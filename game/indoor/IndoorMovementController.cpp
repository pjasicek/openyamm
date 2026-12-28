#include "game/indoor/IndoorMovementController.h"
#include "game/indoor/IndoorMovers.h"

#include "game/FaceEnums.h"
#include "game/indoor/IndoorCollisionPrimitives.h"
#include "game/StringUtils.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <span>
#include <sstream>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr float MaximumRise = 50.0f;
constexpr float MaximumDrop = 160.0f;
constexpr float MaximumStepUpFromCurrentFootZ = MaximumRise;
constexpr float MaximumUphillSlopeNormalZ = 0.70767211914f;
// A monster climbs what counts as a walkable floor, from normal Z 45000/65536 up as in MM8 (IndoorGeometryUtils'
// WalkableSlopeNormalZ): routes are planned over those floors, and MM6-MM8 build most of their ramps at exactly 45
// degrees (0.70711), which the limit above refused (OY-878).
constexpr float ActorUphillSlopeNormalZ = 0.68664550781f;
constexpr float SlideFactor = 0.89263916f;
constexpr float SteepFloorSlideHorizontalSpeed = 10.0f;
constexpr float SteepFloorSlideDownSpeed = 20.0f;
constexpr float GravityPerSecond = 960.0f;
constexpr float GroundSnapSlack = 8.0f;
constexpr float SquatBodyLeadingProbeDistance = 64.0f;
// How far a flyer's back may stand in a ceiling: contact rounding, not a way in.
constexpr float FlyerCeilingSlack = 1.0f;
constexpr float CoplanarFloorHeightTolerance = 1.0f;
constexpr float FlatTreadNormalZ = 0.999f;
// A walkable slope's edge this far above the feet is stepped onto (a flat tread only from GroundSnapSlack up).
constexpr float SlopeFootStepSlack = 0.5f;
constexpr float CylinderCollisionHorizontalEpsilon = 0.0001f;
constexpr float SteepFloorUphillEpsilon = 0.01f;
constexpr float IndoorMovementSubstepDistance = 24.0f;
constexpr int MaxIndoorMovementSubsteps = 64;
constexpr float WallOverlapRecoveryMinVelocity = 480.0f;
constexpr float BlockedWallMinimumUsefulResponseDistance = 0.25f;
// How far along its slide round a decoration or sprite object an actor looks for the wall that slide would pin it to
// (D-208), in combined radii of the body and the collider.
constexpr float RoundColliderWallLookaheadRadii = 4.0f;
constexpr uint8_t StuckAirborneRecoveryRetrySteps = 32;
// At least the edge slack the floor sampler allows around a face's bounds (IndoorGeometryUtils' FloorSlack).
constexpr float SupportFaceBoundsSlack = 16.0f;

bool hasCylinderCollisionHorizontalComponent(float x, float y)
{
    return x * x + y * y > CylinderCollisionHorizontalEpsilon * CylinderCollisionHorizontalEpsilon;
}

int indoorMovementSubstepCount(
    const IndoorMoveState &state,
    float desiredVelocityX,
    float desiredVelocityY,
    bool jumpRequested,
    float deltaSeconds,
    float jumpVelocity,
    float gravityPerSecond
)
{
    const float horizontalVelocity =
        std::sqrt(desiredVelocityX * desiredVelocityX + desiredVelocityY * desiredVelocityY);
    const float horizontalDistance = horizontalVelocity * deltaSeconds;
    const float jumpSpeed = jumpRequested ? jumpVelocity : 0.0f;
    const float verticalSpeed = std::max(std::fabs(state.verticalVelocity), jumpSpeed);
    const float verticalDistance = verticalSpeed * deltaSeconds + gravityPerSecond * deltaSeconds * deltaSeconds;
    const float movementDistance = std::max(horizontalDistance, verticalDistance);

    if (movementDistance <= IndoorMovementSubstepDistance)
    {
        return 1;
    }

    const int substepCount = static_cast<int>(std::ceil(movementDistance / IndoorMovementSubstepDistance));
    return std::clamp(substepCount, 1, MaxIndoorMovementSubsteps);
}

const char *indoorTraceFaceKindName(IndoorFaceKind kind)
{
    switch (kind)
    {
        case IndoorFaceKind::Unknown:
            return "unknown";
        case IndoorFaceKind::Floor:
            return "floor";
        case IndoorFaceKind::Ceiling:
            return "ceiling";
        case IndoorFaceKind::Wall:
            return "wall";
    }

    return "unknown";
}

bool indoorFloorTooSteepForUphillStep(
    const IndoorMapData &indoorMapData,
    const MapDeltaData *pMapDeltaData,
    const IndoorFloorSample &floor,
    float currentFootZ,
    float uphillSlopeNormalZ
)
{
    if (!floor.hasFloor
        || floor.faceIndex >= indoorMapData.faces.size()
        || floor.normalZ <= 0.0f
        || floor.normalZ >= uphillSlopeNormalZ)
    {
        return false;
    }

    if (!floor.isWalkable)
    {
        return floor.height > currentFootZ + SteepFloorUphillEpsilon;
    }

    if (floor.height <= currentFootZ + GroundSnapSlack)
    {
        return false;
    }

    const IndoorFace &face = indoorMapData.faces[floor.faceIndex];
    const uint32_t attributes =
        pMapDeltaData != nullptr && floor.faceIndex < pMapDeltaData->faceAttributes.size()
            ? pMapDeltaData->faceAttributes[floor.faceIndex]
            : face.attributes;

    if (face.facetType == 4 && hasFaceAttribute(attributes, FaceAttribute::Invisible))
    {
        return false;
    }

    return true;
}

// The limit matters only where a floor (IndoorFaceKind::Floor) and a steep one are told apart; callers that ask about
// walls, or treat both alike, leave the default.
bool indoorFaceIsSteepFloorCollisionSurface(
    const IndoorFaceGeometryData &geometry, float uphillSlopeNormalZ = MaximumUphillSlopeNormalZ)
{
    if (geometry.normal.z < IndoorMinimumSteepFloorNormalZ || geometry.normal.z >= uphillSlopeNormalZ)
    {
        return false;
    }

    if (geometry.facetType == 4 && hasFaceAttribute(geometry.attributes, FaceAttribute::Invisible))
    {
        return false;
    }

    return geometry.facetType == 3 || geometry.facetType == 4 || geometry.kind == IndoorFaceKind::Floor;
}

bool indoorFaceBlocksAsWallOverlap(const IndoorFaceGeometryData &geometry, float footZ)
{
    if (geometry.kind != IndoorFaceKind::Wall
        || geometry.isPortal
        || hasFaceAttribute(geometry.attributes, FaceAttribute::Untouchable)
        || geometry.maxZ <= footZ + MaximumRise)
    {
        return false;
    }

    return !indoorFaceIsSteepFloorCollisionSurface(geometry);
}

bool indoorFaceBlocksPathRecovery(const IndoorFaceGeometryData &geometry, float footZ, float uphillSlopeNormalZ)
{
    if (indoorFaceBlocksAsWallOverlap(geometry, footZ))
    {
        return true;
    }

    if (geometry.isPortal
        || hasFaceAttribute(geometry.attributes, FaceAttribute::Untouchable)
        || geometry.maxZ <= footZ + MaximumRise
        || !indoorFaceIsSteepFloorCollisionSurface(geometry, uphillSlopeNormalZ))
    {
        return false;
    }

    return hasCylinderCollisionHorizontalComponent(geometry.normal.x, geometry.normal.y);
}

// A face wholly over the head of a squat body. Its sweep spheres sit at its radius and reach 2R up, over a head H high:
// it would stop under a slab with room to pass (the landing of the Thousand Terrors' spiral).
bool indoorFaceIsOverSquatBodyHead(const IndoorFaceGeometryData &geometry, const IndoorBodyDimensions &body, float footZ)
{
    return body.height < 2.0f * body.radius && geometry.minZ >= footZ + body.height;
}

// The point inside the face's outline seen from above (a face that is not vertical).
bool indoorPointInsideFaceOutlineXY(const IndoorFaceGeometryData &geometry, float x, float y)
{
    bool inside = false;
    const size_t count = geometry.vertices.size();
    for (size_t index = 0, previous = count - 1; index < count; previous = index++)
    {
        const bx::Vec3 &a = geometry.vertices[index];
        const bx::Vec3 &b = geometry.vertices[previous];
        if ((a.y > y) != (b.y > y) && x < a.x + (y - a.y) * (b.x - a.x) / (b.y - a.y))
        {
            inside = !inside;
        }
    }
    return inside;
}

// The face's outline seen from above: the point itself when it lies inside, else the nearest point on an edge.
bx::Vec3 indoorNearestFaceOutlinePointXY(const IndoorFaceGeometryData &geometry, float x, float y)
{
    if (geometry.vertices.empty() || indoorPointInsideFaceOutlineXY(geometry, x, y))
    {
        return {x, y, 0.0f};
    }

    bx::Vec3 nearest = {geometry.vertices.front().x, geometry.vertices.front().y, 0.0f};
    float nearestDistanceSquared = std::numeric_limits<float>::max();
    const size_t count = geometry.vertices.size();

    for (size_t index = 0, previous = count - 1; index < count; previous = index++)
    {
        const float ax = geometry.vertices[previous].x;
        const float ay = geometry.vertices[previous].y;
        const float edgeX = geometry.vertices[index].x - ax;
        const float edgeY = geometry.vertices[index].y - ay;
        const float edgeLengthSquared = edgeX * edgeX + edgeY * edgeY;
        const float t = edgeLengthSquared > 0.0f
            ? std::clamp(((x - ax) * edgeX + (y - ay) * edgeY) / edgeLengthSquared, 0.0f, 1.0f)
            : 0.0f;
        const float pointX = ax + edgeX * t;
        const float pointY = ay + edgeY * t;
        const float distanceSquared = (x - pointX) * (x - pointX) + (y - pointY) * (y - pointY);

        if (distanceSquared < nearestDistanceSquared)
        {
            nearestDistanceSquared = distanceSquared;
            nearest = {pointX, pointY, 0.0f};
        }
    }

    return nearest;
}

bool indoorBodyStartsInsideSteepFloorSweepRadius(
    const IndoorFaceGeometryData &geometry,
    const IndoorBodyDimensions &body,
    float x,
    float y,
    float footZ,
    float uphillSlopeNormalZ
)
{
    if (!indoorFaceIsSteepFloorCollisionSurface(geometry, uphillSlopeNormalZ) || geometry.vertices.empty())
    {
        return false;
    }

    // Not a body under the slope itself: standing within the face's outline, below its surface there, it walks into
    // the face (a cliff of MM9 terrain rising over a floor that runs on under it) and must collide; excused, it walked
    // through the Isle of Ashes' cliffs. A neighbour's plane extended past its edge (cave floor seams) still excuses.
    if (calculateIndoorFaceHeight(geometry, x, y) > footZ + GroundSnapSlack
        && indoorPointInsideFaceOutlineXY(geometry, x, y))
    {
        return false;
    }

    const float lowHeightOffset = std::max(0.0f, body.radius);
    const float highHeightOffset = std::max(lowHeightOffset, body.height - body.radius);
    const float midHeightOffset = (lowHeightOffset + highHeightOffset) * 0.5f;
    const std::array<float, 3> heightOffsets = {{lowHeightOffset, midHeightOffset, highHeightOffset}};

    for (float heightOffset : heightOffsets)
    {
        const bx::Vec3 sphereCenter = {x, y, footZ + heightOffset};
        const bx::Vec3 delta = {
            sphereCenter.x - geometry.vertices.front().x,
            sphereCenter.y - geometry.vertices.front().y,
            sphereCenter.z - geometry.vertices.front().z
        };
        const float planeDistance =
            std::fabs(delta.x * geometry.normal.x + delta.y * geometry.normal.y + delta.z * geometry.normal.z);

        if (planeDistance <= body.radius + 0.5f)
        {
            return true;
        }
    }

    return false;
}

bx::Vec3 applySteepFloorCollisionResponse(
    const bx::Vec3 &step,
    const IndoorFaceGeometryData *pGeometry,
    float deltaSeconds,
    float uphillSlopeNormalZ
)
{
    if (pGeometry == nullptr || !indoorFaceIsSteepFloorCollisionSurface(*pGeometry, uphillSlopeNormalZ))
    {
        return step;
    }

    bx::Vec3 response = step;

    if (response.z > 0.0f)
    {
        response.z = 0.0f;
    }

    response.x += pGeometry->normal.x * SteepFloorSlideHorizontalSpeed * deltaSeconds;
    response.y += pGeometry->normal.y * SteepFloorSlideHorizontalSpeed * deltaSeconds;
    response.z -= SteepFloorSlideDownSpeed * deltaSeconds;
    return response;
}

bool indoorFaceIsInvisibleSupportRamp(const IndoorFace &face, uint32_t attributes)
{
    return face.facetType == 4 && hasFaceAttribute(attributes, FaceAttribute::Invisible);
}

void appendUniqueFaceId(std::vector<uint16_t> &faceIds, uint16_t faceId)
{
    if (std::find(faceIds.begin(), faceIds.end(), faceId) == faceIds.end())
    {
        faceIds.push_back(faceId);
    }
}

void appendValidSectorId(const IndoorMapData &indoorMapData, std::vector<uint16_t> &sectorIds, uint16_t sectorId)
{
    if (sectorId >= indoorMapData.sectors.size())
    {
        return;
    }

    if (std::find(sectorIds.begin(), sectorIds.end(), sectorId) == sectorIds.end())
    {
        sectorIds.push_back(sectorId);
    }
}

IndoorFloorSample sampleInvisibleSupportFaceWithFootprint(
    const IndoorMapData &indoorMapData,
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    uint16_t faceId,
    float x,
    float y,
    float z,
    float maxRise,
    float maxDrop,
    float radius,
    const std::vector<uint8_t> *pFaceExclusionMask
)
{
    if (faceId >= indoorMapData.faces.size())
    {
        return {};
    }

    const IndoorFaceGeometryData *pGeometry = geometryCache.geometryForFace(indoorMapData, vertices, faceId);

    if (pGeometry == nullptr
        || pGeometry->kind != IndoorFaceKind::Floor
        || !pGeometry->isWalkable
        || !indoorFaceIsInvisibleSupportRamp(indoorMapData.faces[faceId], pGeometry->attributes))
    {
        return {};
    }

    const float probeRadius = std::max(radius, 0.0f);

    // Every map's ramps are tried on each step of each body: skip the ones no probe of the footprint can reach.
    if (x + probeRadius < pGeometry->minX - SupportFaceBoundsSlack
        || x - probeRadius > pGeometry->maxX + SupportFaceBoundsSlack
        || y + probeRadius < pGeometry->minY - SupportFaceBoundsSlack
        || y - probeRadius > pGeometry->maxY + SupportFaceBoundsSlack)
    {
        return {};
    }

    const float diagonalProbeRadius = probeRadius * 0.70710678f;
    const std::array<std::pair<float, float>, 9> probes = {{
        {0.0f, 0.0f},
        {probeRadius, 0.0f},
        {-probeRadius, 0.0f},
        {0.0f, probeRadius},
        {0.0f, -probeRadius},
        {diagonalProbeRadius, diagonalProbeRadius},
        {diagonalProbeRadius, -diagonalProbeRadius},
        {-diagonalProbeRadius, diagonalProbeRadius},
        {-diagonalProbeRadius, -diagonalProbeRadius},
    }};

    for (const std::pair<float, float> &probe : probes)
    {
        const IndoorFloorSample probeSample = sampleIndoorFloorOnFace(
            indoorMapData,
            vertices,
            faceId,
            x + probe.first,
            y + probe.second,
            z,
            maxRise,
            maxDrop,
            pFaceExclusionMask,
            &geometryCache);

        if (!probeSample.hasFloor)
        {
            continue;
        }

        const float centerHeight = calculateIndoorFaceHeight(*pGeometry, x, y);
        const float centerDelta = centerHeight - z;

        if (centerDelta > maxRise || centerDelta < -maxDrop)
        {
            continue;
        }

        IndoorFloorSample sample = probeSample;
        sample.height = centerHeight;
        sample.normalZ = pGeometry->normal.z;
        sample.sectorId = static_cast<int16_t>(pGeometry->sectorId);
        sample.faceIndex = faceId;
        return sample;
    }

    return {};
}

IndoorFloorSample sampleMechanismSupportFaceWithFootprint(
    const IndoorMapData &indoorMapData,
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    uint16_t faceId,
    float x,
    float y,
    float z,
    float maxRise,
    float maxDrop,
    float radius,
    const std::vector<uint8_t> *pFaceExclusionMask
)
{
    if (faceId >= indoorMapData.faces.size())
    {
        return {};
    }

    const IndoorFaceGeometryData *pGeometry = geometryCache.geometryForFace(indoorMapData, vertices, faceId);

    if (pGeometry == nullptr || pGeometry->kind != IndoorFaceKind::Floor || !pGeometry->isWalkable)
    {
        return {};
    }

    const IndoorFloorSample centerSample = sampleIndoorFloorOnFace(
        indoorMapData,
        vertices,
        faceId,
        x,
        y,
        z,
        maxRise,
        maxDrop,
        pFaceExclusionMask,
        &geometryCache);

    if (!centerSample.hasFloor)
    {
        return {};
    }

    const float probeRadius = std::max(radius, 0.0f);

    if (probeRadius <= 0.0f)
    {
        return centerSample;
    }

    const float diagonalProbeRadius = probeRadius * 0.70710678f;
    const std::array<std::pair<float, float>, 8> probes = {{
        {probeRadius, 0.0f},
        {-probeRadius, 0.0f},
        {0.0f, probeRadius},
        {0.0f, -probeRadius},
        {diagonalProbeRadius, diagonalProbeRadius},
        {diagonalProbeRadius, -diagonalProbeRadius},
        {-diagonalProbeRadius, diagonalProbeRadius},
        {-diagonalProbeRadius, -diagonalProbeRadius},
    }};

    for (const std::pair<float, float> &probe : probes)
    {
        const IndoorFloorSample probeSample = sampleIndoorFloorOnFace(
            indoorMapData,
            vertices,
            faceId,
            x + probe.first,
            y + probe.second,
            z,
            maxRise,
            maxDrop,
            pFaceExclusionMask,
            &geometryCache);

        if (!probeSample.hasFloor)
        {
            return {};
        }
    }

    return centerSample;
}

float resolveDoorDistance(
    const MapDeltaDoor &door,
    const std::optional<EventRuntimeState> *pEventRuntimeState
)
{
    RuntimeMechanismState runtimeMechanism = {};
    runtimeMechanism.state = door.state;
    runtimeMechanism.timeSinceTriggeredMs = static_cast<float>(door.timeSinceTriggered);
    runtimeMechanism.currentDistance = EventRuntime::calculateMechanismDistance(door, runtimeMechanism);
    runtimeMechanism.isMoving =
        door.state == static_cast<uint16_t>(EvtMechanismState::Opening)
        || door.state == static_cast<uint16_t>(EvtMechanismState::Closing);

    if (pEventRuntimeState != nullptr && pEventRuntimeState->has_value())
    {
        const std::unordered_map<uint32_t, RuntimeMechanismState>::const_iterator iterator =
            (*pEventRuntimeState)->mechanisms.find(door.doorId);

        if (iterator != (*pEventRuntimeState)->mechanisms.end())
        {
            runtimeMechanism = iterator->second;
        }
    }

    return runtimeMechanism.currentDistance;
}

int8_t resolveDoorRotationDirection(
    const MapDeltaDoor &door,
    const std::optional<EventRuntimeState> *pEventRuntimeState
)
{
    if (pEventRuntimeState != nullptr && pEventRuntimeState->has_value())
    {
        const std::unordered_map<uint32_t, RuntimeMechanismState>::const_iterator iterator =
            (*pEventRuntimeState)->mechanisms.find(door.doorId);

        if (iterator != (*pEventRuntimeState)->mechanisms.end())
        {
            return iterator->second.rotationDirection;
        }
    }

    return 1;
}

float resolveDoorSpinDegrees(const MapDeltaDoor &door, const std::optional<EventRuntimeState> *pEventRuntimeState)
{
    if (pEventRuntimeState != nullptr && pEventRuntimeState->has_value())
    {
        const auto iterator = (*pEventRuntimeState)->mechanisms.find(door.doorId);

        if (iterator != (*pEventRuntimeState)->mechanisms.end())
        {
            return iterator->second.spinDegrees;
        }
    }

    return 0.0f;
}

IndoorSweptBody buildPrimitiveSweptBody(
    float x,
    float y,
    float footZ,
    const IndoorBodyDimensions &body
)
{
    IndoorSweptBody sweptBody = {};
    const float lowHeightOffset = std::max(0.0f, body.radius);
    const float highHeightOffset = std::max(lowHeightOffset, body.height - body.radius);

    sweptBody.lowSphere.center = {x, y, footZ + lowHeightOffset};
    sweptBody.lowSphere.radius = body.radius;
    sweptBody.lowSphere.heightOffset = lowHeightOffset;
    sweptBody.highSphere.center = {x, y, footZ + highHeightOffset};
    sweptBody.highSphere.radius = body.radius;
    sweptBody.highSphere.heightOffset = highHeightOffset;
    return sweptBody;
}

float movementDistance(float movementX, float movementY, float movementZ)
{
    return std::sqrt(movementX * movementX + movementY * movementY + movementZ * movementZ);
}

bx::Vec3 movementDirection(float movementX, float movementY, float movementZ)
{
    const float distance = movementDistance(movementX, movementY, movementZ);

    if (distance <= 0.0001f)
    {
        return {0.0f, 0.0f, 0.0f};
    }

    return {movementX / distance, movementY / distance, movementZ / distance};
}

float dotVec(const bx::Vec3 &lhs, const bx::Vec3 &rhs)
{
    return lhs.x * rhs.x + lhs.y * rhs.y + lhs.z * rhs.z;
}

bx::Vec3 addVec(const bx::Vec3 &lhs, const bx::Vec3 &rhs)
{
    return {lhs.x + rhs.x, lhs.y + rhs.y, lhs.z + rhs.z};
}

bx::Vec3 subtractVec(const bx::Vec3 &lhs, const bx::Vec3 &rhs)
{
    return {lhs.x - rhs.x, lhs.y - rhs.y, lhs.z - rhs.z};
}

bx::Vec3 scaleVec(const bx::Vec3 &value, float scale)
{
    return {value.x * scale, value.y * scale, value.z * scale};
}

float lengthVec(const bx::Vec3 &value)
{
    return std::sqrt(dotVec(value, value));
}

bx::Vec3 normalizeVec(const bx::Vec3 &value)
{
    const float length = lengthVec(value);

    if (length <= 0.0001f)
    {
        return {0.0f, 0.0f, 0.0f};
    }

    return scaleVec(value, 1.0f / length);
}

// What the sector face grid depends on besides the map: the doors' faces, vertices and travel.
uint64_t indoorDoorLayoutSignature(const MapDeltaData *pMapDeltaData)
{
    uint64_t hash = 14695981039346656037ull;
    const auto mix = [&hash](uint64_t value)
    {
        hash = (hash ^ value) * 1099511628211ull;
    };

    if (pMapDeltaData == nullptr)
    {
        return hash;
    }

    mix(pMapDeltaData->doors.size());

    for (const MapDeltaDoor &door : pMapDeltaData->doors)
    {
        mix(door.doorId);
        mix(static_cast<uint32_t>(door.directionX));
        mix(static_cast<uint32_t>(door.directionY));
        mix(static_cast<uint32_t>(door.directionZ));
        mix(door.moveLength);

        for (const std::vector<uint16_t> *pList : {&door.vertexIds, &door.faceIds})
        {
            mix(pList->size());

            for (uint16_t value : *pList)
            {
                mix(value);
            }
        }

        for (const std::vector<int16_t> *pList : {&door.xOffsets, &door.yOffsets, &door.zOffsets})
        {
            mix(pList->size());

            for (int16_t value : *pList)
            {
                mix(static_cast<uint16_t>(value));
            }
        }
    }

    return hash;
}
}

IndoorMovementController::IndoorMovementController(
    const IndoorMapData &indoorMapData,
    const std::optional<MapDeltaData> *pMapDeltaData,
    const std::optional<EventRuntimeState> *pEventRuntimeState
)
    : m_pIndoorMapData(&indoorMapData)
    , m_pMapDeltaData(pMapDeltaData)
    , m_pEventRuntimeState(pEventRuntimeState)
{
}

void IndoorMovementController::setSlopeRule(IndoorSlopeRule slopeRule)
{
    m_slopeRule = slopeRule;
}

void IndoorMovementController::setBlockedByActorBarriers(bool blocked)
{
    if (m_blockedByActorBarriers != blocked)
    {
        m_blockedByActorBarriers = blocked;
        invalidateRuntimeGeometryCache();
    }
}

void IndoorMovementController::setActorColliders(const std::vector<IndoorActorCollision> &actorColliders)
{
    m_actorColliders = actorColliders;
}

void IndoorMovementController::updateActorColliderPosition(size_t actorIndex, int16_t sectorId, float x, float y, float z)
{
    for (IndoorActorCollision &collider : m_actorColliders)
    {
        if (collider.actorIndex != actorIndex)
        {
            continue;
        }

        collider.sectorId = sectorId;
        collider.x = x;
        collider.y = y;
        collider.z = z;
        return;
    }
}

void IndoorMovementController::setDecorationColliders(const std::vector<IndoorCylinderCollision> &decorationColliders)
{
    m_decorationColliders = decorationColliders;
}

void IndoorMovementController::setSpriteObjectColliders(
    const std::vector<IndoorCylinderCollision> &spriteObjectColliders)
{
    m_spriteObjectColliders = spriteObjectColliders;
}

