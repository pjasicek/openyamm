#include "game/outdoor/OutdoorMovementController.h"
#include "game/FaceEnums.h"
#include "game/outdoor/OutdoorDecorationMeshCollision.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <optional>

namespace OpenYAMM::Game
{
namespace
{
constexpr float CollisionEpsilon = 0.01f;
constexpr float CollisionMinMoveDistance = 0.5f;
constexpr float SlopeSlideMinMoveDistance = 0.01f;
constexpr float AllowedCollisionOvershoot = -100.0f;
constexpr float ClosestDistance = 0.5f;
constexpr float FloorSelectionHeightTolerance = 5.0f;
constexpr float FloorCheckSlack = 5.0f;
constexpr float FaceGridCellSize = 2048.0f;
constexpr float WalkableNormalZ = OutdoorWalkableNormalZ;
constexpr float DefaultBodyRadius = 37.0f;
constexpr float DefaultBodyHeight = 192.0f;
constexpr float MaxSmallSlopeHeight = 128.0f;
constexpr float GroundSnapHeight = 1.0f;
// How far a terrain lift may take the head into a ceiling. The party stands GroundSnapHeight above the ground, so a
// roof with exactly a body's height of headroom already overlaps it a little.
constexpr float CeilingLiftTolerance = 3.0f;
constexpr float CloseToGroundHeight = 32.0f;
constexpr float ActorGroundSnapDistance = 8.0f;
constexpr float BModelEdgeSupportHeightSlack = 32.0f;
constexpr float BModelEdgeSupportMoveSlack = 2.0f;
constexpr float BModelEdgeSupportVelocitySlack = 1.0f;
// How far along its slide round a decoration or sprite object an actor looks for the wall that slide would pin it to
// (D-208), in combined radii of the body and the collider.
constexpr float RoundColliderWallLookaheadRadii = 4.0f;
constexpr float BModelGroundSupportRise = 128.0f;
constexpr float SlopeSlideGravityMultiplier = 4.0f;
// MM8 pulls the party down steep terrain with 8 x gravity (lea esi,[ecx+eax*8] at 0x474d03); GrayFace's ClimbBetter,
// default in the MM7/MM8 patches and MMerge, lowers it to 2 x. GravityPerSecond is already 2 x gravity.
constexpr float TerrainSlopeSlideGravityMultiplier = 1.0f;
// OE outdoor party gravity is -2 * dtTicks * Gravity, with default Gravity = 5 and dt at 128 Hz.
constexpr float GravityPerSecond = 1280.0f;
constexpr uint8_t PolygonFloor = 0x3;
constexpr uint8_t PolygonInBetweenFloorAndWall = 0x4;
struct FloorSample
{
    bool hasFloor = false;
    float height = 0.0f;
    float normalZ = 1.0f;
    bool fromBModel = false;
    bool isFluid = false;
    bool isBurning = false;
    size_t bModelIndex = 0;
    size_t faceIndex = 0;
};

OutdoorMoveFloorDebugInfo outdoorMoveFloorDebugInfo(const FloorSample &sample)
{
    OutdoorMoveFloorDebugInfo info = {};
    info.hasFloor = sample.hasFloor;
    info.height = sample.height;
    info.normalZ = sample.normalZ;
    info.fromBModel = sample.fromBModel;
    info.isFluid = sample.isFluid;
    info.bModelIndex = sample.bModelIndex;
    info.faceIndex = sample.faceIndex;
    return info;
}

enum class FloorSupportMode
{
    IncludeBModels,
    ActorConditionalBModels,
};

struct CollisionHit
{
    enum class Kind
    {
        Face,
        Decoration,
        Actor,
        SpriteObject,
    };

