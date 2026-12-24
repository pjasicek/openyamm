#include "game/maps/MapBackFaceCulling.h"

#include "game/FaceEnums.h"
#include "game/indoor/IndoorMapData.h"
#include "game/outdoor/OutdoorGeometryUtils.h"
#include "game/outdoor/OutdoorMapData.h"

namespace OpenYAMM::Game
{
std::vector<BackFaceCullingFace> backFaceCullingFaces(const OutdoorMapData &map)
{
    std::vector<BackFaceCullingFace> faces;
    for (const OutdoorBModel &bmodel : map.bmodels)
    {
        for (const OutdoorBModelFace &face : bmodel.faces)
        {
            BackFaceCullingFace cullingFace;
            cullingFace.eligible = !face.translucent && !hasFaceAttribute(face.attributes, FaceAttribute::IsPortal)
                && !face.textureName.empty();
            cullingFace.storedNormal = std::array<float, 3>{
                float(face.planeNormalX), float(face.planeNormalY), float(face.planeNormalZ)};
            if (!hasFaceAttribute(face.attributes, FaceAttribute::Invisible))
            {
                for (uint16_t index : face.vertexIndices)
                {
                    if (index >= bmodel.vertices.size())
                    {
                        cullingFace.points.clear();
                        break;
                    }
                    const bx::Vec3 point = outdoorBModelVertexToWorld(bmodel.vertices[index]);
                    cullingFace.points.push_back({point.x, point.y, point.z});
                }
            }
            faces.push_back(std::move(cullingFace));
        }
    }
    return faces;
}

std::vector<BackFaceCullingFace> backFaceCullingFaces(const IndoorMapData &map)
{
    std::vector<BackFaceCullingFace> faces;
    faces.reserve(map.faces.size());
    for (size_t faceIndex = 0; faceIndex < map.faces.size(); ++faceIndex)
    {
        const IndoorFace &face = map.faces[faceIndex];
        BackFaceCullingFace cullingFace;
        cullingFace.eligible = !face.isPortal && !face.textureName.empty()
            && findIndoorFaceTranslucency(map, faceIndex) == nullptr;
        if (face.planeNormal)
        {
            const std::array<int32_t, 3> &normal = *face.planeNormal;
            cullingFace.storedNormal = std::array<float, 3>{float(normal[0]), float(normal[1]), float(normal[2])};
        }
        if (!hasFaceAttribute(face.attributes, FaceAttribute::Invisible) && !face.decorationCollision)
        {
            for (uint16_t index : face.vertexIndices)
            {
                if (index >= map.vertices.size())
                {
                    cullingFace.points.clear();
                    break;
                }
                const IndoorVertex &vertex = map.vertices[index];
                cullingFace.points.push_back({float(vertex.x), float(vertex.y), float(vertex.z)});
            }
        }
        faces.push_back(std::move(cullingFace));
    }
    return faces;
}

void applyBackFaceCulling(OutdoorMapData &map, BackFaceCulling mode)
{
    const std::vector<uint8_t> culled = backCulledFaces(mode, backFaceCullingFaces(map), OutdoorSlabThickness);
    size_t faceId = 0;
    for (OutdoorBModel &bmodel : map.bmodels)
    {
        for (OutdoorBModelFace &face : bmodel.faces)
        {
            face.backCulled = culled[faceId++] != 0;
        }
    }
}

void applyBackFaceCulling(IndoorMapData &map, BackFaceCulling mode)
{
    const std::vector<uint8_t> culled = backCulledFaces(mode, backFaceCullingFaces(map));
    for (size_t faceIndex = 0; faceIndex < map.faces.size(); ++faceIndex)
    {
        map.faces[faceIndex].backCulled = culled[faceIndex] != 0;
    }
}
}