void IndoorMovementController::invalidateRuntimeGeometryCache()
{
    // The sector face grid and the sector list ranks outlive face changes (refreshRuntimeGeometryCache checks the
    // door layout the grid was built for).
    IndoorSectorFaceGrid sectorFaceGrid = std::move(m_runtimeGeometryCache.sectorFaceGrid);
    std::vector<std::vector<std::pair<int16_t, uint32_t>>> faceSectorListRanks =
        std::move(m_runtimeGeometryCache.faceSectorListRanks);
    const bool sectorFaceGridBuilt = m_runtimeGeometryCache.sectorFaceGridBuilt;
    const uint64_t sectorFaceGridDoorSignature = m_runtimeGeometryCache.sectorFaceGridDoorSignature;
    const bool faceSectorListRanksBuilt = m_runtimeGeometryCache.faceSectorListRanksBuilt;
    m_runtimeGeometryCache = {};
    m_runtimeGeometryCache.sectorFaceGrid = std::move(sectorFaceGrid);
    m_runtimeGeometryCache.faceSectorListRanks = std::move(faceSectorListRanks);
    m_runtimeGeometryCache.sectorFaceGridBuilt = sectorFaceGridBuilt;
    m_runtimeGeometryCache.sectorFaceGridDoorSignature = sectorFaceGridDoorSignature;
    m_runtimeGeometryCache.faceSectorListRanksBuilt = faceSectorListRanksBuilt;
}

void IndoorMovementController::applyMechanismGeometryUpdate(const std::vector<uint32_t> &changedDoorIds)
{
    if (!m_runtimeGeometryCache.valid
        || m_pMapDeltaData == nullptr
        || !m_pMapDeltaData->has_value()
        || changedDoorIds.empty())
    {
        return;
    }

    const std::vector<MapDeltaDoor> &doors = (*m_pMapDeltaData)->doors;

    for (uint32_t changedDoorId : changedDoorIds)
    {
        const std::vector<MapDeltaDoor>::const_iterator doorIterator =
            std::find_if(
                doors.begin(),
                doors.end(),
                [changedDoorId](const MapDeltaDoor &door)
                {
                    return door.doorId == changedDoorId;
                });

        if (doorIterator == doors.end())
        {
            continue;
        }

        const MapDeltaDoor &door = *doorIterator;
        const float distance = resolveDoorDistance(door, m_pEventRuntimeState);
        applyIndoorMechanismDoorToVertices(
            door,
            findIndoorMoverDefinition(*m_pIndoorMapData, door.doorId),
            distance,
            resolveDoorRotationDirection(door, m_pEventRuntimeState),
            m_runtimeGeometryCache.vertices,
            resolveDoorSpinDegrees(door, m_pEventRuntimeState));

        for (uint16_t faceId : door.faceIds)
        {
            m_runtimeGeometryCache.geometryCache.invalidateFace(faceId);
        }
    }
}

uint32_t IndoorMovementController::effectiveFaceAttributes(size_t faceId, const MapDeltaData *pMapDeltaData) const
{
    return pMapDeltaData != nullptr && faceId < pMapDeltaData->faceAttributes.size()
        ? pMapDeltaData->faceAttributes[faceId]
        : m_pIndoorMapData->faces[faceId].attributes;
}

void IndoorMovementController::refreshRuntimeGeometryCache() const
{
    if (m_pIndoorMapData == nullptr)
    {
        return;
    }

    const MapDeltaData *pMapDeltaData =
        m_pMapDeltaData != nullptr && m_pMapDeltaData->has_value() ? &m_pMapDeltaData->value() : nullptr;
    const uint64_t surfaceRevision = pMapDeltaData != nullptr ? pMapDeltaData->surfaceRevision : 0;
    // The cache points at this controller's own grid (a copied or moved controller re-attaches its copy here).
    m_runtimeGeometryCache.geometryCache.setSectorFaceGrid(&m_runtimeGeometryCache.sectorFaceGrid);

    if (m_runtimeGeometryCache.valid && m_runtimeGeometryCache.surfaceRevision == surfaceRevision)
    {
        return;
    }

    const EventRuntimeState *pEventRuntimeState =
        m_pEventRuntimeState != nullptr && m_pEventRuntimeState->has_value() ? &m_pEventRuntimeState->value() : nullptr;
    std::vector<IndoorVertex> vertices = buildIndoorMechanismAdjustedVertices(
        *m_pIndoorMapData,
        pMapDeltaData,
        pEventRuntimeState);

    // Face bits changed and no face moved (a face hidden or made untouchable, a destructible broken): the changed faces
    // alone are redone. Redoing every face's geometry for the masks cost a region-sized map 20-45 ms (2026-11-11).
    if (m_runtimeGeometryCache.valid
        && pMapDeltaData != nullptr
        && m_runtimeGeometryCache.faceAttributes.size() == m_pIndoorMapData->faces.size()
        && std::equal(vertices.begin(), vertices.end(), m_runtimeGeometryCache.vertices.begin(),
            m_runtimeGeometryCache.vertices.end(),
            [](const IndoorVertex &a, const IndoorVertex &b)
            {
                return a.x == b.x && a.y == b.y && a.z == b.z;
            }))
    {
        refreshChangedFaceAttributes(*pMapDeltaData);
        m_runtimeGeometryCache.surfaceRevision = surfaceRevision;
        return;
    }

    m_runtimeGeometryCache.vertices = std::move(vertices);
    // OE updates moved mechanism vertices in-place, then floor and wall collision use that current geometry.
    // Do not add open/closed masking here: platforms, stairs, plates, and doors all need their moved faces sampled.
    m_runtimeGeometryCache.nonBlockingMechanismFaceMask.clear();
    m_runtimeGeometryCache.mechanismBlockingFaceMask.clear();
    m_runtimeGeometryCache.actorSupportFaceMask.clear();
    m_runtimeGeometryCache.mechanismSupportFaceIds.clear();
    m_runtimeGeometryCache.sectorMechanismSupportFaceIds.clear();
    m_runtimeGeometryCache.invisibleSupportRampFaceIds.clear();
    m_runtimeGeometryCache.collisionFaceMask = buildCollisionFaceMask();
    m_runtimeGeometryCache.actorBarrierFaceMask.clear();
    if (m_blockedByActorBarriers && !m_pIndoorMapData->actorBarrierFaceIds.empty())
    {
        m_runtimeGeometryCache.actorBarrierFaceMask.assign(m_pIndoorMapData->faces.size(), 0);
        for (uint16_t faceId : m_pIndoorMapData->actorBarrierFaceIds)
        {
            if (faceId < m_runtimeGeometryCache.actorBarrierFaceMask.size())
            {
                m_runtimeGeometryCache.actorBarrierFaceMask[faceId] = 1;
            }
        }
    }
    m_runtimeGeometryCache.geometryCache.reset(m_pIndoorMapData->faces.size());
    // The grid places the faces no door moves by their bounds and those sliding doors move by their whole travel,
    // so only another door layout (another map state) needs a new one: a face hidden, a moving door or a broken
    // window keeps it (IndoorSectorFaceGrid.h).
    const uint64_t doorLayoutSignature = indoorDoorLayoutSignature(pMapDeltaData);
    if (!m_runtimeGeometryCache.sectorFaceGridBuilt
        || m_runtimeGeometryCache.sectorFaceGridDoorSignature != doorLayoutSignature)
    {
        m_runtimeGeometryCache.sectorFaceGrid.build(
            *m_pIndoorMapData, m_runtimeGeometryCache.vertices, pMapDeltaData);
        m_runtimeGeometryCache.sectorFaceGridBuilt = true;
        m_runtimeGeometryCache.sectorFaceGridDoorSignature = doorLayoutSignature;
    }
    m_runtimeGeometryCache.geometryCache.setSectorFaceGrid(&m_runtimeGeometryCache.sectorFaceGrid);
    std::vector<std::vector<std::pair<int16_t, uint32_t>>> &ranks = m_runtimeGeometryCache.faceSectorListRanks;
    // The sector lists are the map's own: built once.
    if (!m_runtimeGeometryCache.faceSectorListRanksBuilt)
    {
        ranks.assign(m_pIndoorMapData->faces.size(), {});
        for (size_t sectorId = 0; sectorId < m_pIndoorMapData->sectors.size(); ++sectorId)
        {
            const IndoorSector &sector = m_pIndoorMapData->sectors[sectorId];
            uint32_t rank = 0;
            for (const std::vector<uint16_t> *pList :
                {&sector.floorFaceIds, &sector.wallFaceIds, &sector.ceilingFaceIds})
            {
                for (uint16_t faceId : *pList)
                {
                    if (faceId < ranks.size())
                    {
                        ranks[faceId].push_back({static_cast<int16_t>(sectorId), rank});
                    }
                    ++rank;
                }
            }
        }
        m_runtimeGeometryCache.faceSectorListRanksBuilt = true;
    }

    m_runtimeGeometryCache.surfaceRevision = surfaceRevision;
    m_runtimeGeometryCache.geometryCache.setAttributeOverrides(pMapDeltaData);

    if (pMapDeltaData != nullptr)
    {
        rebuildMechanismSupportFaceIds(*pMapDeltaData);
    }

    m_runtimeGeometryCache.faceAttributes.resize(m_pIndoorMapData->faces.size());
    for (size_t faceId = 0; faceId < m_pIndoorMapData->faces.size(); ++faceId)
    {
        m_runtimeGeometryCache.faceAttributes[faceId] = effectiveFaceAttributes(faceId, pMapDeltaData);

        if (faceIsCachedInvisibleSupportRamp(faceId, pMapDeltaData))
        {
            m_runtimeGeometryCache.invisibleSupportRampFaceIds.push_back(static_cast<uint16_t>(faceId));
        }
    }

    m_runtimeGeometryCache.actorSupportFaceMask.assign(m_pIndoorMapData->faces.size(), 0);
    for (size_t faceId = 0; faceId < m_pIndoorMapData->faces.size(); ++faceId)
    {
        m_runtimeGeometryCache.actorSupportFaceMask[faceId] = faceExcludedFromActorSupport(faceId) ? 1 : 0;
    }

    m_runtimeGeometryCache.valid = true;
}

void IndoorMovementController::refreshChangedFaceAttributes(const MapDeltaData &mapDeltaData) const
{
    RuntimeGeometryCache &cache = m_runtimeGeometryCache;
    std::vector<size_t> changedFaces;

    for (size_t faceId = 0; faceId < m_pIndoorMapData->faces.size(); ++faceId)
    {
        const uint32_t attributes = effectiveFaceAttributes(faceId, &mapDeltaData);

        if (attributes != cache.faceAttributes[faceId])
        {
            cache.faceAttributes[faceId] = attributes;
            changedFaces.push_back(faceId);
        }
    }

    // The geometry cache rebuilds a changed face when next asked for (IndoorFaceGeometryCache::geometryForFace).
    cache.geometryCache.setAttributeOverrides(&mapDeltaData);

    for (size_t faceId : changedFaces)
    {
        if (faceId < cache.actorSupportFaceMask.size())
        {
            cache.actorSupportFaceMask[faceId] = faceExcludedFromActorSupport(faceId) ? 1 : 0;
        }

        // The ramp list stays in face order, as a full build makes it.
        std::vector<uint16_t> &ramps = cache.invisibleSupportRampFaceIds;
        const std::vector<uint16_t>::iterator place = std::lower_bound(ramps.begin(), ramps.end(), faceId);
        const bool listed = place != ramps.end() && *place == faceId;
        const bool ramp = faceIsCachedInvisibleSupportRamp(faceId, &mapDeltaData);

        if (listed && !ramp)
        {
            ramps.erase(place);
        }
        else if (!listed && ramp)
        {
            ramps.insert(place, static_cast<uint16_t>(faceId));
        }
    }

    // A carrying door's face may have stopped or started to be a floor the party stands on.
    for (const MapDeltaDoor &door : mapDeltaData.doors)
    {
        for (uint16_t faceId : door.faceIds)
        {
            if (std::binary_search(changedFaces.begin(), changedFaces.end(), size_t(faceId)))
            {
                rebuildMechanismSupportFaceIds(mapDeltaData);
                return;
            }
        }
    }
}

void IndoorMovementController::rebuildMechanismSupportFaceIds(const MapDeltaData &mapDeltaData) const
{
    m_runtimeGeometryCache.mechanismSupportFaceIds.clear();
    std::vector<uint8_t> seenMechanismSupportFaces(m_pIndoorMapData->faces.size(), 0);
    const std::vector<std::vector<uint16_t>> neighboringSectorIds = buildNeighboringIndoorSectorIds(*m_pIndoorMapData);
    m_runtimeGeometryCache.sectorMechanismSupportFaceIds.assign(m_pIndoorMapData->sectors.size(), {});
    for (const MapDeltaDoor &door : mapDeltaData.doors)
    {
        // A carrying rotating mover's faces all may be floors at some point of its swing (the sampler checks).
        const IndoorMoverDefinition *pMover = findIndoorMoverDefinition(*m_pIndoorMapData, door.doorId);
        const bool rotatingCarrier = pMover != nullptr && pMover->carry && pMover->rotation;

        if (!indoorDoorCarriesPartySupport(door, pMover) && !rotatingCarrier)
        {
            continue;
        }

        for (uint16_t faceId : door.faceIds)
        {
            if (faceId >= seenMechanismSupportFaces.size() || seenMechanismSupportFaces[faceId] != 0)
            {
                continue;
            }

            seenMechanismSupportFaces[faceId] = 1;
            const IndoorFaceGeometryData *pGeometry =
                m_runtimeGeometryCache.geometryCache.geometryForFace(
                    *m_pIndoorMapData,
                    m_runtimeGeometryCache.vertices,
                    faceId);

            if (pGeometry != nullptr
                && (rotatingCarrier || (pGeometry->kind == IndoorFaceKind::Floor && pGeometry->isWalkable)))
            {
                m_runtimeGeometryCache.mechanismSupportFaceIds.push_back(faceId);

                std::vector<uint16_t> faceSectorIds;
                appendValidSectorId(*m_pIndoorMapData, faceSectorIds, pGeometry->sectorId);
                appendValidSectorId(*m_pIndoorMapData, faceSectorIds, pGeometry->backSectorId);

                for (uint16_t faceSectorId : faceSectorIds)
                {
                    if (faceSectorId >= neighboringSectorIds.size())
                    {
                        continue;
                    }

                    for (uint16_t nearbySectorId : neighboringSectorIds[faceSectorId])
                    {
                        if (nearbySectorId < m_runtimeGeometryCache.sectorMechanismSupportFaceIds.size())
                        {
                            appendUniqueFaceId(
                                m_runtimeGeometryCache.sectorMechanismSupportFaceIds[nearbySectorId],
                                faceId);
                        }
                    }
                }
            }
        }
    }
}

bool IndoorMovementController::faceIsCachedInvisibleSupportRamp(size_t faceId, const MapDeltaData *pMapDeltaData) const
{
    // Only an invisible face of the ramp type can be one (its geometry's attributes are these): the rest need no
    // geometry here.
    const IndoorFace &face = m_pIndoorMapData->faces[faceId];

    if (!indoorFaceIsInvisibleSupportRamp(face, effectiveFaceAttributes(faceId, pMapDeltaData))
        || faceId > std::numeric_limits<uint16_t>::max())
    {
        return false;
    }

    const IndoorFaceGeometryData *pGeometry =
        m_runtimeGeometryCache.geometryCache.geometryForFace(
            *m_pIndoorMapData, m_runtimeGeometryCache.vertices, faceId);
    return pGeometry != nullptr
        && pGeometry->kind == IndoorFaceKind::Floor
        && pGeometry->isWalkable
        && indoorFaceIsInvisibleSupportRamp(face, pGeometry->attributes);
}

bool IndoorMovementController::faceExcludedFromActorSupport(size_t faceId) const
{
    const bool excludedByMechanism =
        faceId < m_runtimeGeometryCache.nonBlockingMechanismFaceMask.size()
        && m_runtimeGeometryCache.nonBlockingMechanismFaceMask[faceId] != 0;
    const IndoorFaceGeometryData *pGeometry =
        m_runtimeGeometryCache.geometryCache.geometryForFace(
            *m_pIndoorMapData, m_runtimeGeometryCache.vertices, faceId);
    return excludedByMechanism || pGeometry == nullptr || !pGeometry->isWalkable;
}

const IndoorMovementController::RuntimeGeometryCache &IndoorMovementController::runtimeGeometryCache() const
{
    refreshRuntimeGeometryCache();
    return m_runtimeGeometryCache;
}

bool IndoorMovementController::supportFaceIsSky(size_t faceIndex) const
{
    const std::vector<uint32_t> &attributes = runtimeGeometryCache().faceAttributes;
    return faceIndex < attributes.size() && hasFaceAttribute(attributes[faceIndex], FaceAttribute::IndoorSky);
}

bool IndoorMovementController::supportFaceMoves(size_t faceIndex) const
{
    const std::vector<uint16_t> &faceIds = runtimeGeometryCache().mechanismSupportFaceIds;
    return faceIndex <= std::numeric_limits<uint16_t>::max()
        && std::find(faceIds.begin(), faceIds.end(), static_cast<uint16_t>(faceIndex)) != faceIds.end();
}

bool IndoorMovementController::hasFloorBelow(float x, float y, float z) const
{
    if (m_pIndoorMapData == nullptr)
    {
        return false;
    }

    constexpr float AnyDrop = 1000000.0f;
    const RuntimeGeometryCache &cache = runtimeGeometryCache();

    for (size_t sector = 0; sector < m_pIndoorMapData->sectors.size(); ++sector)
    {
        const std::span<const uint16_t> faceIds = cache.sectorFaceGrid.empty()
            ? std::span<const uint16_t>(m_pIndoorMapData->sectors[sector].floorFaceIds)
            : cache.sectorFaceGrid.floorFacesAt(static_cast<int16_t>(sector), x, y);

        for (uint16_t faceId : faceIds)
        {
            if (sampleIndoorFloorOnFace(*m_pIndoorMapData, cache.vertices, faceId, x, y, z, 0.0f, AnyDrop,
                    &cache.nonBlockingMechanismFaceMask, &m_runtimeGeometryCache.geometryCache).hasFloor)
            {
                return true;
            }
        }
    }

    return false;
}

bool IndoorMovementController::supportFaceIsBurning(size_t faceIndex) const
{
    if (m_pIndoorMapData == nullptr || faceIndex >= m_pIndoorMapData->faces.size())
    {
        return false;
    }

    const IndoorFace &face = m_pIndoorMapData->faces[faceIndex];
    const MapDeltaData *pMapDeltaData =
        m_pMapDeltaData != nullptr && m_pMapDeltaData->has_value() ? &m_pMapDeltaData->value() : nullptr;
    const uint32_t attributes =
        pMapDeltaData != nullptr && faceIndex < pMapDeltaData->faceAttributes.size()
            ? pMapDeltaData->faceAttributes[faceIndex]
            : face.attributes;

    if (hasFaceAttribute(attributes, FaceAttribute::Lava))
    {
        return true;
    }

    const std::string textureName = toLowerCopy(face.textureName);
    return textureName == "lava"
        || textureName == "lavtyl"
        || textureName == "lavatyl"
        || textureName.starts_with("lava");
}