    Kind kind = Kind::Face;
    size_t bModelIndex = 0;
    size_t faceIndex = 0;
    size_t colliderIndex = 0;
    uint8_t polygonType = 0;
    float floorHeight = 0.0f;
    float moveDistance = 0.0f;
    float heightOffset = 0.0f;
    bx::Vec3 collisionPoint = {0.0f, 0.0f, 0.0f};
    bx::Vec3 normal = {0.0f, 0.0f, 0.0f};
    float minZ = 0.0f;
    float maxZ = 0.0f;
};

struct CollisionState
{
    bool checkHi = true;
    float radiusLo = DefaultBodyRadius;
    float radiusHi = DefaultBodyRadius;
    bx::Vec3 positionLo = {0.0f, 0.0f, 0.0f};
    bx::Vec3 positionHi = {0.0f, 0.0f, 0.0f};
    bx::Vec3 newPositionLo = {0.0f, 0.0f, 0.0f};
    bx::Vec3 newPositionHi = {0.0f, 0.0f, 0.0f};
    bx::Vec3 velocity = {0.0f, 0.0f, 0.0f};
    bx::Vec3 direction = {0.0f, 0.0f, 0.0f};
    bx::Vec3 collisionPoint = {0.0f, 0.0f, 0.0f};
    float speed = 0.0f;
    float totalMoveDistance = 0.0f;
    float moveDistance = 0.0f;
    float adjustedMoveDistance = 0.0f;
    float heightOffset = 0.0f;
    float bboxMinX = 0.0f;
    float bboxMinY = 0.0f;
    float bboxMinZ = 0.0f;
    float bboxMaxX = 0.0f;
    float bboxMaxY = 0.0f;
    float bboxMaxZ = 0.0f;
    std::optional<CollisionHit> hit;
};

bool outdoorFaceBlocksMovement(const OutdoorFaceGeometryData &geometry)
{
    return !hasFaceAttribute(geometry.attributes, FaceAttribute::Untouchable);
}

bx::Vec3 vecAdd(const bx::Vec3 &left, const bx::Vec3 &right)
{
    return {left.x + right.x, left.y + right.y, left.z + right.z};
}

bx::Vec3 vecSubtract(const bx::Vec3 &left, const bx::Vec3 &right)
{
    return {left.x - right.x, left.y - right.y, left.z - right.z};
}

bx::Vec3 vecScale(const bx::Vec3 &value, float scale)
{
    return {value.x * scale, value.y * scale, value.z * scale};
}

float vecDot(const bx::Vec3 &left, const bx::Vec3 &right)
{
    return left.x * right.x + left.y * right.y + left.z * right.z;
}

bx::Vec3 vecCross(const bx::Vec3 &left, const bx::Vec3 &right)
{
    return {
        left.y * right.z - left.z * right.y,
        left.z * right.x - left.x * right.z,
        left.x * right.y - left.y * right.x
    };
}

float vecLength(const bx::Vec3 &value)
{
    return std::sqrt(vecDot(value, value));
}

bx::Vec3 vecNormalize(const bx::Vec3 &value)
{
    const float length = vecLength(value);

    if (length <= CollisionEpsilon)
    {
        return {0.0f, 0.0f, 0.0f};
    }

    return {value.x / length, value.y / length, value.z / length};
}

bool bboxIntersects(
    float minAx,
    float minAy,
    float minAz,
    float maxAx,
    float maxAy,
    float maxAz,
    float minBx,
    float minBy,
    float minBz,
    float maxBx,
    float maxBy,
    float maxBz
)
{
    return !(maxAx < minBx
        || minAx > maxBx
        || maxAy < minBy
        || minAy > maxBy
        || maxAz < minBz
        || minAz > maxBz);
}

bool isOutdoorLandMaskWater(
    const OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    float x,
    float y)
{
    if (!outdoorLandMask || outdoorLandMask->empty())
    {
        return false;
    }

    const float gridX = outdoorWorldToGridXFloat(outdoorMapData, x);
    const float gridY = outdoorWorldToGridYFloat(outdoorMapData, y);
    const int tileX = std::clamp(static_cast<int>(std::floor(gridX)), 0, outdoorMapData.terrainSide - 2);
    const int tileY = std::clamp(static_cast<int>(std::floor(gridY)), 0, outdoorMapData.terrainSide - 2);
    const int landMaskWidth = outdoorMapData.terrainSide - 1;
    const size_t tileIndex = static_cast<size_t>(tileY * landMaskWidth + tileX);

    if (tileIndex >= outdoorLandMask->size())
    {
        return false;
    }

    return (*outdoorLandMask)[tileIndex] == 0;
}

bool isOutdoorPositionWater(
    const OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    float x,
    float y)
{
    return isOutdoorTerrainWater(outdoorMapData, x, y)
        || isOutdoorLandMaskWater(outdoorMapData, outdoorLandMask, x, y);
}

float pointSegmentDistanceSquared2d(
    float pointX,
    float pointY,
    float segmentStartX,
    float segmentStartY,
    float segmentEndX,
    float segmentEndY
)
{
    const float segmentX = segmentEndX - segmentStartX;
    const float segmentY = segmentEndY - segmentStartY;
    const float segmentLengthSquared = segmentX * segmentX + segmentY * segmentY;

    if (segmentLengthSquared <= CollisionEpsilon)
    {
        const float dx = pointX - segmentStartX;
        const float dy = pointY - segmentStartY;
        return dx * dx + dy * dy;
    }

    const float projection =
        ((pointX - segmentStartX) * segmentX + (pointY - segmentStartY) * segmentY) / segmentLengthSquared;
    const float clampedProjection = std::clamp(projection, 0.0f, 1.0f);
    const float closestX = segmentStartX + segmentX * clampedProjection;
    const float closestY = segmentStartY + segmentY * clampedProjection;
    const float dx = pointX - closestX;
    const float dy = pointY - closestY;
    return dx * dx + dy * dy;
}

bool isPointInsideOrNearPolygon(float x, float y, const std::vector<bx::Vec3> &vertices, float slack)
{
    if (isPointInsideOutdoorPolygon(x, y, vertices))
    {
        return true;
    }

    const float slackSquared = slack * slack;

    for (size_t index = 0; index < vertices.size(); ++index)
    {
        const size_t nextIndex = (index + 1) % vertices.size();
        const float distanceSquared = pointSegmentDistanceSquared2d(
            x,
            y,
            vertices[index].x,
            vertices[index].y,
            vertices[nextIndex].x,
            vertices[nextIndex].y
        );

        if (distanceSquared <= slackSquared)
        {
            return true;
        }
    }

    return false;
}

bool calculateFaceHeight(const OutdoorFaceGeometryData &geometry, float x, float y, float &height)
{
    if (geometry.polygonType == PolygonFloor)
    {
        height = geometry.vertices[0].z;
        return true;
    }

    if (!geometry.hasPlane || std::fabs(geometry.normal.z) <= CollisionEpsilon)
    {
        return false;
    }

    height =
        geometry.vertices[0].z
        - (geometry.normal.x * (x - geometry.vertices[0].x) + geometry.normal.y * (y - geometry.vertices[0].y))
            / geometry.normal.z;
    return true;
}

bool findContactDistance(float a, float b, float c, float currentSolution, float &newSolution)
{
    if (std::fabs(a) <= CollisionEpsilon)
    {
        return false;
    }

    // Normalize the edge quadratic as well: its coefficients use the opposite sign.
    b /= a;
    c /= a;
    if (b >= 0.0f || (c <= 0.0f && b >= -CollisionEpsilon))
    {
        return false;
    }
    // Keep touching and overlapping contacts when moving inward; allow separation and tangential movement.
    if (c <= 0.0f)
    {
        newSolution = 0.0f;
        return currentSolution > 0.0f;
    }
    const float discriminant = b * b - 4.0f * c;
    if (discriminant < 0.0f)
    {
        return false;
    }
    const float contactDistance = (-b - std::sqrt(discriminant)) * 0.5f;
    if (contactDistance >= 0.0f && contactDistance < currentSolution)
    {
        newSolution = contactDistance;
        return true;
    }
    return false;
}

bool collideWithLine(
    const bx::Vec3 &point1,
    const bx::Vec3 &point2,
    float radius,
    float currentMoveDistance,
    const CollisionState &collisionState,
    float &newMoveDistance,
    float &intersection
)
{
    const bx::Vec3 pos = collisionState.positionLo;
    const bx::Vec3 dir = collisionState.direction;
    const bx::Vec3 edge = vecSubtract(point2, point1);
    const bx::Vec3 sphereToVertex = vecSubtract(point1, pos);
    const float edgeLengthSquared = vecDot(edge, edge);
    const float edgeDotDir = vecDot(edge, dir);
    const float edgeDotSphereToVertex = vecDot(edge, sphereToVertex);
    const float sphereToVertexLengthSquared = vecDot(sphereToVertex, sphereToVertex);
    const float a = edgeLengthSquared * -vecDot(dir, dir) + edgeDotDir * edgeDotDir;
    const float b =
        edgeLengthSquared * (2.0f * vecDot(dir, sphereToVertex))
        - (2.0f * edgeDotDir * edgeDotSphereToVertex);
    const float c =
        edgeLengthSquared * (radius * radius - sphereToVertexLengthSquared)
        + (edgeDotSphereToVertex * edgeDotSphereToVertex);

    if (!findContactDistance(a, b, c, currentMoveDistance, newMoveDistance))
    {
        return false;
    }

    const float factor = (edgeDotDir * newMoveDistance - edgeDotSphereToVertex) / edgeLengthSquared;

    if (factor < 0.0f || factor > 1.0f)
    {
        return false;
    }

    intersection = factor;
    return true;
}
}

bool collideSphereWithFace(
    const OutdoorFaceGeometryData &geometry,
    const bx::Vec3 &position,
    float radius,
    const bx::Vec3 &direction,
    float currentMoveDistance,
    bool doubleSidedFace,
    float &moveDistance,
    bx::Vec3 &collisionPoint
)
{
    if (geometry.vertices.size() < 3)
    {
        return false;
    }

    bx::Vec3 collisionNormal = geometry.normal;
    float dirNormalProjection = vecDot(direction, collisionNormal);

    const bool movingAwayFromFace = dirNormalProjection > 0.0f && !doubleSidedFace;
    if (dirNormalProjection > 0.0f && doubleSidedFace)
    {
        collisionNormal = vecScale(collisionNormal, -1.0f);
        dirNormalProjection = -dirNormalProjection;
    }

    const float centerFaceDistance = vecDot(collisionNormal, vecSubtract(position, geometry.vertices[0]));
    float candidateMoveDistance = 0.0f;
    bx::Vec3 projectedPosition = position;
    bool boundaryOnly = false;

    if (movingAwayFromFace || std::fabs(dirNormalProjection) <= CollisionEpsilon)
    {
        if (std::fabs(centerFaceDistance) >= radius)
        {
            return false;
        }

        boundaryOnly = true;
    }
    else
    {
        candidateMoveDistance = (centerFaceDistance - radius) / -dirNormalProjection;

        if (candidateMoveDistance < -radius || candidateMoveDistance > currentMoveDistance)
        {
            // A plane contact outside this step does not exclude a nearby doorway edge.
            boundaryOnly = true;
        }
        else
        {
            projectedPosition = vecAdd(position, vecScale(direction, candidateMoveDistance));
            projectedPosition = vecSubtract(projectedPosition, vecScale(collisionNormal, radius));
        }
    }

    if (!boundaryOnly && isPointInsideOutdoorPolygonProjected(projectedPosition, geometry.vertices, collisionNormal))
    {
        moveDistance = candidateMoveDistance;
        collisionPoint = projectedPosition;
        return true;
    }

    float bestDistance = currentMoveDistance;
    bx::Vec3 bestPoint = {0.0f, 0.0f, 0.0f};
    bool hasCollision = false;
    const float quadraticA = vecDot(direction, direction);

    for (size_t index = 0; index < geometry.vertices.size(); ++index)
    {
        const bx::Vec3 &vertex = geometry.vertices[index];
        const bx::Vec3 posToVertex = vecSubtract(position, vertex);
        const float quadraticB = 2.0f * vecDot(direction, posToVertex);
        const float quadraticC = vecDot(vecSubtract(vertex, position), vecSubtract(vertex, position)) - radius * radius;
        float newDistance = 0.0f;

        if (findContactDistance(quadraticA, quadraticB, quadraticC, bestDistance, newDistance))
        {
            bestDistance = newDistance;
            bestPoint = vertex;
            hasCollision = true;
        }
    }

    for (size_t index = 0; index < geometry.vertices.size(); ++index)
    {
        const size_t nextIndex = (index + 1) % geometry.vertices.size();
        float newDistance = 0.0f;
        float intersection = 0.0f;
        CollisionState tempState = {};
        tempState.positionLo = position;
        tempState.direction = direction;

        if (collideWithLine(
                geometry.vertices[index],
                geometry.vertices[nextIndex],
                radius,
                bestDistance,
                tempState,
                newDistance,
                intersection))
        {
            bestDistance = newDistance;
            bestPoint = vecAdd(
                geometry.vertices[index],
                vecScale(vecSubtract(geometry.vertices[nextIndex], geometry.vertices[index]), intersection));
            hasCollision = true;
        }
    }

    if (!hasCollision)
    {
        return false;
    }

    moveDistance = bestDistance;
    collisionPoint = bestPoint;
    return true;
}

namespace
{
bool collideSphereWithCylinder(
    const bx::Vec3 &centerLo,
    float cylinderRadius,
    float cylinderHeight,
    const bx::Vec3 &position,
    float sphereRadius,
    const bx::Vec3 &direction,
    float currentMoveDistance,
    float &moveDistance,
    bx::Vec3 &collisionPoint
)
{
    const float combinedRadius = cylinderRadius + sphereRadius;
    const float relativeX = position.x - centerLo.x;
    const float relativeY = position.y - centerLo.y;
    const float dirX = direction.x;
    const float dirY = direction.y;
    const float a = dirX * dirX + dirY * dirY;

    if (a <= CollisionEpsilon)
    {
        return false;
    }

    const float b = 2.0f * (relativeX * dirX + relativeY * dirY);
    const float c = relativeX * relativeX + relativeY * relativeY - combinedRadius * combinedRadius;
    float candidateMoveDistance = 0.0f;

    if (c <= 0.0f)
    {
        // Touching or inside (D-209, MM8's 0x46e645 clamps the move at 0): a move toward the axis is stopped where it
        // starts, a move away or along is free, and nothing pushes the body out. A slide along the collider, projected
        // from this contact's normal, leaves a rounding residue that may point inward; the tolerance keeps it a move
        // along, as indoors (IndoorCollisionPrimitives, XD-14's kennel pit).
        if (b >= -CollisionEpsilon * combinedRadius || currentMoveDistance <= 0.0f)
        {
            return false;
        }
    }
    else if (!findContactDistance(a, b, c, currentMoveDistance, candidateMoveDistance))
    {
        return false;
    }

    const float centerZ = position.z + direction.z * candidateMoveDistance;
    const float sphereMinZ = centerZ - sphereRadius;
    const float sphereMaxZ = centerZ + sphereRadius;
    const float cylinderMinZ = centerLo.z;
    const float cylinderMaxZ = centerLo.z + cylinderHeight;

    if (sphereMaxZ < cylinderMinZ || sphereMinZ > cylinderMaxZ)
    {
        return false;
    }

    const bx::Vec3 centerAtHit = vecAdd(position, vecScale(direction, candidateMoveDistance));
    bx::Vec3 outward = {
        centerAtHit.x - centerLo.x,
        centerAtHit.y - centerLo.y,
        0.0f
    };
    outward = vecNormalize(outward);

    if (vecLength(outward) <= CollisionEpsilon)
    {
        return false;
    }

    collisionPoint = {
        centerLo.x + outward.x * cylinderRadius,
        centerLo.y + outward.y * cylinderRadius,
        std::clamp(centerAtHit.z, cylinderMinZ, cylinderMaxZ)
    };
    moveDistance = candidateMoveDistance;
    return true;
}

bool rangesOverlap(float minA, float maxA, float minB, float maxB)
{
    return !(maxA < minB || minA > maxB);
}

void resolveActorCylinderOverlaps(
    bx::Vec3 &bodyPosition,
    float bodyRadius,
    float bodyHeight,
    const std::vector<OutdoorActorCollision> &actorColliders,
    const std::optional<OutdoorIgnoredActorCollider> &ignoredActorCollider,
    std::vector<size_t> *pContactedActorIndices = nullptr)
{
    // Actors separate through swept movement, which also checks world geometry.
    // An unconditional push-out could put them through a nearby wall.
    if (ignoredActorCollider)
    {
        return;
    }

    for (int iteration = 0; iteration < 4; ++iteration)
    {
        bool resolvedAny = false;

        for (const OutdoorActorCollision &collider : actorColliders)
        {
            const float actorRadius = static_cast<float>(collider.radius);
            const float combinedRadius = bodyRadius + actorRadius;
            const float deltaX = bodyPosition.x - static_cast<float>(collider.worldX);
            const float deltaY = bodyPosition.y - static_cast<float>(collider.worldY);
            const float distanceSquared = deltaX * deltaX + deltaY * deltaY;

            if (distanceSquared >= combinedRadius * combinedRadius)
            {
                continue;
            }

            const float partyMinZ = bodyPosition.z;
            const float partyMaxZ = bodyPosition.z + bodyHeight;
            const float actorMinZ = static_cast<float>(collider.worldZ);
            const float actorMaxZ = actorMinZ + static_cast<float>(collider.height);

            if (!rangesOverlap(partyMinZ, partyMaxZ, actorMinZ, actorMaxZ))
            {
                continue;
            }

            if (pContactedActorIndices != nullptr)
            {
                pContactedActorIndices->push_back(collider.sourceIndex);
            }

            float distance = std::sqrt(distanceSquared);
            float outwardX = 1.0f;
            float outwardY = 0.0f;

            if (distance > CollisionEpsilon)
            {
                outwardX = deltaX / distance;
                outwardY = deltaY / distance;
            }
            else
            {
                distance = 0.0f;
            }

            const float pushDistance = combinedRadius - distance + ClosestDistance;
            bodyPosition.x += outwardX * pushDistance;
            bodyPosition.y += outwardY * pushDistance;
            resolvedAny = true;
        }

        if (!resolvedAny)
        {
            break;
        }
    }
}

bool prepareCollisionState(
    CollisionState &collisionState,
    float deltaSeconds,
    float minMoveDistance = CollisionMinMoveDistance)
{
    collisionState.speed = vecLength(collisionState.velocity);

    if (collisionState.speed <= CollisionEpsilon)
    {
        return true;
    }

    collisionState.direction = vecScale(collisionState.velocity, 1.0f / collisionState.speed);
    collisionState.moveDistance = deltaSeconds * collisionState.speed - collisionState.totalMoveDistance;

    if (collisionState.moveDistance <= minMoveDistance)
    {
        return true;
    }

    collisionState.newPositionLo = vecAdd(
        collisionState.positionLo,
        vecScale(collisionState.direction, collisionState.moveDistance));
    collisionState.newPositionHi = vecAdd(
        collisionState.positionHi,
        vecScale(collisionState.direction, collisionState.moveDistance));
    collisionState.adjustedMoveDistance = collisionState.moveDistance;
    collisionState.hit.reset();

    const auto updateBounds = [&collisionState](const bx::Vec3 &position, float radius)
    {
        collisionState.bboxMinX = std::min(collisionState.bboxMinX, position.x - radius);
        collisionState.bboxMinY = std::min(collisionState.bboxMinY, position.y - radius);
        collisionState.bboxMinZ = std::min(collisionState.bboxMinZ, position.z - radius);
        collisionState.bboxMaxX = std::max(collisionState.bboxMaxX, position.x + radius);
        collisionState.bboxMaxY = std::max(collisionState.bboxMaxY, position.y + radius);
        collisionState.bboxMaxZ = std::max(collisionState.bboxMaxZ, position.z + radius);
    };

    collisionState.bboxMinX = std::numeric_limits<float>::max();
    collisionState.bboxMinY = std::numeric_limits<float>::max();
    collisionState.bboxMinZ = std::numeric_limits<float>::max();
    collisionState.bboxMaxX = std::numeric_limits<float>::lowest();
    collisionState.bboxMaxY = std::numeric_limits<float>::lowest();
    collisionState.bboxMaxZ = std::numeric_limits<float>::lowest();
    updateBounds(collisionState.positionLo, collisionState.radiusLo);
    updateBounds(collisionState.newPositionLo, collisionState.radiusLo);
    updateBounds(collisionState.positionHi, collisionState.radiusHi);
    updateBounds(collisionState.newPositionHi, collisionState.radiusHi);

    return false;
}

void collideBodyWithFace(CollisionState &collisionState, const OutdoorFaceGeometryData &geometry, bool doubleSidedFace)
{
    auto collideOnce = [&collisionState, &geometry, doubleSidedFace](
                           const bx::Vec3 &oldPosition,
                           float radius,
                           float heightOffset)
    {
        if (!doubleSidedFace)
        {
            const float distanceOld = vecDot(geometry.normal, vecSubtract(oldPosition, geometry.vertices[0]));
            if (distanceOld <= 0.0f)
            {
                return;
            }
        }

        float moveDistance = collisionState.adjustedMoveDistance;
        bx::Vec3 collisionPoint = {0.0f, 0.0f, 0.0f};

        if (!collideSphereWithFace(
                geometry,
                oldPosition,
                radius,
                collisionState.direction,
                collisionState.adjustedMoveDistance,
                doubleSidedFace,
                moveDistance,
                collisionPoint))
        {
            return;
        }

        if (moveDistance <= AllowedCollisionOvershoot || moveDistance >= collisionState.adjustedMoveDistance)
        {
            return;
        }

        float floorHeight = geometry.minZ;
        calculateFaceHeight(geometry, collisionPoint.x, collisionPoint.y, floorHeight);

        collisionState.adjustedMoveDistance = moveDistance;
        collisionState.collisionPoint = collisionPoint;
        collisionState.heightOffset = heightOffset;
        collisionState.hit = CollisionHit{
            CollisionHit::Kind::Face,
            geometry.bModelIndex,
            geometry.faceIndex,
            0,
            geometry.polygonType,
            floorHeight,
            moveDistance,
            heightOffset,
            collisionPoint,
            geometry.normal,
            geometry.minZ,
            geometry.maxZ
        };
    };

    collideOnce(collisionState.positionLo, collisionState.radiusLo, 0.0f);

    if (!collisionState.checkHi)
    {
        return;
    }

    collideOnce(
        collisionState.positionHi,
        collisionState.radiusHi,
        collisionState.positionHi.z - collisionState.positionLo.z);

    bx::Vec3 midPosition = vecScale(vecAdd(collisionState.positionLo, collisionState.positionHi), 0.5f);
    collideOnce(midPosition, collisionState.radiusHi, midPosition.z - collisionState.positionLo.z);

    const float faceCenterZ = (geometry.minZ + geometry.maxZ) * 0.5f;

    if (faceCenterZ > collisionState.positionLo.z
        && faceCenterZ < collisionState.positionHi.z
        && std::fabs(midPosition.z - faceCenterZ) > 10.0f)
    {
        const float heightOffset = faceCenterZ - collisionState.positionLo.z;
        midPosition.z = faceCenterZ;
        collideOnce(midPosition, collisionState.radiusHi, heightOffset);
    }
}

void collideOutdoorWithModels(
    CollisionState &collisionState,
    const std::vector<OutdoorFaceGeometryData> &faces,
    const std::vector<size_t> *pCandidateFaceIndices = nullptr,
    bool doubleSidedFaces = false)
{
    auto collideFace =
        [&collisionState, doubleSidedFaces](const OutdoorFaceGeometryData &geometry)
    {
        if (!outdoorFaceBlocksMovement(geometry))
        {
            return;
        }

        if (!bboxIntersects(
                collisionState.bboxMinX,
                collisionState.bboxMinY,
                collisionState.bboxMinZ,
                collisionState.bboxMaxX,
                collisionState.bboxMaxY,
                collisionState.bboxMaxZ,
                geometry.minX,
                geometry.minY,
                geometry.minZ,
                geometry.maxX,
                geometry.maxY,
                geometry.maxZ))
        {
            return;
        }

        collideBodyWithFace(collisionState, geometry, doubleSidedFaces);
    };

    if (pCandidateFaceIndices != nullptr)
    {
        for (size_t faceIndex : *pCandidateFaceIndices)
        {
            if (faceIndex >= faces.size())
            {
                return;
            }

            collideFace(faces[faceIndex]);
        }

        return;
    }

    for (const OutdoorFaceGeometryData &geometry : faces)
    {
        collideFace(geometry);
    }
}

void collideOutdoorWithDecorations(
    CollisionState &collisionState,
    const std::vector<OutdoorDecorationCollision> &decorationColliders,
    const std::vector<bool> &hiddenEntities)
{
    auto collideOnce = [&collisionState, &decorationColliders, &hiddenEntities](
                           const bx::Vec3 &position,
                           float radius,
                           float heightOffset)
    {
        for (size_t decorationIndex = 0; decorationIndex < decorationColliders.size(); ++decorationIndex)
        {
            const OutdoorDecorationCollision &collider = decorationColliders[decorationIndex];

            if (collider.entityIndex < hiddenEntities.size() && hiddenEntities[collider.entityIndex])
            {
                continue;
            }

            const bx::Vec3 centerLo = {
                static_cast<float>(collider.worldX),
                static_cast<float>(collider.worldY),
                static_cast<float>(collider.worldZ)
            };
            const float colliderRadius = static_cast<float>(collider.radius);
            const float colliderHeight = static_cast<float>(collider.height);
            const float cylinderMinX = centerLo.x - colliderRadius;
            const float cylinderMinY = centerLo.y - colliderRadius;
            const float cylinderMinZ = centerLo.z;
            const float cylinderMaxX = centerLo.x + colliderRadius;
            const float cylinderMaxY = centerLo.y + colliderRadius;
            const float cylinderMaxZ = centerLo.z + colliderHeight;

            if (!bboxIntersects(
                    collisionState.bboxMinX,
                    collisionState.bboxMinY,
                    collisionState.bboxMinZ,
                    collisionState.bboxMaxX,
                    collisionState.bboxMaxY,
                    collisionState.bboxMaxZ,
                    cylinderMinX,
                    cylinderMinY,
                    cylinderMinZ,
                    cylinderMaxX,
                    cylinderMaxY,
                    cylinderMaxZ))
            {
                continue;
            }

            float moveDistance = collisionState.adjustedMoveDistance;
            bx::Vec3 collisionPoint = {0.0f, 0.0f, 0.0f};

            // A decoration the sweep misses, or meets no nearer than the best hit so far, leaves the rest of the
            // decorations in the sweep box to test (D-209: a stand of mushrooms on D2, out03's stalagmites).
            if (!collideSphereWithCylinder(
                    centerLo,
                    colliderRadius,
                    colliderHeight,
                    position,
                    radius,
                    collisionState.direction,
                    collisionState.adjustedMoveDistance,
                    moveDistance,
                    collisionPoint))
            {
                continue;
            }

            if (moveDistance <= AllowedCollisionOvershoot || moveDistance >= collisionState.adjustedMoveDistance)
            {
                continue;
            }

            const bx::Vec3 outward = vecNormalize(
                bx::Vec3{
                    collisionPoint.x - centerLo.x,
                    collisionPoint.y - centerLo.y,
                    0.0f
                });

            collisionState.adjustedMoveDistance = moveDistance;
            collisionState.collisionPoint = collisionPoint;
            collisionState.heightOffset = heightOffset;
            collisionState.hit = CollisionHit{
                CollisionHit::Kind::Decoration,
                0,
                0,
                decorationIndex,
                0,
                0.0f,
                moveDistance,
                heightOffset,
                collisionPoint,
                outward,
                centerLo.z,
                centerLo.z + colliderHeight
            };
        }
    };

    collideOnce(collisionState.positionLo, collisionState.radiusLo, 0.0f);

    if (!collisionState.checkHi)
    {
        return;
    }

    collideOnce(
        collisionState.positionHi,
        collisionState.radiusHi,
        collisionState.positionHi.z - collisionState.positionLo.z);

    const bx::Vec3 midPosition = vecScale(vecAdd(collisionState.positionLo, collisionState.positionHi), 0.5f);
    collideOnce(midPosition, collisionState.radiusHi, midPosition.z - collisionState.positionLo.z);
}

void collideOutdoorWithActors(
    CollisionState &collisionState,
    const std::vector<OutdoorActorCollision> &actorColliders,
    const std::optional<OutdoorIgnoredActorCollider> &ignoredActorCollider)
{
    auto collideOnce = [&collisionState, &actorColliders, &ignoredActorCollider](
                           const bx::Vec3 &position,
                           float radius,
                           float heightOffset)
    {
        for (size_t actorIndex = 0; actorIndex < actorColliders.size(); ++actorIndex)
        {
            const OutdoorActorCollision &collider = actorColliders[actorIndex];

            if (ignoredActorCollider
                && collider.source == ignoredActorCollider->source
                && collider.sourceIndex == ignoredActorCollider->sourceIndex)
            {
                continue;
            }

            const bx::Vec3 centerLo = {
                static_cast<float>(collider.worldX),
                static_cast<float>(collider.worldY),
                static_cast<float>(collider.worldZ)
            };
            const float colliderRadius = static_cast<float>(collider.radius);
            const float colliderHeight = static_cast<float>(collider.height);
            const float cylinderMinX = centerLo.x - colliderRadius;
            const float cylinderMinY = centerLo.y - colliderRadius;
            const float cylinderMinZ = centerLo.z;
            const float cylinderMaxX = centerLo.x + colliderRadius;
            const float cylinderMaxY = centerLo.y + colliderRadius;
            const float cylinderMaxZ = centerLo.z + colliderHeight;

            if (!bboxIntersects(
                    collisionState.bboxMinX,
                    collisionState.bboxMinY,
                    collisionState.bboxMinZ,
                    collisionState.bboxMaxX,
                    collisionState.bboxMaxY,
                    collisionState.bboxMaxZ,
                    cylinderMinX,
                    cylinderMinY,
                    cylinderMinZ,
                    cylinderMaxX,
                    cylinderMaxY,
                    cylinderMaxZ))
            {
                continue;
            }

            float moveDistance = collisionState.adjustedMoveDistance;
            bx::Vec3 collisionPoint = {0.0f, 0.0f, 0.0f};

            if (!collideSphereWithCylinder(
                    centerLo,
                    colliderRadius,
                    colliderHeight,
                    position,
                    radius,
                    collisionState.direction,
                    collisionState.adjustedMoveDistance,
                    moveDistance,
                    collisionPoint))
            {
                continue;
            }

            if (moveDistance <= AllowedCollisionOvershoot || moveDistance >= collisionState.adjustedMoveDistance)
            {
                continue;
            }

            const bx::Vec3 outward = vecNormalize(
                bx::Vec3{
                    collisionPoint.x - centerLo.x,
                    collisionPoint.y - centerLo.y,
                    0.0f
                });

            collisionState.adjustedMoveDistance = moveDistance;
            collisionState.collisionPoint = collisionPoint;
            collisionState.heightOffset = heightOffset;
            collisionState.hit = CollisionHit{
                CollisionHit::Kind::Actor,
                0,
                0,
                actorIndex,
                0,
                0.0f,
                moveDistance,
                heightOffset,
                collisionPoint,
                outward,
                centerLo.z,
                centerLo.z + colliderHeight
            };
        }
    };

    collideOnce(collisionState.positionLo, collisionState.radiusLo, 0.0f);

    if (!collisionState.checkHi)
    {
        return;
    }

    collideOnce(
        collisionState.positionHi,
        collisionState.radiusHi,
        collisionState.positionHi.z - collisionState.positionLo.z);

    const bx::Vec3 midPosition = vecScale(vecAdd(collisionState.positionLo, collisionState.positionHi), 0.5f);
    collideOnce(midPosition, collisionState.radiusHi, midPosition.z - collisionState.positionLo.z);
}

void collideOutdoorWithSpriteObjects(
    CollisionState &collisionState,
    const std::vector<OutdoorSpriteObjectCollision> &spriteObjectColliders,
    const std::vector<size_t> *pCandidateIndices)
{
    auto collideOnce = [&collisionState, &spriteObjectColliders, pCandidateIndices](
                           const bx::Vec3 &position,
                           float radius,
                           float heightOffset)
    {
        auto collideObject = [&](size_t objectIndex)
        {
            const OutdoorSpriteObjectCollision &collider = spriteObjectColliders[objectIndex];
            const bx::Vec3 centerLo = {
                static_cast<float>(collider.worldX),
                static_cast<float>(collider.worldY),
                static_cast<float>(collider.worldZ)
            };
            const float colliderRadius = static_cast<float>(collider.radius);
            const float colliderHeight = static_cast<float>(collider.height);
            const float cylinderMinX = centerLo.x - colliderRadius;
            const float cylinderMinY = centerLo.y - colliderRadius;
            const float cylinderMinZ = centerLo.z;
            const float cylinderMaxX = centerLo.x + colliderRadius;
            const float cylinderMaxY = centerLo.y + colliderRadius;
            const float cylinderMaxZ = centerLo.z + colliderHeight;

            if (!bboxIntersects(
                    collisionState.bboxMinX,
                    collisionState.bboxMinY,
                    collisionState.bboxMinZ,
                    collisionState.bboxMaxX,
                    collisionState.bboxMaxY,
                    collisionState.bboxMaxZ,
                    cylinderMinX,
                    cylinderMinY,
                    cylinderMinZ,
                    cylinderMaxX,
                    cylinderMaxY,
                    cylinderMaxZ))
            {
                return;
            }

            float moveDistance = collisionState.adjustedMoveDistance;
            bx::Vec3 collisionPoint = {0.0f, 0.0f, 0.0f};

            if (!collideSphereWithCylinder(
                    centerLo,
                    colliderRadius,
                    colliderHeight,
                    position,
                    radius,
                    collisionState.direction,
                    collisionState.adjustedMoveDistance,
                    moveDistance,
                    collisionPoint))
            {
                return;
            }

            if (moveDistance <= AllowedCollisionOvershoot || moveDistance >= collisionState.adjustedMoveDistance)
            {
                return;
            }

            const bx::Vec3 outward = vecNormalize(
                bx::Vec3{
                    collisionPoint.x - centerLo.x,
                    collisionPoint.y - centerLo.y,
                    0.0f
                });

            collisionState.adjustedMoveDistance = moveDistance;
            collisionState.collisionPoint = collisionPoint;
            collisionState.heightOffset = heightOffset;
            collisionState.hit = CollisionHit{
                CollisionHit::Kind::SpriteObject,
                0,
                0,
                objectIndex,
                0,
                0.0f,
                moveDistance,
                heightOffset,
                collisionPoint,
                outward,
                centerLo.z,
                centerLo.z + colliderHeight
            };
        };

        if (pCandidateIndices != nullptr)
        {
            for (size_t objectIndex : *pCandidateIndices)
            {
                collideObject(objectIndex);
            }
        }
        else
        {
            for (size_t objectIndex = 0; objectIndex < spriteObjectColliders.size(); ++objectIndex)
            {
                collideObject(objectIndex);
            }
        }
    };

    collideOnce(collisionState.positionLo, collisionState.radiusLo, 0.0f);

    if (!collisionState.checkHi)
    {
        return;
    }

    collideOnce(
        collisionState.positionHi,
        collisionState.radiusHi,
        collisionState.positionHi.z - collisionState.positionLo.z);

    const bx::Vec3 midPosition = vecScale(vecAdd(collisionState.positionLo, collisionState.positionHi), 0.5f);
    collideOnce(midPosition, collisionState.radiusHi, midPosition.z - collisionState.positionLo.z);
}

const OutdoorFaceGeometryData *findFaceGeometry(
    const std::vector<OutdoorFaceGeometryData> &faces,
    size_t bModelIndex,
    size_t faceIndex)
{
    for (const OutdoorFaceGeometryData &geometry : faces)
    {
        if (geometry.bModelIndex == bModelIndex && geometry.faceIndex == faceIndex)
        {
            return &geometry;
        }
    }

    return nullptr;
}

float faceSignedDistance(const OutdoorFaceGeometryData &geometry, const bx::Vec3 &point)
{
    return vecDot(geometry.normal, vecSubtract(point, geometry.vertices[0]));
}

// The 2D distance from a point to a face's outline seen from above; 0 inside it.
float pointPolygonDistance2d(float x, float y, const std::vector<bx::Vec3> &vertices)
{
    if (isPointInsideOutdoorPolygon(x, y, vertices))
    {
        return 0.0f;
    }

    float distanceSquared = std::numeric_limits<float>::max();

    for (size_t index = 0; index < vertices.size(); ++index)
    {
        const size_t nextIndex = (index + 1) % vertices.size();
        distanceSquared = std::min(distanceSquared, pointSegmentDistanceSquared2d(
            x, y, vertices[index].x, vertices[index].y, vertices[nextIndex].x, vertices[nextIndex].y));
    }

    return std::sqrt(distanceSquared);
}

// How deep the top of a standing body reaches into the faces above it, as the sweep sees it: the round head (the high
// sphere), not a flat-topped cylinder, so a body that rests against a sloped ceiling is not inside it. Only faces up to
// 45 degrees off level are ceilings; a steeper overhang is a wall, along which the sweep slides.
float ceilingPenetration(
    const std::vector<OutdoorFaceGeometryData> &faces,
    const std::vector<size_t> &candidateFaceIndices,
    const bx::Vec3 &feet,
    float clearanceBottomZ,
    float radius,
    float height)
{
    const bx::Vec3 head = {feet.x, feet.y, feet.z + std::max(height - radius, radius)};
    float deepest = 0.0f;

    for (size_t faceIndex : candidateFaceIndices)
    {
        const OutdoorFaceGeometryData &geometry = faces[faceIndex];

        if (!outdoorFaceBlocksMovement(geometry)
            || geometry.normal.z > -WalkableNormalZ
            || geometry.maxX < feet.x - radius || geometry.minX > feet.x + radius
            || geometry.maxY < feet.y - radius || geometry.minY > feet.y + radius
            || geometry.maxZ <= clearanceBottomZ || geometry.minZ >= head.z + radius)
        {
            continue;
        }

        const float planeDistance = vecDot(geometry.normal, vecSubtract(head, geometry.vertices.front()));
        const bx::Vec3 nearestOnPlane = vecSubtract(head, vecScale(geometry.normal, planeDistance));

        if (isPointInsideOutdoorPolygonProjected(nearestOnPlane, geometry.vertices, geometry.normal))
        {
            if (nearestOnPlane.z > clearanceBottomZ)
            {
                deepest = std::max(deepest, radius - planeDistance);
            }

            continue;
        }

        for (size_t index = 0; index < geometry.vertices.size(); ++index)
        {
            const bx::Vec3 &start = geometry.vertices[index];
            const bx::Vec3 edge = vecSubtract(geometry.vertices[(index + 1) % geometry.vertices.size()], start);
            const bx::Vec3 toHead = vecSubtract(head, start);
            const float lengthSquared = vecDot(edge, edge);
            const float along =
                lengthSquared > CollisionEpsilon ? std::clamp(vecDot(toHead, edge) / lengthSquared, 0.0f, 1.0f) : 0.0f;
            const bx::Vec3 nearest = vecScale(edge, along);

            if (start.z + nearest.z > clearanceBottomZ)
            {
                deepest = std::max(deepest, radius - vecLength(vecSubtract(toHead, nearest)));
            }
        }
    }

    return deepest;
}

bool actorFloorRiseHasClearance(
    const std::vector<OutdoorFaceGeometryData> &faces,
    const std::vector<size_t> &candidateFaceIndices,
    const FloorSample &floor,
    const bx::Vec3 &position,
    float radius,
    float height)
{
    const float targetFootZ = floor.height + GroundSnapHeight;
    const float bodyMinZ = position.z + CollisionEpsilon;
    const float bodyMaxZ = targetFootZ + height - CollisionEpsilon;

    // Test the whole vertical lift and standing volume, using the floor query's existing XY candidates.
    // A radius-expanded plane height interval also covers sloped ceilings and off-center face edges.
    for (size_t faceIndex : candidateFaceIndices)
    {
        const OutdoorFaceGeometryData &geometry = faces[faceIndex];
        if (!outdoorFaceBlocksMovement(geometry)
            || (floor.fromBModel && geometry.bModelIndex == floor.bModelIndex && geometry.faceIndex == floor.faceIndex)
            || geometry.maxX < position.x - radius || geometry.minX > position.x + radius
            || geometry.maxY < position.y - radius || geometry.minY > position.y + radius
            || geometry.maxZ <= bodyMinZ || geometry.minZ >= bodyMaxZ)
        {
            continue;
        }

        float minZ = geometry.minZ;
        float maxZ = geometry.maxZ;
        if (std::fabs(geometry.normal.z) > CollisionEpsilon)
        {
            float centerHeight = 0.0f;
            if (!calculateFaceHeight(geometry, position.x, position.y, centerHeight))
            {
                continue;
            }

            // Treads and adjoining ramp faces below the destination are support, not overhead blockers.
            if (geometry.isWalkable
                && (geometry.maxZ <= floor.height + CollisionEpsilon
                    || centerHeight <= floor.height + CollisionEpsilon))
            {
                continue;
            }

            const float heightVariation = radius
                * std::sqrt(geometry.normal.x * geometry.normal.x + geometry.normal.y * geometry.normal.y)
                / std::fabs(geometry.normal.z);
            minZ = std::max(minZ, centerHeight - heightVariation);
            maxZ = std::min(maxZ, centerHeight + heightVariation);
        }
        else if (maxZ <= targetFootZ + CollisionEpsilon)
        {
            // The ordinary horizontal sweep handles risers; a step may stand above one.
            continue;
        }

        if (maxZ <= bodyMinZ || minZ >= bodyMaxZ)
        {
            continue;
        }

        const float distance = pointPolygonDistance2d(position.x, position.y, geometry.vertices);

        if (distance > radius - CollisionEpsilon)
        {
            continue;
        }

        // The sweep moves the body's low sphere, its centre radius + 1 over the feet: a face that stays under that
        // sphere's rounded bottom at its distance is a lip the sweep crosses (a tread's edge a few units over rising
        // land), not a body in the lift (D-192). A flat bottom here stalled walkers uphill only.
        const float roundedBottomZ =
            position.z + GroundSnapHeight + radius - std::sqrt(std::max(0.0f, radius * radius - distance * distance));

        if (maxZ > roundedBottomZ + CollisionEpsilon)
        {
            return false;
        }
    }

    return true;
}

std::optional<FloorSample> queryPreferredSupportFloor(
    const std::vector<OutdoorFaceGeometryData> &faces,
    const OutdoorMoveState &state,
    float bodyRadius,
    float maxFloorRise,
    float x,
    float y,
    float z)
{
    if (state.supportKind != OutdoorSupportKind::BModelFace)
    {
        return std::nullopt;
    }

    const OutdoorFaceGeometryData *pGeometry =
        findFaceGeometry(faces, state.supportBModelIndex, state.supportFaceIndex);

    if (pGeometry == nullptr
        || !outdoorFaceBlocksMovement(*pGeometry)
        || !pGeometry->isWalkable
        || x < pGeometry->minX - bodyRadius
        || x > pGeometry->maxX + bodyRadius
        || y < pGeometry->minY - bodyRadius
        || y > pGeometry->maxY + bodyRadius
        || !isPointInsideOrNearPolygon(x, y, pGeometry->vertices, bodyRadius))
    {
        return std::nullopt;
    }

    float height = 0.0f;

    if (!calculateFaceHeight(*pGeometry, x, y, height) || height > z + maxFloorRise)
    {
        return std::nullopt;
    }

    return FloorSample{
        true,
        height,
        std::fabs(pGeometry->normal.z),
        true,
        hasFaceAttribute(pGeometry->attributes, FaceAttribute::Fluid),
        false,
        pGeometry->bModelIndex,
        pGeometry->faceIndex
    };
}

bool canRetainBModelEdgeSupport(
    const OutdoorMoveState &state,
    bool retainBModelEdgeSupport,
    float x,
    float y)
{
    if (!retainBModelEdgeSupport
        || state.airborne
        || state.supportKind != OutdoorSupportKind::BModelFace
        || std::fabs(state.verticalVelocity) > BModelEdgeSupportVelocitySlack)
    {
        return false;
    }

    const float deltaX = x - state.x;
    const float deltaY = y - state.y;
    return deltaX * deltaX + deltaY * deltaY <= BModelEdgeSupportMoveSlack * BModelEdgeSupportMoveSlack;
}

bool preferredSupportCanWin(
    const OutdoorMoveState &state,
    const FloorSample &preferredSample,
    const FloorSample &bestSample,
    bool retainBModelEdgeSupport,
    float x,
    float y,
    float z)
{
    if (preferredSample.height >= bestSample.height)
    {
        return true;
    }

    return canRetainBModelEdgeSupport(state, retainBModelEdgeSupport, x, y)
        && preferredSample.height >= bestSample.height - BModelEdgeSupportHeightSlack
        && z <= preferredSample.height + GroundSnapHeight + BModelEdgeSupportHeightSlack;
}

bool isSteepBModelSlideFace(const OutdoorFaceGeometryData &geometry)
{
    if (geometry.normal.z <= 0.0f || geometry.normal.z >= WalkableNormalZ)
    {
        return false;
    }

    return geometry.maxZ - geometry.minZ >= MaxSmallSlopeHeight;
}

bool actorCanStepUpWithinCurrentBModel(
    const std::optional<OutdoorMoveState> &preferredState,
    const OutdoorFaceGeometryData &geometry,
    float height,
    float maxFloorRise)
{
    if (!preferredState
        || preferredState->airborne
        || preferredState->supportKind != OutdoorSupportKind::BModelFace
        || preferredState->supportBModelIndex != geometry.bModelIndex)
    {
        return false;
    }

    return height <= preferredState->footZ - GroundSnapHeight + maxFloorRise + CollisionEpsilon;
}

std::optional<FloorSample> queryBModelFootprintSupportFloor(
    const std::vector<OutdoorFaceGeometryData> &faces,
    const std::vector<size_t> *pCandidateFaceIndices,
    const OutdoorMoveState &state,
    float bodyRadius,
    float maxFloorRise,
    float x,
    float y,
    float z,
    bool retainBModelEdgeSupport)
{
    if (!canRetainBModelEdgeSupport(state, retainBModelEdgeSupport, x, y))
    {
        return std::nullopt;
    }

    std::optional<FloorSample> bestSample;

    auto inspectGeometry =
        [&](const OutdoorFaceGeometryData &geometry)
    {
        if (!outdoorFaceBlocksMovement(geometry)
            || !geometry.isWalkable
            || x < geometry.minX - bodyRadius
            || x > geometry.maxX + bodyRadius
            || y < geometry.minY - bodyRadius
            || y > geometry.maxY + bodyRadius
            || !isPointInsideOrNearPolygon(x, y, geometry.vertices, bodyRadius))
        {
            return;
        }

        float height = 0.0f;

        if (!calculateFaceHeight(geometry, x, y, height)
            || height > z + maxFloorRise
            || height < z - CloseToGroundHeight)
        {
            return;
        }

        if (bestSample && height <= bestSample->height)
        {
            return;
        }

        bestSample = FloorSample{
            true,
            height,
            std::fabs(geometry.normal.z),
            true,
            hasFaceAttribute(geometry.attributes, FaceAttribute::Fluid),
            false,
            geometry.bModelIndex,
            geometry.faceIndex
        };
    };

    if (pCandidateFaceIndices != nullptr)
    {
        for (size_t faceIndex : *pCandidateFaceIndices)
        {
            if (faceIndex < faces.size())
            {
                inspectGeometry(faces[faceIndex]);
            }
        }
    }
    else
    {
        for (const OutdoorFaceGeometryData &geometry : faces)
        {
            inspectGeometry(geometry);
        }
    }

    return bestSample;
}

FloorSample queryFloorLevel(
    const OutdoorMapData &outdoorMapData,
    bool bModelGround,
    const std::vector<OutdoorFaceGeometryData> &faces,
    const std::optional<OutdoorMoveState> &preferredState,
    const std::vector<size_t> *pCandidateFaceIndices,
    float bodyRadius,
    float maxFloorRise,
    float x,
    float y,
    float z,
    FloorSupportMode supportMode,
    bool retainBModelEdgeSupport = false)
{
    const float effectiveMaxFloorRise = maxFloorRise;
    const uint8_t terrainFlags = bModelGround ? 0 : sampleOutdoorTerrainTileAttributes(outdoorMapData, x, y);
    const FloorSample terrainSample = {
        !bModelGround,
        bModelGround ? 0.0f : sampleOutdoorRenderedTerrainHeight(outdoorMapData, x, y),
        bModelGround ? 1.0f : sampleOutdoorTerrainNormalZ(outdoorMapData, x, y),
        false,
        (terrainFlags & 0x02) != 0,
        (terrainFlags & 0x01) != 0,
        0,
        0
    };

    // All accepted model samples are within the rise limit. Select the highest directly,
    // retaining terrain as the minimum support height, without allocating a sample vector.
    FloorSample bestSample = terrainSample;

    auto appendFloorSample =
        [&](const OutdoorFaceGeometryData &geometry)
    {
        const float floorSlack = bModelGround ? std::max(FloorCheckSlack, bodyRadius) : FloorCheckSlack;

        if (!outdoorFaceBlocksMovement(geometry)
            || !geometry.isWalkable
            || x < geometry.minX - floorSlack
            || x > geometry.maxX + floorSlack
            || y < geometry.minY - floorSlack
            || y > geometry.maxY + floorSlack
            || !isPointInsideOrNearPolygon(x, y, geometry.vertices, floorSlack))
        {
            return;
        }

        float height = 0.0f;

        if (!calculateFaceHeight(geometry, x, y, height))
        {
            return;
        }

        if (height > z + maxFloorRise && geometry.notAStep)
        {
            return;
        }

        if (height > z + effectiveMaxFloorRise)
        {
            return;
        }

        if (supportMode == FloorSupportMode::ActorConditionalBModels
            && z - GroundSnapHeight + CollisionEpsilon < height
            && !actorCanStepUpWithinCurrentBModel(preferredState, geometry, height, maxFloorRise))
        {
            return;
        }

        if (!bestSample.hasFloor || height >= bestSample.height)
        {
            bestSample = {
                true,
                height,
                std::fabs(geometry.normal.z),
                true,
                hasFaceAttribute(geometry.attributes, FaceAttribute::Fluid),
                false,
                geometry.bModelIndex,
                geometry.faceIndex
            };
        }
    };

    if (pCandidateFaceIndices != nullptr)
    {
        for (size_t faceIndex : *pCandidateFaceIndices)
        {
            if (faceIndex >= faces.size())
            {
                continue;
            }

            appendFloorSample(faces[faceIndex]);
        }


        if (preferredState)
        {
            const std::optional<FloorSample> preferredSample =
                queryPreferredSupportFloor(faces, *preferredState, bodyRadius, effectiveMaxFloorRise, x, y, z);

            if (preferredSample
                && preferredSupportCanWin(
                    *preferredState,
                    *preferredSample,
                    bestSample,
                    retainBModelEdgeSupport,
                    x,
                    y,
                    z)
                && preferredSample->height <= z + effectiveMaxFloorRise
                && (supportMode != FloorSupportMode::ActorConditionalBModels
                    || z - GroundSnapHeight + CollisionEpsilon >= preferredSample->height))
            {
                bestSample = *preferredSample;
            }
        }

        const std::optional<FloorSample> footprintSample = preferredState
            ? queryBModelFootprintSupportFloor(
                faces,
                pCandidateFaceIndices,
                *preferredState,
                bodyRadius,
                effectiveMaxFloorRise,
                x,
                y,
                z,
                retainBModelEdgeSupport)
            : std::nullopt;

        if (footprintSample && footprintSample->height >= bestSample.height)
        {
            bestSample = *footprintSample;
        }

        return bestSample;
    }

    for (const OutdoorFaceGeometryData &geometry : faces)
    {
        appendFloorSample(geometry);
    }


    if (preferredState)
    {
        const std::optional<FloorSample> preferredSample =
            queryPreferredSupportFloor(faces, *preferredState, bodyRadius, effectiveMaxFloorRise, x, y, z);

        if (preferredSample
            && preferredSupportCanWin(
                *preferredState,
                *preferredSample,
                bestSample,
                retainBModelEdgeSupport,
                x,
                y,
                z)
            && preferredSample->height <= z + effectiveMaxFloorRise
            && (supportMode != FloorSupportMode::ActorConditionalBModels
                || z - GroundSnapHeight + CollisionEpsilon >= preferredSample->height))
        {
            bestSample = *preferredSample;
        }
    }

    const std::optional<FloorSample> footprintSample = preferredState
        ? queryBModelFootprintSupportFloor(
            faces,
            nullptr,
            *preferredState,
            bodyRadius,
            effectiveMaxFloorRise,
            x,
            y,
            z,
            retainBModelEdgeSupport)
        : std::nullopt;

    if (footprintSample && footprintSample->height >= bestSample.height)
    {
        bestSample = *footprintSample;
    }

    return bestSample;
}

}

OutdoorMovementController::OutdoorMovementController(
    const OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    const std::optional<OutdoorDecorationCollisionSet> &outdoorDecorationCollisionSet,
    const std::optional<OutdoorActorCollisionSet> &outdoorActorCollisionSet,
    const std::optional<OutdoorSpriteObjectCollisionSet> &outdoorSpriteObjectCollisionSet
)
    : OutdoorMovementController(
        outdoorMapData,
        std::nullopt,
        outdoorLandMask,
        outdoorDecorationCollisionSet,
        outdoorActorCollisionSet,
        outdoorSpriteObjectCollisionSet)
{
}

OutdoorMovementController::OutdoorMovementController(
    const OutdoorMapData &outdoorMapData,
    const std::optional<MapBounds> &mapBounds,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    const std::optional<OutdoorDecorationCollisionSet> &outdoorDecorationCollisionSet,
    const std::optional<OutdoorActorCollisionSet> &outdoorActorCollisionSet,
    const std::optional<OutdoorSpriteObjectCollisionSet> &outdoorSpriteObjectCollisionSet
)
    : m_pOutdoorMapData(&outdoorMapData)
    , m_mapBounds(mapBounds)
    , m_outdoorLandMask(outdoorLandMask)
{
    buildFaceCache(outdoorDecorationCollisionSet);
    buildDecorationColliderCache(outdoorDecorationCollisionSet);
    buildActorColliderCache(outdoorActorCollisionSet);
    buildSpriteObjectColliderCache(outdoorSpriteObjectCollisionSet);
}

OutdoorMoveState OutdoorMovementController::initializeState(float x, float y, float footZHint) const
{
    return initializeStateForBody(x, y, footZHint, DefaultBodyRadius);
}

OutdoorMoveState OutdoorMovementController::initializeStateForBody(
    float x,
    float y,
    float footZHint,
    float bodyRadius) const
{
    return initializeStateForBody(x, y, footZHint, bodyRadius, false, false);
}

OutdoorMoveState OutdoorMovementController::initializePartyArrivalState(
    float x,
    float y,
    float footZHint,
    float bodyRadius,
    float stepUp,
    bool keepHeight) const
{
    return initializeStateForBody(x, y, footZHint, bodyRadius, false, keepHeight, stepUp);
}

OutdoorMoveState OutdoorMovementController::initializeActorStateForBody(
    float x,
    float y,
    float footZHint,
    float bodyRadius) const
{
    return initializeStateForBody(x, y, footZHint, bodyRadius, true, false);
}

OutdoorMoveState OutdoorMovementController::initializeActorStateForBodyPreservingZ(
    float x,
    float y,
    float footZHint,
    float bodyRadius) const
{
    return initializeStateForBody(x, y, footZHint, bodyRadius, true, true);
}

OutdoorMoveState OutdoorMovementController::initializeStateForBody(
    float x,
    float y,
    float footZHint,
    float bodyRadius,
    bool actorConditionalBModelSupport,
    bool preserveFootZ,
    float arrivalStepUp) const
{
    clampPositionToBounds(std::max(1.0f, bodyRadius), x, y);
    std::vector<size_t> candidateFaceIndices;
    collectFaceCandidates(
        x - std::max(bodyRadius, FloorCheckSlack),
        y - std::max(bodyRadius, FloorCheckSlack),
        x + std::max(bodyRadius, FloorCheckSlack),
        y + std::max(bodyRadius, FloorCheckSlack),
        candidateFaceIndices);
    const bool bModelGround = outdoorMapUsesBModelGround(*m_pOutdoorMapData);
    const float initialMaxFloorRise = std::max(
        bModelGround ? BModelGroundSupportRise : FloorSelectionHeightTolerance, arrivalStepUp);
    const FloorSample floor =
        queryFloorLevel(
            *m_pOutdoorMapData,
            bModelGround,
            m_faces,
            std::nullopt,
            &candidateFaceIndices,
            bodyRadius,
            initialMaxFloorRise,
            x,
            y,
            footZHint,
            actorConditionalBModelSupport
                ? FloorSupportMode::ActorConditionalBModels
                : FloorSupportMode::IncludeBModels);
    OutdoorMoveState state = {};
    state.x = x;
    state.y = y;
    const float groundZ = floor.hasFloor ? floor.height + GroundSnapHeight : footZHint;
    state.footZ = preserveFootZ || !floor.hasFloor ? footZHint : groundZ;
    state.verticalVelocity = 0.0f;
    state.supportKind = !floor.hasFloor
        ? OutdoorSupportKind::None
        : (floor.fromBModel ? OutdoorSupportKind::BModelFace : OutdoorSupportKind::Terrain);
    state.supportBModelIndex = floor.bModelIndex;
    state.supportFaceIndex = floor.faceIndex;
    state.supportIsFluid = floor.isFluid;
    state.supportOnWater = floor.hasFloor
        && (floor.isFluid
        || (!floor.fromBModel
            && (isOutdoorTerrainWater(*m_pOutdoorMapData, x, y)
                || isOutdoorLandMaskWater(*m_pOutdoorMapData, m_outdoorLandMask, x, y))));
    state.supportOnBurning = floor.hasFloor && floor.isBurning;
    state.airborne = state.footZ > groundZ + GroundSnapHeight;
    state.landedThisFrame = false;
    state.fallStartZ = state.footZ;
    state.fallDistance = 0.0f;
    return state;
}

OutdoorMoveState OutdoorMovementController::resolveMove(
    const OutdoorMoveState &state,
    float desiredVelocityX,
    float desiredVelocityY,
    float desiredVelocityZ,
    bool jumpRequested,
    bool flyUpRequested,
    bool flyDownRequested,
    bool flyingActive,
    bool waterWalkActive,
    float jumpVelocity,
    float flyVerticalSpeed,
    float maxFlightHeight,
    float deltaSeconds,
    std::vector<size_t> *pContactedActorIndices,
    float jumpLift,
    OutdoorMoveDebugInfo *pDebugInfo
) const
{
    return resolveMoveForBody(
        state,
        OutdoorBodyDimensions{DefaultBodyRadius, DefaultBodyHeight},
        desiredVelocityX,
        desiredVelocityY,
        desiredVelocityZ,
        jumpRequested,
        flyUpRequested,
        flyDownRequested,
        flyingActive,
        waterWalkActive,
        jumpVelocity,
        flyVerticalSpeed,
        maxFlightHeight,
        deltaSeconds,
        pContactedActorIndices,
        std::nullopt,
        jumpLift,
        pDebugInfo);
}

OutdoorMoveState OutdoorMovementController::resolveMoveForBody(
    const OutdoorMoveState &state,
    const OutdoorBodyDimensions &body,
    float desiredVelocityX,
    float desiredVelocityY,
    float desiredVelocityZ,
    bool jumpRequested,
    bool flyUpRequested,
    bool flyDownRequested,
    bool flyingActive,
    bool waterWalkActive,
    float jumpVelocity,
    float flyVerticalSpeed,
    float maxFlightHeight,
    float deltaSeconds,
    std::vector<size_t> *pContactedActorIndices,
    const std::optional<OutdoorIgnoredActorCollider> &ignoredActorCollider,
    float jumpLift,
    OutdoorMoveDebugInfo *pDebugInfo
) const
{
    if (pDebugInfo != nullptr)
    {
        *pDebugInfo = {};
        pDebugInfo->startX = state.x;
        pDebugInfo->startY = state.y;
        pDebugInfo->startZ = state.footZ;
        pDebugInfo->requestedVelocityX = desiredVelocityX;
        pDebugInfo->requestedVelocityY = desiredVelocityY;
        pDebugInfo->requestedVelocityZ = desiredVelocityZ;
        pDebugInfo->flyingActive = flyingActive;
        pDebugInfo->jumpRequested = jumpRequested;
        pDebugInfo->flyUpRequested = flyUpRequested;
        pDebugInfo->flyDownRequested = flyDownRequested;
    }

    const float bodyRadius = std::max(1.0f, body.radius);
    // A body shorter than it is wide checks only its low sphere (checkHi), like the original.
    const float bodyHeight = std::max(1.0f, body.height);
    const float maxStepHeight = std::max(CollisionEpsilon, body.maxStepHeight);
    const bool bModelGround = outdoorMapUsesBModelGround(*m_pOutdoorMapData);
    const bool retainBModelEdgeSupport =
        !jumpRequested
        && !flyUpRequested
        && !flyDownRequested
        && !flyingActive
        && desiredVelocityX * desiredVelocityX + desiredVelocityY * desiredVelocityY
            <= BModelEdgeSupportVelocitySlack * BModelEdgeSupportVelocitySlack
        && std::fabs(desiredVelocityZ) <= BModelEdgeSupportVelocitySlack;
    std::vector<size_t> candidateFaceIndices;
    collectFaceCandidates(
        state.x - std::max(bodyRadius, FloorCheckSlack),
        state.y - std::max(bodyRadius, FloorCheckSlack),
        state.x + std::max(bodyRadius, FloorCheckSlack),
        state.y + std::max(bodyRadius, FloorCheckSlack),
        candidateFaceIndices);
    const FloorSample currentFloor =
        queryFloorLevel(
            *m_pOutdoorMapData,
            bModelGround,
            m_faces,
            state,
            &candidateFaceIndices,
            bodyRadius,
            FloorSelectionHeightTolerance,
            state.x,
            state.y,
            state.footZ,
            FloorSupportMode::IncludeBModels,
            retainBModelEdgeSupport);
    const OutdoorFaceGeometryData *pCurrentBModelGeometry = currentFloor.fromBModel
        ? findFaceGeometry(currentFloor.bModelIndex, currentFloor.faceIndex)
        : nullptr;
    const float currentGroundLevel =
        currentFloor.hasFloor ? currentFloor.height + GroundSnapHeight : std::numeric_limits<float>::lowest();
    const bool partyAtHighSlope =
        currentFloor.hasFloor
        && !currentFloor.fromBModel
        && !bModelGround
        && outdoorTerrainSlopeTooHigh(*m_pOutdoorMapData, state.x, state.y);
    bool partyNotTouchingFloor = state.footZ > currentGroundLevel + GroundSnapHeight;
    const bool partyCloseToGround = state.footZ <= currentGroundLevel + CloseToGroundHeight;
    const bool partyOnSteepBModel =
        pCurrentBModelGeometry != nullptr
        && isSteepBModelSlideFace(*pCurrentBModelGeometry)
        && partyCloseToGround;
    const bool wasAirborne = state.airborne || partyNotTouchingFloor;
    float fallStartZ = state.fallStartZ;

    if (pDebugInfo != nullptr)
    {
        pDebugInfo->currentFloor = outdoorMoveFloorDebugInfo(currentFloor);
        pDebugInfo->wasAirborne = wasAirborne;
        pDebugInfo->partyNotTouchingFloor = partyNotTouchingFloor;
        pDebugInfo->partyCloseToGround = partyCloseToGround;
        pDebugInfo->partyOnSteepBModel = partyOnSteepBModel;
    }

    if (wasAirborne)
    {
        fallStartZ = std::max(fallStartZ, state.footZ);
    }
    else
    {
        fallStartZ = state.footZ;
    }

    bx::Vec3 partyNewPosition = {state.x, state.y, state.footZ};
    bx::Vec3 partyInputSpeed = {desiredVelocityX, desiredVelocityY, state.verticalVelocity};
    bool slopeSlideActive = false;

    if (currentFloor.hasFloor && partyNewPosition.z < currentGroundLevel)
    {
        partyNewPosition.z = currentGroundLevel;
        partyInputSpeed.z = 0.0f;
    }

    if (flyingActive)
    {
        partyInputSpeed.z = desiredVelocityZ;

        if (flyUpRequested && !flyDownRequested)
        {
            partyInputSpeed.z += flyVerticalSpeed;
        }
        else if (flyDownRequested && !flyUpRequested)
        {
            partyInputSpeed.z -= flyVerticalSpeed;
        }

        if (partyInputSpeed.z > 0.0f)
        {
            const float remainingFlightAscent = std::max(0.0f, maxFlightHeight - partyNewPosition.z);
            const float maxFlightAscentSpeed = remainingFlightAscent / std::max(deltaSeconds, CollisionEpsilon);
            partyInputSpeed.z = std::min(partyInputSpeed.z, maxFlightAscentSpeed);
        }
    }
    else if ((!partyAtHighSlope || currentFloor.fromBModel) &&
             (!partyNotTouchingFloor || (partyCloseToGround && partyInputSpeed.z <= 0.0f)) &&
             !state.supportOnDeepWater() &&
             !state.supportOnBurning &&
             jumpRequested)
    {
        partyInputSpeed.z = jumpVelocity;
        partyNewPosition.z += jumpLift;
    }
    else if (partyNotTouchingFloor && !partyOnSteepBModel)
    {
        partyInputSpeed.z -= GravityPerSecond * deltaSeconds;
    }
    else if (!currentFloor.fromBModel && partyAtHighSlope)
    {
        // MM8 0x474cea: on a steep terrain triangle the party keeps its input; gravity pulls along the slope and the
        // terrain reflects the velocity (v += n * |n.v|), so walking uphill still gains ground against the slide.
        slopeSlideActive = true;
        partyNewPosition.z = currentGroundLevel;
        const bx::Vec3 slopeNormal =
            sampleOutdoorRenderedTerrainNormal(*m_pOutdoorMapData, partyNewPosition.x, partyNewPosition.y);
        partyInputSpeed.z -= GravityPerSecond * TerrainSlopeSlideGravityMultiplier * deltaSeconds;
        const float normalVelocity = vecDot(partyInputSpeed, slopeNormal);
        partyInputSpeed = vecAdd(partyInputSpeed, vecScale(slopeNormal, std::fabs(normalVelocity)));
    }
    else if (partyOnSteepBModel)
    {
        slopeSlideActive = true;
        const bx::Vec3 slopeNormal = pCurrentBModelGeometry->normal;
        const float terrainDownhillLengthSquared = slopeNormal.x * slopeNormal.x + slopeNormal.y * slopeNormal.y;

        if (terrainDownhillLengthSquared > CollisionEpsilon * CollisionEpsilon)
        {
            const float downhillVelocity = partyInputSpeed.x * slopeNormal.x + partyInputSpeed.y * slopeNormal.y;

            if (downhillVelocity < 0.0f)
            {
                partyInputSpeed.x -= slopeNormal.x * downhillVelocity / terrainDownhillLengthSquared;
                partyInputSpeed.y -= slopeNormal.y * downhillVelocity / terrainDownhillLengthSquared;
            }
        }

        partyInputSpeed.z -= GravityPerSecond * SlopeSlideGravityMultiplier * deltaSeconds;
        const float normalVelocity = vecDot(partyInputSpeed, slopeNormal);

        if (normalVelocity < 0.0f)
        {
            partyInputSpeed = vecSubtract(partyInputSpeed, vecScale(slopeNormal, normalVelocity));
        }
    }

    if (pDebugInfo != nullptr)
    {
        pDebugInfo->slopeSlideActive = slopeSlideActive;
        pDebugInfo->inputVelocityZBeforeCollision = partyInputSpeed.z;
    }

    std::optional<FloorSample> steppedBModelFloorSupport;
    const auto runCollisionPass =
        [this, deltaSeconds, &state, pContactedActorIndices, bodyRadius, bodyHeight, &ignoredActorCollider,
            &candidateFaceIndices, partyCloseToGround, wasAirborne, flyingActive, waterWalkActive,
            &steppedBModelFloorSupport, slopeSlideActive, bModelGround, maxStepHeight, pDebugInfo](
            bx::Vec3 &passPosition,
            bx::Vec3 &passInputSpeed,
            bool &passPartyNotOnModel,
            int passKind)
    {
        CollisionState collisionState = {};
        collisionState.radiusLo = bodyRadius;
        collisionState.radiusHi = bodyRadius;
        collisionState.checkHi = bodyRadius * 2.0f <= bodyHeight;
        const float minMoveDistance =
            slopeSlideActive ? SlopeSlideMinMoveDistance : CollisionMinMoveDistance;

        auto bModelStepHasHeadroom =
            [&](const FloorSample &floor, float x, float y) -> bool
        {
            std::vector<size_t> clearanceFaceIndices;
            collectFaceCandidates(
                x - bodyRadius,
                y - bodyRadius,
                x + bodyRadius,
                y + bodyRadius,
                clearanceFaceIndices);

            const float sweptBodyMinZ = passPosition.z + GroundSnapHeight + CollisionEpsilon;
            const float steppedBodyMaxZ = floor.height + bodyHeight - CollisionEpsilon;

            for (size_t clearanceFaceIndex : clearanceFaceIndices)
            {
                if (clearanceFaceIndex >= m_faces.size())
                {
                    continue;
                }

                const OutdoorFaceGeometryData &geometry = m_faces[clearanceFaceIndex];

                if (!outdoorFaceBlocksMovement(geometry)
                    || (geometry.bModelIndex == floor.bModelIndex && geometry.faceIndex == floor.faceIndex)
                    || geometry.maxZ <= sweptBodyMinZ
                    || geometry.minZ >= steppedBodyMaxZ
                    || std::fabs(geometry.normal.z) <= CollisionEpsilon
                    || !isPointInsideOrNearPolygon(x, y, geometry.vertices, bodyRadius))
                {
                    continue;
                }

                float obstructionHeight = 0.0f;

                if (!calculateFaceHeight(geometry, x, y, obstructionHeight)
                    || obstructionHeight <= sweptBodyMinZ
                    || obstructionHeight >= steppedBodyMaxZ)
                {
                    continue;
                }

                if (geometry.isWalkable
                    && std::fabs(obstructionHeight - floor.height) <= CollisionEpsilon)
                {
                    continue;
                }

                return false;
            }

            return true;
        };

        auto bModelFloorCanStepTo =
            [&](const FloorSample &floor, float x, float y) -> bool
        {
            if (passKind != 1)
            {
                return false;
            }

            if (!floor.hasFloor || !floor.fromBModel)
            {
                return false;
            }

            const OutdoorFaceGeometryData *pGeometry = findFaceGeometry(floor.bModelIndex, floor.faceIndex);

            if (pGeometry == nullptr
                || !outdoorFaceBlocksMovement(*pGeometry)
                || !pGeometry->isWalkable
                || pGeometry->notAStep)
            {
                return false;
            }

            const float floorRise = floor.height - passPosition.z;
            return floorRise > 0.0f
                && floorRise < maxStepHeight
                && bModelStepHasHeadroom(floor, x, y);
        };

        auto selectBModelStepFloor =
            [&](const FloorSample &allNewFloor,
                const FloorSample &xAdvanceFloor,
                const FloorSample &yAdvanceFloor,
                const bx::Vec3 &candidatePosition) -> std::optional<FloorSample>
        {
            std::optional<FloorSample> selectedFloor;

            auto inspectFloor =
                [&](const FloorSample &floor, float x, float y)
            {
                if (!bModelFloorCanStepTo(floor, x, y))
                {
                    return;
                }

                if (!selectedFloor || floor.height > selectedFloor->height)
                {
                    selectedFloor = floor;
                }
            };

            inspectFloor(allNewFloor, candidatePosition.x, candidatePosition.y);
            inspectFloor(xAdvanceFloor, candidatePosition.x, passPosition.y);
            inspectFloor(yAdvanceFloor, passPosition.x, candidatePosition.y);
            return selectedFloor;
        };

        auto applyBModelStepFloor =
            [&](const std::optional<FloorSample> &floor)
        {
            if (!floor)
            {
                return;
            }

            passPosition.z = std::max(passPosition.z, floor->height);
            steppedBModelFloorSupport = *floor;
            if (pDebugInfo != nullptr)
            {
                pDebugInfo->steppedBModelFloor = outdoorMoveFloorDebugInfo(*steppedBModelFloorSupport);
            }
        };

        // The tread of a riser whose top edge the low sphere touched, or null. The riser and its tread share that edge
        // and are touched at the same distance, so the face stored first in the model was the one hit: with the riser
        // first a 32 high step stopped a party walking straight at it (OY-664). The original's faces have no edges to
        // touch: the body goes on until its centre is over the tread. So the tread must let the centre get there; a
        // ledge in front of a wall, or one under a low ceiling, stays a wall.
        auto findRiserTread =
            [&](const OutdoorFaceGeometryData &riser, const CollisionHit &hit) -> const OutdoorFaceGeometryData *
        {
            constexpr float TopEdgeTolerance = 1.0f;
            constexpr float TreadProbeDepth = 1.0f;

            if (passKind != 1
                || bModelGround
                || hit.heightOffset != 0.0f
                || std::fabs(riser.normal.z) > CollisionEpsilon
                || std::fabs(hit.collisionPoint.z - riser.maxZ) > TopEdgeTolerance)
            {
                return nullptr;
            }

            const float probeX = hit.collisionPoint.x - riser.normal.x * TreadProbeDepth;
            const float probeY = hit.collisionPoint.y - riser.normal.y * TreadProbeDepth;
            std::vector<size_t> nearbyFaceIndices;
            collectFaceCandidates(
                probeX - bodyRadius,
                probeY - bodyRadius,
                probeX + bodyRadius,
                probeY + bodyRadius,
                nearbyFaceIndices);
            const OutdoorFaceGeometryData *pTread = nullptr;

            for (size_t faceIndex : nearbyFaceIndices)
            {
                if (faceIndex >= m_faces.size())
                {
                    continue;
                }

                const OutdoorFaceGeometryData &geometry = m_faces[faceIndex];

                if (!outdoorFaceBlocksMovement(geometry))
                {
                    continue;
                }

                if (geometry.polygonType == PolygonFloor
                    && geometry.isWalkable
                    && !geometry.notAStep
                    && std::fabs(geometry.vertices[0].z - riser.maxZ) <= TopEdgeTolerance
                    && geometry.vertices[0].z > passPosition.z
                    && geometry.vertices[0].z - passPosition.z < maxStepHeight
                    && isPointInsideOutdoorPolygon(probeX, probeY, geometry.vertices))
                {
                    pTread = &geometry;
                    continue;
                }

                // What tops out below the sphere's centre over the tread (the next stair) is a step again, not a wall.
                if (geometry.maxZ > riser.maxZ + bodyRadius
                    && geometry.minZ < riser.maxZ + bodyHeight - CollisionEpsilon
                    && isPointInsideOrNearPolygon(
                        probeX, probeY, geometry.vertices, bodyRadius - TreadProbeDepth - ClosestDistance))
                {
                    return nullptr;
                }
            }

            return pTread;
        };

        for (int attempt = 0; attempt < 5; ++attempt)
        {
            if (pDebugInfo != nullptr)
            {
                pDebugInfo->collisionAttempts++;
                pDebugInfo->lastCollisionPass = passKind;
                pDebugInfo->lastPassStart = passPosition;
                pDebugInfo->lastPassInputVelocity = passInputSpeed;
            }

            std::vector<size_t> candidateSpriteObjectIndices;
            resolveActorCylinderOverlaps(
                passPosition,
                bodyRadius,
                bodyHeight,
                m_actorColliders,
                ignoredActorCollider,
                pContactedActorIndices);
            collisionState.positionHi =
                vecAdd(passPosition, bx::Vec3{0.0f, 0.0f, bodyHeight - collisionState.radiusLo});
            collisionState.positionLo = vecAdd(passPosition, bx::Vec3{0.0f, 0.0f, collisionState.radiusLo});
            collisionState.velocity = passInputSpeed;

            if (prepareCollisionState(collisionState, deltaSeconds, minMoveDistance))
            {
                break;
            }

            collectFaceCandidates(
                collisionState.bboxMinX,
                collisionState.bboxMinY,
                collisionState.bboxMaxX,
                collisionState.bboxMaxY,
                candidateFaceIndices);
            collideOutdoorWithModels(collisionState, m_faces, &candidateFaceIndices, bModelGround);
            collideOutdoorWithDecorations(collisionState, m_decorationColliders, m_hiddenDecorationEntities);
            collideOutdoorWithActors(collisionState, m_actorColliders, ignoredActorCollider);
            collectSpriteObjectCandidates(
                collisionState.bboxMinX,
                collisionState.bboxMinY,
                collisionState.bboxMaxX,
                collisionState.bboxMaxY,
                candidateSpriteObjectIndices);
            collideOutdoorWithSpriteObjects(
                collisionState,
                m_spriteObjectColliders,
                candidateSpriteObjectIndices.empty() ? nullptr : &candidateSpriteObjectIndices);

            bx::Vec3 newPosLow = {0.0f, 0.0f, 0.0f};

            if (collisionState.adjustedMoveDistance >= collisionState.moveDistance)
            {
                newPosLow = {
                    collisionState.newPositionLo.x,
                    collisionState.newPositionLo.y,
                    collisionState.newPositionLo.z - collisionState.radiusLo
                };
            }
            else
            {
                newPosLow = vecAdd(
                    passPosition,
                    vecScale(collisionState.direction, collisionState.adjustedMoveDistance - ClosestDistance));
                collisionState.collisionPoint =
                    vecSubtract(collisionState.collisionPoint, vecScale(collisionState.direction, ClosestDistance));
            }

            collectFaceCandidates(
                newPosLow.x - std::max(bodyRadius, FloorCheckSlack),
                newPosLow.y - std::max(bodyRadius, FloorCheckSlack),
                newPosLow.x + std::max(bodyRadius, FloorCheckSlack),
                newPosLow.y + std::max(bodyRadius, FloorCheckSlack),
                candidateFaceIndices);
            const FloorSample allNewFloor = queryFloorLevel(
                *m_pOutdoorMapData,
                bModelGround,
                m_faces,
                state,
                &candidateFaceIndices,
                bodyRadius,
                FloorSelectionHeightTolerance,
                newPosLow.x,
                newPosLow.y,
                newPosLow.z,
                FloorSupportMode::IncludeBModels);
            const FloorSample allNewStepFloor = queryFloorLevel(
                *m_pOutdoorMapData,
                bModelGround,
                m_faces,
                state,
                &candidateFaceIndices,
                bodyRadius,
                maxStepHeight,
                newPosLow.x,
                newPosLow.y,
                newPosLow.z,
                FloorSupportMode::IncludeBModels);
            collectFaceCandidates(
                newPosLow.x - std::max(bodyRadius, FloorCheckSlack),
                passPosition.y - std::max(bodyRadius, FloorCheckSlack),
                newPosLow.x + std::max(bodyRadius, FloorCheckSlack),
                passPosition.y + std::max(bodyRadius, FloorCheckSlack),
                candidateFaceIndices);
            const FloorSample xAdvanceFloor = queryFloorLevel(
                *m_pOutdoorMapData,
                bModelGround,
                m_faces,
                state,
                &candidateFaceIndices,
                bodyRadius,
                FloorSelectionHeightTolerance,
                newPosLow.x,
                passPosition.y,
                newPosLow.z,
                FloorSupportMode::IncludeBModels);
            const FloorSample xAdvanceStepFloor = queryFloorLevel(
                *m_pOutdoorMapData,
                bModelGround,
                m_faces,
                state,
                &candidateFaceIndices,
                bodyRadius,
                maxStepHeight,
                newPosLow.x,
                passPosition.y,
                newPosLow.z,
                FloorSupportMode::IncludeBModels);
            collectFaceCandidates(
                passPosition.x - std::max(bodyRadius, FloorCheckSlack),
                newPosLow.y - std::max(bodyRadius, FloorCheckSlack),
                passPosition.x + std::max(bodyRadius, FloorCheckSlack),
                newPosLow.y + std::max(bodyRadius, FloorCheckSlack),
                candidateFaceIndices);
            const FloorSample yAdvanceFloor = queryFloorLevel(
                *m_pOutdoorMapData,
                bModelGround,
                m_faces,
                state,
                &candidateFaceIndices,
                bodyRadius,
                FloorSelectionHeightTolerance,
                passPosition.x,
                newPosLow.y,
                newPosLow.z,
                FloorSupportMode::IncludeBModels);
            const FloorSample yAdvanceStepFloor = queryFloorLevel(
                *m_pOutdoorMapData,
                bModelGround,
                m_faces,
                state,
                &candidateFaceIndices,
                bodyRadius,
                maxStepHeight,
                passPosition.x,
                newPosLow.y,
                newPosLow.z,
                FloorSupportMode::IncludeBModels);
            const std::optional<FloorSample> bModelStepFloor =
                selectBModelStepFloor(
                    allNewStepFloor,
                    xAdvanceStepFloor,
                    yAdvanceStepFloor,
                    newPosLow);

            if (pDebugInfo != nullptr)
            {
                pDebugInfo->lastPassNewLow = newPosLow;
                pDebugInfo->lastAllNewFloor = outdoorMoveFloorDebugInfo(allNewFloor);
                pDebugInfo->lastXAdvanceFloor = outdoorMoveFloorDebugInfo(xAdvanceFloor);
                pDebugInfo->lastYAdvanceFloor = outdoorMoveFloorDebugInfo(yAdvanceFloor);
            }

            passPartyNotOnModel =
                !xAdvanceFloor.fromBModel
                && !yAdvanceFloor.fromBModel
                && !allNewFloor.fromBModel
                && !bModelStepFloor;

            if (!passPartyNotOnModel)
            {
                passPosition.x = newPosLow.x;
                passPosition.y = newPosLow.y;
            }
            else if (bModelGround)
            {
                passPosition.x = newPosLow.x;
                passPosition.y = newPosLow.y;
            }
            else
            {
                bool moveInX = true;
                bool moveInY = true;
                const bool currentOnWater =
                    isOutdoorPositionWater(*m_pOutdoorMapData, m_outdoorLandMask, passPosition.x, passPosition.y);
                const bool xAdvanceOnWater =
                    isOutdoorPositionWater(*m_pOutdoorMapData, m_outdoorLandMask, newPosLow.x, passPosition.y);
                const bool yAdvanceOnWater =
                    isOutdoorPositionWater(*m_pOutdoorMapData, m_outdoorLandMask, passPosition.x, newPosLow.y);
                const bool allowWaterEntry =
                    wasAirborne || flyingActive || !partyCloseToGround || waterWalkActive || currentOnWater;
                const float maxSteepTerrainAdvanceHeight =
                    passPosition.z - GroundSnapHeight + CollisionEpsilon;

                if (outdoorTerrainSlopeTooHigh(*m_pOutdoorMapData, newPosLow.x, passPosition.y)
                    && xAdvanceFloor.height > maxSteepTerrainAdvanceHeight)
                {
                    moveInX = false;
                }

                if (outdoorTerrainSlopeTooHigh(*m_pOutdoorMapData, passPosition.x, newPosLow.y)
                    && yAdvanceFloor.height > maxSteepTerrainAdvanceHeight)
                {
                    moveInY = false;
                }

                if (!allowWaterEntry && xAdvanceOnWater)
                {
                    moveInX = false;
                }

                if (!allowWaterEntry && yAdvanceOnWater)
                {
                    moveInY = false;
                }

                if (moveInX)
                {
                    passPosition.x = newPosLow.x;

                    if (moveInY)
                    {
                        passPosition.y = newPosLow.y;
                    }
                }
                else if (moveInY)
                {
                    passPosition.y = newPosLow.y;
                }
                else if (outdoorTerrainSlopeTooHigh(*m_pOutdoorMapData, newPosLow.x, newPosLow.y)
                    && allNewFloor.height <= maxSteepTerrainAdvanceHeight)
                {
                    passPosition.x = newPosLow.x;
                    passPosition.y = newPosLow.y;
                }

            }

            if (collisionState.adjustedMoveDistance >= collisionState.moveDistance)
            {
                if (!passPartyNotOnModel)
                {
                    passPosition.x = collisionState.newPositionLo.x;
                    passPosition.y = collisionState.newPositionLo.y;
                }

                passPosition.z = collisionState.newPositionLo.z - collisionState.radiusLo;
                applyBModelStepFloor(bModelStepFloor);
                break;
            }

            collisionState.totalMoveDistance += collisionState.adjustedMoveDistance;
            passPosition = newPosLow;
            applyBModelStepFloor(bModelStepFloor);

            if (!collisionState.hit)
            {
                passInputSpeed = vecScale(passInputSpeed, 0.89263916f);
                if (pDebugInfo != nullptr)
                {
                    pDebugInfo->lastHitKind = 0;
                    pDebugInfo->lastPassOutputVelocity = passInputSpeed;
                }
                continue;
            }

            const CollisionHit &hit = *collisionState.hit;

            if (pDebugInfo != nullptr)
            {
                switch (hit.kind)
                {
                    case CollisionHit::Kind::Face:
                        pDebugInfo->lastHitKind = 1;
                        break;
                    case CollisionHit::Kind::Decoration:
                        pDebugInfo->lastHitKind = 2;
                        break;
                    case CollisionHit::Kind::Actor:
                        pDebugInfo->lastHitKind = 3;
                        break;
                    case CollisionHit::Kind::SpriteObject:
                        pDebugInfo->lastHitKind = 4;
                        break;
                }

                pDebugInfo->lastHitBModelIndex = hit.bModelIndex;
                pDebugInfo->lastHitFaceIndex = hit.faceIndex;
                pDebugInfo->lastHitColliderIndex = hit.colliderIndex;
                pDebugInfo->lastHitPolygonType = hit.polygonType;
                pDebugInfo->lastHitFloorHeight = hit.floorHeight;
                pDebugInfo->lastHitMoveDistance = hit.moveDistance;
                pDebugInfo->lastHitAdjustedMoveDistance = collisionState.adjustedMoveDistance;
                pDebugInfo->lastHitHeightOffset = hit.heightOffset;
                pDebugInfo->lastHitPoint = hit.collisionPoint;
                pDebugInfo->lastHitNormal = hit.normal;
            }

            if (hit.kind == CollisionHit::Kind::Actor)
            {
                if (hit.colliderIndex < m_actorColliders.size() && pContactedActorIndices != nullptr)
                {
                    pContactedActorIndices->push_back(m_actorColliders[hit.colliderIndex].sourceIndex);
                }

                passInputSpeed = vecScale(passInputSpeed, 0.89263916f);
                if (pDebugInfo != nullptr)
                {
                    pDebugInfo->lastPassOutputVelocity = passInputSpeed;
                }
                continue;
            }

            if (hit.kind == CollisionHit::Kind::Decoration
                || hit.kind == CollisionHit::Kind::SpriteObject)
            {
                bx::Vec3 colliderCenter = {0.0f, 0.0f, 0.0f};

                if (hit.kind == CollisionHit::Kind::Decoration)
                {
                    if (hit.colliderIndex >= m_decorationColliders.size())
                    {
                        passInputSpeed = vecScale(passInputSpeed, 0.89263916f);
                        continue;
                    }

                    colliderCenter = {
                        static_cast<float>(m_decorationColliders[hit.colliderIndex].worldX),
                        static_cast<float>(m_decorationColliders[hit.colliderIndex].worldY),
                        static_cast<float>(m_decorationColliders[hit.colliderIndex].worldZ)
                    };
                }
                else
                {
                    if (hit.colliderIndex >= m_spriteObjectColliders.size())
                    {
                        passInputSpeed = vecScale(passInputSpeed, 0.89263916f);
                        continue;
                    }

                    colliderCenter = {
                        static_cast<float>(m_spriteObjectColliders[hit.colliderIndex].worldX),
                        static_cast<float>(m_spriteObjectColliders[hit.colliderIndex].worldY),
                        static_cast<float>(m_spriteObjectColliders[hit.colliderIndex].worldZ)
                    };
                }

                const bx::Vec3 slidePlaneOrigin = collisionState.collisionPoint;
                bx::Vec3 slidePlaneNormal = {
                    slidePlaneOrigin.x - colliderCenter.x,
                    slidePlaneOrigin.y - colliderCenter.y,
                    0.0f
                };
                slidePlaneNormal = vecNormalize(slidePlaneNormal);

                if (vecLength(slidePlaneNormal) <= CollisionEpsilon)
                {
                    passInputSpeed = vecScale(passInputSpeed, 0.89263916f);
                    if (pDebugInfo != nullptr)
                    {
                        pDebugInfo->lastPassOutputVelocity = passInputSpeed;
                    }
                    continue;
                }

                const float destinationPlaneDistance =
                    vecDot(vecSubtract(collisionState.newPositionLo, slidePlaneOrigin), slidePlaneNormal);
                const bx::Vec3 newDestination = vecSubtract(
                    collisionState.newPositionLo,
                    vecScale(slidePlaneNormal, destinationPlaneDistance));
                bx::Vec3 newDirection = vecSubtract(newDestination, collisionState.collisionPoint);
                newDirection.z = 0.0f;
                newDirection = vecNormalize(newDirection);
                passInputSpeed = vecScale(newDirection, vecDot(newDirection, passInputSpeed));
                if (pDebugInfo != nullptr)
                {
                    pDebugInfo->lastPassOutputVelocity = passInputSpeed;
                }
                continue;
            }

            const OutdoorFaceGeometryData *pGeometry = nullptr;

            pGeometry = findFaceGeometry(hit.bModelIndex, hit.faceIndex);

            if (!pGeometry)
            {
                passInputSpeed = vecScale(passInputSpeed, 0.89263916f);
                if (pDebugInfo != nullptr)
                {
                    pDebugInfo->lastPassOutputVelocity = passInputSpeed;
                }
                continue;
            }

            bool faceSlopeTooSteep =
                pGeometry->normal.z > 0.0f
                && pGeometry->normal.z < WalkableNormalZ;

            if (faceSlopeTooSteep && (pGeometry->maxZ - pGeometry->minZ) < MaxSmallSlopeHeight)
            {
                faceSlopeTooSteep = false;
            }

            const bx::Vec3 slidePlaneOrigin = vecSubtract(
                collisionState.collisionPoint,
                bx::Vec3{0.0f, 0.0f, collisionState.heightOffset});
            bx::Vec3 slidePlaneNormal = vecSubtract(
                vecAdd(newPosLow, bx::Vec3{0.0f, 0.0f, collisionState.radiusLo}),
                slidePlaneOrigin);
            slidePlaneNormal = vecNormalize(slidePlaneNormal);

            if (vecLength(slidePlaneNormal) <= CollisionEpsilon)
            {
                passInputSpeed = vecScale(passInputSpeed, 0.89263916f);
                if (pDebugInfo != nullptr)
                {
                    pDebugInfo->lastPassOutputVelocity = passInputSpeed;
                }
                continue;
            }

            const float destinationPlaneDistance =
                vecDot(vecSubtract(collisionState.newPositionLo, slidePlaneOrigin), slidePlaneNormal);
            const bx::Vec3 newDestination = vecSubtract(
                collisionState.newPositionLo,
                vecScale(slidePlaneNormal, destinationPlaneDistance));
            bx::Vec3 newDirection = vecSubtract(newDestination, slidePlaneOrigin);

            if (faceSlopeTooSteep && newDirection.z > 0.0f)
            {
                newDirection.z = 0.0f;
            }

            newDirection = vecNormalize(newDirection);

            if (faceSlopeTooSteep)
            {
                passInputSpeed = vecAdd(
                    passInputSpeed,
                    bx::Vec3{pGeometry->normal.x * 10.0f, pGeometry->normal.y * 10.0f, -20.0f});
            }

            passInputSpeed = vecScale(newDirection, vecDot(newDirection, passInputSpeed));
            if (pDebugInfo != nullptr)
            {
                pDebugInfo->lastPassOutputVelocity = passInputSpeed;
            }

            float hitFloorHeight = hit.floorHeight;

            if (pGeometry->polygonType != PolygonFloor)
            {
                if (const OutdoorFaceGeometryData *pTread = findRiserTread(*pGeometry, hit))
                {
                    pGeometry = pTread;
                    hitFloorHeight = pTread->vertices[0].z;
                }
            }

            if (pGeometry->polygonType == PolygonFloor || pGeometry->polygonType == PolygonInBetweenFloorAndWall)
            {
                if (pGeometry->polygonType == PolygonFloor)
                {
                    const float floorRise = hitFloorHeight - passPosition.z;

                    if (!pGeometry->notAStep && floorRise > 0.0f && floorRise < maxStepHeight)
                    {
                        passPosition.z = hitFloorHeight;
                        steppedBModelFloorSupport = FloorSample{
                            true,
                            hitFloorHeight,
                            std::fabs(pGeometry->normal.z),
                            true,
                            hasFaceAttribute(pGeometry->attributes, FaceAttribute::Fluid),
                            false,
                            pGeometry->bModelIndex,
                            pGeometry->faceIndex
                        };
                        if (pDebugInfo != nullptr)
                        {
                            pDebugInfo->steppedBModelFloor =
                                outdoorMoveFloorDebugInfo(*steppedBModelFloorSupport);
                        }
                    }
                }
            }
            else
            {
                passInputSpeed = vecScale(passInputSpeed, 0.89263916f);
                if (pDebugInfo != nullptr)
                {
                    pDebugInfo->lastPassOutputVelocity = passInputSpeed;
                }
            }

        }
    };

    const float savedZSpeed = partyInputSpeed.z;
    bx::Vec3 horizontalInputSpeed = {partyInputSpeed.x, partyInputSpeed.y, 0.0f};
    bool partyNotOnModel = !currentFloor.fromBModel;
    const float horizontalPassStartZ = partyNewPosition.z;
    runCollisionPass(partyNewPosition, horizontalInputSpeed, partyNotOnModel, 1);
    const float horizontalPassEndZ = partyNewPosition.z;

    if (pDebugInfo != nullptr)
    {
        pDebugInfo->horizontalPassStartZ = horizontalPassStartZ;
        pDebugInfo->horizontalPassEndZ = horizontalPassEndZ;
        pDebugInfo->horizontalPassRaisedZ = horizontalPassEndZ > horizontalPassStartZ + CollisionEpsilon;
    }

    if (partyNewPosition.z <= state.footZ)
    {
        bx::Vec3 verticalInputSpeed = {0.0f, 0.0f, savedZSpeed};
        if (pDebugInfo != nullptr)
        {
            pDebugInfo->verticalPassRan = true;
            pDebugInfo->verticalPassStartZ = partyNewPosition.z;
        }
        runCollisionPass(partyNewPosition, verticalInputSpeed, partyNotOnModel, 2);
        if (pDebugInfo != nullptr)
        {
            pDebugInfo->verticalPassEndZ = partyNewPosition.z;
        }
        partyInputSpeed.z = verticalInputSpeed.z;
    }
    else
    {
        partyInputSpeed.z = savedZSpeed;
    }

    collectFaceCandidates(
        partyNewPosition.x - std::max(bodyRadius, FloorCheckSlack),
        partyNewPosition.y - std::max(bodyRadius, FloorCheckSlack),
        partyNewPosition.x + std::max(bodyRadius, FloorCheckSlack),
        partyNewPosition.y + std::max(bodyRadius, FloorCheckSlack),
        candidateFaceIndices);
    FloorSample finalFloor = queryFloorLevel(
        *m_pOutdoorMapData,
        bModelGround,
        m_faces,
        state,
        &candidateFaceIndices,
        bodyRadius,
        FloorSelectionHeightTolerance,
        partyNewPosition.x,
        partyNewPosition.y,
        partyNewPosition.z,
        FloorSupportMode::IncludeBModels,
        retainBModelEdgeSupport);

    if (retainBModelEdgeSupport
        && steppedBModelFloorSupport
        && (!finalFloor.hasFloor || steppedBModelFloorSupport->height >= finalFloor.height)
        && partyNewPosition.z <= steppedBModelFloorSupport->height + GroundSnapHeight)
    {
        finalFloor = *steppedBModelFloorSupport;
    }

    // Terrain support is snapped after the sweeps. On a rising slope that lift can push the head through a low roof the
    // sweep at the old foot height had cleared. BModel steps check their own headroom (bModelStepHasHeadroom).
    const auto liftTakesHeadIntoCeiling = [&]() -> bool
    {
        const float liftedFootZ = finalFloor.height + GroundSnapHeight;

        if (!finalFloor.hasFloor
            || finalFloor.fromBModel
            || liftedFootZ <= std::max(partyNewPosition.z, state.footZ + CollisionEpsilon))
        {
            return false;
        }

        // What the lifted feet stand above is not overhead, unless the head passed it on the way up.
        const float clearanceBottomZ = std::min(liftedFootZ, state.footZ + bodyHeight);
        return ceilingPenetration(m_faces, candidateFaceIndices, {partyNewPosition.x, partyNewPosition.y, liftedFootZ},
            clearanceBottomZ, bodyRadius, bodyHeight) > CeilingLiftTolerance;
    };

    if (!bModelGround && !steppedBModelFloorSupport && liftTakesHeadIntoCeiling())
    {
        const auto collectFacesAround = [&](float x, float y)
        {
            const float reach = std::max(bodyRadius, FloorCheckSlack);
            collectFaceCandidates(x - reach, y - reach, x + reach, y + reach, candidateFaceIndices);
        };
        const float sweptFootZ = partyNewPosition.z;
        collectFacesAround(state.x, state.y);
        // A party that is already inside a ceiling (an old save, a teleport) may walk out of it any way it can.
        const bool startsInsideCeiling = ceilingPenetration(m_faces, candidateFaceIndices,
            {state.x, state.y, state.footZ}, state.footZ, bodyRadius, bodyHeight) > CeilingLiftTolerance;
        const bx::Vec3 alongX = {partyInputSpeed.x, 0.0f, 0.0f};
        const bx::Vec3 alongY = {0.0f, partyInputSpeed.y, 0.0f};
        const bool mostlyAlongX = std::fabs(alongX.x) >= std::fabs(alongY.y);
        // Slide along the ceiling with the larger part of the move, else the smaller one, else stay. The ordinary
        // landing below decides the height there.
        const std::array<bx::Vec3, 3> fallbackSpeeds = {{
            mostlyAlongX ? alongX : alongY,
            mostlyAlongX ? alongY : alongX,
            {0.0f, 0.0f, 0.0f}
        }};

        for (size_t index = 0; index < fallbackSpeeds.size() && !startsInsideCeiling; ++index)
        {
            partyNewPosition = {state.x, state.y, sweptFootZ};

            if (index + 1 < fallbackSpeeds.size())
            {
                // A part of the move is a move of its own: walls stop it like any other.
                bx::Vec3 slideSpeed = fallbackSpeeds[index];
                runCollisionPass(partyNewPosition, slideSpeed, partyNotOnModel, 1);

                if (steppedBModelFloorSupport || partyNewPosition.z != sweptFootZ)
                {
                    steppedBModelFloorSupport.reset();
                    continue;
                }
            }

            collectFacesAround(partyNewPosition.x, partyNewPosition.y);
            finalFloor = queryFloorLevel(
                *m_pOutdoorMapData,
                bModelGround,
                m_faces,
                state,
                &candidateFaceIndices,
                bodyRadius,
                FloorSelectionHeightTolerance,
                partyNewPosition.x,
                partyNewPosition.y,
                partyNewPosition.z,
                FloorSupportMode::IncludeBModels,
                retainBModelEdgeSupport);

            if (!liftTakesHeadIntoCeiling())
            {
                break;
            }
        }
    }

    if (pDebugInfo != nullptr)
    {
        pDebugInfo->finalFloor = outdoorMoveFloorDebugInfo(finalFloor);
    }

    const float finalGroundLevel =
        finalFloor.hasFloor ? finalFloor.height + GroundSnapHeight : std::numeric_limits<float>::lowest();
    bool landedThisFrame = false;
    float fallDistance = 0.0f;

    if (finalFloor.hasFloor && partyNewPosition.z <= finalGroundLevel)
    {
        landedThisFrame = wasAirborne && partyInputSpeed.z <= 0.0f;
        fallDistance = std::max(0.0f, fallStartZ - finalGroundLevel);
        partyNewPosition.z = finalGroundLevel;
        partyInputSpeed.z = 0.0f;
    }
    else if (finalFloor.hasFloor
        && finalFloor.fromBModel
        && finalFloor.normalZ >= WalkableNormalZ
        && wasAirborne
        && partyInputSpeed.z <= 0.0f)
    {
        // The body sphere comes to rest on a sloped face above the face height under its centre, so it would
        // never reach the ground snap height and land; walking keeps the same resting offset.
        const float slopeRestHeight = (bodyRadius + ClosestDistance) / finalFloor.normalZ - bodyRadius;

        if (partyNewPosition.z <= finalGroundLevel + slopeRestHeight)
        {
            landedThisFrame = true;
            fallDistance = std::max(0.0f, fallStartZ - partyNewPosition.z);
            partyInputSpeed.z = 0.0f;
        }
    }

    if (!landedThisFrame
        && finalFloor.hasFloor
        && state.airborne
        && partyInputSpeed.z <= 0.0f
        && partyNewPosition.z <= finalGroundLevel + GroundSnapHeight)
    {
        // A falling step that ends within the snap height above the ground is no longer airborne (below), so it
        // lands here; otherwise the fall ended without its landing and its damage, depending only on where the
        // last step stopped (1 in about 11 falls of the same height).
        landedThisFrame = true;
        fallDistance = std::max(0.0f, fallStartZ - finalGroundLevel);
        partyNewPosition.z = finalGroundLevel;
        partyInputSpeed.z = 0.0f;
    }

    if (landedThisFrame
        && !finalFloor.fromBModel
        && isOutdoorVoidCell(*m_pOutdoorMapData,
            int(std::floor(outdoorWorldToGridXFloat(*m_pOutdoorMapData, partyNewPosition.x))),
            int(std::floor(outdoorWorldToGridYFloat(*m_pOutdoorMapData, partyNewPosition.y)))))
    {
        // The void's floor (terrain.void) is no ground: a party that walked over the world's edge is lifted back onto
        // the rim by the map's rescue, whose fall is the only one it takes.
        fallDistance = 0.0f;
    }

    OutdoorMoveState result = {};
    float clampedX = partyNewPosition.x;
    float clampedY = partyNewPosition.y;
    clampPositionToBounds(bodyRadius, clampedX, clampedY);
    result.x = clampedX;
    result.y = clampedY;
    result.footZ = partyNewPosition.z;
    result.verticalVelocity = partyInputSpeed.z;
    result.supportKind = !finalFloor.hasFloor
        ? OutdoorSupportKind::None
        : (finalFloor.fromBModel ? OutdoorSupportKind::BModelFace : OutdoorSupportKind::Terrain);
    result.supportBModelIndex = finalFloor.bModelIndex;
    result.supportFaceIndex = finalFloor.faceIndex;
    result.supportIsFluid = finalFloor.isFluid;
    if (landedThisFrame)
    {
        result.airborne = false;
    }
    else if (state.airborne)
    {
        result.airborne = result.footZ > finalGroundLevel + GroundSnapHeight;
    }
    else
    {
        result.airborne = result.footZ > finalGroundLevel + CloseToGroundHeight;
    }
    result.supportOnWater = finalFloor.hasFloor
        && !result.airborne
        && (finalFloor.isFluid
            || (!finalFloor.fromBModel
                && !bModelGround
                && isOutdoorPositionWater(
                    *m_pOutdoorMapData,
                    m_outdoorLandMask,
                    partyNewPosition.x,
                    partyNewPosition.y)));
    result.supportOnBurning = finalFloor.hasFloor
        && !result.airborne
        && !finalFloor.fromBModel
        && !bModelGround
        && isOutdoorTerrainBurning(*m_pOutdoorMapData, partyNewPosition.x, partyNewPosition.y);
    result.landedThisFrame = landedThisFrame;
    result.fallDistance = landedThisFrame ? fallDistance : 0.0f;
    result.fallStartZ = result.airborne ? std::max(fallStartZ, result.footZ) : result.footZ;
    if (pDebugInfo != nullptr)
    {
        pDebugInfo->endX = result.x;
        pDebugInfo->endY = result.y;
        pDebugInfo->endZ = result.footZ;
        pDebugInfo->outputVelocityZ = result.verticalVelocity;
    }
    return result;
}

bool OutdoorMovementController::hasNonFluidBModelFloorUnder(
    float x,
    float y,
    float footZ,
    float reach,
    float maxFloorRise) const
{
    if (m_pOutdoorMapData == nullptr)
    {
        return false;
    }

    const float slack = std::max(reach, 0.0f);
    std::vector<size_t> candidateFaceIndices;
    collectFaceCandidates(x - slack, y - slack, x + slack, y + slack, candidateFaceIndices);

    for (size_t faceIndex : candidateFaceIndices)
    {
        if (faceIndex >= m_faces.size())
        {
            continue;
        }

        const OutdoorFaceGeometryData &geometry = m_faces[faceIndex];
        float height = 0.0f;

        if (outdoorFaceBlocksMovement(geometry)
            && geometry.isWalkable
            && !hasFaceAttribute(geometry.attributes, FaceAttribute::Fluid)
            && x >= geometry.minX - slack
            && x <= geometry.maxX + slack
            && y >= geometry.minY - slack
            && y <= geometry.maxY + slack
            && isPointInsideOrNearPolygon(x, y, geometry.vertices, slack)
            && calculateFaceHeight(geometry, x, y, height)
            && height <= footZ + maxFloorRise
            && height >= footZ - CloseToGroundHeight)
        {
            return true;
        }
    }

    return false;
}

std::optional<MapBoundaryEdge> OutdoorMovementController::detectBoundaryBlock(
    const OutdoorMoveState &previousState,
    const OutdoorMoveState &currentState,
    float desiredVelocityX,
    float desiredVelocityY) const
{
    (void)previousState;

    if (!m_mapBounds.has_value())
    {
        return std::nullopt;
    }

    constexpr float BoundEpsilon = 0.5f;
    const MapBounds &bounds = *m_mapBounds;
    const float boundaryRadius = DefaultBodyRadius;
    const bool blockedWest = currentState.x <= static_cast<float>(bounds.minX) + boundaryRadius + BoundEpsilon;
    const bool blockedEast = currentState.x >= static_cast<float>(bounds.maxX) - boundaryRadius - BoundEpsilon;
    const bool blockedSouth = currentState.y <= static_cast<float>(bounds.minY) + boundaryRadius + BoundEpsilon;
    const bool blockedNorth = currentState.y >= static_cast<float>(bounds.maxY) - boundaryRadius - BoundEpsilon;

    if (desiredVelocityX < 0.0f && blockedWest)
    {
        return MapBoundaryEdge::West;
    }

    if (desiredVelocityX > 0.0f && blockedEast)
    {
        return MapBoundaryEdge::East;
    }

    if (desiredVelocityY < 0.0f && blockedSouth)
    {
        return MapBoundaryEdge::South;
    }

    if (desiredVelocityY > 0.0f && blockedNorth)
    {
        return MapBoundaryEdge::North;
    }

    return std::nullopt;
}

OutdoorMoveState OutdoorMovementController::resolveOutdoorActorMove(
    const OutdoorMoveState &state,
    const OutdoorBodyDimensions &body,
    float desiredVelocityX,
    float desiredVelocityY,
    float verticalVelocity,
    bool flyingActive,
    float deltaSeconds,
    std::vector<size_t> *pContactedActorIndices,
    const std::optional<OutdoorIgnoredActorCollider> &ignoredActorCollider,
    bx::Vec3 *pResolvedVelocity,
    bool *pResolvedVelocityUpdatesYaw
) const
{
    const float bodyRadius = std::max(1.0f, body.radius);
    const float bodyHeight = std::max(1.0f, body.height);
    const bool bModelGround = outdoorMapUsesBModelGround(*m_pOutdoorMapData);
    const float maxStepHeight = std::max(CollisionEpsilon, body.maxStepHeight);
    std::vector<size_t> candidateFaceIndices;
    collectFaceCandidates(
        state.x - std::max(bodyRadius, FloorCheckSlack),
        state.y - std::max(bodyRadius, FloorCheckSlack),
        state.x + std::max(bodyRadius, FloorCheckSlack),
        state.y + std::max(bodyRadius, FloorCheckSlack),
        candidateFaceIndices);
    FloorSample currentFloor = queryFloorLevel(
        *m_pOutdoorMapData,
        bModelGround,
        m_faces,
        state,
        &candidateFaceIndices,
        bodyRadius,
        maxStepHeight,
        state.x,
        state.y,
        state.footZ,
        FloorSupportMode::ActorConditionalBModels);
    bool actorGrounded = !state.airborne;
    bx::Vec3 actorPosition = {state.x, state.y, state.footZ};
    bx::Vec3 actorVelocity = {desiredVelocityX, desiredVelocityY, verticalVelocity};
    bool resolvedVelocityUpdatesYaw = false;

    const auto settleActorToGround =
        [&](FloorSample &floor) -> bool
    {
        if (floor.hasFloor && floor.height + GroundSnapHeight > actorPosition.z + CollisionEpsilon
            && !actorFloorRiseHasClearance(m_faces, candidateFaceIndices, floor, actorPosition, bodyRadius, bodyHeight))
        {
            // An upper floor without clearance must not hide usable support below it.
            floor = queryFloorLevel(
                *m_pOutdoorMapData, bModelGround, m_faces, state, &candidateFaceIndices, bodyRadius, 0.0f,
                actorPosition.x, actorPosition.y, actorPosition.z, FloorSupportMode::ActorConditionalBModels);
            if (floor.hasFloor && floor.height + GroundSnapHeight > actorPosition.z + CollisionEpsilon
                && !actorFloorRiseHasClearance(
                    m_faces, candidateFaceIndices, floor, actorPosition, bodyRadius, bodyHeight))
            {
                return false;
            }
        }

        if (!floor.hasFloor)
        {
            actorGrounded = false;
            return true;
        }

        const float groundLevel = floor.height + GroundSnapHeight;

        if (actorPosition.z < groundLevel)
        {
            actorPosition.z = groundLevel;
            actorVelocity.z = 0.0f;
            actorGrounded = true;
            return true;
        }

        if (!flyingActive && actorGrounded && actorVelocity.z <= 0.0f)
        {
            const float dropToGround = actorPosition.z - groundLevel;

            if (dropToGround > 0.0f && dropToGround <= ActorGroundSnapDistance)
            {
                actorPosition.z = groundLevel;

                if (actorVelocity.z < 0.0f)
                {
                    actorVelocity.z = 0.0f;
                }
            }
        }

        actorGrounded = actorPosition.z <= groundLevel + CollisionEpsilon;
        return true;
    };

    if (!settleActorToGround(currentFloor))
    {
        if (pResolvedVelocity != nullptr)
        {
            *pResolvedVelocity = {0.0f, 0.0f, 0.0f};
        }
        if (pResolvedVelocityUpdatesYaw != nullptr)
        {
            *pResolvedVelocityUpdatesYaw = false;
        }
        return state;
    }

    FloorSample supportFloor = currentFloor;
    bx::Vec3 supportPosition = actorPosition;

    if (!flyingActive && !actorGrounded)
    {
        actorVelocity.z -= GravityPerSecond * deltaSeconds;
        actorGrounded = false;
    }

    CollisionState collisionState = {};
    collisionState.radiusLo = bodyRadius;
    collisionState.radiusHi = bodyRadius;
    collisionState.checkHi = bodyRadius * 2.0f <= bodyHeight;

    // D-208, as indoors (IndoorMovementController's roundColliderDetour): an actor that met a decoration or sprite
    // object and slides along it toward a BModel wall standing too close to the collider for the body to pass between
    // them goes round the collider's other side instead. Its slide ended in the corner of the wall and the collider (a
    // fixture on a wall), the slide along the wall led back into the collider, and it walked in place for good while
    // its way led on past it. Whether the slide in `slideDirection` (horizontal, unit) is such a slide.
    const auto slideIntoFixtureCorner =
        [&](const bx::Vec3 &colliderCenter, float colliderRadius, const bx::Vec3 &slideDirection) -> bool
    {
        const bx::Vec3 wanted = vecNormalize({desiredVelocityX, desiredVelocityY, 0.0f});

        if (vecLength(wanted) <= CollisionEpsilon)
        {
            return false;
        }

        CollisionState probe = {};
        probe.radiusLo = collisionState.radiusLo;
        probe.radiusHi = collisionState.radiusHi;
        probe.checkHi = collisionState.checkHi;
        probe.positionLo = vecAdd(actorPosition, bx::Vec3{0.0f, 0.0f, bodyRadius + 1.0f});
        probe.positionHi = vecAdd(actorPosition, bx::Vec3{0.0f, 0.0f, bodyHeight - bodyRadius - 1.0f});
        probe.positionHi.z = std::max(probe.positionHi.z, probe.positionLo.z);
        probe.velocity = vecScale(slideDirection, (bodyRadius + colliderRadius) * RoundColliderWallLookaheadRadii);

        if (prepareCollisionState(probe, 1.0f))
        {
            return false;
        }

        std::vector<size_t> probeFaceIndices;
        collectFaceCandidates(probe.bboxMinX, probe.bboxMinY, probe.bboxMaxX, probe.bboxMaxY, probeFaceIndices);
        collideOutdoorWithModels(probe, m_faces, &probeFaceIndices, bModelGround);

        if (!probe.hit || probe.hit->kind != CollisionHit::Kind::Face || std::fabs(probe.hit->normal.z) > 0.5f)
        {
            return false;
        }

        bx::Vec3 wallNormal = vecNormalize({probe.hit->normal.x, probe.hit->normal.y, 0.0f});
        const bx::Vec3 wallPoint = probe.hit->collisionPoint;

        if (vecDot(vecSubtract(actorPosition, wallPoint), wallNormal) < 0.0f)
        {
            wallNormal = vecScale(wallNormal, -1.0f);
        }

        const bx::Vec3 toAxis = {colliderCenter.x - actorPosition.x, colliderCenter.y - actorPosition.y, 0.0f};
        const bx::Vec3 wantedAlongWall = vecSubtract(wanted, vecScale(wallNormal, vecDot(wanted, wallNormal)));
        const float colliderGapToWall =
            vecDot({colliderCenter.x - wallPoint.x, colliderCenter.y - wallPoint.y, 0.0f}, wallNormal)
            - colliderRadius;
        return vecDot(wanted, wallNormal) < 0.0f
            && vecDot(wantedAlongWall, toAxis) > 0.0f
            && colliderGapToWall < 2.0f * bodyRadius;
    };

    for (int attempt = 0; attempt < 100; ++attempt)
    {
        std::vector<size_t> candidateSpriteObjectIndices;
        resolveActorCylinderOverlaps(
            actorPosition,
            bodyRadius,
            bodyHeight,
            m_actorColliders,
            ignoredActorCollider,
            pContactedActorIndices);
        collisionState.positionLo = vecAdd(actorPosition, bx::Vec3{0.0f, 0.0f, bodyRadius + 1.0f});
        collisionState.positionHi = vecAdd(actorPosition, bx::Vec3{0.0f, 0.0f, bodyHeight - bodyRadius - 1.0f});
        collisionState.positionHi.z = std::max(collisionState.positionHi.z, collisionState.positionLo.z);
        collisionState.velocity = actorVelocity;

        if (prepareCollisionState(collisionState, deltaSeconds))
        {
            break;
        }

        collectFaceCandidates(
            collisionState.bboxMinX,
            collisionState.bboxMinY,
            collisionState.bboxMaxX,
            collisionState.bboxMaxY,
            candidateFaceIndices);
        collideOutdoorWithModels(collisionState, m_faces, &candidateFaceIndices, bModelGround);
        collideOutdoorWithDecorations(collisionState, m_decorationColliders, m_hiddenDecorationEntities);
        collideOutdoorWithActors(collisionState, m_actorColliders, ignoredActorCollider);
        collectSpriteObjectCandidates(
            collisionState.bboxMinX,
            collisionState.bboxMinY,
            collisionState.bboxMaxX,
            collisionState.bboxMaxY,
            candidateSpriteObjectIndices);
        collideOutdoorWithSpriteObjects(
            collisionState,
            m_spriteObjectColliders,
            candidateSpriteObjectIndices.empty() ? nullptr : &candidateSpriteObjectIndices);

        actorPosition = vecAdd(actorPosition, vecScale(collisionState.direction, collisionState.adjustedMoveDistance));
        collectFaceCandidates(
            actorPosition.x - std::max(bodyRadius, FloorCheckSlack),
            actorPosition.y - std::max(bodyRadius, FloorCheckSlack),
            actorPosition.x + std::max(bodyRadius, FloorCheckSlack),
            actorPosition.y + std::max(bodyRadius, FloorCheckSlack),
            candidateFaceIndices);
        FloorSample newFloor = queryFloorLevel(
            *m_pOutdoorMapData,
            bModelGround,
            m_faces,
            state,
            &candidateFaceIndices,
            bodyRadius,
            maxStepHeight,
            actorPosition.x,
            actorPosition.y,
            actorPosition.z,
            FloorSupportMode::ActorConditionalBModels);
        if (!settleActorToGround(newFloor))
        {
            actorPosition = supportPosition;
            actorVelocity = {0.0f, 0.0f, 0.0f};
            break;
        }
        supportFloor = newFloor;
        supportPosition = actorPosition;

        if (collisionState.adjustedMoveDistance >= collisionState.moveDistance)
        {
            break;
        }

        collisionState.totalMoveDistance += collisionState.adjustedMoveDistance;

        if (!collisionState.hit)
        {
            actorVelocity = vecScale(actorVelocity, 0.89263916f);
            continue;
        }

        const CollisionHit &hit = *collisionState.hit;

        if (hit.kind == CollisionHit::Kind::Decoration
            || hit.kind == CollisionHit::Kind::Actor
            || hit.kind == CollisionHit::Kind::SpriteObject)
        {
            bx::Vec3 colliderCenter = {0.0f, 0.0f, 0.0f};
            float colliderRadius = 0.0f;

            if (hit.kind == CollisionHit::Kind::Decoration)
            {
                if (hit.colliderIndex >= m_decorationColliders.size())
                {
                    actorVelocity = vecScale(actorVelocity, 0.89263916f);
                    continue;
                }

                colliderCenter = {
                    static_cast<float>(m_decorationColliders[hit.colliderIndex].worldX),
                    static_cast<float>(m_decorationColliders[hit.colliderIndex].worldY),
                    static_cast<float>(m_decorationColliders[hit.colliderIndex].worldZ)
                };
                colliderRadius = m_decorationColliders[hit.colliderIndex].radius;
            }
            else if (hit.kind == CollisionHit::Kind::Actor)
            {
                if (hit.colliderIndex >= m_actorColliders.size())
                {
                    actorVelocity = vecScale(actorVelocity, 0.89263916f);
                    continue;
                }

                colliderCenter = {
                    static_cast<float>(m_actorColliders[hit.colliderIndex].worldX),
                    static_cast<float>(m_actorColliders[hit.colliderIndex].worldY),
                    static_cast<float>(m_actorColliders[hit.colliderIndex].worldZ)
                };

                if (pContactedActorIndices != nullptr)
                {
                    pContactedActorIndices->push_back(m_actorColliders[hit.colliderIndex].sourceIndex);
                }
            }
            else
            {
                if (hit.colliderIndex >= m_spriteObjectColliders.size())
                {
                    actorVelocity = vecScale(actorVelocity, 0.89263916f);
                    continue;
                }

                colliderCenter = {
                    static_cast<float>(m_spriteObjectColliders[hit.colliderIndex].worldX),
                    static_cast<float>(m_spriteObjectColliders[hit.colliderIndex].worldY),
                    static_cast<float>(m_spriteObjectColliders[hit.colliderIndex].worldZ)
                };
                colliderRadius = m_spriteObjectColliders[hit.colliderIndex].radius;
            }

            const bx::Vec3 slidePlaneOrigin = collisionState.collisionPoint;
            bx::Vec3 slidePlaneNormal = {
                slidePlaneOrigin.x - colliderCenter.x,
                slidePlaneOrigin.y - colliderCenter.y,
                0.0f
            };
            slidePlaneNormal = vecNormalize(slidePlaneNormal);

            if (vecLength(slidePlaneNormal) <= CollisionEpsilon)
            {
                actorVelocity = vecScale(actorVelocity, 0.89263916f);
                continue;
            }

            if (hit.kind == CollisionHit::Kind::Actor)
            {
                const float inwardVelocity = std::min(0.0f, vecDot(actorVelocity, slidePlaneNormal));
                actorVelocity = vecSubtract(actorVelocity, vecScale(slidePlaneNormal, inwardVelocity));
                actorVelocity = vecScale(actorVelocity, 0.89263916f);
                continue;
            }

            const float destinationPlaneDistance =
                vecDot(vecSubtract(collisionState.newPositionLo, slidePlaneOrigin), slidePlaneNormal);
            const bx::Vec3 newDestination = vecSubtract(
                collisionState.newPositionLo,
                vecScale(slidePlaneNormal, destinationPlaneDistance));
            bx::Vec3 newDirection = vecSubtract(newDestination, collisionState.collisionPoint);
            newDirection.z = 0.0f;
            newDirection = vecNormalize(newDirection);
            const float horizontalSpeed = std::sqrt(actorVelocity.x * actorVelocity.x
                + actorVelocity.y * actorVelocity.y);
            // D-209: an actor goes round a decoration or sprite object along it at its own (damped) speed, as MM8
            // keeps an actor's speed when it turns away from one; only the way it slides comes from the projection.
            // Slowed to the projected part, a walker the AI aims near the collider's axis (a waypoint behind a
            // trunk) crawled round it for seconds at a fifth of its speed. The floor keeps the step past the sweep's
            // minimum move.
            const float minimumSlideSpeed = std::min(horizontalSpeed, std::max(horizontalSpeed / 8.0f,
                (CollisionMinMoveDistance + CollisionEpsilon) / std::max(deltaSeconds, 0.001f)));
            const float slideSpeed = std::max(horizontalSpeed * 0.89263916f, minimumSlideSpeed);
            const float projectedSpeed = vecDot(newDirection, actorVelocity) * 0.89263916f;

            // Head-on: a projection slower than that floor (a trunk in the walker's path; the corner of a wall and a
            // fixture, where the slide drifts to that point) gives no way to slide. The walker goes round on the side
            // of its way the body already stands; within an eighth of the contact radius of that line, where the
            // AI's own aim swings the side from step to step (it walked in place, a step either way), the actor's
            // index decides.
            if (std::fabs(projectedSpeed) < minimumSlideSpeed)
            {
                const bx::Vec3 tangent = {-slidePlaneNormal.y, slidePlaneNormal.x, 0.0f};
                const bx::Vec3 wanted = vecNormalize({desiredVelocityX, desiredVelocityY, 0.0f});
                const bx::Vec3 offset = {actorPosition.x - colliderCenter.x, actorPosition.y - colliderCenter.y, 0.0f};
                const bx::Vec3 lateral = vecSubtract(offset, vecScale(wanted, vecDot(offset, wanted)));
                const float side = vecLength(lateral) > vecLength(offset) / 8.0f ? vecDot(lateral, tangent)
                    : (ignoredActorCollider && ignoredActorCollider->sourceIndex % 2 != 0 ? -1.0f : 1.0f);
                newDirection = side < 0.0f ? vecScale(tangent, -1.0f) : tangent;
            }
            else if (projectedSpeed < 0.0f)
            {
                newDirection = vecScale(newDirection, -1.0f);
            }

            if (vecLength(newDirection) > CollisionEpsilon
                && slideIntoFixtureCorner(colliderCenter, colliderRadius, newDirection))
            {
                actorVelocity = vecScale(newDirection, -slideSpeed);
                continue;
            }

            actorVelocity = vecScale(newDirection, slideSpeed);
            continue;
        }

        const OutdoorFaceGeometryData *pGeometry = nullptr;

        pGeometry = findFaceGeometry(hit.bModelIndex, hit.faceIndex);

        if (pGeometry == nullptr)
        {
            actorVelocity = vecScale(actorVelocity, 0.89263916f);
            continue;
        }

        if (pGeometry->polygonType == PolygonFloor)
        {
            const float floorRise = hit.floorHeight - actorPosition.z;

            if (!pGeometry->notAStep && floorRise > 0.0f && floorRise < maxStepHeight)
            {
                const FloorSample stepFloor = {
                    true, hit.floorHeight, std::fabs(pGeometry->normal.z), true,
                    hasFaceAttribute(pGeometry->attributes, FaceAttribute::Fluid), false,
                    hit.bModelIndex, hit.faceIndex
                };
                if (!actorFloorRiseHasClearance(
                        m_faces, candidateFaceIndices, stepFloor, actorPosition, bodyRadius, bodyHeight))
                {
                    actorVelocity.x = 0.0f;
                    actorVelocity.y = 0.0f;
                    break;
                }
                actorPosition.z = hit.floorHeight + GroundSnapHeight;
                actorVelocity.z = 0.0f;
                actorGrounded = true;
            }
            else
            {
                if (actorVelocity.z < 0.0f)
                {
                    actorVelocity.z = 0.0f;
                }

                if (actorPosition.z - GroundSnapHeight + CollisionEpsilon >= hit.floorHeight)
                {
                    actorPosition.z = std::max(actorPosition.z, hit.floorHeight + GroundSnapHeight);
                }

                if (vecDot(actorVelocity, actorVelocity) < 400.0f)
                {
                    actorVelocity.x = 0.0f;
                    actorVelocity.y = 0.0f;
                }
            }
        }
        else
        {
            const bx::Vec3 contactCenter = vecAdd(
                actorPosition, bx::Vec3{0.0f, 0.0f, bodyRadius + 1.0f + hit.heightOffset});
            const bx::Vec3 contactDelta = vecSubtract(contactCenter, hit.collisionPoint);
            const float contactDistance = vecLength(contactDelta);
            const bx::Vec3 contactNormal = contactDistance > CollisionEpsilon
                ? vecScale(contactDelta, 1.0f / contactDistance) : pGeometry->normal;
            float velocityDotNormal = vecDot(contactNormal, actorVelocity);
            velocityDotNormal = std::max(std::abs(velocityDotNormal), collisionState.speed / 8.0f);
            actorVelocity = vecAdd(actorVelocity, vecScale(contactNormal, velocityDotNormal));

            if (pGeometry->polygonType != PolygonInBetweenFloorAndWall)
            {
                // An edge contact must not push the actor back to the infinite wall plane,
                // which can move it into a neighbor that the movement sweep already avoided.
                const float overshoot = bodyRadius - contactDistance;

                if (overshoot > 0.0f)
                {
                    actorPosition = vecAdd(actorPosition, vecScale(contactNormal, overshoot));
                }

                resolvedVelocityUpdatesYaw = true;
            }
        }

        actorVelocity = vecScale(actorVelocity, 0.89263916f);
    }

    // Most moves already end at a validated support position. Only collision pushout/step response
    // can change it afterward; avoid repeating the face-grid and floor queries for ordinary movement.
    if (actorPosition.x != supportPosition.x || actorPosition.y != supportPosition.y
        || actorPosition.z != supportPosition.z)
    {
        collectFaceCandidates(
            actorPosition.x - std::max(bodyRadius, FloorCheckSlack),
            actorPosition.y - std::max(bodyRadius, FloorCheckSlack),
            actorPosition.x + std::max(bodyRadius, FloorCheckSlack),
            actorPosition.y + std::max(bodyRadius, FloorCheckSlack),
            candidateFaceIndices);
        FloorSample finalFloor = queryFloorLevel(
            *m_pOutdoorMapData, bModelGround, m_faces, state, &candidateFaceIndices, bodyRadius, maxStepHeight,
            actorPosition.x, actorPosition.y, actorPosition.z, FloorSupportMode::ActorConditionalBModels);
        if (settleActorToGround(finalFloor))
        {
            supportFloor = finalFloor;
        }
        else
        {
            actorPosition = supportPosition;
            actorVelocity = {0.0f, 0.0f, 0.0f};
        }
    }
    const FloorSample &finalFloor = supportFloor;
    const float finalGroundLevel = finalFloor.height + GroundSnapHeight;

    OutdoorMoveState result = {};
    result.x = actorPosition.x;
    result.y = actorPosition.y;
    clampPositionToBounds(body.radius, result.x, result.y);
    result.footZ = actorPosition.z;
    result.verticalVelocity = actorVelocity.z;
    result.supportKind = !finalFloor.hasFloor
        ? OutdoorSupportKind::None
        : (finalFloor.fromBModel ? OutdoorSupportKind::BModelFace : OutdoorSupportKind::Terrain);
    result.supportBModelIndex = finalFloor.bModelIndex;
    result.supportFaceIndex = finalFloor.faceIndex;
    result.supportIsFluid = finalFloor.isFluid;
    result.supportOnWater = finalFloor.hasFloor && finalFloor.isFluid;
    result.supportOnBurning = finalFloor.hasFloor && finalFloor.isBurning;
    result.airborne = !finalFloor.hasFloor || actorPosition.z > finalGroundLevel + GroundSnapHeight;
    result.landedThisFrame = false;
    result.fallStartZ = result.footZ;
    result.fallDistance = 0.0f;

    if (pResolvedVelocity != nullptr)
    {
        *pResolvedVelocity = actorVelocity;
    }

    if (pResolvedVelocityUpdatesYaw != nullptr)
    {
        *pResolvedVelocityUpdatesYaw = resolvedVelocityUpdatesYaw;
    }

    return result;
}

void OutdoorMovementController::setHiddenDecorationEntities(const std::vector<bool> &hiddenEntities)
{
    m_hiddenDecorationEntities = hiddenEntities;
    applyHiddenDecorationMeshFaces(m_faces, m_firstDecorationMeshFace, m_hiddenDecorationEntities);
}

void OutdoorMovementController::setActorColliders(const std::vector<OutdoorActorCollision> &actorColliders)
{
    m_actorColliders = actorColliders;
}

void OutdoorMovementController::clampPositionToBounds(float bodyRadius, float &x, float &y) const
{
    if (!m_mapBounds.has_value())
    {
        return;
    }

    const MapBounds &bounds = *m_mapBounds;
    const float radius = std::max(0.0f, bodyRadius);
    const float minX = static_cast<float>(bounds.minX) + radius;
    const float maxX = static_cast<float>(bounds.maxX) - radius;
    const float minY = static_cast<float>(bounds.minY) + radius;
    const float maxY = static_cast<float>(bounds.maxY) - radius;

    x = std::clamp(x, minX, maxX);
    y = std::clamp(y, minY, maxY);
}

void OutdoorMovementController::buildFaceCache(
    const std::optional<OutdoorDecorationCollisionSet> &outdoorDecorationCollisionSet)
{
    m_faces.clear();
    m_faceIndexById.clear();

    for (size_t bModelIndex = 0; bModelIndex < m_pOutdoorMapData->bmodels.size(); ++bModelIndex)
    {
        const OutdoorBModel &bModel = m_pOutdoorMapData->bmodels[bModelIndex];

        for (size_t faceIndex = 0; faceIndex < bModel.faces.size(); ++faceIndex)
        {
            const OutdoorBModelFace &face = bModel.faces[faceIndex];

            if (face.vertexIndices.size() < 3)
            {
                continue;
            }

            OutdoorFaceGeometryData geometry = {};

            if (!buildOutdoorFaceGeometry(bModel, bModelIndex, face, faceIndex, geometry, true))
            {
                continue;
            }

            m_faces.push_back(std::move(geometry));
            const uint64_t faceId =
                (static_cast<uint64_t>(bModelIndex) << 32) | static_cast<uint32_t>(faceIndex);
            m_faceIndexById[faceId] = m_faces.size() - 1;
        }
    }

    // The decorations' collision meshes after the BModels' faces (their model indices are past every BModel's).
    m_firstDecorationMeshFace = m_faces.size();

    if (outdoorDecorationCollisionSet)
    {
        for (const OutdoorFaceGeometryData &geometry : outdoorDecorationCollisionSet->meshFaces)
        {
            m_faces.push_back(geometry);
            const uint64_t faceId = (static_cast<uint64_t>(geometry.bModelIndex) << 32)
                | static_cast<uint32_t>(geometry.faceIndex);
            m_faceIndexById[faceId] = m_faces.size() - 1;
        }
    }

    buildFaceSpatialIndex();
}

void OutdoorMovementController::buildFaceSpatialIndex()
{
    m_faceGridCells.clear();
    m_faceGridVisitMarks.clear();
    m_faceGridVisitGeneration = 1;
    m_faceGridMinX = 0.0f;
    m_faceGridMinY = 0.0f;
    m_faceGridWidth = 0;
    m_faceGridHeight = 0;

    if (m_faces.empty())
    {
        return;
    }

    float minX = m_faces.front().minX;
    float minY = m_faces.front().minY;
    float maxX = m_faces.front().maxX;
    float maxY = m_faces.front().maxY;

    for (const OutdoorFaceGeometryData &face : m_faces)
    {
        minX = std::min(minX, face.minX);
        minY = std::min(minY, face.minY);
        maxX = std::max(maxX, face.maxX);
        maxY = std::max(maxY, face.maxY);
    }

    m_faceGridMinX = minX;
    m_faceGridMinY = minY;
    m_faceGridWidth = std::max<size_t>(1, static_cast<size_t>(std::floor((maxX - minX) / FaceGridCellSize)) + 1);
    m_faceGridHeight = std::max<size_t>(1, static_cast<size_t>(std::floor((maxY - minY) / FaceGridCellSize)) + 1);
    m_faceGridCells.assign(m_faceGridWidth * m_faceGridHeight, {});
    m_faceGridVisitMarks.assign(m_faces.size(), 0);
    const auto clampCellX =
        [this](float x)
    {
        const int cell = static_cast<int>(std::floor((x - m_faceGridMinX) / FaceGridCellSize));
        return static_cast<size_t>(std::clamp(cell, 0, static_cast<int>(m_faceGridWidth) - 1));
    };
    const auto clampCellY =
        [this](float y)
    {
        const int cell = static_cast<int>(std::floor((y - m_faceGridMinY) / FaceGridCellSize));
        return static_cast<size_t>(std::clamp(cell, 0, static_cast<int>(m_faceGridHeight) - 1));
    };

    for (size_t faceIndex = 0; faceIndex < m_faces.size(); ++faceIndex)
    {
        const OutdoorFaceGeometryData &face = m_faces[faceIndex];
        const size_t minCellX = clampCellX(face.minX);
        const size_t maxCellX = clampCellX(face.maxX);
        const size_t minCellY = clampCellY(face.minY);
        const size_t maxCellY = clampCellY(face.maxY);

        for (size_t cellY = minCellY; cellY <= maxCellY; ++cellY)
        {
            for (size_t cellX = minCellX; cellX <= maxCellX; ++cellX)
            {
                m_faceGridCells[cellY * m_faceGridWidth + cellX].push_back(faceIndex);
            }
        }
    }
}

void OutdoorMovementController::collectFaceCandidates(
    float minX,
    float minY,
    float maxX,
    float maxY,
    std::vector<size_t> &faceIndices) const
{
    faceIndices.clear();

    if (m_faces.empty())
    {
        return;
    }

    if (m_faceGridCells.empty() || m_faceGridWidth == 0 || m_faceGridHeight == 0)
    {
        faceIndices.reserve(m_faces.size());

        for (size_t faceIndex = 0; faceIndex < m_faces.size(); ++faceIndex)
        {
            faceIndices.push_back(faceIndex);
        }

        return;
    }

    if (m_faceGridVisitMarks.size() != m_faces.size())
    {
        m_faceGridVisitMarks.assign(m_faces.size(), 0);
        m_faceGridVisitGeneration = 1;
    }

    ++m_faceGridVisitGeneration;

    if (m_faceGridVisitGeneration == 0)
    {
        std::fill(m_faceGridVisitMarks.begin(), m_faceGridVisitMarks.end(), 0);
        m_faceGridVisitGeneration = 1;
    }

    const float clampedMinX = std::min(minX, maxX);
    const float clampedMinY = std::min(minY, maxY);
    const float clampedMaxX = std::max(minX, maxX);
    const float clampedMaxY = std::max(minY, maxY);
    const int minCellX = std::clamp(
        static_cast<int>(std::floor((clampedMinX - m_faceGridMinX) / FaceGridCellSize)),
        0,
        static_cast<int>(m_faceGridWidth) - 1);
    const int maxCellX = std::clamp(
        static_cast<int>(std::floor((clampedMaxX - m_faceGridMinX) / FaceGridCellSize)),
        0,
        static_cast<int>(m_faceGridWidth) - 1);
    const int minCellY = std::clamp(
        static_cast<int>(std::floor((clampedMinY - m_faceGridMinY) / FaceGridCellSize)),
        0,
        static_cast<int>(m_faceGridHeight) - 1);
    const int maxCellY = std::clamp(
        static_cast<int>(std::floor((clampedMaxY - m_faceGridMinY) / FaceGridCellSize)),
        0,
        static_cast<int>(m_faceGridHeight) - 1);

    for (int cellY = minCellY; cellY <= maxCellY; ++cellY)
    {
        for (int cellX = minCellX; cellX <= maxCellX; ++cellX)
        {
            const size_t gridIndex = static_cast<size_t>(cellY) * m_faceGridWidth + static_cast<size_t>(cellX);
            const std::vector<size_t> &cellFaceIndices = m_faceGridCells[gridIndex];

            for (size_t faceIndex : cellFaceIndices)
            {
                if (faceIndex >= m_faceGridVisitMarks.size())
                {
                    continue;
                }

                if (m_faceGridVisitMarks[faceIndex] == m_faceGridVisitGeneration)
                {
                    continue;
                }

                m_faceGridVisitMarks[faceIndex] = m_faceGridVisitGeneration;
                faceIndices.push_back(faceIndex);
            }
        }
    }
}

const OutdoorFaceGeometryData *OutdoorMovementController::findFaceGeometry(size_t bModelIndex, size_t faceIndex) const
{
    const uint64_t faceId =
        (static_cast<uint64_t>(bModelIndex) << 32) | static_cast<uint32_t>(faceIndex);
    const auto iterator = m_faceIndexById.find(faceId);

    if (iterator == m_faceIndexById.end() || iterator->second >= m_faces.size())
    {
        return nullptr;
    }

    return &m_faces[iterator->second];
}

void OutdoorMovementController::setFaceAttributes(size_t bModelIndex, size_t faceIndex, uint32_t attributes)
{
    const uint64_t faceId =
        (static_cast<uint64_t>(bModelIndex) << 32) | static_cast<uint32_t>(faceIndex);
    const auto iterator = m_faceIndexById.find(faceId);

    if (iterator == m_faceIndexById.end() || iterator->second >= m_faces.size())
    {
        return;
    }

    m_faces[iterator->second].attributes = attributes;
}

void OutdoorMovementController::updateFaceGeometries(const std::vector<OutdoorFaceGeometryData> &geometries)
{
    bool changedAny = false;
    bool spatialIndexNeedsRebuild = false;

    for (const OutdoorFaceGeometryData &geometry : geometries)
    {
        const uint64_t faceId =
            (static_cast<uint64_t>(geometry.bModelIndex) << 32) | static_cast<uint32_t>(geometry.faceIndex);
        const auto iterator = m_faceIndexById.find(faceId);

        if (iterator == m_faceIndexById.end() || iterator->second >= m_faces.size())
        {
            continue;
        }

        spatialIndexNeedsRebuild = spatialIndexNeedsRebuild
            || !outdoorFaceOccupiesSameGridCells(
                m_faces[iterator->second],
                geometry,
                m_faceGridMinX,
                m_faceGridMinY,
                m_faceGridWidth,
                m_faceGridHeight,
                FaceGridCellSize);
        m_faces[iterator->second] = geometry;
        changedAny = true;
    }

    if (changedAny && spatialIndexNeedsRebuild)
    {
        buildFaceSpatialIndex();
    }
}

void OutdoorMovementController::buildDecorationColliderCache(
    const std::optional<OutdoorDecorationCollisionSet> &outdoorDecorationCollisionSet)
{
    m_decorationColliders.clear();

    if (!outdoorDecorationCollisionSet)
    {
        return;
    }

    m_decorationColliders.reserve(outdoorDecorationCollisionSet->colliders.size());

    for (const OutdoorDecorationCollision &collision : outdoorDecorationCollisionSet->colliders)
    {
        m_decorationColliders.push_back(collision);
    }
}

void OutdoorMovementController::buildActorColliderCache(
    const std::optional<OutdoorActorCollisionSet> &outdoorActorCollisionSet)
{
    m_actorColliders.clear();

    if (!outdoorActorCollisionSet)
    {
        return;
    }

    m_actorColliders.reserve(outdoorActorCollisionSet->colliders.size());

    for (const OutdoorActorCollision &collision : outdoorActorCollisionSet->colliders)
    {
        m_actorColliders.push_back(collision);
    }
}

void OutdoorMovementController::buildSpriteObjectColliderCache(
    const std::optional<OutdoorSpriteObjectCollisionSet> &outdoorSpriteObjectSet)
{
    m_spriteObjectColliders.clear();
    m_spriteObjectGridCells.clear();
    m_spriteObjectGridMinX = 0.0f;
    m_spriteObjectGridMinY = 0.0f;
    m_spriteObjectGridWidth = 0;
    m_spriteObjectGridHeight = 0;

    if (!outdoorSpriteObjectSet)
    {
        return;
    }

    m_spriteObjectColliders.reserve(outdoorSpriteObjectSet->colliders.size());

    for (const OutdoorSpriteObjectCollision &collision : outdoorSpriteObjectSet->colliders)
    {
        m_spriteObjectColliders.push_back(collision);
    }

    if (m_spriteObjectColliders.empty())
    {
        return;
    }

    float minX = std::numeric_limits<float>::max();
    float minY = std::numeric_limits<float>::max();
    float maxX = std::numeric_limits<float>::lowest();
    float maxY = std::numeric_limits<float>::lowest();

    for (const OutdoorSpriteObjectCollision &collision : m_spriteObjectColliders)
    {
        minX = std::min(minX, static_cast<float>(collision.worldX));
        minY = std::min(minY, static_cast<float>(collision.worldY));
        maxX = std::max(maxX, static_cast<float>(collision.worldX));
        maxY = std::max(maxY, static_cast<float>(collision.worldY));
    }

    m_spriteObjectGridMinX = minX;
    m_spriteObjectGridMinY = minY;
    m_spriteObjectGridWidth = static_cast<size_t>(std::floor((maxX - minX) / FaceGridCellSize)) + 1;
    m_spriteObjectGridHeight = static_cast<size_t>(std::floor((maxY - minY) / FaceGridCellSize)) + 1;
    m_spriteObjectGridCells.assign(m_spriteObjectGridWidth * m_spriteObjectGridHeight, {});

    for (size_t objectIndex = 0; objectIndex < m_spriteObjectColliders.size(); ++objectIndex)
    {
        const OutdoorSpriteObjectCollision &collision = m_spriteObjectColliders[objectIndex];
        const size_t cellX = std::min(
            static_cast<size_t>(std::max(
                0.0f,
                std::floor((static_cast<float>(collision.worldX) - minX) / FaceGridCellSize))),
            m_spriteObjectGridWidth - 1);
        const size_t cellY = std::min(
            static_cast<size_t>(std::max(
                0.0f,
                std::floor((static_cast<float>(collision.worldY) - minY) / FaceGridCellSize))),
            m_spriteObjectGridHeight - 1);
        m_spriteObjectGridCells[cellY * m_spriteObjectGridWidth + cellX].push_back(objectIndex);
    }
}

void OutdoorMovementController::collectSpriteObjectCandidates(
    float minX,
    float minY,
    float maxX,
    float maxY,
    std::vector<size_t> &indices) const
{
    indices.clear();

    if (m_spriteObjectGridCells.empty() || m_spriteObjectGridWidth == 0 || m_spriteObjectGridHeight == 0)
    {
        return;
    }

    const int startCellX = std::clamp(
        static_cast<int>(std::floor((minX - m_spriteObjectGridMinX) / FaceGridCellSize)),
        0,
        static_cast<int>(m_spriteObjectGridWidth) - 1);
    const int endCellX = std::clamp(
        static_cast<int>(std::floor((maxX - m_spriteObjectGridMinX) / FaceGridCellSize)),
        0,
        static_cast<int>(m_spriteObjectGridWidth) - 1);
    const int startCellY = std::clamp(
        static_cast<int>(std::floor((minY - m_spriteObjectGridMinY) / FaceGridCellSize)),
        0,
        static_cast<int>(m_spriteObjectGridHeight) - 1);
    const int endCellY = std::clamp(
        static_cast<int>(std::floor((maxY - m_spriteObjectGridMinY) / FaceGridCellSize)),
        0,
        static_cast<int>(m_spriteObjectGridHeight) - 1);

    for (int cellY = startCellY; cellY <= endCellY; ++cellY)
    {
        for (int cellX = startCellX; cellX <= endCellX; ++cellX)
        {
            const std::vector<size_t> &cell =
                m_spriteObjectGridCells[static_cast<size_t>(cellY) * m_spriteObjectGridWidth
                    + static_cast<size_t>(cellX)];
            indices.insert(indices.end(), cell.begin(), cell.end());
        }
    }
}
}