IndoorMoveState IndoorMovementController::resolveGroundedSupportState(
    const IndoorMoveState &state,
    const IndoorBodyDimensions &body
) const
{
    if (m_pIndoorMapData == nullptr || !state.grounded)
    {
        return state;
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    IndoorFaceGeometryCache &geometryCache = m_runtimeGeometryCache.geometryCache;
    const std::vector<IndoorVertex> &vertices = runtimeCache.vertices;
    const std::vector<uint8_t> &supportFaceMask = runtimeCache.actorSupportFaceMask;
    const std::optional<int16_t> preferredSectorId =
        state.sectorId >= 0 ? std::optional<int16_t>(state.sectorId) : std::nullopt;

    const IndoorFloorSample currentSupportFloor =
        state.supportFaceIndex != static_cast<size_t>(-1)
        ? sampleCurrentSupportFloor(
            vertices,
            geometryCache,
            state.supportFaceIndex,
            state.x,
            state.y,
            state.footZ,
            GroundSnapSlack,
            IndoorActorMaxDropHeight,
            body,
            &supportFaceMask)
        : IndoorFloorSample{};

    if (currentSupportFloor.hasFloor && std::fabs(currentSupportFloor.height - state.footZ) <= GroundSnapSlack)
    {
        return state;
    }

    const IndoorFloorSample floor = sampleSupportedFloor(
        vertices,
        geometryCache,
        state.x,
        state.y,
        state.footZ,
        GroundSnapSlack,
        IndoorActorMaxDropHeight,
        body,
        preferredSectorId,
        &supportFaceMask);

    if (!floor.hasFloor || !floor.isWalkable)
    {
        return state;
    }

    if (floor.height > state.footZ + GroundSnapSlack || state.footZ - floor.height > IndoorActorMaxDropHeight)
    {
        return state;
    }

    const std::optional<int16_t> eyeSectorId =
        findIndoorSectorForPoint(
            *m_pIndoorMapData,
            vertices,
            {state.x, state.y, floor.height + body.height},
            &geometryCache,
            false);

    if (!eyeSectorId)
    {
        return state;
    }

    IndoorMoveState resolved = state;
    resolved.footZ = floor.height;
    resolved.verticalVelocity = 0.0f;
    resolved.sectorId = floor.sectorId;
    resolved.eyeSectorId = *eyeSectorId;
    resolved.supportFaceIndex = floor.faceIndex;
    resolved.grounded = true;
    resolved.fallStartZ = resolved.footZ;
    return resolved;
}

std::optional<int16_t> IndoorMovementController::eyeSectorOfBody(
    float x,
    float y,
    float footZ,
    const IndoorBodyDimensions &body) const
{
    if (m_pIndoorMapData == nullptr)
    {
        return std::nullopt;
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    return findIndoorSectorForPoint(
        *m_pIndoorMapData,
        runtimeCache.vertices,
        {x, y, footZ + body.height},
        &m_runtimeGeometryCache.geometryCache,
        false);
}

IndoorMovementController::SweptCollisionRequest IndoorMovementController::buildSweptCollisionRequest(
    const IndoorMoveState &state,
    const IndoorBodyDimensions &body,
    float desiredVelocityX,
    float desiredVelocityY,
    bool jumpRequested,
    float deltaSeconds,
    std::optional<size_t> ignoredActorIndex,
    bool blockActorSlide,
    bool allowUnsupportedPathRecovery,
    bool allowBlockedWallRecovery
) const
{
    SweptCollisionRequest request = {};
    request.startState = state;
    request.body = body;
    request.velocity = {desiredVelocityX, desiredVelocityY, state.verticalVelocity};
    request.deltaSeconds = deltaSeconds;
    request.jumpRequested = jumpRequested;
    request.ignoredActorIndex = ignoredActorIndex;
    request.blockActorSlide = blockActorSlide;
    request.allowUnsupportedPathRecovery = allowUnsupportedPathRecovery;
    request.allowBlockedWallRecovery = allowBlockedWallRecovery;
    return request;
}

IndoorMovementController::SweptCollisionBody IndoorMovementController::buildSweptCollisionBody(
    const IndoorMoveState &state,
    const IndoorBodyDimensions &body
) const
{
    SweptCollisionBody collisionBody = {};
    const float lowHeightOffset = std::max(0.0f, body.radius);
    const float highHeightOffset = std::max(lowHeightOffset, body.height - body.radius);

    collisionBody.radius = body.radius;
    collisionBody.height = body.height;
    collisionBody.lowSphere.center = {state.x, state.y, state.footZ + lowHeightOffset};
    collisionBody.lowSphere.radius = body.radius;
    collisionBody.lowSphere.heightOffset = lowHeightOffset;
    collisionBody.highSphere.center = {state.x, state.y, state.footZ + highHeightOffset};
    collisionBody.highSphere.radius = body.radius;
    collisionBody.highSphere.heightOffset = highHeightOffset;
    return collisionBody;
}

IndoorMovementController::SweptCollisionState IndoorMovementController::buildSweptCollisionState(
    const SweptCollisionRequest &request
) const
{
    SweptCollisionState state = {};
    const float moveX = request.velocity.x * request.deltaSeconds;
    const float moveY = request.velocity.y * request.deltaSeconds;
    const float moveZ = request.velocity.z * request.deltaSeconds;
    const float moveDistance = std::sqrt(moveX * moveX + moveY * moveY + moveZ * moveZ);

    state.position = {
        request.startState.x,
        request.startState.y,
        request.startState.footZ
    };
    state.velocity = request.velocity;
    state.moveDistance = moveDistance;
    state.adjustedMoveDistance = moveDistance;
    state.body = buildSweptCollisionBody(request.startState, request.body);
    state.sectorId = request.startState.sectorId;
    state.eyeSectorId = request.startState.eyeSectorId;
    state.supportFaceIndex = request.startState.supportFaceIndex;
    state.grounded = request.startState.grounded;

    if (moveDistance > 0.0001f)
    {
        state.direction = {
            moveX / moveDistance,
            moveY / moveDistance,
            moveZ / moveDistance
        };
    }

    return state;
}

IndoorFloorSample IndoorMovementController::sampleSupportedFloor(
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    float x,
    float y,
    float z,
    float maxRise,
    float maxDrop,
    const IndoorBodyDimensions &body,
    std::optional<int16_t> preferredSectorId,
    const std::vector<uint8_t> *pFaceExclusionMask
) const
{
    if (m_pIndoorMapData == nullptr)
    {
        return {};
    }

    IndoorFloorSample bestSample = sampleIndoorFloor(
        *m_pIndoorMapData,
        vertices,
        x,
        y,
        z,
        maxRise,
        maxDrop,
        preferredSectorId,
        pFaceExclusionMask,
        &geometryCache);

    auto evaluateMechanismSupportFace = [&](uint16_t faceId)
    {
        const IndoorFloorSample candidate = sampleMechanismSupportFaceWithFootprint(
            *m_pIndoorMapData,
            vertices,
            geometryCache,
            faceId,
            x,
            y,
            z,
            maxRise,
            maxDrop,
            body.radius,
            pFaceExclusionMask
        );

        if (!candidate.hasFloor)
        {
            return;
        }

        if (!bestSample.hasFloor || candidate.height >= bestSample.height - GroundSnapSlack)
        {
            bestSample = candidate;
        }
    };

    std::array<int16_t, 3> mechanismSupportSectorIds = {{-1, -1, -1}};
    size_t mechanismSupportSectorIdCount = 0;
    const auto appendMechanismSupportSectorId = [&](std::optional<int16_t> sectorId)
    {
        if (!sectorId
            || *sectorId < 0
            || static_cast<size_t>(*sectorId) >= m_runtimeGeometryCache.sectorMechanismSupportFaceIds.size())
        {
            return;
        }

        for (size_t index = 0; index < mechanismSupportSectorIdCount; ++index)
        {
            if (mechanismSupportSectorIds[index] == *sectorId)
            {
                return;
            }
        }

        mechanismSupportSectorIds[mechanismSupportSectorIdCount++] = *sectorId;
    };

    appendMechanismSupportSectorId(preferredSectorId);

    if (bestSample.hasFloor)
    {
        appendMechanismSupportSectorId(bestSample.sectorId);
    }

    if (mechanismSupportSectorIdCount == 0)
    {
        const std::optional<int16_t> resolvedSectorId =
            findIndoorSectorForPoint(*m_pIndoorMapData, vertices, {x, y, z}, &geometryCache);
        appendMechanismSupportSectorId(resolvedSectorId);
    }

    if (mechanismSupportSectorIdCount > 0)
    {
        for (size_t sectorIdIndex = 0; sectorIdIndex < mechanismSupportSectorIdCount; ++sectorIdIndex)
        {
            const int16_t sectorId = mechanismSupportSectorIds[sectorIdIndex];

            for (uint16_t faceId : m_runtimeGeometryCache.sectorMechanismSupportFaceIds[sectorId])
            {
                evaluateMechanismSupportFace(faceId);
            }
        }
    }
    else
    {
        for (uint16_t faceId : m_runtimeGeometryCache.mechanismSupportFaceIds)
        {
            evaluateMechanismSupportFace(faceId);
        }
    }

    for (uint16_t faceId : m_runtimeGeometryCache.invisibleSupportRampFaceIds)
    {
        const IndoorFloorSample candidate = sampleInvisibleSupportFaceWithFootprint(
            *m_pIndoorMapData,
            vertices,
            geometryCache,
            faceId,
            x,
            y,
            z,
            maxRise,
            maxDrop,
            body.radius,
            pFaceExclusionMask);

        if (!candidate.hasFloor)
        {
            continue;
        }

        if (!bestSample.hasFloor || candidate.height >= bestSample.height - GroundSnapSlack)
        {
            bestSample = candidate;
        }
    }

    return bestSample;
}

bool IndoorMovementController::floorFaceTopsSolid(
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    const IndoorFaceGeometryData &floor
) const
{
    if (m_pIndoorMapData == nullptr || floor.sectorId >= m_pIndoorMapData->sectors.size())
    {
        return false;
    }

    std::vector<uint8_t> &states = m_runtimeGeometryCache.floorFaceTopsSolidStates;

    if (states.size() != m_pIndoorMapData->faces.size())
    {
        states.assign(m_pIndoorMapData->faces.size(), 0);
    }

    if (floor.faceIndex >= states.size())
    {
        return false;
    }

    if (states[floor.faceIndex] == 0)
    {
        bool topsSolid = false;

        for (uint16_t wallFaceId : m_pIndoorMapData->sectors[floor.sectorId].wallFaceIds)
        {
            const IndoorFaceGeometryData *pWall =
                geometryCache.geometryForFace(*m_pIndoorMapData, vertices, wallFaceId);

            if (pWall != nullptr && indoorFaceRunsDownFromFloorEdge(floor, *pWall))
            {
                topsSolid = true;
                break;
            }
        }

        states[floor.faceIndex] = topsSolid ? 2 : 1;
    }

    return states[floor.faceIndex] == 2;
}

IndoorFloorSample IndoorMovementController::sampleSupportedFloorOnFace(
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    size_t faceIndex,
    float x,
    float y,
    float z,
    float maxRise,
    float maxDrop,
    const IndoorBodyDimensions &body,
    const std::vector<uint8_t> *pFaceExclusionMask
) const
{
    (void)body;

    if (m_pIndoorMapData == nullptr)
    {
        return {};
    }

    IndoorFloorSample bestSample = sampleIndoorFloorOnFace(
        *m_pIndoorMapData,
        vertices,
        faceIndex,
        x,
        y,
        z,
        maxRise,
        maxDrop,
        pFaceExclusionMask,
        &geometryCache);

    return bestSample;
}

IndoorFloorSample IndoorMovementController::sampleCurrentSupportFloor(
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    size_t faceIndex,
    float x,
    float y,
    float z,
    float maxRise,
    float maxDrop,
    const IndoorBodyDimensions &body,
    const std::vector<uint8_t> *pFaceExclusionMask
) const
{
    if (faceIndex == static_cast<size_t>(-1) || faceIndex > std::numeric_limits<uint16_t>::max())
    {
        return {};
    }

    const uint16_t faceId = static_cast<uint16_t>(faceIndex);
    const bool mechanismSupportFace =
        std::find(
            m_runtimeGeometryCache.mechanismSupportFaceIds.begin(),
            m_runtimeGeometryCache.mechanismSupportFaceIds.end(),
            faceId) != m_runtimeGeometryCache.mechanismSupportFaceIds.end();

    if (mechanismSupportFace && m_pIndoorMapData != nullptr)
    {
        return sampleMechanismSupportFaceWithFootprint(
            *m_pIndoorMapData,
            vertices,
            geometryCache,
            faceId,
            x,
            y,
            z,
            maxRise,
            maxDrop,
            body.radius,
            pFaceExclusionMask);
    }

    return sampleSupportedFloorOnFace(
        vertices,
        geometryCache,
        faceIndex,
        x,
        y,
        z,
        maxRise,
        maxDrop,
        body,
        pFaceExclusionMask);
}

IndoorFloorSample IndoorMovementController::sampleApproximateSupportedFloor(
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    float x,
    float y,
    float z,
    float maxRise,
    float maxDrop,
    const IndoorBodyDimensions &body,
    std::optional<int16_t> preferredSectorId,
    size_t preferredFaceIndex,
    const std::vector<uint8_t> *pFaceExclusionMask
) const
{
    const std::array<std::tuple<float, float, float>, 5> probes = {{
        {-2.0f, 0.0f, 40.0f},
        {2.0f, 0.0f, 40.0f},
        {0.0f, -2.0f, 40.0f},
        {0.0f, 2.0f, 40.0f},
        {0.0f, 0.0f, 140.0f},
    }};

    IndoorFloorSample bestSample = {};

    for (const std::tuple<float, float, float> &probe : probes)
    {
        const float probeX = x + std::get<0>(probe);
        const float probeY = y + std::get<1>(probe);
        const float probeZ = z + std::get<2>(probe);
        IndoorFloorSample candidate = sampleSupportedFloor(
            vertices,
            geometryCache,
            probeX,
            probeY,
            probeZ,
            maxRise,
            maxDrop,
            body,
            preferredSectorId,
            pFaceExclusionMask);

        if (preferredFaceIndex != static_cast<size_t>(-1))
        {
            IndoorFloorSample preferredCandidate = sampleSupportedFloorOnFace(
                vertices,
                geometryCache,
                preferredFaceIndex,
                probeX,
                probeY,
                probeZ,
                maxRise,
                maxDrop,
                body,
                pFaceExclusionMask);

            if (preferredCandidate.hasFloor
                && (!candidate.hasFloor || preferredCandidate.height >= candidate.height - GroundSnapSlack))
            {
                candidate = preferredCandidate;
            }
        }

        if (!candidate.hasFloor)
        {
            continue;
        }

        if (!bestSample.hasFloor || candidate.height > bestSample.height)
        {
            bestSample = candidate;
        }
    }

    return bestSample;
}

IndoorMoveState IndoorMovementController::initializeStateFromEyePosition(
    float x,
    float y,
    float eyeZ,
    const IndoorBodyDimensions &body
) const
{
    IndoorMoveState state = {};
    state.x = x;
    state.y = y;
    state.eyeHeight = body.height;
    state.footZ = eyeZ - body.height;
    state.fallStartZ = state.footZ;

    if (m_pIndoorMapData == nullptr)
    {
        return state;
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    IndoorFaceGeometryCache &geometryCache = m_runtimeGeometryCache.geometryCache;
    const std::vector<IndoorVertex> &vertices = runtimeCache.vertices;
    const std::vector<uint8_t> &nonBlockingMechanismFaceMask = runtimeCache.nonBlockingMechanismFaceMask;
    const std::vector<uint8_t> &mechanismBlockingFaceMask = runtimeCache.mechanismBlockingFaceMask;
    const std::vector<uint8_t> &collisionFaceMask = runtimeCache.collisionFaceMask;

    // The sector the eye is in, as a movement step finds it: a floor face's own sector can lie below the eye (a lift deck
    // filling a floor hole belongs to the shaft under it), and the view is drawn from the eye's sector.
    auto eyeSectorAt = [&](float candidateX, float candidateY, float footZ, int16_t floorSectorId)
    {
        return findIndoorSectorForPoint(
            *m_pIndoorMapData, vertices, {candidateX, candidateY, footZ + body.height}, &geometryCache, false)
            .value_or(floorSectorId);
    };

    auto buildGroundedState = [&](float candidateX, float candidateY, float candidateEyeZ) -> std::optional<IndoorMoveState>
    {
        IndoorFloorSample floor = sampleSupportedFloor(
            vertices,
            geometryCache,
            candidateX,
            candidateY,
            candidateEyeZ - body.height,
            MaximumRise,
            body.height + 1024.0f,
            body,
            std::nullopt,
            &nonBlockingMechanismFaceMask);

        if (!floor.hasFloor)
        {
            floor = sampleSupportedFloor(
                vertices,
                geometryCache,
                candidateX,
                candidateY,
                candidateEyeZ,
                body.height + MaximumRise,
                body.height + 1024.0f,
                body,
                std::nullopt,
                &nonBlockingMechanismFaceMask);
        }

        if (!floor.hasFloor)
        {
            floor = sampleSupportedFloor(
                vertices,
                geometryCache,
                candidateX,
                candidateY,
                candidateEyeZ - body.height * 0.5f,
                body.height,
                body.height + 1024.0f,
                body,
                std::nullopt,
                &nonBlockingMechanismFaceMask);
        }

        if (!floor.hasFloor)
        {
            floor = sampleApproximateSupportedFloor(
                vertices,
                geometryCache,
                candidateX,
                candidateY,
                candidateEyeZ - body.height,
                MaximumRise,
                body.height + 1024.0f,
                body,
                std::nullopt,
                static_cast<size_t>(-1),
                &nonBlockingMechanismFaceMask);
        }

        if (!floor.hasFloor)
        {
            return std::nullopt;
        }

        IndoorMoveState candidateState = {};
        candidateState.x = candidateX;
        candidateState.y = candidateY;
        candidateState.eyeHeight = body.height;
        candidateState.footZ = floor.height;
        candidateState.sectorId = floor.sectorId;
        candidateState.eyeSectorId = eyeSectorAt(candidateX, candidateY, floor.height, floor.sectorId);
        candidateState.supportFaceIndex = floor.faceIndex;
        candidateState.grounded = true;
        candidateState.fallStartZ = candidateState.footZ;
        return candidateState;
    };

    auto tryInitializeState = [&](float candidateX, float candidateY, float candidateEyeZ) -> std::optional<IndoorMoveState>
    {
        IndoorMoveState candidateState = {};
        candidateState.x = candidateX;
        candidateState.y = candidateY;
        candidateState.eyeHeight = body.height;
        candidateState.footZ = candidateEyeZ - body.height;
        candidateState.fallStartZ = candidateState.footZ;

        IndoorFloorSample floor = sampleSupportedFloor(
            vertices,
            geometryCache,
            candidateX,
            candidateY,
            candidateState.footZ,
            MaximumRise,
            MaximumDrop,
            body,
            std::nullopt,
            &nonBlockingMechanismFaceMask);

        if (!floor.hasFloor)
        {
            floor = sampleApproximateSupportedFloor(
                vertices,
                geometryCache,
                candidateX,
                candidateY,
                candidateEyeZ - body.height,
                MaximumRise,
                MaximumDrop,
                body,
                std::nullopt,
                static_cast<size_t>(-1),
                &nonBlockingMechanismFaceMask);
        }

        if (floor.hasFloor)
        {
            candidateState.footZ = floor.height;
            candidateState.sectorId = floor.sectorId;
            candidateState.eyeSectorId = eyeSectorAt(candidateX, candidateY, floor.height, floor.sectorId);
            candidateState.supportFaceIndex = floor.faceIndex;
            candidateState.grounded = true;
            candidateState.fallStartZ = candidateState.footZ;
        }
        else
        {
            const std::optional<int16_t> sectorId =
                findIndoorSectorForPoint(
                    *m_pIndoorMapData,
                    vertices,
                    {candidateX, candidateY, candidateEyeZ},
                    &geometryCache,
                    false);
            candidateState.sectorId = sectorId.value_or(-1);
            candidateState.eyeSectorId = candidateState.sectorId;
        }

        const bool collides = collidesAtPosition(
                vertices,
                geometryCache,
                candidateState.x,
                candidateState.y,
                candidateState.footZ,
                body,
                &collisionFaceMask,
                &mechanismBlockingFaceMask,
                candidateState.sectorId >= 0 ? std::optional<int16_t>(candidateState.sectorId) : std::nullopt,
                candidateState.eyeSectorId >= 0 ? std::optional<int16_t>(candidateState.eyeSectorId) : std::nullopt,
                candidateState.supportFaceIndex,
                static_cast<size_t>(-1),
                0.0f,
                0.0f,
                nullptr);

        if (collides)
        {
            return std::nullopt;
        }

        return candidateState;
    };

    if (const std::optional<IndoorMoveState> exactState = tryInitializeState(x, y, eyeZ))
    {
        return *exactState;
    }

    if (const std::optional<IndoorMoveState> groundedState = buildGroundedState(x, y, eyeZ))
    {
        return *groundedState;
    }

    return state;
}

std::optional<IndoorMoveState> IndoorMovementController::airborneStateAt(
    float x,
    float y,
    float footZ,
    const IndoorBodyDimensions &body
) const
{
    if (m_pIndoorMapData == nullptr)
    {
        return std::nullopt;
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    IndoorFaceGeometryCache &geometryCache = m_runtimeGeometryCache.geometryCache;
    const std::optional<int16_t> sectorId =
        findIndoorSectorForPoint(*m_pIndoorMapData, runtimeCache.vertices, {x, y, footZ + 1.0f}, &geometryCache, false);
    const std::optional<int16_t> eyeSectorId = findIndoorSectorForPoint(
        *m_pIndoorMapData, runtimeCache.vertices, {x, y, footZ + body.height}, &geometryCache, false);

    if (!sectorId || !eyeSectorId)
    {
        return std::nullopt;
    }

    if (collidesAtPosition(
            runtimeCache.vertices,
            geometryCache,
            x,
            y,
            footZ,
            body,
            &runtimeCache.collisionFaceMask,
            &runtimeCache.mechanismBlockingFaceMask,
            *sectorId,
            *eyeSectorId,
            static_cast<size_t>(-1),
            static_cast<size_t>(-1),
            0.0f,
            0.0f,
            nullptr))
    {
        return std::nullopt;
    }

    IndoorMoveState state = {};
    state.x = x;
    state.y = y;
    state.footZ = footZ;
    state.eyeHeight = body.height;
    state.sectorId = *sectorId;
    state.eyeSectorId = *eyeSectorId;
    state.fallStartZ = footZ;
    return state;
}

bool IndoorMovementController::hasFloorAt(float x, float y, float z, float maxRise, float maxDrop) const
{
    if (m_pIndoorMapData == nullptr)
    {
        return false;
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    IndoorBodyDimensions point;
    point.radius = 0.0f;
    return sampleSupportedFloor(
        runtimeCache.vertices,
        m_runtimeGeometryCache.geometryCache,
        x,
        y,
        z,
        maxRise,
        maxDrop,
        point,
        std::nullopt,
        &runtimeCache.nonBlockingMechanismFaceMask).hasFloor;
}

// A step-up lifts a body walking onto a tread as soon as its lower sphere meets the tread's edge, with its centre still
// up to a radius short of the tread. Support was otherwise tested at the centre alone, so the body lost the tread on
// the next step: it dipped between the treads of a stair, and one that stopped there sank back down the edge or, lifted
// again, bobbed. A grounded body therefore keeps a flat tread its footprint still overlaps while it stands still or
// keeps heading onto it. One moving away keeps the centre test: walking off a ledge or down a stair drops at once.
IndoorMoveState IndoorMovementController::holdFootprintSupport(
    const IndoorMoveState &start,
    const IndoorMoveState &resolved,
    const IndoorBodyDimensions &body,
    bool requireWalkableSupport
) const
{
    constexpr float NoHeadwayDistance = 0.05f;
    const size_t faceIndex = start.supportFaceIndex;

    if (resolved.grounded || resolved.verticalVelocity > 0.0f || faceIndex >= m_pIndoorMapData->faces.size())
    {
        return resolved;
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    const std::vector<uint8_t> &supportFaceMask =
        requireWalkableSupport ? runtimeCache.actorSupportFaceMask : runtimeCache.nonBlockingMechanismFaceMask;

    // Mover faces carry their bodies by their own footprint rule (sampleMechanismSupportFaceWithFootprint).
    if ((faceIndex < supportFaceMask.size() && supportFaceMask[faceIndex] != 0)
        || std::find(
               runtimeCache.mechanismSupportFaceIds.begin(),
               runtimeCache.mechanismSupportFaceIds.end(),
               static_cast<uint16_t>(faceIndex)) != runtimeCache.mechanismSupportFaceIds.end())
    {
        return resolved;
    }

    const IndoorFaceGeometryData *pGeometry =
        m_runtimeGeometryCache.geometryCache.geometryForFace(*m_pIndoorMapData, runtimeCache.vertices, faceIndex);

    if (pGeometry == nullptr
        || pGeometry->kind != IndoorFaceKind::Floor
        || !pGeometry->isWalkable
        || pGeometry->normal.z < FlatTreadNormalZ)
    {
        return resolved;
    }

    const float deltaX = resolved.x - start.x;
    const float deltaY = resolved.y - start.y;
    const bool standingStill = deltaX * deltaX + deltaY * deltaY <= NoHeadwayDistance * NoHeadwayDistance;
    IndoorMoveState held = standingStill ? start : resolved;
    const bx::Vec3 nearest = indoorNearestFaceOutlinePointXY(*pGeometry, held.x, held.y);
    const float towardTreadX = nearest.x - held.x;
    const float towardTreadY = nearest.y - held.y;

    if (towardTreadX * towardTreadX + towardTreadY * towardTreadY >= body.radius * body.radius
        || (!standingStill && deltaX * towardTreadX + deltaY * towardTreadY <= 0.0f))
    {
        return resolved;
    }

    const float height = calculateIndoorFaceHeight(*pGeometry, held.x, held.y);

    if (std::fabs(height - start.footZ) > GroundSnapSlack || held.footZ < height - GroundSnapSlack)
    {
        return resolved;
    }

    held.footZ = height;
    held.verticalVelocity = 0.0f;
    held.grounded = true;
    held.supportFaceIndex = faceIndex;
    held.landedThisFrame = false;
    held.fallStartZ = height;
    held.fallDistance = 0.0f;
    return held;
}

IndoorMoveState IndoorMovementController::resolveMove(
    const IndoorMoveState &state,
    const IndoorBodyDimensions &body,
    float desiredVelocityX,
    float desiredVelocityY,
    bool jumpRequested,
    float deltaSeconds,
    std::vector<size_t> *pContactedActorIndices,
    std::optional<size_t> ignoredActorIndex,
    bool blockActorSlide,
    IndoorMoveDebugInfo *pDebugInfo,
    bool flyingActive,
    bool ignoreActorCollisions,
    float jumpVelocity,
    float jumpLift,
    bool lockVerticalPosition,
    bool preventGroundActorLedgeDrop,
    bool allowUnsupportedPathRecovery,
    bool allowBlockedWallRecovery,
    bool requireWalkableSupport,
    float gravityPerSecond
) const
{
    if (m_pIndoorMapData == nullptr || deltaSeconds <= 0.0f)
    {
        return state;
    }

    struct FlyingMoveScope
    {
        bool &flag;
        const bool previous;
        FlyingMoveScope(bool &target, bool flying) : flag(target), previous(target)
        {
            flag = flying;
        }
        ~FlyingMoveScope()
        {
            flag = previous;
        }
    };
    const FlyingMoveScope flyingMoveScope(m_resolvingFlyingMove, flyingActive && !jumpRequested);
    const bool mayHoldFootprintSupport = state.grounded && !jumpRequested && !flyingActive && !lockVerticalPosition;
    const auto finishMove = [&](const IndoorMoveState &resolved) -> IndoorMoveState
    {
        return mayHoldFootprintSupport ? holdFootprintSupport(state, resolved, body, requireWalkableSupport) : resolved;
    };
    const int substepCount = indoorMovementSubstepCount(
        state,
        desiredVelocityX,
        desiredVelocityY,
        jumpRequested,
        deltaSeconds,
        jumpVelocity,
        gravityPerSecond);

    if (substepCount <= 1)
    {
        return finishMove(resolveMoveSingleStep(
            state,
            body,
            desiredVelocityX,
            desiredVelocityY,
            jumpRequested,
            deltaSeconds,
            pContactedActorIndices,
            ignoredActorIndex,
            blockActorSlide,
            pDebugInfo,
            flyingActive,
            ignoreActorCollisions,
            jumpVelocity,
            jumpLift,
            lockVerticalPosition,
            preventGroundActorLedgeDrop,
            allowUnsupportedPathRecovery,
            allowBlockedWallRecovery,
            requireWalkableSupport,
            gravityPerSecond));
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    IndoorFaceGeometryCache &geometryCache = m_runtimeGeometryCache.geometryCache;
    const float preflightEyeZ =
        state.eyeZ() + state.verticalVelocity * deltaSeconds + (jumpRequested ? jumpVelocity * deltaSeconds : 0.0f);
    const std::optional<int16_t> preflightEyeSectorId = findIndoorSectorForPoint(
        *m_pIndoorMapData,
        runtimeCache.vertices,
        {state.x + desiredVelocityX * deltaSeconds, state.y + desiredVelocityY * deltaSeconds, preflightEyeZ},
        &geometryCache,
        false);

    if (!preflightEyeSectorId)
    {
        return finishMove(resolveMoveSingleStep(
            state,
            body,
            desiredVelocityX,
            desiredVelocityY,
            jumpRequested,
            deltaSeconds,
            pContactedActorIndices,
            ignoredActorIndex,
            blockActorSlide,
            pDebugInfo,
            flyingActive,
            ignoreActorCollisions,
            jumpVelocity,
            jumpLift,
            lockVerticalPosition,
            preventGroundActorLedgeDrop,
            allowUnsupportedPathRecovery,
            allowBlockedWallRecovery,
            requireWalkableSupport,
            gravityPerSecond));
    }

    IndoorMoveState currentState = state;
    IndoorMoveDebugInfo stepDebug = {};
    const float substepDeltaSeconds = deltaSeconds / static_cast<float>(substepCount);
    float maxLandingFallDistance = 0.0f;

    for (int substepIndex = 0; substepIndex < substepCount; ++substepIndex)
    {
        const bool substepJumpRequested = jumpRequested && substepIndex == 0;
        currentState = resolveMoveSingleStep(
            currentState,
            body,
            desiredVelocityX,
            desiredVelocityY,
            substepJumpRequested,
            substepDeltaSeconds,
            pContactedActorIndices,
            ignoredActorIndex,
            blockActorSlide,
            &stepDebug,
            flyingActive,
            ignoreActorCollisions,
            jumpVelocity,
            jumpLift,
            lockVerticalPosition,
            preventGroundActorLedgeDrop,
            allowUnsupportedPathRecovery,
            allowBlockedWallRecovery,
            requireWalkableSupport,
            gravityPerSecond);

        if (currentState.landedThisFrame)
        {
            maxLandingFallDistance = std::max(maxLandingFallDistance, currentState.fallDistance);
        }

        if (blockActorSlide
            && (stepDebug.primaryBlockKind == IndoorMoveBlockKind::Actor
                || stepDebug.primaryBlockKind == IndoorMoveBlockKind::Party))
        {
            break;
        }
    }

    if (pDebugInfo != nullptr)
    {
        *pDebugInfo = stepDebug;
    }

    if (maxLandingFallDistance > 0.0f)
    {
        currentState.landedThisFrame = true;
        currentState.fallDistance = maxLandingFallDistance;
    }

    return finishMove(currentState);
}

IndoorMoveState IndoorMovementController::resolveFlyingActorMove(
    const IndoorMoveState &state,
    const IndoorBodyDimensions &body,
    float desiredVelocityX,
    float desiredVelocityY,
    float deltaSeconds,
    std::vector<size_t> *pContactedActorIndices,
    std::optional<size_t> ignoredActorIndex,
    bool blockActorSlide,
    IndoorMoveDebugInfo *pHorizontalDebugInfo,
    IndoorMoveDebugInfo *pVerticalDebugInfo,
    bool ignoreActorCollisions
) const
{
    if (pVerticalDebugInfo != nullptr)
    {
        *pVerticalDebugInfo = {};
    }

    // How far a flyer's back passes the lowest ceiling over its feet in the sectors its body may be in (a cave's roof
    // slopes down to its walls, and at a room's edge the floor and the roof can belong to different rooms). A body
    // lower than two radii is swept as a ball at foot + radius, so it needs the ball's height, as in MM8 (its upper
    // sphere never lies under the lower one): held at its own height, a Dragonfly (30 high, radius 60) had the ball's
    // centre over a flat ceiling, where the walls end, and slid into the wall (OY-681).
    const float ceilingBodyHeight = indoorFlyerClearanceHeight(body);
    struct CeilingOverlap
    {
        float depth = 0.0f;
        size_t faceIndex = static_cast<size_t>(-1);
    };
    const auto ceilingOverlap =
        [this, ceilingBodyHeight](
            float x, float y, float footZ, const std::array<int16_t, 5> &sectorIds) -> CeilingOverlap
    {
        const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
        CeilingOverlap overlap = {};

        for (size_t index = 0; index < sectorIds.size(); ++index)
        {
            const int16_t sectorId = sectorIds[index];

            if (sectorId < 0 || std::find(sectorIds.begin(), sectorIds.begin() + index, sectorId)
                != sectorIds.begin() + index)
            {
                continue;
            }

            const IndoorCeilingSample ceiling = sampleIndoorCeiling(
                *m_pIndoorMapData,
                runtimeCache.vertices,
                x,
                y,
                footZ,
                sectorId,
                &runtimeCache.nonBlockingMechanismFaceMask,
                &m_runtimeGeometryCache.geometryCache);

            if (ceiling.hasCeiling && footZ + ceilingBodyHeight - ceiling.height > overlap.depth)
            {
                overlap = {footZ + ceilingBodyHeight - ceiling.height, ceiling.faceIndex};
            }
        }

        return overlap;
    };

    // Lifts a flyer that moved into a rising floor onto it. Where its body would pass the ceiling there is no way on:
    // nothing is returned, with the slope to slide along in blockingFaceIndex. A Blood Sucker pressed into the foot of
    // a cave wall in Goblinwatch rose along it through the sloped roof and flew on in the rock.
    size_t blockingFaceIndex = static_cast<size_t>(-1);
    const auto constrainToFlyingFloor =
        [this, &body, &state, &ceilingOverlap, &blockingFaceIndex](const IndoorMoveState &candidate)
        -> std::optional<IndoorMoveState>
    {
        if (m_pIndoorMapData == nullptr)
        {
            return candidate;
        }

        const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
        IndoorFaceGeometryCache &geometryCache = m_runtimeGeometryCache.geometryCache;
        const std::vector<IndoorVertex> &vertices = runtimeCache.vertices;

        if (vertices.empty())
        {
            return candidate;
        }

        const std::optional<int16_t> preferredSectorId =
            candidate.sectorId >= 0 ? std::optional<int16_t>(candidate.sectorId) : std::nullopt;
        const float probeZ = candidate.footZ + std::max(body.radius, 1.0f);
        const IndoorFloorSample floor =
            sampleSupportedFloor(
                vertices,
                geometryCache,
                candidate.x,
                candidate.y,
                probeZ,
                body.height + 1024.0f,
                body.height + 1024.0f,
                body,
                preferredSectorId,
                &runtimeCache.nonBlockingMechanismFaceMask);

        const bool lifted =
            floor.hasFloor && candidate.footZ < floor.height && floor.height <= probeZ + GroundSnapSlack;
        const std::array<int16_t, 5> sectorIds =
            {floor.sectorId, candidate.sectorId, candidate.eyeSectorId, state.sectorId, state.eyeSectorId};
        const CeilingOverlap overlap =
            ceilingOverlap(candidate.x, candidate.y, lifted ? floor.height : candidate.footZ, sectorIds);

        // A body too tall for the place it already stands in may still move, but no deeper into the ceiling: a slack
        // per step would let it creep through.
        if (overlap.depth > FlyerCeilingSlack
            && overlap.depth > ceilingOverlap(state.x, state.y, state.footZ, sectorIds).depth)
        {
            blockingFaceIndex = lifted ? floor.faceIndex : overlap.faceIndex;
            return std::nullopt;
        }

        if (!lifted)
        {
            return candidate;
        }

        IndoorMoveState constrained = candidate;
        constrained.footZ = floor.height;
        constrained.verticalVelocity = std::max(0.0f, constrained.verticalVelocity);
        constrained.sectorId = floor.sectorId;
        constrained.supportFaceIndex = static_cast<size_t>(-1);
        constrained.grounded = false;
        constrained.fallStartZ = constrained.footZ;

        const std::optional<int16_t> eyeSectorId =
            findIndoorSectorForPoint(
                *m_pIndoorMapData,
                vertices,
                {constrained.x, constrained.y, constrained.eyeZ()},
                &geometryCache,
                false);
        constrained.eyeSectorId = eyeSectorId.value_or(floor.sectorId);

        return constrained;
    };

    IndoorMoveState horizontalState = state;
    const float savedVerticalVelocity = state.verticalVelocity;
    horizontalState.verticalVelocity = 0.0f;

    const auto moveHorizontally = [&](float velocityX, float velocityY) -> std::optional<IndoorMoveState>
    {
        return constrainToFlyingFloor(resolveMove(
            horizontalState,
            body,
            velocityX,
            velocityY,
            false,
            deltaSeconds,
            pContactedActorIndices,
            ignoredActorIndex,
            blockActorSlide,
            pHorizontalDebugInfo,
            true,
            ignoreActorCollisions,
            420.0f,
            1.0f,
            true));
    };

    std::optional<IndoorMoveState> horizontalMove = moveHorizontally(desiredVelocityX, desiredVelocityY);

    if (!horizontalMove)
    {
        // Slide along the slope that left no room.
        const IndoorFaceGeometryData *pSlope = m_runtimeGeometryCache.geometryCache.geometryForFace(
            *m_pIndoorMapData, runtimeGeometryCache().vertices, blockingFaceIndex);
        const bx::Vec3 away = pSlope != nullptr
            ? normalizeVec({pSlope->normal.x, pSlope->normal.y, 0.0f}) : bx::Vec3{0.0f, 0.0f, 0.0f};
        const float into = std::min(0.0f, desiredVelocityX * away.x + desiredVelocityY * away.y);
        horizontalMove = into < 0.0f
            ? moveHorizontally(desiredVelocityX - away.x * into, desiredVelocityY - away.y * into) : std::nullopt;
    }

    IndoorMoveState resolvedState = horizontalMove.value_or(state);

    if (resolvedState.footZ > state.footZ)
    {
        return resolvedState;
    }

    resolvedState.verticalVelocity = savedVerticalVelocity;
    IndoorMoveState verticalState =
        resolveMove(
            resolvedState,
            body,
            0.0f,
            0.0f,
            false,
            deltaSeconds,
            pContactedActorIndices,
            ignoredActorIndex,
            blockActorSlide,
            pVerticalDebugInfo,
            true,
            ignoreActorCollisions);
    return constrainToFlyingFloor(verticalState).value_or(resolvedState);
}

IndoorMoveState IndoorMovementController::resolveMoveSingleStep(
    const IndoorMoveState &state,
    const IndoorBodyDimensions &body,
    float desiredVelocityX,
    float desiredVelocityY,
    bool jumpRequested,
    float deltaSeconds,
    std::vector<size_t> *pContactedActorIndices,
    std::optional<size_t> ignoredActorIndex,
    bool blockActorSlide,
    IndoorMoveDebugInfo *pDebugInfo,
    bool flyingActive,
    bool ignoreActorCollisions,
    float jumpVelocity,
    float jumpLift,
    bool lockVerticalPosition,
    bool preventGroundActorLedgeDrop,
    bool allowUnsupportedPathRecovery,
    bool allowBlockedWallRecovery,
    bool requireWalkableSupport,
    float gravityPerSecond
) const
{
    if (m_pIndoorMapData == nullptr || deltaSeconds <= 0.0f)
    {
        return state;
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    IndoorFaceGeometryCache &geometryCache = m_runtimeGeometryCache.geometryCache;
    const std::vector<IndoorVertex> &vertices = runtimeCache.vertices;
    const std::vector<uint8_t> &nonBlockingMechanismFaceMask = runtimeCache.nonBlockingMechanismFaceMask;
    const std::vector<uint8_t> &supportFaceMask =
        requireWalkableSupport ? runtimeCache.actorSupportFaceMask : runtimeCache.nonBlockingMechanismFaceMask;
    const std::vector<uint8_t> &mechanismBlockingFaceMask = runtimeCache.mechanismBlockingFaceMask;
    const std::vector<uint8_t> &collisionFaceMask = runtimeCache.collisionFaceMask;
    const MapDeltaData *pMapDeltaData =
        m_pMapDeltaData != nullptr && m_pMapDeltaData->has_value() ? &m_pMapDeltaData->value() : nullptr;
    const bool steepSlopesClimbable = m_slopeRule == IndoorSlopeRule::Party;
    // An open-air map whose scene blocks steep slopes has its cliffs drawn at the higher limit, for the party and the
    // monsters alike.
    const float uphillSlopeNormalZ = steepSlopesClimbable || m_pIndoorMapData->partySteepSlopesBlock
        ? MaximumUphillSlopeNormalZ : ActorUphillSlopeNormalZ;
    const auto floorTooSteepForUphillStep =
        [&](const IndoorFloorSample &floor, float currentFootZ) -> bool
    {
        return !steepSlopesClimbable
            && indoorFloorTooSteepForUphillStep(
                *m_pIndoorMapData, pMapDeltaData, floor, currentFootZ, uphillSlopeNormalZ);
    };
    const auto steepFloorCollisionResponse =
        [&](const bx::Vec3 &step, const IndoorFaceGeometryData *pGeometry) -> bx::Vec3
    {
        return steepSlopesClimbable
            ? step : applySteepFloorCollisionResponse(step, pGeometry, deltaSeconds, uphillSlopeNormalZ);
    };

    const SweptCollisionRequest sweptRequest = buildSweptCollisionRequest(
        state,
        body,
        desiredVelocityX,
        desiredVelocityY,
        jumpRequested,
        deltaSeconds,
        ignoredActorIndex,
        blockActorSlide,
        allowUnsupportedPathRecovery,
        allowBlockedWallRecovery);
    const SweptCollisionState sweptState = buildSweptCollisionState(sweptRequest);
    IndoorMoveState resolved = state;
    const float stepX = sweptState.velocity.x * sweptRequest.deltaSeconds;
    const float stepY = sweptState.velocity.y * sweptRequest.deltaSeconds;
    const bool flying = flyingActive && !jumpRequested;
    const bool wasAirborne = !state.grounded;
    const float stepFallStartZ = wasAirborne ? std::max(state.fallStartZ, state.footZ) : state.footZ;
    const std::optional<int16_t> preferredSectorId =
        state.sectorId >= 0 ? std::optional<int16_t>(state.sectorId) : std::nullopt;
    const IndoorFloorSample currentFloor = sampleSupportedFloor(
        vertices,
        geometryCache,
        state.x,
        state.y,
        state.footZ,
        MaximumRise,
        body.height + 1024.0f,
        body,
        preferredSectorId,
        &supportFaceMask);
    const IndoorFloorSample preferredCurrentFloor =
        state.grounded && state.supportFaceIndex != static_cast<size_t>(-1)
        ? sampleCurrentSupportFloor(
            vertices,
            geometryCache,
            state.supportFaceIndex,
            state.x,
            state.y,
            state.footZ,
            MaximumRise,
            body.height + 1024.0f,
            body,
            &supportFaceMask)
        : IndoorFloorSample{};
    const IndoorFloorSample effectiveCurrentFloor =
        preferredCurrentFloor.hasFloor
        && (!currentFloor.hasFloor || preferredCurrentFloor.height >= currentFloor.height - GroundSnapSlack)
        ? preferredCurrentFloor
        : currentFloor;
    const bool supportedByCurrentFloor =
        !flying && effectiveCurrentFloor.hasFloor && state.footZ <= effectiveCurrentFloor.height + GroundSnapSlack;
    float candidateFootZ = state.footZ;
    float candidateVerticalVelocity = state.verticalVelocity;
    bool candidateGrounded = !flying && state.grounded && supportedByCurrentFloor;
    bool fullMoveBlockedByActor = false;
    IndoorWallCollision fullMoveWallCollision = {};

    // A tread the body stepped up onto during this step (the edge step-up in the sweep below). The rest of the step's
    // movement is resolved at the centre, which is still short of the tread; the body ends the step standing on it.
    size_t liftedTreadFaceIndex = static_cast<size_t>(-1);
    float liftedTreadFootZ = 0.0f;
    // The height of the ground at a point ahead when it can be walked to from here: followed in parts whose rise stays
    // within a step up the steepest walkable slope (tan 1.06).
    const auto walkedGroundHeight = [&](const bx::Vec3 &from, float toX, float toY) -> std::optional<float>
    {
        constexpr float SteepestWalkableRise = 1.06f;
        const float distance = movementDistance(toX - from.x, toY - from.y, 0.0f);
        const int partCount =
            std::max(1, static_cast<int>(std::ceil(distance * SteepestWalkableRise / MaximumRise)));
        float groundZ = from.z;

        for (int part = 1; part <= partCount; ++part)
        {
            const float fraction = static_cast<float>(part) / static_cast<float>(partCount);
            const IndoorFloorSample ground = sampleSupportedFloor(
                vertices,
                geometryCache,
                from.x + (toX - from.x) * fraction,
                from.y + (toY - from.y) * fraction,
                groundZ,
                MaximumRise,
                IndoorActorMaxDropHeight,
                body,
                preferredSectorId,
                &supportFaceMask);

            if (!ground.hasFloor || !ground.isWalkable || ground.normalZ < uphillSlopeNormalZ)
            {
                return std::nullopt;
            }

            groundZ = ground.height;
        }

        return groundZ;
    };
    const auto finalizeFallState = [&](IndoorMoveState result) -> IndoorMoveState
    {
        if (!result.grounded
            && liftedTreadFaceIndex != static_cast<size_t>(-1)
            && result.verticalVelocity <= 0.0f
            && std::fabs(result.footZ - liftedTreadFootZ) <= GroundSnapSlack)
        {
            result.footZ = liftedTreadFootZ;
            result.verticalVelocity = 0.0f;
            result.grounded = true;
            result.supportFaceIndex = liftedTreadFaceIndex;
        }

        if (pDebugInfo != nullptr && pDebugInfo->collisionResponseSucceeded)
        {
            const float distance = pDebugInfo->wantedHorizontalMove
                ? movementDistance(result.x - state.x, result.y - state.y, 0.0f)
                : movementDistance(result.x - state.x, result.y - state.y, result.footZ - state.footZ);
            pDebugInfo->collisionResponseSucceeded = distance > 0.0001f;
        }
        result.landedThisFrame = false;
        result.fallDistance = 0.0f;

        if (flying || lockVerticalPosition)
        {
            result.fallStartZ = result.footZ;
            return result;
        }

        if (result.grounded)
        {
            if (wasAirborne && result.footZ < stepFallStartZ)
            {
                result.landedThisFrame = true;
                result.fallDistance = stepFallStartZ - result.footZ;
            }

            result.fallStartZ = result.footZ;
            return result;
        }

        result.fallStartZ = wasAirborne ? std::max(stepFallStartZ, result.footZ) : result.footZ;
        return result;
    };

    const auto appendContactedActorIndex = [&](size_t actorIndex)
    {
        if (pContactedActorIndices == nullptr)
        {
            return;
        }

        if (std::find(pContactedActorIndices->begin(), pContactedActorIndices->end(), actorIndex)
            == pContactedActorIndices->end())
        {
            pContactedActorIndices->push_back(actorIndex);
        }
    };

    if (pDebugInfo != nullptr)
    {
        *pDebugInfo = {};
        pDebugInfo->wantedHorizontalMove = stepX * stepX + stepY * stepY > 0.0001f;
        pDebugInfo->startSectorId = state.sectorId;
        pDebugInfo->startEyeSectorId = state.eyeSectorId;
    }

    if (candidateGrounded)
    {
        candidateFootZ = effectiveCurrentFloor.height;
        candidateVerticalVelocity = 0.0f;

        if (sweptRequest.jumpRequested)
        {
            candidateGrounded = false;
            candidateVerticalVelocity = jumpVelocity;
            candidateFootZ += jumpLift;
        }
    }

    if (!candidateGrounded && !flying)
    {
        candidateVerticalVelocity -= gravityPerSecond * deltaSeconds;
        candidateFootZ += candidateVerticalVelocity * deltaSeconds;
    }
    else if (flying)
    {
        candidateFootZ += candidateVerticalVelocity * deltaSeconds;
    }

    auto tryResolvePosition =
        [&](
            float currentX,
            float currentY,
            float candidateX,
            float candidateY,
            float positionFootZ,
            float positionVerticalVelocity,
            IndoorMoveState &candidateState,
            bool testFaceCollision,
            bool *pHitActor,
            IndoorWallCollision *pWallCollision,
            size_t ignoredOverlapFaceIndex = static_cast<size_t>(-1)) -> bool
    {
        IndoorFloorSample floor = sampleSupportedFloor(
            vertices,
            geometryCache,
            candidateX,
            candidateY,
            positionFootZ,
            MaximumRise,
            body.height + 1024.0f,
            body,
            preferredSectorId,
            &supportFaceMask);
        const IndoorFloorSample preferredFloor =
            state.grounded && state.supportFaceIndex != static_cast<size_t>(-1)
            ? sampleCurrentSupportFloor(
                vertices,
                geometryCache,
                state.supportFaceIndex,
                candidateX,
                candidateY,
                positionFootZ,
                MaximumRise,
                body.height + 1024.0f,
                body,
                &supportFaceMask)
            : IndoorFloorSample{};
        IndoorFloorSample approximateFloor = {};

        if (preferredFloor.hasFloor
            && (!floor.hasFloor || preferredFloor.height >= floor.height - GroundSnapSlack))
        {
            floor = preferredFloor;
        }

        if (!floor.hasFloor && state.grounded && !sweptRequest.jumpRequested)
        {
            approximateFloor = sampleApproximateSupportedFloor(
                vertices,
                geometryCache,
                candidateX,
                candidateY,
                positionFootZ,
                MaximumRise,
                body.height + 1024.0f,
                body,
                preferredSectorId,
                state.supportFaceIndex,
                &supportFaceMask);
            floor = approximateFloor;
        }

        const float movementX = candidateX - currentX;
        const float movementY = candidateY - currentY;
        const float movementLength = std::sqrt(movementX * movementX + movementY * movementY);
        IndoorFloorSample leadingFootprintFloor = {};
        const bool guardGroundActorAgainstLedgeDrop =
            preventGroundActorLedgeDrop
            && state.grounded
            && !flying
            && !sweptRequest.jumpRequested
            && movementLength > 0.0001f;
        const auto floorDropsBelowActorLedgeGuard =
            [&state](const IndoorFloorSample &sample) -> bool
        {
            return !sample.hasFloor || sample.height < state.footZ - IndoorActorMaxDropHeight;
        };
        const auto recordInvalidPosition =
            [&](
                IndoorMoveInvalidPositionReason reason,
                const IndoorFloorSample &debugFloor,
                const IndoorFloorSample &debugLeadingFloor,
                const IndoorCeilingSample *pDebugCeiling,
                std::optional<int16_t> debugEyeSectorId,
                float debugFootZ)
        {
            if (pDebugInfo == nullptr)
            {
                return;
            }

            pDebugInfo->invalidPositionReason = reason;
            pDebugInfo->invalidCandidatePosition = {candidateX, candidateY, debugFootZ};
            pDebugInfo->invalidFloorHas = debugFloor.hasFloor;
            pDebugInfo->invalidFloorFaceIndex =
                debugFloor.hasFloor ? debugFloor.faceIndex : static_cast<size_t>(-1);
            pDebugInfo->invalidFloorSectorId = debugFloor.hasFloor ? debugFloor.sectorId : int16_t(-1);
            pDebugInfo->invalidFloorHeight = debugFloor.hasFloor ? debugFloor.height : 0.0f;
            pDebugInfo->invalidFloorNormalZ = debugFloor.hasFloor ? debugFloor.normalZ : 0.0f;
            pDebugInfo->invalidLeadingFloorHas = debugLeadingFloor.hasFloor;
            pDebugInfo->invalidLeadingFloorFaceIndex =
                debugLeadingFloor.hasFloor ? debugLeadingFloor.faceIndex : static_cast<size_t>(-1);
            pDebugInfo->invalidLeadingFloorSectorId =
                debugLeadingFloor.hasFloor ? debugLeadingFloor.sectorId : int16_t(-1);
            pDebugInfo->invalidLeadingFloorHeight =
                debugLeadingFloor.hasFloor ? debugLeadingFloor.height : 0.0f;
            pDebugInfo->invalidLeadingFloorNormalZ =
                debugLeadingFloor.hasFloor ? debugLeadingFloor.normalZ : 0.0f;
            pDebugInfo->invalidCeilingHas = pDebugCeiling != nullptr && pDebugCeiling->hasCeiling;
            pDebugInfo->invalidCeilingHeight =
                pDebugCeiling != nullptr && pDebugCeiling->hasCeiling ? pDebugCeiling->height : 0.0f;
            pDebugInfo->invalidEyeSectorId = debugEyeSectorId.value_or(int16_t(-1));
        };

        // A floor of the current sector at (x, y), too high to step onto and within `reach` above that: the rising
        // part of a steep cave slope, which floor samples skip.
        const auto sampleSectorFloorOverhead = [&](float x, float y, float reach) -> IndoorFloorSample
        {
            if (flying || state.sectorId < 0 || static_cast<size_t>(state.sectorId) >= m_pIndoorMapData->sectors.size())
            {
                return {};
            }

            for (uint16_t faceId : m_pIndoorMapData->sectors[state.sectorId].floorFaceIds)
            {
                const IndoorFloorSample sample = sampleIndoorFloorOnFace(
                    *m_pIndoorMapData,
                    vertices,
                    faceId,
                    x,
                    y,
                    positionFootZ + MaximumRise,
                    reach,
                    0.0f,
                    &supportFaceMask,
                    &geometryCache);

                if (sample.hasFloor && sample.height > positionFootZ + MaximumRise)
                {
                    return sample;
                }
            }

            return {};
        };

        if (guardGroundActorAgainstLedgeDrop && floorDropsBelowActorLedgeGuard(floor))
        {
            recordInvalidPosition(
                IndoorMoveInvalidPositionReason::ActorLedgeDrop,
                floor,
                leadingFootprintFloor,
                nullptr,
                std::nullopt,
                positionFootZ);
            return false;
        }

        if (state.grounded
            && !flying
            && !sweptRequest.jumpRequested
            && movementLength > 0.0001f)
        {
            // A squat body's radius ahead can pass over a stair's next tread, too high to step to, onto the floor
            // under the stair (the Thousand Terrors' spiral): it never stepped up and stood crushed under that tread's
            // underside. It looks for the next tread a party's reach ahead.
            const bool squatBody = body.height < 2.0f * body.radius;
            const float probeDistance = squatBody ? std::min(body.radius, SquatBodyLeadingProbeDistance) : body.radius;
            const float probeX = candidateX + movementX / movementLength * probeDistance;
            const float probeY = candidateY + movementY / movementLength * probeDistance;
            leadingFootprintFloor = sampleSupportedFloor(
                vertices,
                geometryCache,
                probeX,
                probeY,
                positionFootZ,
                MaximumRise,
                body.height + 1024.0f,
                body,
                preferredSectorId,
                &supportFaceMask);

            // Up 45 degrees the ground a radius over 50 ahead is out of the sample's reach: the missing floor passed
            // for a drop and held every such body at the ramp's foot (OY-878).
            const auto groundRisesAhead = [&]() -> bool
            {
                const std::optional<float> groundZ =
                    walkedGroundHeight({candidateX, candidateY, positionFootZ}, probeX, probeY);
                return groundZ.has_value() && *groundZ > positionFootZ;
            };

            if (guardGroundActorAgainstLedgeDrop
                && floorDropsBelowActorLedgeGuard(leadingFootprintFloor)
                && !groundRisesAhead())
            {
                recordInvalidPosition(
                    IndoorMoveInvalidPositionReason::LeadingActorLedgeDrop,
                    floor,
                    leadingFootprintFloor,
                    nullptr,
                    std::nullopt,
                    positionFootZ);
                return false;
            }

            // The probe ahead can reach under a steep cave slope of this room and find another room's floor far below,
            // which would drop the body into that room.
            const auto probeReachedUnderSectorFloor = [&]()
            {
                constexpr float AnyHeight = 8192.0f;
                const float middleX = (candidateX + probeX) * 0.5f;
                const float middleY = (candidateY + probeY) * 0.5f;
                return leadingFootprintFloor.sectorId != state.sectorId
                    && leadingFootprintFloor.height < floor.height - MaximumDrop
                    && (sampleSectorFloorOverhead(candidateX, candidateY, AnyHeight).hasFloor
                        || sampleSectorFloorOverhead(middleX, middleY, AnyHeight).hasFloor
                        || sampleSectorFloorOverhead(probeX, probeY, AnyHeight).hasFloor);
            };

            // A face ahead at another height is stepped onto early. A coplanar one changes no height; keeping the face
            // under the centre stops the support face flickering across tile seams, where it would toggle pressure
            // plates every step. A squat body also steps up from another face of its tread (a tread built of two
            // faces): its centre reaches the riser, and the next tread's underside over it, before it steps.
            const bool standsOnSupport = floor.faceIndex == state.supportFaceIndex
                || (squatBody && std::abs(floor.height - state.footZ) <= CoplanarFloorHeightTolerance);
            // Only from tread to tread: on sloped faces (terrain converted to floors) the surface is continuous and
            // the face ahead's height a radius away is not the height here; taking it lifted and dropped the body at
            // every seam (a rapid up-down on MM9 terrain).
            const bool treadToTread =
                floor.normalZ >= FlatTreadNormalZ && leadingFootprintFloor.normalZ >= FlatTreadNormalZ;
            if (floor.hasFloor
                && standsOnSupport
                && treadToTread
                && leadingFootprintFloor.hasFloor
                && leadingFootprintFloor.faceIndex != floor.faceIndex
                && std::abs(leadingFootprintFloor.height - floor.height) > CoplanarFloorHeightTolerance
                && !floorTooSteepForUphillStep(leadingFootprintFloor, state.footZ)
                && leadingFootprintFloor.height <= state.footZ + MaximumStepUpFromCurrentFootZ
                && !probeReachedUnderSectorFloor())
            {
                floor = leadingFootprintFloor;
            }
        }

        // A walkable floor under the centre above the chosen one and within a step of the feet passes through the
        // body: stand on it. The original engine samples the floor a body radius over the feet and takes the nearest;
        // the sample at the feet kept a sloped floor running on under a buried slab (MM9 terrain under the sunken end
        // of a bridge deck: Ravensford's moat bridge, the Isle of Ashes' bridge ramp), and the body walked on inside
        // the slab until its underside met the terrain and trapped it. Trigger faces laid as bare sheets are not
        // stood on this way (the MM9 converter's invisible trigger plates a few units over a floor fired again), but a
        // trigger face that tops a solid is: a plate block sunk into the floor (Xeen's Plane of Water test plate, 4
        // over the arena floor that runs on under it) was otherwise walked inside and fired only on some approaches
        // (D-174). Nor mover faces, whose support has its own rules: monsters lifted onto a sunken door's 20-unit
        // top were not carried as it rose and held it open (Ruined Temple door 34).
        if (floor.hasFloor
            && state.grounded
            && !flying
            && !sweptRequest.jumpRequested)
        {
            constexpr uint32_t TriggerFaceAttributes = faceAttributeBit(FaceAttribute::PressurePlate)
                | faceAttributeBit(FaceAttribute::TriggerByTouch);
            constexpr int MaximumOverlappingFloorSamples = 4;
            float windowTop = state.footZ + MaximumStepUpFromCurrentFootZ;

            for (int sampleIndex = 0;
                 sampleIndex < MaximumOverlappingFloorSamples
                     && windowTop > floor.height + CoplanarFloorHeightTolerance;
                 ++sampleIndex)
            {
                const IndoorFloorSample overlappingFloor = sampleSupportedFloor(
                    vertices,
                    geometryCache,
                    candidateX,
                    candidateY,
                    windowTop,
                    0.0f,
                    windowTop - floor.height - CoplanarFloorHeightTolerance,
                    body,
                    preferredSectorId,
                    &supportFaceMask);

                if (!overlappingFloor.hasFloor
                    || overlappingFloor.faceIndex == floor.faceIndex
                    || overlappingFloor.height <= floor.height + CoplanarFloorHeightTolerance)
                {
                    break;
                }

                const IndoorFaceGeometryData *pOverlappingGeometry =
                    geometryCache.geometryForFace(*m_pIndoorMapData, vertices, overlappingFloor.faceIndex);

                const bool moverFace = std::find(
                    m_runtimeGeometryCache.mechanismSupportFaceIds.begin(),
                    m_runtimeGeometryCache.mechanismSupportFaceIds.end(),
                    static_cast<uint16_t>(overlappingFloor.faceIndex))
                    != m_runtimeGeometryCache.mechanismSupportFaceIds.end();

                const bool triggerSheet = pOverlappingGeometry != nullptr
                    && (pOverlappingGeometry->attributes & TriggerFaceAttributes) != 0
                    && !floorFaceTopsSolid(vertices, geometryCache, *pOverlappingGeometry);

                if (moverFace || triggerSheet)
                {
                    windowTop = overlappingFloor.height - CoplanarFloorHeightTolerance;
                    continue;
                }

                // Only a floor under the centre itself: support samples reach a body radius round it (invisible
                // ramps), which stood the party on the lip of a riser ahead with its centre over the floor below.
                if (overlappingFloor.isWalkable
                    && !floorTooSteepForUphillStep(overlappingFloor, state.footZ)
                    && pOverlappingGeometry != nullptr
                    && indoorPointInsideFaceOutlineXY(*pOverlappingGeometry, candidateX, candidateY))
                {
                    floor = overlappingFloor;
                }

                break;
            }
        }

        if (floor.hasFloor
            && !flying
            && !sweptRequest.jumpRequested
            && floorTooSteepForUphillStep(floor, state.footZ))
        {
            if (leadingFootprintFloor.hasFloor)
            {
                if (leadingFootprintFloor.faceIndex != floor.faceIndex
                    && !floorTooSteepForUphillStep(leadingFootprintFloor, state.footZ)
                    && leadingFootprintFloor.height <= state.footZ + MaximumStepUpFromCurrentFootZ)
                {
                    floor = leadingFootprintFloor;
                }
            }
        }

        if (floor.hasFloor
            && !flying
            && !sweptRequest.jumpRequested
            && floorTooSteepForUphillStep(floor, state.footZ))
        {
            const IndoorFaceGeometryData *pSteepFloorGeometry =
                geometryCache.geometryForFace(*m_pIndoorMapData, vertices, floor.faceIndex);
            if (pWallCollision != nullptr
                && state.grounded
                && floor.faceIndex != state.supportFaceIndex
                && pSteepFloorGeometry != nullptr
                && indoorFaceBlocksPathRecovery(*pSteepFloorGeometry, state.footZ, uphillSlopeNormalZ))
            {
                pWallCollision->hit = true;
                pWallCollision->normal = pSteepFloorGeometry->normal;
                pWallCollision->faceIndex = floor.faceIndex;
            }

            recordInvalidPosition(
                IndoorMoveInvalidPositionReason::SteepFloor,
                floor,
                leadingFootprintFloor,
                nullptr,
                std::nullopt,
                positionFootZ);
            return false;
        }

        if (floor.hasFloor
            && !flying
            && !sweptRequest.jumpRequested
            && !state.grounded
            && state.supportFaceIndex == static_cast<size_t>(-1)
            && !sweptRequest.allowUnsupportedPathRecovery
            && state.verticalVelocity <= 0.0f
            && floor.height > state.footZ + GroundSnapSlack)
        {
            recordInvalidPosition(
                IndoorMoveInvalidPositionReason::UnsupportedStepUp,
                floor,
                leadingFootprintFloor,
                nullptr,
                std::nullopt,
                positionFootZ);
            return false;
        }

        // The floor sample skipped a slope of the current room and took another room's floor far below: the body
        // would stand inside the slope.
        if (floor.hasFloor && floor.sectorId != state.sectorId && floor.height < positionFootZ - MaximumDrop)
        {
            const IndoorFloorSample embeddingFloor =
                sampleSectorFloorOverhead(candidateX, candidateY, body.height - MaximumRise);

            if (embeddingFloor.hasFloor)
            {
                recordInvalidPosition(
                    IndoorMoveInvalidPositionReason::StepUpTooHigh,
                    embeddingFloor,
                    leadingFootprintFloor,
                    nullptr,
                    std::nullopt,
                    positionFootZ);
                return false;
            }
        }

        if (floor.hasFloor
            && !flying
            && !sweptRequest.jumpRequested
            && floor.height > state.footZ + MaximumStepUpFromCurrentFootZ)
        {
            recordInvalidPosition(
                IndoorMoveInvalidPositionReason::StepUpTooHigh,
                floor,
                leadingFootprintFloor,
                nullptr,
                std::nullopt,
                positionFootZ);
            return false;
        }

        float resolvedFootZ = positionFootZ;
        float resolvedVerticalVelocity = positionVerticalVelocity;
        bool resolvedGrounded = false;

        if (floor.hasFloor)
        {
            const bool unsupportedPathRecovery =
                sweptRequest.allowUnsupportedPathRecovery
                && !state.grounded
                && state.supportFaceIndex == static_cast<size_t>(-1)
                && !sweptRequest.jumpRequested;
            const float snapAboveSlack =
                unsupportedPathRecovery ? std::max(GroundSnapSlack, body.radius) : GroundSnapSlack;
            const bool closeEnoughToSnapToFloor =
                positionFootZ <= floor.height + snapAboveSlack
                && positionFootZ >= floor.height - MaximumDrop;
            const bool shouldSnapToFloor =
                !flying
                && positionVerticalVelocity <= 0.0f
                && closeEnoughToSnapToFloor
                && (state.grounded || unsupportedPathRecovery || positionFootZ <= floor.height + GroundSnapSlack);

            if (shouldSnapToFloor)
            {
                resolvedFootZ = floor.height;
                resolvedVerticalVelocity = 0.0f;
                resolvedGrounded = true;
            }
        }

        // Exact edges: the sloped underside of a stair landing, extended past its edge, would be a ceiling over the
        // landing itself and hold the body there.
        IndoorCeilingSample ceiling = sampleIndoorCeiling(
            *m_pIndoorMapData,
            vertices,
            candidateX,
            candidateY,
            resolvedFootZ,
            floor.hasFloor && floor.sectorId >= 0 ? std::optional<int16_t>(floor.sectorId) : preferredSectorId,
            &nonBlockingMechanismFaceMask,
            &geometryCache,
            0.0f);

        if (ceiling.hasCeiling && !flying && resolvedFootZ + body.height > ceiling.height)
        {
            resolvedFootZ = ceiling.height - body.height;
            resolvedVerticalVelocity = std::min(resolvedVerticalVelocity, 0.0f);
        }

        if (floor.hasFloor && !flying && resolvedFootZ < floor.height)
        {
            if (ceiling.hasCeiling)
            {
                recordInvalidPosition(
                    IndoorMoveInvalidPositionReason::CeilingFloorCrush,
                    floor,
                    leadingFootprintFloor,
                    &ceiling,
                    std::nullopt,
                    resolvedFootZ);
                return false;
            }

            resolvedFootZ = floor.height;
            resolvedVerticalVelocity = 0.0f;
            resolvedGrounded = !flying;
        }

        // A permitted downward step starts a fall when it exceeds GroundSnapSlack.
        // The floor probes above enforce the ledge limit; requiring grounded here
        // would prevent actors from ever walking off such steps.

        const float resolvedEyeZ = resolvedFootZ + body.height;
        const std::optional<int16_t> eyeSectorId = findIndoorSectorForPoint(
            *m_pIndoorMapData,
            vertices,
            {candidateX, candidateY, resolvedEyeZ},
            &geometryCache,
            false);
        if (!eyeSectorId)
        {
            recordInvalidPosition(
                IndoorMoveInvalidPositionReason::MissingEyeSector,
                floor,
                leadingFootprintFloor,
                &ceiling,
                std::nullopt,
                resolvedFootZ);
            return false;
        }

        const std::optional<int16_t> floorSectorId =
            floor.hasFloor && floor.sectorId >= 0 ? std::optional<int16_t>(floor.sectorId) : std::nullopt;
        const std::optional<int16_t> fallbackSectorId =
            state.sectorId >= 0 ? std::optional<int16_t>(state.sectorId) : std::nullopt;
        const std::optional<int16_t> primarySectorId =
            floorSectorId ? floorSectorId : (eyeSectorId ? eyeSectorId : fallbackSectorId);

        if (testFaceCollision
            && collidesAtPosition(
                vertices,
                geometryCache,
                candidateX,
                candidateY,
                resolvedFootZ,
                body,
                &collisionFaceMask,
                &mechanismBlockingFaceMask,
                primarySectorId,
                eyeSectorId,
                state.grounded ? state.supportFaceIndex : static_cast<size_t>(-1),
                ignoredOverlapFaceIndex,
                candidateX - currentX,
                candidateY - currentY,
                pWallCollision))
        {
            recordInvalidPosition(
                IndoorMoveInvalidPositionReason::FaceCollision,
                floor,
                leadingFootprintFloor,
                &ceiling,
                eyeSectorId,
                resolvedFootZ);
            return false;
        }

        if (collidesWithActors(
                currentX,
                currentY,
                candidateX,
                candidateY,
                resolvedFootZ,
                body,
                pContactedActorIndices,
                sweptRequest.ignoredActorIndex,
                ignoreActorCollisions,
                pHitActor))
        {
            recordInvalidPosition(
                IndoorMoveInvalidPositionReason::ActorCollision,
                floor,
                leadingFootprintFloor,
                &ceiling,
                eyeSectorId,
                resolvedFootZ);
            return false;
        }

        candidateState.x = candidateX;
        candidateState.y = candidateY;
        candidateState.footZ = resolvedFootZ;
        candidateState.verticalVelocity = resolvedVerticalVelocity;
        candidateState.sectorId = floor.hasFloor ? floor.sectorId : eyeSectorId.value_or(state.sectorId);
        candidateState.eyeSectorId = *eyeSectorId;
        candidateState.supportFaceIndex =
            floor.hasFloor && resolvedGrounded ? floor.faceIndex : static_cast<size_t>(-1);
        candidateState.grounded = resolvedGrounded;

        return true;
    };

    auto writePrimaryBlockDebug = [&]()
    {
        if (pDebugInfo == nullptr)
        {
            return;
        }

        if (fullMoveBlockedByActor)
        {
            pDebugInfo->primaryBlockKind = IndoorMoveBlockKind::Actor;
        }
        else if (fullMoveWallCollision.hit)
        {
            pDebugInfo->primaryBlockKind = IndoorMoveBlockKind::Wall;
            pDebugInfo->hitFaceIndex = fullMoveWallCollision.faceIndex;
            pDebugInfo->hitNormal = fullMoveWallCollision.normal;
        }
        else
        {
            pDebugInfo->primaryBlockKind = IndoorMoveBlockKind::InvalidPosition;
        }
    };

    const auto findCurrentWallOverlap = [&](const IndoorMoveState &moveState) -> IndoorWallCollision
    {
        IndoorWallCollision bestOverlap = {};
        float bestPenetration = -1.0f;
        const std::vector<const IndoorFaceGeometryData *> candidateFaces = collectSweptCollisionFaceCandidates(
            vertices,
            geometryCache,
            moveState.x,
            moveState.y,
            moveState.footZ,
            body,
            0.0f,
            0.0f,
            0.0f,
            &collisionFaceMask,
            &mechanismBlockingFaceMask,
            moveState.sectorId >= 0 ? std::optional<int16_t>(moveState.sectorId) : std::nullopt,
            moveState.eyeSectorId >= 0 ? std::optional<int16_t>(moveState.eyeSectorId) : std::nullopt);

        for (const IndoorFaceGeometryData *pGeometry : candidateFaces)
        {
            if (pGeometry == nullptr
                || !(indoorFaceBlocksAsWallOverlap(*pGeometry, moveState.footZ)
                    || (sweptRequest.allowBlockedWallRecovery
                        && indoorFaceBlocksPathRecovery(*pGeometry, moveState.footZ, uphillSlopeNormalZ)))
                || (moveState.grounded
                    && pGeometry->faceIndex == moveState.supportFaceIndex
                    && indoorFaceIsSteepFloorCollisionSurface(*pGeometry))
                || !isIndoorCylinderBlockedByFace(
                    *pGeometry,
                    moveState.x,
                    moveState.y,
                    moveState.footZ,
                    body.radius,
                    body.height))
            {
                continue;
            }

            const bx::Vec3 bodyCenter = {
                moveState.x,
                moveState.y,
                moveState.footZ + std::min(body.height * 0.5f, std::max(body.radius, 1.0f))
            };
            const float planeDistance =
                std::fabs(dotVec(subtractVec(bodyCenter, pGeometry->vertices.front()), pGeometry->normal));
            const float penetration = body.radius - planeDistance;

            if (!bestOverlap.hit || penetration > bestPenetration)
            {
                bestOverlap.hit = true;
                bestOverlap.normal = pGeometry->normal;
                bestOverlap.faceIndex = pGeometry->faceIndex;
                bestPenetration = penetration;
            }
        }

        return bestOverlap;
    };

    const auto recoveryTraceBlockedByFace =
        [&](
            const IndoorMoveState &baseState,
            float candidateX,
            float candidateY,
            size_t ignoredFaceIndex = static_cast<size_t>(-1)) -> bool
    {
        const float movementX = candidateX - baseState.x;
        const float movementY = candidateY - baseState.y;
        const float movementLength = std::sqrt(movementX * movementX + movementY * movementY);

        if (movementLength <= 0.0001f)
        {
            return false;
        }

        const bx::Vec3 direction = {movementX / movementLength, movementY / movementLength, 0.0f};
        const std::vector<const IndoorFaceGeometryData *> candidateFaces = collectSweptCollisionFaceCandidates(
            vertices,
            geometryCache,
            baseState.x,
            baseState.y,
            baseState.footZ,
            body,
            movementX,
            movementY,
            0.0f,
            &collisionFaceMask,
            &mechanismBlockingFaceMask,
            baseState.sectorId >= 0 ? std::optional<int16_t>(baseState.sectorId) : std::nullopt,
            baseState.eyeSectorId >= 0 ? std::optional<int16_t>(baseState.eyeSectorId) : std::nullopt);
        std::vector<const IndoorFaceGeometryData *> blockingFaces;
        blockingFaces.reserve(candidateFaces.size());

        for (const IndoorFaceGeometryData *pFace : candidateFaces)
        {
            if (pFace == nullptr)
            {
                continue;
            }

            if (pFace->faceIndex == ignoredFaceIndex)
            {
                continue;
            }

            if ((pFace->kind == IndoorFaceKind::Wall && pFace->maxZ <= baseState.footZ + MaximumRise)
                || indoorFaceIsOverSquatBodyHead(*pFace, body, baseState.footZ))
            {
                continue;
            }

            if (pFace->kind == IndoorFaceKind::Floor
                && pFace->isWalkable
                && pFace->normal.z >= uphillSlopeNormalZ)
            {
                continue;
            }

            blockingFaces.push_back(pFace);
        }

        IndoorFaceSweepOptions sweepOptions = {};
        sweepOptions.pCollisionFaceMask = &collisionFaceMask;
        sweepOptions.pMechanismBlockingFaceMask = &mechanismBlockingFaceMask;
        sweepOptions.includePortalFaces = false;
        sweepOptions.pActorBarrierFaceMask = actorBarrierFaceMask();
        return selectNearestIndoorFaceHit(
            buildPrimitiveSweptBody(baseState.x, baseState.y, baseState.footZ, body),
            direction,
            movementLength,
            blockingFaces,
            sweepOptions).has_value();
    };

    const auto tryRecoverFromWallOverlap =
        [&](const IndoorMoveState &baseState, const IndoorWallCollision &overlap) -> std::optional<IndoorMoveState>
    {
        bx::Vec3 recoveryDirection = normalizeVec({overlap.normal.x, overlap.normal.y, 0.0f});
        const IndoorFaceGeometryData *pGeometry =
            geometryCache.geometryForFace(*m_pIndoorMapData, vertices, overlap.faceIndex);

        if (!overlap.hit || lengthVec(recoveryDirection) <= 0.0001f
            || pGeometry == nullptr || pGeometry->vertices.empty())
        {
            return std::nullopt;
        }

        const bx::Vec3 bodyCenter = {
            baseState.x,
            baseState.y,
            baseState.footZ + std::min(body.height * 0.5f, std::max(body.radius, 1.0f))
        };
        const float signedDistance =
            dotVec(subtractVec(bodyCenter, pGeometry->vertices.front()), pGeometry->normal);

        // Recover toward the actor's existing side of the surface. Trying the opposite
        // side when a crowd blocks escape can teleport the actor through a closed door.
        if (signedDistance * dotVec(recoveryDirection, pGeometry->normal) < 0.0f)
        {
            recoveryDirection = scaleVec(recoveryDirection, -1.0f);
        }

        constexpr std::array<float, 7> RecoveryDistances = {{4.0f, 8.0f, 16.0f, 32.0f, 64.0f, 96.0f, 128.0f}};

        for (float distance : RecoveryDistances)
        {
            const float candidateX = baseState.x + recoveryDirection.x * distance;
            const float candidateY = baseState.y + recoveryDirection.y * distance;
            if (recoveryTraceBlockedByFace(baseState, candidateX, candidateY, overlap.faceIndex))
            {
                continue;
            }

            IndoorMoveState recoveredState = {};
            if (tryResolvePosition(
                    baseState.x,
                    baseState.y,
                    candidateX,
                    candidateY,
                    baseState.footZ,
                    0.0f,
                    recoveredState,
                    true,
                    nullptr,
                    nullptr,
                    overlap.faceIndex))
            {
                if (pDebugInfo != nullptr)
                {
                    pDebugInfo->collisionResponseTried = true;
                    pDebugInfo->collisionResponseSucceeded = true;
                    pDebugInfo->primaryBlockKind = IndoorMoveBlockKind::Wall;
                    pDebugInfo->hitFaceIndex = overlap.faceIndex;
                    pDebugInfo->hitNormal = overlap.normal;
                    pDebugInfo->responseStep = {
                        recoveredState.x - baseState.x,
                        recoveredState.y - baseState.y,
                        recoveredState.footZ - baseState.footZ
                    };
                }

                return recoveredState;
            }
        }

        return std::nullopt;
    };

    const auto tryRecoverAlongWallTangent =
        [&](const IndoorMoveState &baseState, const IndoorWallCollision &wall) -> std::optional<IndoorMoveState>
    {
        if (!sweptRequest.allowBlockedWallRecovery
            || !wall.hit
            || flying
            || !baseState.grounded
            || sweptRequest.jumpRequested)
        {
            return std::nullopt;
        }

        const bx::Vec3 horizontalNormal = normalizeVec({wall.normal.x, wall.normal.y, 0.0f});
        const bx::Vec3 horizontalStep = {stepX, stepY, 0.0f};

        if (lengthVec(horizontalNormal) <= 0.0001f || lengthVec(horizontalStep) <= 0.0001f)
        {
            return std::nullopt;
        }

        bx::Vec3 tangent = normalizeVec({-horizontalNormal.y, horizontalNormal.x, 0.0f});

        if (dotVec(tangent, horizontalStep) < 0.0f)
        {
            tangent = scaleVec(tangent, -1.0f);
        }

        constexpr std::array<float, 6> RecoveryDistances = {{4.0f, 8.0f, 16.0f, 32.0f, 48.0f, 64.0f}};

        for (float directionSign : {1.0f, -1.0f})
        {
            const bx::Vec3 recoveryDirection = scaleVec(tangent, directionSign);

            for (float distance : RecoveryDistances)
            {
                const float candidateX = baseState.x + recoveryDirection.x * distance;
                const float candidateY = baseState.y + recoveryDirection.y * distance;

                if (recoveryTraceBlockedByFace(baseState, candidateX, candidateY, wall.faceIndex))
                {
                    continue;
                }

                IndoorMoveState recoveredState = {};

                if (tryResolvePosition(
                        baseState.x,
                        baseState.y,
                        candidateX,
                        candidateY,
                        baseState.footZ,
                        0.0f,
                        recoveredState,
                        true,
                        nullptr,
                        nullptr,
                        wall.faceIndex))
                {
                    if (pDebugInfo != nullptr)
                    {
                        pDebugInfo->collisionResponseTried = true;
                        pDebugInfo->collisionResponseSucceeded = true;
                        pDebugInfo->primaryBlockKind = IndoorMoveBlockKind::Wall;
                        pDebugInfo->hitFaceIndex = wall.faceIndex;
                        pDebugInfo->hitNormal = wall.normal;
                        pDebugInfo->responseStep = {
                            recoveredState.x - baseState.x,
                            recoveredState.y - baseState.y,
                            recoveredState.footZ - baseState.footZ
                        };
                    }

                    return recoveredState;
                }
            }
        }

        return std::nullopt;
    };

    const auto tryRecoverUnsupportedTowardStep = [&](const IndoorMoveState &baseState) -> std::optional<IndoorMoveState>
    {
        if (!sweptRequest.allowUnsupportedPathRecovery
            || flying
            || sweptRequest.jumpRequested
            || baseState.grounded
            || baseState.supportFaceIndex != static_cast<size_t>(-1))
        {
            return std::nullopt;
        }

        const bx::Vec3 horizontalStep = {stepX, stepY, 0.0f};
        const bx::Vec3 horizontalDirection = normalizeVec(horizontalStep);

        if (lengthVec(horizontalDirection) <= 0.0001f)
        {
            return std::nullopt;
        }

        const bx::Vec3 perpendicular = {-horizontalDirection.y, horizontalDirection.x, 0.0f};
        const float maxRecoveryDistance = std::clamp(body.radius + IndoorMovementSubstepDistance * 2.0f, 64.0f, 256.0f);
        const float smallLateralOffset = std::min(body.radius * 0.25f, 32.0f);
        const float largeLateralOffset = std::min(body.radius * 0.5f, 64.0f);
        constexpr std::array<float, 9> RecoveryDistances =
            {{8.0f, 16.0f, 32.0f, 48.0f, 64.0f, 96.0f, 128.0f, 192.0f, 256.0f}};
        const std::array<float, 5> LateralOffsets =
            {{0.0f, smallLateralOffset, -smallLateralOffset, largeLateralOffset, -largeLateralOffset}};

        for (float distance : RecoveryDistances)
        {
            if (distance > maxRecoveryDistance)
            {
                continue;
            }

            for (float lateralOffset : LateralOffsets)
            {
                const float candidateX =
                    baseState.x + horizontalDirection.x * distance + perpendicular.x * lateralOffset;
                const float candidateY =
                    baseState.y + horizontalDirection.y * distance + perpendicular.y * lateralOffset;
                const IndoorFloorSample floor = sampleSupportedFloor(
                    vertices,
                    geometryCache,
                    candidateX,
                    candidateY,
                    baseState.footZ,
                    MaximumRise,
                    body.height + 1024.0f,
                    body,
                    preferredSectorId,
                    &supportFaceMask);

                if (!floor.hasFloor
                    || floorTooSteepForUphillStep(floor, baseState.footZ)
                    || recoveryTraceBlockedByFace(baseState, candidateX, candidateY))
                {
                    continue;
                }

                const float recoveryFootZ = std::min(baseState.footZ, floor.height + GroundSnapSlack);
                IndoorMoveState recoveredState = {};

                if (tryResolvePosition(
                        baseState.x,
                        baseState.y,
                        candidateX,
                        candidateY,
                        recoveryFootZ,
                        0.0f,
                        recoveredState,
                        true,
                        nullptr,
                        nullptr))
                {
                    if (pDebugInfo != nullptr)
                    {
                        pDebugInfo->collisionResponseTried = true;
                        pDebugInfo->collisionResponseSucceeded = true;
                        pDebugInfo->responseStep = {
                            recoveredState.x - baseState.x,
                            recoveredState.y - baseState.y,
                            recoveredState.footZ - baseState.footZ
                        };
                    }

                    return recoveredState;
                }
            }
        }

        return std::nullopt;
    };

    // An airborne body that no move or slide can leave would hang forever: its feet below a steep slope it cannot
    // climb, or wedged between converging walls. Settle it at the nearest reachable valid position so it falls again.
    // A lifted candidate is traced at its lift, which is how it clears the lip the lift is for. One over a walkable
    // floor is preferred: a monster pressed against a tunnel's sloped side, its centre a few units past the crease
    // where the floor ends, sat on the floor's edge with the slope against it; every move and every trace at its own
    // height met that edge, and the nearest valid spot (beside it, still over the slope) dropped it back into the
    // crease (Connecting Tunnels' dagrells, 2026-11-11).
    const auto tryRecoverStuckAirborne = [&](const IndoorMoveState &baseState) -> std::optional<IndoorMoveState>
    {
        // A body that cannot move sideways still falls: resolve the step again without the horizontal input.
        // That step runs this search itself when it cannot move either.
        if (stepX * stepX + stepY * stepY > 0.0001f)
        {
            return resolveMoveSingleStep(
                state,
                body,
                0.0f,
                0.0f,
                false,
                deltaSeconds,
                pContactedActorIndices,
                ignoredActorIndex,
                blockActorSlide,
                pDebugInfo,
                flyingActive,
                ignoreActorCollisions,
                jumpVelocity,
                jumpLift,
                lockVerticalPosition,
                preventGroundActorLedgeDrop,
                allowUnsupportedPathRecovery,
                allowBlockedWallRecovery,
                requireWalkableSupport,
                gravityPerSecond);
        }

        constexpr std::array<float, 6> RecoveryDistances = {{4.0f, 8.0f, 16.0f, 32.0f, 48.0f, 64.0f}};
        constexpr std::array<float, 2> RecoveryLifts = {{0.0f, GroundSnapSlack * 2.0f}};
        constexpr int RecoveryDirectionCount = 8;
        std::optional<IndoorMoveState> unsupportedRecovery;

        const auto recovered = [&](const IndoorMoveState &recoveredState) -> IndoorMoveState
        {
            if (pDebugInfo != nullptr)
            {
                pDebugInfo->collisionResponseTried = true;
                pDebugInfo->collisionResponseSucceeded = true;
                pDebugInfo->responseStep = {
                    recoveredState.x - baseState.x,
                    recoveredState.y - baseState.y,
                    recoveredState.footZ - baseState.footZ
                };
            }

            return recoveredState;
        };

        for (float distance : RecoveryDistances)
        {
            for (float lift : RecoveryLifts)
            {
                IndoorMoveState liftedState = baseState;
                liftedState.footZ += lift;

                for (int directionIndex = 0; directionIndex < RecoveryDirectionCount; ++directionIndex)
                {
                    const float angle =
                        static_cast<float>(directionIndex) * bx::kPi2 / static_cast<float>(RecoveryDirectionCount);
                    const float candidateX = baseState.x + std::cos(angle) * distance;
                    const float candidateY = baseState.y + std::sin(angle) * distance;

                    if (recoveryTraceBlockedByFace(liftedState, candidateX, candidateY))
                    {
                        continue;
                    }

                    IndoorMoveState recoveredState = {};

                    if (!tryResolvePosition(
                            baseState.x,
                            baseState.y,
                            candidateX,
                            candidateY,
                            liftedState.footZ,
                            0.0f,
                            recoveredState,
                            true,
                            nullptr,
                            nullptr))
                    {
                        continue;
                    }

                    const IndoorFloorSample floor = sampleSupportedFloor(
                        vertices,
                        geometryCache,
                        candidateX,
                        candidateY,
                        recoveredState.footZ,
                        MaximumRise,
                        body.height + 1024.0f,
                        body,
                        preferredSectorId,
                        &supportFaceMask);

                    if (recoveredState.grounded || (floor.hasFloor && floor.isWalkable))
                    {
                        return recovered(recoveredState);
                    }

                    if (!unsupportedRecovery)
                    {
                        unsupportedRecovery = recoveredState;
                    }
                }
            }
        }

        if (unsupportedRecovery)
        {
            return recovered(*unsupportedRecovery);
        }

        return std::nullopt;
    };

    // Swept responses can converge to no movement at all; an airborne body must not stay there. A failed search
    // waits before it repeats, so a body stuck where no position is valid does not search every step.
    const auto finalizeSweptState = [&](const IndoorMoveState &result) -> IndoorMoveState
    {
        if (result.grounded
            || flying
            || lockVerticalPosition
            || movementDistance(result.x - state.x, result.y - state.y, result.footZ - state.footZ) > 0.0001f)
        {
            return finalizeFallState(result);
        }

        // Nothing moved, so gravity must not keep accelerating the body: an ever larger fall speed would only
        // raise the substep count of every later step.
        IndoorMoveState stuckState = result;
        stuckState.verticalVelocity = 0.0f;

        if (stuckState.stuckRecoveryCooldownSteps > 0)
        {
            --stuckState.stuckRecoveryCooldownSteps;
            return finalizeFallState(stuckState);
        }

        if (const std::optional<IndoorMoveState> recoveredState = tryRecoverStuckAirborne(result))
        {
            return finalizeFallState(*recoveredState);
        }

        stuckState.stuckRecoveryCooldownSteps = StuckAirborneRecoveryRetrySteps;
        return finalizeFallState(stuckState);
    };

    if (!state.grounded
        && state.supportFaceIndex != static_cast<size_t>(-1)
        && std::fabs(state.verticalVelocity) >= WallOverlapRecoveryMinVelocity)
    {
        const IndoorWallCollision overlap = findCurrentWallOverlap(state);

        if (const std::optional<IndoorMoveState> recoveredState = tryRecoverFromWallOverlap(state, overlap))
        {
            return finalizeFallState(*recoveredState);
        }
    }

    auto selectNearestActorBodyHit =
        [&](const IndoorMoveState &moveState, const bx::Vec3 &direction, float distance)
        -> std::optional<SweptCollisionHit>
    {
        if (!hasCylinderCollisionHorizontalComponent(direction.x, direction.y))
        {
            return std::nullopt;
        }

        std::optional<SweptCollisionHit> bestHit;
        const IndoorSweptBody contactSweptBody =
            buildPrimitiveSweptBody(moveState.x, moveState.y, moveState.footZ, body);

        for (size_t colliderIndex = 0; colliderIndex < m_actorColliders.size(); ++colliderIndex)
        {
            const IndoorActorCollision &collider = m_actorColliders[colliderIndex];

            if (sweptRequest.ignoredActorIndex.has_value()
                && collider.actorIndex == *sweptRequest.ignoredActorIndex)
            {
                continue;
            }

            if (ignoreActorCollisions && collider.reportActorContact)
            {
                continue;
            }

            if (collider.sectorId >= 0
                && collider.sectorId != moveState.sectorId
                && collider.sectorId != moveState.eyeSectorId)
            {
                continue;
            }

            IndoorSweptCylinder cylinder = {};
            cylinder.baseCenter = {collider.x, collider.y, collider.z};
            cylinder.radius = collider.radius;
            cylinder.height = collider.height;

            const std::optional<IndoorSweptCylinderHit> cylinderHit =
                sweepIndoorBodyAgainstCylinder(contactSweptBody, direction, distance, cylinder);

            if (!cylinderHit)
            {
                continue;
            }

            if (collider.reportActorContact)
            {
                appendContactedActorIndex(collider.actorIndex);
            }

            if (bestHit && cylinderHit->adjustedMoveDistance >= bestHit->adjustedMoveDistance)
            {
                continue;
            }

            SweptCollisionHit hit = {};
            hit.type = collider.reportActorContact ? SweptCollisionHitType::Actor : SweptCollisionHitType::Party;
            hit.colliderIndex = colliderIndex;
            hit.actorIndex = collider.actorIndex;
            hit.point = cylinderHit->point;
            hit.normal = cylinderHit->normal;
            hit.heightOffset = cylinderHit->heightOffset;
            hit.moveDistance = cylinderHit->moveDistance;
            hit.adjustedMoveDistance = cylinderHit->adjustedMoveDistance;
            bestHit = hit;
        }

        return bestHit;
    };
    auto selectNearestCylinderBodyHit =
        [&](
            const IndoorMoveState &moveState,
            const bx::Vec3 &direction,
            float distance,
            const std::vector<IndoorCylinderCollision> &colliders,
            SweptCollisionHitType hitType)
        -> std::optional<SweptCollisionHit>
    {
        if (!hasCylinderCollisionHorizontalComponent(direction.x, direction.y))
        {
            return std::nullopt;
        }

        std::optional<SweptCollisionHit> bestHit;
        const IndoorSweptBody sweptBody = buildPrimitiveSweptBody(moveState.x, moveState.y, moveState.footZ, body);

        for (size_t colliderIndex = 0; colliderIndex < colliders.size(); ++colliderIndex)
        {
            const IndoorCylinderCollision &collider = colliders[colliderIndex];

            if (collider.sectorId >= 0
                && collider.sectorId != moveState.sectorId
                && collider.sectorId != moveState.eyeSectorId)
            {
                continue;
            }

            IndoorSweptCylinder cylinder = {};
            cylinder.baseCenter = {collider.x, collider.y, collider.z};
            cylinder.radius = collider.radius;
            cylinder.height = collider.height;

            const std::optional<IndoorSweptCylinderHit> cylinderHit =
                sweepIndoorBodyAgainstCylinder(sweptBody, direction, distance, cylinder);

            if (!cylinderHit)
            {
                continue;
            }

            if (bestHit && cylinderHit->adjustedMoveDistance >= bestHit->adjustedMoveDistance)
            {
                continue;
            }

            SweptCollisionHit hit = {};
            hit.type = hitType;
            hit.colliderIndex = colliderIndex;
            hit.point = cylinderHit->point;
            hit.normal = cylinderHit->normal;
            hit.heightOffset = cylinderHit->heightOffset;
            hit.moveDistance = cylinderHit->moveDistance;
            hit.adjustedMoveDistance = cylinderHit->adjustedMoveDistance;
            bestHit = hit;
        }

        return bestHit;
    };

    if (lockVerticalPosition)
    {
        candidateFootZ = state.footZ;
        candidateVerticalVelocity = 0.0f;
    }

    const auto lockVerticalStep =
        [lockVerticalPosition, uphillSlopeNormalZ](
            const bx::Vec3 &step,
            const IndoorFaceGeometryData *pGeometry = nullptr) -> bx::Vec3
    {
        if (!lockVerticalPosition
            || step.z <= 0.0f
            || (pGeometry != nullptr && !indoorFaceIsSteepFloorCollisionSurface(*pGeometry, uphillSlopeNormalZ)))
        {
            return step;
        }

        return {step.x, step.y, 0.0f};
    };

    const float stepZ = candidateFootZ - state.footZ;
    IndoorMoveState iterativeState = state;
    bx::Vec3 remainingStep = lockVerticalStep({stepX, stepY, stepZ});
    float iterativeVerticalVelocity = candidateVerticalVelocity;
    bool sweptFaceHit = false;
    bool sweptFailed = false;
    constexpr int MaxSweptIterations = 8;
    std::array<bx::Vec3, MaxSweptIterations> contactNormals = {{
        {0.0f, 0.0f, 0.0f}, {0.0f, 0.0f, 0.0f}, {0.0f, 0.0f, 0.0f}, {0.0f, 0.0f, 0.0f},
        {0.0f, 0.0f, 0.0f}, {0.0f, 0.0f, 0.0f}, {0.0f, 0.0f, 0.0f}, {0.0f, 0.0f, 0.0f}
    }};
    size_t contactCount = 0;
    // Faces met ahead that the feet walk onto (groundWalkedOnto below): no obstacle to the body.
    std::array<size_t, MaxSweptIterations> walkedGroundFaces = {};
    size_t walkedGroundFaceCount = 0;

    // The nearest face a move of the body from moveState meets, of those the swept response answers.
    const auto sweepResponseFaces =
        [&](const IndoorMoveState &moveState, const bx::Vec3 &step) -> std::optional<IndoorSweptFaceHit>
    {
        const std::vector<const IndoorFaceGeometryData *> candidateFaces = collectSweptCollisionFaceCandidates(
            vertices,
            geometryCache,
            moveState.x,
            moveState.y,
            moveState.footZ,
            body,
            step.x,
            step.y,
            step.z,
            &collisionFaceMask,
            &mechanismBlockingFaceMask,
            moveState.sectorId >= 0 ? std::optional<int16_t>(moveState.sectorId) : std::nullopt,
            moveState.eyeSectorId >= 0 ? std::optional<int16_t>(moveState.eyeSectorId) : std::nullopt);
        std::vector<const IndoorFaceGeometryData *> responseFaceCandidates;
        responseFaceCandidates.reserve(candidateFaces.size());

        for (const IndoorFaceGeometryData *pFace : candidateFaces)
        {
            if (pFace == nullptr)
            {
                continue;
            }

            if ((pFace->kind == IndoorFaceKind::Wall && pFace->maxZ <= moveState.footZ + MaximumRise)
                || indoorFaceIsOverSquatBodyHead(*pFace, body, moveState.footZ))
            {
                continue;
            }

            if (moveState.grounded
                && pFace->faceIndex == moveState.supportFaceIndex
                && (pFace->kind == IndoorFaceKind::Floor || indoorFaceIsSteepFloorCollisionSurface(*pFace)))
            {
                continue;
            }

            if (indoorBodyStartsInsideSteepFloorSweepRadius(
                    *pFace, body, moveState.x, moveState.y, moveState.footZ, uphillSlopeNormalZ))
            {
                continue;
            }

            const auto walkedEnd = walkedGroundFaces.begin() + walkedGroundFaceCount;

            if (std::find(walkedGroundFaces.begin(), walkedEnd, pFace->faceIndex) != walkedEnd)
            {
                continue;
            }

            responseFaceCandidates.push_back(pFace);
        }

        IndoorFaceSweepOptions sweepOptions = {};
        sweepOptions.pCollisionFaceMask = &collisionFaceMask;
        sweepOptions.pMechanismBlockingFaceMask = &mechanismBlockingFaceMask;
        sweepOptions.includePortalFaces = false;
        sweepOptions.pActorBarrierFaceMask = actorBarrierFaceMask();
        return selectNearestIndoorFaceHit(
            buildPrimitiveSweptBody(moveState.x, moveState.y, moveState.footZ, body),
            movementDirection(step.x, step.y, step.z),
            movementDistance(step.x, step.y, step.z),
            responseFaceCandidates,
            sweepOptions);
    };

    // D-208: an actor that met a decoration or sprite object (a round collider) and slides along it toward a wall that
    // stands too close to the collider for the body to pass between them goes round the collider's other side, away
    // from that wall, with the rest of its step. Its slide would end in the corner of the wall and the collider (a
    // torch or sconce on the wall), and from there the slide along the wall led back into the collider: it walked in
    // place for good while its way led on past the fixture (DD-12's sconce, XD-12's torch, a shipped MM6 torch). In
    // MM6-MM8 an actor that meets a decoration turns away from it. Returns the step round the other side, if so.
    const auto roundColliderDetour =
        [&](const IndoorMoveState &moveState, const SweptCollisionHit &hit, const bx::Vec3 &slideStep,
            float leftoverDistance) -> std::optional<bx::Vec3>
    {
        const std::vector<IndoorCylinderCollision> &colliders =
            hit.type == SweptCollisionHitType::Decoration ? m_decorationColliders : m_spriteObjectColliders;

        if (!sweptRequest.ignoredActorIndex.has_value() || hit.colliderIndex >= colliders.size())
        {
            return std::nullopt;
        }

        const bx::Vec3 slideDirection = normalizeVec({slideStep.x, slideStep.y, 0.0f});
        const bx::Vec3 wanted = normalizeVec({stepX, stepY, 0.0f});

        if (lengthVec(slideDirection) <= 0.0001f || lengthVec(wanted) <= 0.0001f)
        {
            return std::nullopt;
        }

        const IndoorCylinderCollision &collider = colliders[hit.colliderIndex];
        const float combinedRadius = body.radius + collider.radius;
        const std::optional<IndoorSweptFaceHit> wallHit = sweepResponseFaces(
            moveState, scaleVec(slideDirection, combinedRadius * RoundColliderWallLookaheadRadii));

        if (!wallHit || std::fabs(wallHit->normal.z) > 0.5f)
        {
            return std::nullopt;
        }

        bx::Vec3 wallNormal = normalizeVec({wallHit->normal.x, wallHit->normal.y, 0.0f});

        if (dotVec({moveState.x - wallHit->point.x, moveState.y - wallHit->point.y, 0.0f}, wallNormal) < 0.0f)
        {
            wallNormal = scaleVec(wallNormal, -1.0f);
        }

        const bx::Vec3 toAxis = {collider.x - moveState.x, collider.y - moveState.y, 0.0f};
        const bx::Vec3 wantedAlongWall = subtractVec(wanted, scaleVec(wallNormal, dotVec(wanted, wallNormal)));
        const float colliderGapToWall =
            dotVec({collider.x - wallHit->point.x, collider.y - wallHit->point.y, 0.0f}, wallNormal)
            - collider.radius;

        // Held only when the way leads into that wall and on along it past the collider, and the body cannot pass
        // between the two. An actor whose way leads back along the wall slides off as before.
        if (dotVec(wanted, wallNormal) >= 0.0f
            || dotVec(wantedAlongWall, toAxis) <= 0.0f
            || colliderGapToWall >= 2.0f * body.radius)
        {
            return std::nullopt;
        }

        const float detourDistance = leftoverDistance * SlideFactor;
        return scaleVec(slideDirection, -detourDistance);
    };

    const auto projectStepAfterFaceHit =
        [&](
            const bx::Vec3 &step,
            const SweptCollisionHit &hit,
            const IndoorFaceGeometryData *pHitGeometry) -> bx::Vec3
    {
        // Use the sweep's contact normal. Reconstructing it at the backed-off
        // position tilts a tangent slide into the opposite floor or ceiling.
        bx::Vec3 slideDirection = normalizeVec(projectIndoorVelocityAlongPlane(step, hit.normal, 1.0f));
        if (!steepSlopesClimbable
            && pHitGeometry != nullptr
            && indoorFaceIsSteepFloorCollisionSurface(*pHitGeometry, uphillSlopeNormalZ)
            && slideDirection.z > 0.0f)
        {
            const bx::Vec3 horizontalSlideDirection = normalizeVec({slideDirection.x, slideDirection.y, 0.0f});
            if (lengthVec(horizontalSlideDirection) > 0.0001f)
            {
                slideDirection = horizontalSlideDirection;
            }
        }

        const bx::Vec3 responseStep = scaleVec(slideDirection, dotVec(step, slideDirection) * SlideFactor);
        return lockVerticalStep(
            steepFloorCollisionResponse(responseStep, pHitGeometry),
            pHitGeometry);
    };

    // A monster on a slope has its body's round bottom in the ground ahead: the floor at a 45 degree ramp's top edge,
    // or the other slope of a crease, met it as a wall and held it below the top for good (OY-878). Where the feet walk
    // to the contact it is no obstacle; the floor under them sets the height. A tread within a step of the feet, met at
    // its edge, is left to the step-up unless the slope itself leads up to it.
    const auto groundWalkedOnto =
        [&](const IndoorMoveState &moveState, const SweptCollisionHit &hit, const IndoorFaceGeometryData *pHitGeometry)
        -> bool
    {
        if (hit.type != SweptCollisionHitType::Floor
            || steepSlopesClimbable
            || flying
            || lockVerticalPosition
            || !moveState.grounded
            || moveState.supportFaceIndex == static_cast<size_t>(-1)
            || walkedGroundFaceCount >= walkedGroundFaces.size()
            || pHitGeometry == nullptr
            || !pHitGeometry->isWalkable
            || pHitGeometry->normal.z < uphillSlopeNormalZ)
        {
            return false;
        }

        const IndoorFaceGeometryData *pSupport =
            geometryCache.geometryForFace(*m_pIndoorMapData, vertices, moveState.supportFaceIndex);
        const float contactZ = calculateIndoorFaceHeight(*pHitGeometry, hit.point.x, hit.point.y);

        if (pSupport == nullptr
            || !pSupport->isWalkable
            || pSupport->normal.z >= FlatTreadNormalZ)
        {
            return false;
        }

        if (hit.boundaryHit
            && contactZ < moveState.footZ + MaximumStepUpFromCurrentFootZ
            && std::fabs(calculateIndoorFaceHeight(*pSupport, hit.point.x, hit.point.y) - contactZ) > GroundSnapSlack)
        {
            return false;
        }

        const std::optional<float> groundZ =
            walkedGroundHeight({moveState.x, moveState.y, moveState.footZ}, hit.point.x, hit.point.y);
        return groundZ.has_value() && std::fabs(*groundZ - contactZ) <= GroundSnapSlack;
    };

    if (movementDistance(remainingStep.x, remainingStep.y, remainingStep.z) <= 0.0001f)
    {
        IndoorMoveState stationaryState = {};

        if (tryResolvePosition(
                state.x,
                state.y,
                state.x,
                state.y,
                candidateFootZ,
                candidateVerticalVelocity,
                stationaryState,
                false,
                nullptr,
                nullptr))
        {
            if (pDebugInfo != nullptr)
            {
                pDebugInfo->fullMoveSucceeded = true;
            }

            return finalizeFallState(stationaryState);
        }

        return finalizeSweptState(state);
    }

    for (int iteration = 0; iteration < MaxSweptIterations; ++iteration)
    {
        const float remainingDistance = movementDistance(remainingStep.x, remainingStep.y, remainingStep.z);

        if (remainingDistance <= 0.0001f)
        {
            if (pDebugInfo != nullptr && sweptFaceHit)
            {
                pDebugInfo->collisionResponseSucceeded = true;
            }

            return finalizeSweptState(iterativeState);
        }

        const bx::Vec3 remainingDirection =
            movementDirection(remainingStep.x, remainingStep.y, remainingStep.z);
        const std::optional<IndoorSweptFaceHit> faceHit = sweepResponseFaces(iterativeState, remainingStep);
        const std::optional<SweptCollisionHit> actorBodyHit =
            selectNearestActorBodyHit(iterativeState, remainingDirection, remainingDistance);
        const std::optional<SweptCollisionHit> decorationBodyHit =
            selectNearestCylinderBodyHit(
                iterativeState,
                remainingDirection,
                remainingDistance,
                m_decorationColliders,
                SweptCollisionHitType::Decoration);
        const std::optional<SweptCollisionHit> spriteObjectBodyHit =
            selectNearestCylinderBodyHit(
                iterativeState,
                remainingDirection,
                remainingDistance,
                m_spriteObjectColliders,
                SweptCollisionHitType::SpriteObject);
        std::optional<SweptCollisionHit> nearestHit;
        const IndoorFaceGeometryData *pNearestHitGeometry = nullptr;

        if (faceHit)
        {
            const IndoorFaceGeometryData *pHitGeometry =
                geometryCache.geometryForFace(*m_pIndoorMapData, vertices, faceHit->faceIndex);
            SweptCollisionHit hit = {};
            hit.type =
                pHitGeometry != nullptr && pHitGeometry->kind == IndoorFaceKind::Floor
                ? SweptCollisionHitType::Floor
                : pHitGeometry != nullptr && pHitGeometry->kind == IndoorFaceKind::Ceiling
                    ? SweptCollisionHitType::Ceiling
                    : SweptCollisionHitType::Face;
            hit.boundaryHit = faceHit->boundaryHit;
            hit.faceIndex = faceHit->faceIndex;
            hit.point = faceHit->point;
            hit.normal = faceHit->normal;
            hit.heightOffset = faceHit->heightOffset;
            hit.moveDistance = faceHit->moveDistance;
            hit.adjustedMoveDistance = faceHit->adjustedMoveDistance;
            nearestHit = hit;
            pNearestHitGeometry = pHitGeometry;
        }

        if (actorBodyHit
            && (!nearestHit || actorBodyHit->adjustedMoveDistance < nearestHit->adjustedMoveDistance))
        {
            nearestHit = actorBodyHit;
            pNearestHitGeometry = nullptr;
        }

        if (decorationBodyHit
            && (!nearestHit || decorationBodyHit->adjustedMoveDistance < nearestHit->adjustedMoveDistance))
        {
            nearestHit = decorationBodyHit;
            pNearestHitGeometry = nullptr;
        }

        if (spriteObjectBodyHit
            && (!nearestHit || spriteObjectBodyHit->adjustedMoveDistance < nearestHit->adjustedMoveDistance))
        {
            nearestHit = spriteObjectBodyHit;
            pNearestHitGeometry = nullptr;
        }

        if (!nearestHit)
        {
            const float targetX = iterativeState.x + remainingStep.x;
            const float targetY = iterativeState.y + remainingStep.y;
            const float targetFootZ = iterativeState.footZ + remainingStep.z;
            bool hitActor = false;
            IndoorWallCollision wallCollision = {};
            IndoorMoveState targetState = {};

            if (tryResolvePosition(
                    iterativeState.x,
                    iterativeState.y,
                    targetX,
                    targetY,
                    targetFootZ,
                    iterativeVerticalVelocity,
                    targetState,
                    true,
                    &hitActor,
                    &wallCollision))
            {
                if (pDebugInfo != nullptr)
                {
                    pDebugInfo->fullMoveSucceeded = !sweptFaceHit;
                    pDebugInfo->collisionResponseSucceeded = sweptFaceHit;
                }

                return finalizeFallState(targetState);
            }

            fullMoveBlockedByActor = hitActor;
            fullMoveWallCollision = wallCollision;

            if (fullMoveWallCollision.hit && !fullMoveBlockedByActor)
            {
                const IndoorFaceGeometryData *pWallGeometry =
                    geometryCache.geometryForFace(*m_pIndoorMapData, vertices, fullMoveWallCollision.faceIndex);
                const bx::Vec3 projectedSlideStep =
                    projectIndoorVelocityAlongPlane(remainingStep, fullMoveWallCollision.normal, SlideFactor);
                const bx::Vec3 slideStep = lockVerticalStep(
                    steepFloorCollisionResponse(projectedSlideStep, pWallGeometry),
                    pWallGeometry);

                if (movementDistance(slideStep.x, slideStep.y, slideStep.z) > 0.0001f)
                {
                    IndoorMoveState slideState = {};

                    if (tryResolvePosition(
                            iterativeState.x,
                            iterativeState.y,
                            iterativeState.x + slideStep.x,
                            iterativeState.y + slideStep.y,
                            iterativeState.footZ + slideStep.z,
                            iterativeVerticalVelocity,
                            slideState,
                            true,
                            nullptr,
                            nullptr))
                    {
                        if (pDebugInfo != nullptr)
                        {
                            pDebugInfo->fullMoveSucceeded = false;
                            pDebugInfo->collisionResponseTried = true;
                            pDebugInfo->collisionResponseSucceeded = true;
                            pDebugInfo->primaryBlockKind = IndoorMoveBlockKind::Wall;
                            pDebugInfo->hitFaceIndex = fullMoveWallCollision.faceIndex;
                            pDebugInfo->hitNormal = fullMoveWallCollision.normal;
                            pDebugInfo->responseStep = slideStep;
                        }

                        return finalizeFallState(slideState);
                    }
                }
            }

            sweptFailed = true;
            break;
        }

        if (groundWalkedOnto(iterativeState, *nearestHit, pNearestHitGeometry))
        {
            walkedGroundFaces[walkedGroundFaceCount++] = nearestHit->faceIndex;
            continue;
        }

        sweptFaceHit =
            sweptFaceHit
            || nearestHit->type == SweptCollisionHitType::Face
            || nearestHit->type == SweptCollisionHitType::Floor
            || nearestHit->type == SweptCollisionHitType::Ceiling;

        if (pDebugInfo != nullptr)
        {
            pDebugInfo->collisionResponseTried = true;
            pDebugInfo->primaryBlockKind =
                nearestHit->type == SweptCollisionHitType::Party
                ? IndoorMoveBlockKind::Party
                : nearestHit->type == SweptCollisionHitType::Actor
                    ? IndoorMoveBlockKind::Actor
                    : IndoorMoveBlockKind::Wall;
            pDebugInfo->hitFaceIndex = nearestHit->faceIndex;
            pDebugInfo->hitNormal = nearestHit->normal;
            pDebugInfo->hitPoint = nearestHit->point;
            pDebugInfo->hitMoveDistance = nearestHit->moveDistance;
            pDebugInfo->hitAdjustedMoveDistance = nearestHit->adjustedMoveDistance;
            pDebugInfo->hitHeightOffset = nearestHit->heightOffset;
        }

        if (nearestHit->type == SweptCollisionHitType::Floor && iterativeVerticalVelocity < 0.0f
            && nearestHit->normal.z > 0.0001f)
        {
            iterativeVerticalVelocity = 0.0f;
        }
        else if (nearestHit->type == SweptCollisionHitType::Ceiling && iterativeVerticalVelocity > 0.0f
            && nearestHit->normal.z < -0.0001f)
        {
            iterativeVerticalVelocity = 0.0f;
        }

        const float advanceDistance = std::clamp(nearestHit->adjustedMoveDistance, 0.0f, remainingDistance);
        const float advancedX = iterativeState.x + remainingDirection.x * advanceDistance;
        const float advancedY = iterativeState.y + remainingDirection.y * advanceDistance;
        const float advancedFootZ = iterativeState.footZ + remainingDirection.z * advanceDistance;
        IndoorMoveState advancedState = {};

        if (!tryResolvePosition(
                iterativeState.x,
                iterativeState.y,
                advancedX,
                advancedY,
                advancedFootZ,
                iterativeVerticalVelocity,
                advancedState,
                false,
                nullptr,
                nullptr))
        {
            const bool canRecoverFromUnresolvedFaceHit =
                sweptRequest.allowBlockedWallRecovery
                && nearestHit->type == SweptCollisionHitType::Face
                && pNearestHitGeometry != nullptr
                && indoorFaceBlocksPathRecovery(*pNearestHitGeometry, iterativeState.footZ, uphillSlopeNormalZ);

            if (canRecoverFromUnresolvedFaceHit)
            {
                IndoorWallCollision wall = {};
                wall.hit = true;
                wall.normal = nearestHit->normal;
                wall.faceIndex = nearestHit->faceIndex;

                if (const std::optional<IndoorMoveState> recoveredState =
                        tryRecoverAlongWallTangent(iterativeState, wall))
                {
                    return finalizeFallState(*recoveredState);
                }

                if (const std::optional<IndoorMoveState> recoveredState =
                        tryRecoverFromWallOverlap(iterativeState, wall))
                {
                    return finalizeFallState(*recoveredState);
                }
            }

            sweptFailed = true;
            break;
        }

        if (nearestHit->type == SweptCollisionHitType::Floor
            && nearestHit->boundaryHit
            && pNearestHitGeometry != nullptr
            && !pNearestHitGeometry->vertices.empty()
            && !sweptRequest.jumpRequested)
        {
            // The tread's height where the body met its edge: a flat tread has one height, a sloped face (terrain
            // converted to floors) another at each point, and its first vertex may lie far above the contact.
            const float stepFloorZ =
                calculateIndoorFaceHeight(*pNearestHitGeometry, nearestHit->point.x, nearestHit->point.y);
            const float stepDelta = stepFloorZ - iterativeState.footZ;

            // A step-up is for a body walking onto the tread. One that only falls or slides past the edge, or is
            // pressed against a wall behind a lip too narrow to take its centre, was lifted with its centre off the
            // tread; the support test at the centre dropped it on the next step and it met the edge again, an endless
            // bob (MM9 Sturmford City's ledge at the foot of a wall, its railings). Such a
            // body stays below and the edge answers it like any other contact, as in the original, where support is
            // only ever taken under the centre.
            const auto liftsOntoTread = [&]() -> bool
            {
                const float normalLengthXY =
                    std::sqrt(nearestHit->normal.x * nearestHit->normal.x + nearestHit->normal.y * nearestHit->normal.y);
                const float towardTreadX = normalLengthXY > 0.0001f ? -nearestHit->normal.x / normalLengthXY : 0.0f;
                const float towardTreadY = normalLengthXY > 0.0001f ? -nearestHit->normal.y / normalLengthXY : 0.0f;

                if (stepX * stepX + stepY * stepY <= 0.0001f
                    || (normalLengthXY > 0.0001f && stepX * towardTreadX + stepY * towardTreadY <= 0.0f))
                {
                    return false;
                }

                constexpr float InsideTreadEdgeDistance = 1.0f;
                const float treadX = nearestHit->point.x + towardTreadX * InsideTreadEdgeDistance;
                const float treadY = nearestHit->point.y + towardTreadY * InsideTreadEdgeDistance;
                // Met at a corner, the point inward from the contact lies off the tread (a tread may be split into
                // several faces of one height): the body passes beside it.
                constexpr float TreadHeightTolerance = 2.0f;
                const IndoorFloorSample treadFloor = sampleSupportedFloor(
                    vertices,
                    geometryCache,
                    treadX,
                    treadY,
                    stepFloorZ,
                    TreadHeightTolerance,
                    TreadHeightTolerance,
                    body,
                    static_cast<int16_t>(pNearestHitGeometry->sectorId),
                    &supportFaceMask);

                if (!treadFloor.hasFloor || std::fabs(treadFloor.height - stepFloorZ) > TreadHeightTolerance)
                {
                    return false;
                }

                return !collidesAtPosition(
                    vertices,
                    geometryCache,
                    treadX,
                    treadY,
                    stepFloorZ,
                    body,
                    &collisionFaceMask,
                    &mechanismBlockingFaceMask,
                    static_cast<int16_t>(pNearestHitGeometry->sectorId),
                    iterativeState.eyeSectorId >= 0
                        ? std::optional<int16_t>(iterativeState.eyeSectorId)
                        : std::nullopt,
                    nearestHit->faceIndex,
                    static_cast<size_t>(-1),
                    treadX - iterativeState.x,
                    treadY - iterativeState.y,
                    nullptr);
            };

            // A flat tread this close to the feet is the floor under them, but a walkable slope met at its foot (not
            // the face under the feet, and walking up it) is climbed from there: a ramp made of thin triangles
            // (Thjorad Mine's, north from the landing at x -3604) put an edge of the next one at the body's front at
            // every step, a hit at no distance that a slide along the edge never cleared, and the body stood at the
            // ramp's foot for good.
            const bool climbsSlope = pNearestHitGeometry->normal.z < FlatTreadNormalZ
                && nearestHit->faceIndex != iterativeState.supportFaceIndex
                && stepX * pNearestHitGeometry->normal.x + stepY * pNearestHitGeometry->normal.y < 0.0f;
            const float minimumStepDelta = climbsSlope ? SlopeFootStepSlack : GroundSnapSlack;

            if (pNearestHitGeometry->normal.z >= uphillSlopeNormalZ
                && stepDelta >= minimumStepDelta
                && stepDelta < MaximumStepUpFromCurrentFootZ
                && liftsOntoTread())
            {
                advancedState.footZ = stepFloorZ;
                advancedState.verticalVelocity = 0.0f;
                advancedState.grounded = true;
                advancedState.supportFaceIndex = nearestHit->faceIndex;
                liftedTreadFaceIndex = nearestHit->faceIndex;
                liftedTreadFootZ = stepFloorZ;
                advancedState.sectorId = static_cast<int16_t>(pNearestHitGeometry->sectorId);
                advancedState.eyeSectorId = advancedState.sectorId;
                iterativeVerticalVelocity = 0.0f;
                nearestHit->normal = pNearestHitGeometry->normal;
            }
        }

        // A monster falling onto a slope it can walk rests on its body's round bottom, with its feet radius / normal.z
        // - radius over the ground under them: more than the landing's snap on any steep slope, so it never landed and
        // slid along in the air (OY-878). It lands where the slope carries it. So does the party, but only while nothing
        // moves it: the short hops of a party walking over steep creases carry it past spots where a grounded one stops
        // for good, and a landing there would stop it on slopes it can climb.
        if (nearestHit->type == SweptCollisionHitType::Floor
            && (!steepSlopesClimbable || (wasAirborne && stepX * stepX + stepY * stepY <= 0.0001f))
            && !flying
            && !lockVerticalPosition
            && !sweptRequest.jumpRequested
            && !advancedState.grounded
            && iterativeVerticalVelocity <= 0.0f
            && pNearestHitGeometry != nullptr
            && pNearestHitGeometry->isWalkable
            && pNearestHitGeometry->normal.z >= uphillSlopeNormalZ
            && pNearestHitGeometry->normal.z < FlatTreadNormalZ)
        {
            const float restingGap = body.radius / pNearestHitGeometry->normal.z - body.radius;
            const IndoorFloorSample ground = sampleSupportedFloor(
                vertices,
                geometryCache,
                advancedState.x,
                advancedState.y,
                advancedState.footZ,
                0.0f,
                restingGap + GroundSnapSlack,
                body,
                preferredSectorId,
                &supportFaceMask);
            IndoorMoveState landedState = {};

            if (ground.hasFloor
                && ground.isWalkable
                && ground.normalZ >= uphillSlopeNormalZ
                && tryResolvePosition(
                    advancedState.x,
                    advancedState.y,
                    advancedState.x,
                    advancedState.y,
                    ground.height,
                    0.0f,
                    landedState,
                    true,
                    nullptr,
                    nullptr)
                && landedState.grounded)
            {
                if (pDebugInfo != nullptr)
                {
                    pDebugInfo->collisionResponseSucceeded = true;
                }

                return finalizeFallState(landedState);
            }
        }

        if (movementDistance(advancedState.x - iterativeState.x, advancedState.y - iterativeState.y,
                advancedState.footZ - iterativeState.footZ) > 0.0001f)
        {
            contactCount = 0;
        }
        contactNormals[contactCount++] = nearestHit->normal;
        iterativeState = advancedState;

        if (sweptRequest.blockActorSlide
            && (nearestHit->type == SweptCollisionHitType::Actor
                || nearestHit->type == SweptCollisionHitType::Party))
        {
            return finalizeFallState(iterativeState);
        }

        const float consumedDistance = std::clamp(nearestHit->moveDistance, 0.0f, remainingDistance);
        const float leftoverDistance = std::max(0.0f, remainingDistance - consumedDistance);

        if (leftoverDistance <= 0.0001f)
        {
            if (pDebugInfo != nullptr)
            {
                pDebugInfo->collisionResponseSucceeded = true;
            }

            return finalizeSweptState(iterativeState);
        }

        const bx::Vec3 leftoverStep = {
            remainingDirection.x * leftoverDistance,
            remainingDirection.y * leftoverDistance,
            remainingDirection.z * leftoverDistance
        };
        const float responseDamping =
            nearestHit->type == SweptCollisionHitType::Floor ? 1.0f : SlideFactor;

        if (nearestHit->type == SweptCollisionHitType::Face && nearestHit->boundaryHit)
        {
            remainingStep = projectStepAfterFaceHit(leftoverStep, *nearestHit, pNearestHitGeometry);
        }
        else
        {
            const bx::Vec3 responseStep =
                projectIndoorVelocityAlongPlane(leftoverStep, nearestHit->normal, responseDamping);
            remainingStep =
                lockVerticalStep(
                    steepFloorCollisionResponse(responseStep, pNearestHitGeometry),
                    pNearestHitGeometry);

            if (nearestHit->type == SweptCollisionHitType::Decoration
                || nearestHit->type == SweptCollisionHitType::SpriteObject)
            {
                if (const std::optional<bx::Vec3> detourStep =
                        roundColliderDetour(iterativeState, *nearestHit, remainingStep, leftoverDistance))
                {
                    remainingStep = *detourStep;
                }
            }
        }

        // A slide against a second face must also respect the first contact.
        // Otherwise floor/ceiling seams alternate zero-distance hits forever.
        for (size_t contactIndex = 0; contactIndex + 1 < contactCount; ++contactIndex)
        {
            const bx::Vec3 &normal = contactNormals[contactIndex];
            if (dotVec(remainingStep, normal) >= -0.0001f)
            {
                continue;
            }
            const bx::Vec3 crease = normalizeVec(bx::cross(normal, nearestHit->normal));
            remainingStep = scaleVec(crease, dotVec(leftoverStep, crease) * responseDamping);
            for (size_t otherIndex = 0; otherIndex < contactCount; ++otherIndex)
            {
                if (dotVec(remainingStep, contactNormals[otherIndex]) < -0.0001f)
                {
                    remainingStep = {0.0f, 0.0f, 0.0f};
                    break;
                }
            }
        }

        if (pDebugInfo != nullptr)
        {
            pDebugInfo->responseStep = remainingStep;
        }

        const bool wallResponseCollapsed =
            sweptRequest.allowBlockedWallRecovery
            && nearestHit->type == SweptCollisionHitType::Face
            && pNearestHitGeometry != nullptr
            && indoorFaceBlocksPathRecovery(*pNearestHitGeometry, advancedState.footZ, uphillSlopeNormalZ)
            && movementDistance(remainingStep.x, remainingStep.y, remainingStep.z)
                <= BlockedWallMinimumUsefulResponseDistance;

        if (wallResponseCollapsed)
        {
            IndoorWallCollision wall = {};
            wall.hit = true;
            wall.normal = nearestHit->normal;
            wall.faceIndex = nearestHit->faceIndex;

            if (const std::optional<IndoorMoveState> recoveredState =
                    tryRecoverAlongWallTangent(iterativeState, wall))
            {
                return finalizeFallState(*recoveredState);
            }

            if (const std::optional<IndoorMoveState> recoveredState =
                    tryRecoverFromWallOverlap(iterativeState, wall))
            {
                return finalizeFallState(*recoveredState);
            }
        }
    }

    if (!sweptFailed && sweptFaceHit)
    {
        if (pDebugInfo != nullptr)
        {
            pDebugInfo->collisionResponseSucceeded = true;
        }

        return finalizeSweptState(iterativeState);
    }

    if (fullMoveWallCollision.hit)
    {
        if (const std::optional<IndoorMoveState> recoveredState =
                tryRecoverAlongWallTangent(iterativeState, fullMoveWallCollision))
        {
            return finalizeFallState(*recoveredState);
        }

        if (const std::optional<IndoorMoveState> recoveredState =
                tryRecoverFromWallOverlap(iterativeState, fullMoveWallCollision))
        {
            return finalizeFallState(*recoveredState);
        }
    }

    const IndoorWallCollision currentOverlap = findCurrentWallOverlap(iterativeState);

    if (currentOverlap.hit)
    {
        if (const std::optional<IndoorMoveState> recoveredState =
                tryRecoverAlongWallTangent(iterativeState, currentOverlap))
        {
            return finalizeFallState(*recoveredState);
        }

        if (const std::optional<IndoorMoveState> recoveredState =
                tryRecoverFromWallOverlap(iterativeState, currentOverlap))
        {
            return finalizeFallState(*recoveredState);
        }
    }

    if (const std::optional<IndoorMoveState> recoveredState = tryRecoverUnsupportedTowardStep(iterativeState))
    {
        return finalizeFallState(*recoveredState);
    }

    writePrimaryBlockDebug();
    return finalizeSweptState(iterativeState);
}

IndoorCollisionTraceInfo IndoorMovementController::traceCollisionIssues(
    const IndoorMoveState &start,
    const IndoorMoveState &end,
    const IndoorBodyDimensions &body
) const
{
    IndoorCollisionTraceInfo trace = {};

    if (m_pIndoorMapData == nullptr)
    {
        return trace;
    }

    const float moveX = end.x - start.x;
    const float moveY = end.y - start.y;
    const float moveZ = end.footZ - start.footZ;
    const float moveDistance = movementDistance(moveX, moveY, moveZ);
    trace.sectorChanged = start.sectorId != end.sectorId || start.eyeSectorId != end.eyeSectorId;
    trace.supportLost = start.grounded && !end.grounded && end.supportFaceIndex == static_cast<size_t>(-1);
    trace.suddenDrop = start.grounded && !end.grounded && start.footZ - end.footZ > MaximumDrop * 0.5f;

    if (moveDistance <= 0.0001f)
    {
        return trace;
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    IndoorFaceGeometryCache &geometryCache = m_runtimeGeometryCache.geometryCache;
    const std::vector<IndoorVertex> &vertices = runtimeCache.vertices;
    const std::vector<uint8_t> &collisionFaceMask = runtimeCache.collisionFaceMask;
    const std::vector<uint8_t> &mechanismBlockingFaceMask = runtimeCache.mechanismBlockingFaceMask;
    const std::optional<int16_t> startSector =
        start.sectorId >= 0 ? std::optional<int16_t>(start.sectorId) : std::nullopt;
    const std::optional<int16_t> startEyeSector =
        start.eyeSectorId >= 0 ? std::optional<int16_t>(start.eyeSectorId) : std::nullopt;
    const bx::Vec3 direction = movementDirection(moveX, moveY, moveZ);
    const IndoorSweptBody sweptBody = buildPrimitiveSweptBody(start.x, start.y, start.footZ, body);
    const std::vector<const IndoorFaceGeometryData *> candidates = collectSweptCollisionFaceCandidates(
        vertices,
        geometryCache,
        start.x,
        start.y,
        start.footZ,
        body,
        moveX,
        moveY,
        moveZ,
        &collisionFaceMask,
        &mechanismBlockingFaceMask,
        startSector,
        startEyeSector);
    std::vector<const IndoorFaceGeometryData *> blockingWallCandidates;
    blockingWallCandidates.reserve(candidates.size());

    for (const IndoorFaceGeometryData *pGeometry : candidates)
    {
        if (pGeometry == nullptr
            || !indoorFaceBlocksAsWallOverlap(*pGeometry, std::min(start.footZ, end.footZ)))
        {
            continue;
        }

        blockingWallCandidates.push_back(pGeometry);
    }

    IndoorFaceSweepOptions sweepOptions = {};
    sweepOptions.pCollisionFaceMask = &collisionFaceMask;
    sweepOptions.pMechanismBlockingFaceMask = &mechanismBlockingFaceMask;
    sweepOptions.includePortalFaces = false;
    sweepOptions.pActorBarrierFaceMask = actorBarrierFaceMask();

    const std::optional<IndoorSweptFaceHit> wallHit =
        selectNearestIndoorFaceHit(sweptBody, direction, moveDistance, blockingWallCandidates, sweepOptions);

    if (wallHit && wallHit->adjustedMoveDistance <= moveDistance + 0.5f)
    {
        trace.crossedBlockingFace = true;
        trace.blockingFaceIndex = wallHit->faceIndex;
        trace.blockingFaceNormal = wallHit->normal;
        trace.blockingFacePoint = wallHit->point;
        trace.blockingFaceMoveDistance = wallHit->moveDistance;
        trace.blockingFaceAdjustedMoveDistance = wallHit->adjustedMoveDistance;
    }

    if (trace.sectorChanged)
    {
        std::vector<uint16_t> portalFaceIds;

        const auto appendPortalFaces = [this, &portalFaceIds](int16_t sectorId)
        {
            if (sectorId < 0 || static_cast<size_t>(sectorId) >= m_pIndoorMapData->sectors.size())
            {
                return;
            }

            for (uint16_t faceIndex : m_pIndoorMapData->sectors[sectorId].portalFaceIds)
            {
                if (std::find(portalFaceIds.begin(), portalFaceIds.end(), faceIndex) == portalFaceIds.end())
                {
                    portalFaceIds.push_back(faceIndex);
                }
            }
        };

        appendPortalFaces(start.sectorId);
        appendPortalFaces(start.eyeSectorId);
        appendPortalFaces(end.sectorId);
        appendPortalFaces(end.eyeSectorId);

        for (uint16_t faceIndex : portalFaceIds)
        {
            const IndoorFaceGeometryData *pGeometry =
                geometryCache.geometryForFace(*m_pIndoorMapData, vertices, faceIndex);

            if (pGeometry == nullptr)
            {
                continue;
            }

            if (indoorSweptBodyTouchesPortalFace(sweptBody, direction, moveDistance, *pGeometry))
            {
                trace.sectorTransitionTouchedPortal = true;
                trace.portalFaceIndex = faceIndex;
                break;
            }
        }
    }

    return trace;
}

std::string IndoorMovementController::buildCollisionTraceProbeDetails(
    const IndoorMoveState &start,
    const IndoorMoveState &end,
    const IndoorBodyDimensions &body
) const
{
    if (m_pIndoorMapData == nullptr)
    {
        return {};
    }

    const RuntimeGeometryCache &runtimeCache = runtimeGeometryCache();
    IndoorFaceGeometryCache &geometryCache = m_runtimeGeometryCache.geometryCache;
    const std::vector<IndoorVertex> &vertices = runtimeCache.vertices;
    const std::vector<uint8_t> &nonBlockingMechanismFaceMask = runtimeCache.nonBlockingMechanismFaceMask;
    const std::vector<uint8_t> &collisionFaceMask = runtimeCache.collisionFaceMask;
    const std::vector<uint8_t> &mechanismBlockingFaceMask = runtimeCache.mechanismBlockingFaceMask;
    const float moveX = end.x - start.x;
    const float moveY = end.y - start.y;
    const float moveZ = end.footZ - start.footZ;
    const float moveDistance = movementDistance(moveX, moveY, moveZ);
    const bx::Vec3 direction =
        moveDistance > 0.0001f ? movementDirection(moveX, moveY, moveZ) : bx::Vec3{0.0f, 0.0f, 0.0f};
    const IndoorSweptBody sweptBody = buildPrimitiveSweptBody(start.x, start.y, start.footZ, body);
    const IndoorSweptBodyBounds sweptBounds = buildIndoorSweptBodyBounds(sweptBody, direction, moveDistance);
    const std::optional<int16_t> startSector =
        start.sectorId >= 0 ? std::optional<int16_t>(start.sectorId) : std::nullopt;
    const std::optional<int16_t> startEyeSector =
        start.eyeSectorId >= 0 ? std::optional<int16_t>(start.eyeSectorId) : std::nullopt;
    const std::vector<int16_t> sweptSectorIds = collectSweptCollisionSectorIds(
        vertices,
        geometryCache,
        start.x,
        start.y,
        start.footZ,
        body,
        moveX,
        moveY,
        moveZ,
        startSector,
        startEyeSector);
    const IndoorFloorSample startFloor = sampleSupportedFloor(
        vertices,
        geometryCache,
        start.x,
        start.y,
        start.footZ,
        MaximumRise,
        body.height + 1024.0f,
        body,
        startSector,
        &nonBlockingMechanismFaceMask);
    const IndoorFloorSample endFloor = sampleSupportedFloor(
        vertices,
        geometryCache,
        end.x,
        end.y,
        end.footZ,
        MaximumRise,
        body.height + 1024.0f,
        body,
        end.sectorId >= 0 ? std::optional<int16_t>(end.sectorId) : std::nullopt,
        &nonBlockingMechanismFaceMask);
    const bx::Vec3 endBodyCenter = {
        end.x,
        end.y,
        end.footZ + std::min(body.height * 0.5f, std::max(body.radius, 1.0f))
    };

    struct ProbeFace
    {
        const IndoorFaceGeometryData *pGeometry = nullptr;
        std::optional<IndoorSweptFaceHit> sweepHit;
        float planeDistance = 0.0f;
        bool boundsTouch = false;
        bool blockedAtEnd = false;
        bool portalTouch = false;
        bool relevantSector = false;
        bool supportFace = false;
        int priority = 0;
    };

    const auto sectorIsRelevant =
        [&sweptSectorIds, &start, &end](uint16_t sectorId) -> bool
        {
            const int16_t signedSectorId = static_cast<int16_t>(sectorId);

            if (signedSectorId == start.sectorId
                || signedSectorId == start.eyeSectorId
                || signedSectorId == end.sectorId
                || signedSectorId == end.eyeSectorId)
            {
                return true;
            }

            return std::find(sweptSectorIds.begin(), sweptSectorIds.end(), signedSectorId) != sweptSectorIds.end();
        };

    IndoorFaceSweepOptions sweepOptions = {};
    sweepOptions.pCollisionFaceMask = &collisionFaceMask;
    sweepOptions.pMechanismBlockingFaceMask = &mechanismBlockingFaceMask;
    sweepOptions.includePortalFaces = true;
    sweepOptions.pActorBarrierFaceMask = actorBarrierFaceMask();

    std::vector<ProbeFace> probeFaces;
    probeFaces.reserve(32);

    for (size_t faceIndex = 0; faceIndex < m_pIndoorMapData->faces.size(); ++faceIndex)
    {
        const IndoorFaceGeometryData *pGeometry =
            geometryCache.geometryForFace(*m_pIndoorMapData, vertices, faceIndex);

        if (pGeometry == nullptr || pGeometry->vertices.empty())
        {
            continue;
        }

        const bool relevantSector =
            sectorIsRelevant(pGeometry->sectorId)
            || sectorIsRelevant(pGeometry->backSectorId);
        const bool supportFace =
            faceIndex == start.supportFaceIndex
            || faceIndex == end.supportFaceIndex
            || (startFloor.hasFloor && faceIndex == startFloor.faceIndex)
            || (endFloor.hasFloor && faceIndex == endFloor.faceIndex);
        const bool boundsTouch = indoorSweptBodyBoundsTouchFace(sweptBounds, *pGeometry, body.radius + 48.0f);
        const bool blockedAtEnd =
            indoorFaceBlocksAsWallOverlap(*pGeometry, end.footZ)
            && isIndoorCylinderBlockedByFace(*pGeometry, end.x, end.y, end.footZ, body.radius, body.height);
        const bool portalTouch =
            pGeometry->isPortal
            && moveDistance > 0.0001f
            && indoorSweptBodyTouchesPortalFace(sweptBody, direction, moveDistance, *pGeometry);
        std::optional<IndoorSweptFaceHit> sweepHit;

        if (moveDistance > 0.0001f
            && boundsTouch
            && canSweepAgainstIndoorFace(*pGeometry, sweepOptions))
        {
            sweepHit = sweepIndoorBodyAgainstFace(sweptBody, direction, moveDistance, *pGeometry, sweepOptions);
        }

        if (!supportFace && !blockedAtEnd && !portalTouch && !sweepHit && !(relevantSector && boundsTouch))
        {
            continue;
        }

        ProbeFace face = {};
        face.pGeometry = pGeometry;
        face.sweepHit = sweepHit;
        face.boundsTouch = boundsTouch;
        face.blockedAtEnd = blockedAtEnd;
        face.portalTouch = portalTouch;
        face.relevantSector = relevantSector;
        face.supportFace = supportFace;
        face.planeDistance = std::fabs(dotVec(subtractVec(endBodyCenter, pGeometry->vertices.front()), pGeometry->normal));
        face.priority =
            sweepHit || blockedAtEnd || portalTouch
                ? 0
                : supportFace
                    ? 1
                    : relevantSector && boundsTouch
                        ? 2
                        : relevantSector
                            ? 3
                            : 4;
        probeFaces.push_back(face);
    }

    std::sort(
        probeFaces.begin(),
        probeFaces.end(),
        [](const ProbeFace &left, const ProbeFace &right)
        {
            if (left.priority != right.priority)
            {
                return left.priority < right.priority;
            }

            return left.planeDistance < right.planeDistance;
        });

    std::ostringstream out;
    out << " trace_swept_sectors=\"";

    for (size_t index = 0; index < sweptSectorIds.size(); ++index)
    {
        if (index > 0)
        {
            out << ",";
        }

        out << sweptSectorIds[index];
    }

    out << "\""
        << " trace_start_floor_has=" << (startFloor.hasFloor ? "true" : "false")
        << " trace_start_floor=" << startFloor.faceIndex
        << " trace_start_floor_sector=" << startFloor.sectorId
        << " trace_start_floor_height=" << startFloor.height
        << " trace_start_floor_normal_z=" << startFloor.normalZ
        << " trace_end_floor_has=" << (endFloor.hasFloor ? "true" : "false")
        << " trace_end_floor=" << endFloor.faceIndex
        << " trace_end_floor_sector=" << endFloor.sectorId
        << " trace_end_floor_height=" << endFloor.height
        << " trace_end_floor_normal_z=" << endFloor.normalZ
        << " trace_near_faces=\"";

    constexpr size_t MaxProbeFaces = 18;
    const size_t faceCount = std::min(MaxProbeFaces, probeFaces.size());

    for (size_t index = 0; index < faceCount; ++index)
    {
        const ProbeFace &face = probeFaces[index];
        const IndoorFaceGeometryData &geometry = *face.pGeometry;

        if (index > 0)
        {
            out << ";";
        }

        out << geometry.faceIndex
            << ":kind=" << indoorTraceFaceKindName(geometry.kind)
            << ":portal=" << (geometry.isPortal ? "true" : "false")
            << ":facet=" << static_cast<int>(geometry.facetType)
            << ":sector=" << geometry.sectorId
            << ":back=" << geometry.backSectorId
            << ":normal=(" << geometry.normal.x << "," << geometry.normal.y << "," << geometry.normal.z << ")"
            << ":bounds=(" << geometry.minX << "," << geometry.minY << "," << geometry.minZ
            << ")-(" << geometry.maxX << "," << geometry.maxY << "," << geometry.maxZ << ")"
            << ":dist=" << face.planeDistance
            << ":bounds_touch=" << (face.boundsTouch ? "true" : "false")
            << ":blocked_end=" << (face.blockedAtEnd ? "true" : "false")
            << ":portal_touch=" << (face.portalTouch ? "true" : "false")
            << ":support=" << (face.supportFace ? "true" : "false")
            << ":relevant_sector=" << (face.relevantSector ? "true" : "false");

        if (face.sweepHit)
        {
            out << ":sweep_hit=true"
                << ":hit_move=" << face.sweepHit->moveDistance
                << ":hit_adjusted=" << face.sweepHit->adjustedMoveDistance
                << ":hit_point=(" << face.sweepHit->point.x
                << "," << face.sweepHit->point.y
                << "," << face.sweepHit->point.z << ")"
                << ":hit_height_offset=" << face.sweepHit->heightOffset
                << ":boundary=" << (face.sweepHit->boundaryHit ? "true" : "false");
        }
        else
        {
            out << ":sweep_hit=false";
        }
    }

    out << "\"";
    return out.str();
}

bool IndoorMovementController::collidesAtPosition(
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    float x,
    float y,
    float footZ,
    const IndoorBodyDimensions &body,
    const std::vector<uint8_t> *pCollisionFaceMask,
    const std::vector<uint8_t> *pMechanismBlockingFaceMask,
    std::optional<int16_t> primarySectorId,
    std::optional<int16_t> secondarySectorId,
    size_t ignoredSupportFaceIndex,
    size_t ignoredOverlapFaceIndex,
    float movementX,
    float movementY,
    IndoorWallCollision *pWallCollision
) const
{
    if (m_pIndoorMapData == nullptr)
    {
        return false;
    }

    const std::vector<const IndoorFaceGeometryData *> candidateFaces = collectSweptCollisionFaceCandidates(
        vertices,
        geometryCache,
        x - movementX,
        y - movementY,
        footZ,
        body,
        movementX,
        movementY,
        0.0f,
        pCollisionFaceMask,
        pMechanismBlockingFaceMask,
        primarySectorId,
        secondarySectorId);
    IndoorWallCollision bestWallCollision = {};
    float bestWallScore = -1.0f;
    const float movementLength = std::sqrt(movementX * movementX + movementY * movementY);

    for (const IndoorFaceGeometryData *pGeometry : candidateFaces)
    {
        if (pGeometry != nullptr
            && (pGeometry->faceIndex == ignoredOverlapFaceIndex
                || (pGeometry->faceIndex == ignoredSupportFaceIndex
                    && (pGeometry->kind == IndoorFaceKind::Floor
                        || indoorFaceIsSteepFloorCollisionSurface(*pGeometry)))))
        {
            continue;
        }

        if (pGeometry == nullptr
            || !indoorFaceBlocksAsWallOverlap(*pGeometry, footZ)
            || !isIndoorCylinderBlockedByFace(*pGeometry, x, y, footZ, body.radius, body.height))
        {
            continue;
        }

        const bx::Vec3 oldCenter = {
            x - movementX,
            y - movementY,
            footZ + std::min(body.height * 0.5f, std::max(body.radius, 1.0f))
        };
        const bx::Vec3 newCenter = {
            x,
            y,
            footZ + std::min(body.height * 0.5f, std::max(body.radius, 1.0f))
        };
        const float oldSignedDistance =
            dotVec(subtractVec(oldCenter, pGeometry->vertices.front()), pGeometry->normal);
        const float newSignedDistance =
            dotVec(subtractVec(newCenter, pGeometry->vertices.front()), pGeometry->normal);
        const float oldDistance = std::abs(oldSignedDistance);
        const float newDistance = std::abs(newSignedDistance);
        const bool startedInsideWallRadius = oldDistance <= body.radius + 0.5f;
        const bool stayedOnSameSide =
            oldSignedDistance == 0.0f
            || newSignedDistance == 0.0f
            || (oldSignedDistance > 0.0f) == (newSignedDistance > 0.0f);
        const bool didNotMoveTowardWall = newDistance >= oldDistance - 0.5f;

        if (startedInsideWallRadius && stayedOnSameSide && didNotMoveTowardWall)
        {
            continue;
        }

        if (pWallCollision == nullptr)
        {
            return true;
        }

        bx::Vec3 hitNormal = {
            pGeometry->normal.x,
            pGeometry->normal.y,
            0.0f
        };
        const float hitNormalLength = std::sqrt(hitNormal.x * hitNormal.x + hitNormal.y * hitNormal.y);
        float score = 1.0f;

        if (movementLength > 0.0001f && hitNormalLength > 0.0001f)
        {
            hitNormal.x /= hitNormalLength;
            hitNormal.y /= hitNormalLength;
            score = std::abs(movementX * hitNormal.x + movementY * hitNormal.y) / movementLength;
        }

        if (!bestWallCollision.hit || score > bestWallScore)
        {
            bestWallCollision.hit = true;
            bestWallCollision.normal = pGeometry->normal;
            bestWallCollision.faceIndex = pGeometry->faceIndex;
            bestWallScore = score;
        }
    }

    if (bestWallCollision.hit && pWallCollision != nullptr)
    {
        *pWallCollision = bestWallCollision;
        return true;
    }

    return false;
}

std::vector<int16_t> IndoorMovementController::collectSweptCollisionSectorIds(
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    float startX,
    float startY,
    float startFootZ,
    const IndoorBodyDimensions &body,
    float movementX,
    float movementY,
    float movementZ,
    std::optional<int16_t> primarySectorId,
    std::optional<int16_t> secondarySectorId
) const
{
    std::vector<int16_t> sectorIds;

    if (m_pIndoorMapData == nullptr)
    {
        return sectorIds;
    }

    const auto appendSectorId = [&](int16_t sectorId)
    {
        if (sectorId < 0 || static_cast<size_t>(sectorId) >= m_pIndoorMapData->sectors.size())
        {
            return;
        }

        if (std::find(sectorIds.begin(), sectorIds.end(), sectorId) != sectorIds.end())
        {
            return;
        }

        sectorIds.push_back(sectorId);
    };
    const IndoorSweptBody sweptBody = buildPrimitiveSweptBody(startX, startY, startFootZ, body);
    const bx::Vec3 direction = movementDirection(movementX, movementY, movementZ);
    const float distance = movementDistance(movementX, movementY, movementZ);
    const auto appendPortalAdjacentSectors = [&](int16_t sectorId)
    {
        if (sectorId < 0 || static_cast<size_t>(sectorId) >= m_pIndoorMapData->sectors.size())
        {
            return;
        }

        const IndoorSector &sector = m_pIndoorMapData->sectors[sectorId];

        for (uint16_t faceId : sector.portalFaceIds)
        {
            const IndoorFaceGeometryData *pGeometry =
                geometryCache.geometryForFace(*m_pIndoorMapData, vertices, faceId);

            if (pGeometry == nullptr || !indoorSweptBodyTouchesPortalFace(sweptBody, direction, distance, *pGeometry))
            {
                continue;
            }

            if (pGeometry->sectorId == static_cast<uint16_t>(sectorId))
            {
                appendSectorId(static_cast<int16_t>(pGeometry->backSectorId));
            }
            else if (pGeometry->backSectorId == static_cast<uint16_t>(sectorId))
            {
                appendSectorId(static_cast<int16_t>(pGeometry->sectorId));
            }
        }
    };

    if (primarySectorId)
    {
        appendSectorId(*primarySectorId);
    }

    if (secondarySectorId)
    {
        appendSectorId(*secondarySectorId);
    }

    const size_t baseSectorCount = sectorIds.size();

    for (size_t index = 0; index < baseSectorCount; ++index)
    {
        appendPortalAdjacentSectors(sectorIds[index]);
    }

    return sectorIds;
}

std::vector<const IndoorFaceGeometryData *> IndoorMovementController::collectSweptCollisionFaceCandidates(
    const std::vector<IndoorVertex> &vertices,
    IndoorFaceGeometryCache &geometryCache,
    float startX,
    float startY,
    float startFootZ,
    const IndoorBodyDimensions &body,
    float movementX,
    float movementY,
    float movementZ,
    const std::vector<uint8_t> *pCollisionFaceMask,
    const std::vector<uint8_t> *pMechanismBlockingFaceMask,
    std::optional<int16_t> primarySectorId,
    std::optional<int16_t> secondarySectorId
) const
{
    std::vector<const IndoorFaceGeometryData *> candidates;

    if (m_pIndoorMapData == nullptr)
    {
        return candidates;
    }

    const std::vector<int16_t> collisionSectorIds = collectSweptCollisionSectorIds(
        vertices,
        geometryCache,
        startX,
        startY,
        startFootZ,
        body,
        movementX,
        movementY,
        movementZ,
        primarySectorId,
        secondarySectorId);
    const IndoorSweptBody sweptBody = buildPrimitiveSweptBody(startX, startY, startFootZ, body);
    const bx::Vec3 sweepDirection = movementDirection(movementX, movementY, movementZ);
    const float sweepDistance = movementDistance(movementX, movementY, movementZ);
    const IndoorSweptBodyBounds sweptBounds =
        buildIndoorSweptBodyBounds(sweptBody, sweepDirection, sweepDistance);
    const auto sectorIsRelevant =
        [&collisionSectorIds](uint16_t sectorId) -> bool
        {
            const int16_t signedSectorId = static_cast<int16_t>(sectorId);

            if (collisionSectorIds.size() == 1)
            {
                return collisionSectorIds[0] == signedSectorId;
            }

            if (collisionSectorIds.size() == 2)
            {
                return collisionSectorIds[0] == signedSectorId || collisionSectorIds[1] == signedSectorId;
            }

            return std::find(collisionSectorIds.begin(), collisionSectorIds.end(), signedSectorId)
                != collisionSectorIds.end();
        };

    const bool useSectorFilteredFaces = !collisionSectorIds.empty();
    const IndoorSectorFaceGrid *pFaceGrid = geometryCache.sectorFaceGrid();
    const bool useFaceGrid = useSectorFilteredFaces && pFaceGrid != nullptr && !pFaceGrid->empty()
        && std::isfinite(startX) && std::isfinite(startY);
    struct SectorFaceCandidate
    {
        uint16_t faceIndex = 0;
        bool requireCollisionMask = false;
    };

    std::vector<SectorFaceCandidate> sectorFaceIds;

    if (useSectorFilteredFaces)
    {
        const bool useCollisionFaceMask = pCollisionFaceMask != nullptr && !pCollisionFaceMask->empty();
        const auto appendFaceIds = [&sectorFaceIds](
            const std::vector<uint16_t> &faceIds,
            bool requireCollisionMask)
        {
            for (uint16_t faceId : faceIds)
            {
                sectorFaceIds.push_back({faceId, requireCollisionMask});
            }
        };

        for (int16_t sectorId : collisionSectorIds)
        {
            if (sectorId < 0 || static_cast<size_t>(sectorId) >= m_pIndoorMapData->sectors.size())
            {
                continue;
            }

            const IndoorSector &sector = m_pIndoorMapData->sectors[sectorId];

            // With the grid only the cylinder faces come from the lists (the grid gives the rest near the move).
            if (!useFaceGrid)
            {
                appendFaceIds(sector.floorFaceIds, false);
                appendFaceIds(sector.wallFaceIds, false);
                appendFaceIds(sector.ceilingFaceIds, false);
            }

            if (useCollisionFaceMask)
            {
                appendFaceIds(sector.cylinderFaceIds, true);
            }
        }

        candidates.reserve(sectorFaceIds.size());
    }
    else
    {
        candidates.reserve(m_pIndoorMapData->faces.size());
    }

    uint32_t candidateVisitStamp = 0;
    if (useSectorFilteredFaces)
    {
        const size_t faceCount = m_pIndoorMapData->faces.size();
        if (m_candidateFaceVisitStamps.size() != faceCount)
        {
            m_candidateFaceVisitStamps.assign(faceCount, 0);
            m_candidateFaceVisitStamp = 1;
        }

        ++m_candidateFaceVisitStamp;
        if (m_candidateFaceVisitStamp == 0)
        {
            std::fill(m_candidateFaceVisitStamps.begin(), m_candidateFaceVisitStamps.end(), 0);
            m_candidateFaceVisitStamp = 1;
        }

        candidateVisitStamp = m_candidateFaceVisitStamp;
    }

    const auto appendCandidateFace = [&](size_t faceIndex, bool requireCollisionMask)
    {
        if (faceIndex >= m_pIndoorMapData->faces.size())
        {
            return;
        }

        if (requireCollisionMask
            && pCollisionFaceMask != nullptr
            && !pCollisionFaceMask->empty()
            && (faceIndex >= pCollisionFaceMask->size() || (*pCollisionFaceMask)[faceIndex] == 0))
        {
            return;
        }

        if (pMechanismBlockingFaceMask != nullptr
            && faceIndex < pMechanismBlockingFaceMask->size()
            && (*pMechanismBlockingFaceMask)[faceIndex] == 0)
        {
            return;
        }

        if (useSectorFilteredFaces)
        {
            if (m_candidateFaceVisitStamps[faceIndex] == candidateVisitStamp)
            {
                return;
            }

            m_candidateFaceVisitStamps[faceIndex] = candidateVisitStamp;
        }

        const IndoorFaceGeometryData *pGeometry = geometryCache.geometryForFace(
            *m_pIndoorMapData,
            vertices,
            faceIndex);

        if (pGeometry == nullptr
            || (!collisionSectorIds.empty()
                && !sectorIsRelevant(pGeometry->sectorId)
                && !sectorIsRelevant(pGeometry->backSectorId))
            || !indoorSweptBodyBoundsTouchFace(sweptBounds, *pGeometry))
        {
            return;
        }

        IndoorFaceSweepOptions sweepOptions = {};
        sweepOptions.pCollisionFaceMask = requireCollisionMask ? pCollisionFaceMask : nullptr;
        sweepOptions.pMechanismBlockingFaceMask = pMechanismBlockingFaceMask;
        sweepOptions.includePortalFaces = false;
        sweepOptions.pActorBarrierFaceMask = actorBarrierFaceMask();

        if (!canSweepAgainstIndoorFace(*pGeometry, sweepOptions))
        {
            return;
        }

        candidates.push_back(pGeometry);
    };

    if (useFaceGrid)
    {
        // Only the faces the grid finds near the move, widened by the body's radius, instead of every face of the
        // sectors: a region's open air is one sector of 27 000 faces, and every monster's move tested them all
        // (docs/mm9_rework/BLV_GEOMETRY_COSTS.md, E2). In face order; the cylinder faces after, with their mask.
        std::vector<size_t> nearFaces;
        collectIndoorSegmentFaceCandidates(*m_pIndoorMapData, geometryCache, collisionSectorIds,
            {startX, startY, startFootZ}, {startX + movementX, startY + movementY, startFootZ + movementZ},
            body.radius + 1.0f, nearFaces);
        // The sector lists' order: the first of the move's sectors whose floor, wall or ceiling list holds the face,
        // then its place there (cylinder-only faces have no rank and come with the cylinder pass below).
        const std::vector<std::vector<std::pair<int16_t, uint32_t>>> &ranks =
            m_runtimeGeometryCache.faceSectorListRanks;
        std::vector<std::pair<uint64_t, size_t>> ordered;
        ordered.reserve(nearFaces.size());
        for (size_t faceIndex : nearFaces)
        {
            if (faceIndex >= ranks.size())
            {
                continue;
            }
            for (size_t sectorOrder = 0; sectorOrder < collisionSectorIds.size(); ++sectorOrder)
            {
                const auto found = std::find_if(ranks[faceIndex].begin(), ranks[faceIndex].end(),
                    [&](const std::pair<int16_t, uint32_t> &entry)
                    { return entry.first == collisionSectorIds[sectorOrder]; });
                if (found != ranks[faceIndex].end())
                {
                    ordered.push_back({(uint64_t(sectorOrder) << 32) | found->second, faceIndex});
                    break;
                }
            }
        }
        std::sort(ordered.begin(), ordered.end());
        candidates.reserve(ordered.size() + sectorFaceIds.size());
        for (const std::pair<uint64_t, size_t> &entry : ordered)
        {
            appendCandidateFace(entry.second, false);
        }
        for (const SectorFaceCandidate &candidate : sectorFaceIds)
        {
            if (candidate.requireCollisionMask)
            {
                appendCandidateFace(candidate.faceIndex, true);
            }
        }
        return candidates;
    }

    if (useSectorFilteredFaces)
    {
        for (const SectorFaceCandidate &candidate : sectorFaceIds)
        {
            if (candidate.requireCollisionMask)
            {
                continue;
            }

            appendCandidateFace(candidate.faceIndex, candidate.requireCollisionMask);
        }

        for (const SectorFaceCandidate &candidate : sectorFaceIds)
        {
            if (!candidate.requireCollisionMask)
            {
                continue;
            }

            appendCandidateFace(candidate.faceIndex, candidate.requireCollisionMask);
        }
    }
    else
    {
        for (size_t faceIndex = 0; faceIndex < m_pIndoorMapData->faces.size(); ++faceIndex)
        {
            appendCandidateFace(faceIndex, false);
        }
    }

    return candidates;
}

bool IndoorMovementController::collidesWithActors(
    float currentX,
    float currentY,
    float candidateX,
    float candidateY,
    float footZ,
    const IndoorBodyDimensions &body,
    std::vector<size_t> *pContactedActorIndices,
    std::optional<size_t> ignoredActorIndex,
    bool ignoreActorCollisions,
    bool *pHitActor
) const
{
    if (!hasCylinderCollisionHorizontalComponent(candidateX - currentX, candidateY - currentY))
    {
        return false;
    }

    const float bodyMinZ = footZ;
    const float bodyMaxZ = footZ + body.height;

    for (const IndoorActorCollision &collider : m_actorColliders)
    {
        if (ignoredActorIndex.has_value() && collider.actorIndex == *ignoredActorIndex)
        {
            continue;
        }

        if (ignoreActorCollisions && collider.reportActorContact)
        {
            continue;
        }

        if (bodyMaxZ < collider.z || bodyMinZ > collider.z + collider.height)
        {
            continue;
        }

        const float minimumDistance = body.radius + collider.radius;

        if (minimumDistance <= 0.0f)
        {
            continue;
        }

        const float candidateDeltaX = candidateX - collider.x;
        const float candidateDeltaY = candidateY - collider.y;
        const float candidateDistanceSquared =
            candidateDeltaX * candidateDeltaX + candidateDeltaY * candidateDeltaY;

        // The swept contact can round just inside the cylinder. Do not reject
        // that contact before its tangential sliding response can run.
        const float contactDistance = std::max(0.0f, minimumDistance - 0.01f);
        if (candidateDistanceSquared >= contactDistance * contactDistance)
        {
            continue;
        }

        const float currentDeltaX = currentX - collider.x;
        const float currentDeltaY = currentY - collider.y;
        const float currentDistanceSquared = currentDeltaX * currentDeltaX + currentDeltaY * currentDeltaY;

        const float approach =
            currentDeltaX * (candidateX - currentX) + currentDeltaY * (candidateY - currentY);
        if (currentDistanceSquared < minimumDistance * minimumDistance && approach >= 0.0f)
        {
            continue;
        }

        if (pContactedActorIndices != nullptr
            && collider.reportActorContact
            && std::find(
                pContactedActorIndices->begin(),
                pContactedActorIndices->end(),
                collider.actorIndex) == pContactedActorIndices->end())
        {
            pContactedActorIndices->push_back(collider.actorIndex);
        }

        if (pHitActor != nullptr)
        {
            *pHitActor = true;
        }

        return true;
    }

    return false;
}

const std::vector<uint8_t> *IndoorMovementController::actorBarrierFaceMask() const
{
    const std::vector<uint8_t> &mask = m_runtimeGeometryCache.actorBarrierFaceMask;
    return mask.empty() || m_resolvingFlyingMove ? nullptr : &mask;
}

std::vector<uint8_t> IndoorMovementController::buildCollisionFaceMask() const
{
    std::vector<uint8_t> result;

    if (m_pIndoorMapData == nullptr)
    {
        return result;
    }

    result.assign(m_pIndoorMapData->faces.size(), 0);
    bool hasExplicitCollisionFaces = false;

    for (const IndoorSector &sector : m_pIndoorMapData->sectors)
    {
        for (uint16_t faceId : sector.cylinderFaceIds)
        {
            if (faceId >= result.size())
            {
                continue;
            }

            result[faceId] = 1;
            hasExplicitCollisionFaces = true;
        }
    }

    if (!hasExplicitCollisionFaces)
    {
        result.clear();
    }

    return result;
}
}
