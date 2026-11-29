#include "core/ContactFaces.h"
#include "core/Coplanar.h"

#include "engine/render/CookedTextureHeader.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <map>
#include <optional>
#include <span>

namespace OpenYAMM::Studio
{
namespace
{
using Point3 = std::array<double, 3>;

struct PlaneFace
{
    size_t node = 0;
    size_t face = 0;
    Point3 normal = {};
    double offset = 0.0;
    double area = 0.0;
    Point3 low = {};
    Point3 high = {};
    std::vector<Point3> points;
    bool convex = true;
    bool cover = false;
    bool candidate = false;
};

std::string lowerText(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(), [](unsigned char letter)
    {
        return static_cast<char>(std::tolower(letter));
    });
    return text;
}

double dotOf(const Point3 &a, const Point3 &b)
{
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}

// Every corner of `face` within a unit of the plane of `of`.
bool onPlaneOf(const PlaneFace &face, const PlaneFace &of)
{
    return std::all_of(face.points.begin(), face.points.end(), [&of](const Point3 &point)
    {
        return std::abs(dotOf(of.normal, point) - of.offset) <= CoplanarPlaneDistance;
    });
}

std::array<long long, 3> normalKey(const Point3 &normal)
{
    return {std::llround(normal[0] * 300.0), std::llround(normal[1] * 300.0), std::llround(normal[2] * 300.0)};
}

// The cooked texture's alpha use (CookedTexture.cpp writes the header as 64-bit fields, its alpha use the
// thirteenth): nothing when the bytes are not a cooked texture of the current version.
std::optional<bool> cookedShowsThrough(const std::filesystem::path &path)
{
    std::ifstream stream(path, std::ios::binary);
    std::array<uint8_t, Engine::CookedTextureHeaderBytes> header = {};

    if (!stream || !stream.read(reinterpret_cast<char *>(header.data()), header.size()))
    {
        return std::nullopt;
    }

    if (!Engine::readCookedTextureSize(std::span<const uint8_t>(header.data(), header.size())))
    {
        return std::nullopt;
    }

    uint64_t alphaUse = 0;
    std::memcpy(&alphaUse, header.data() + 12 * sizeof(uint64_t), sizeof(alphaUse));
    return alphaUse != 0;
}

// A PNG with an alpha channel (grey or colour with alpha) or a transparent colour (a tRNS chunk before its pixels).
std::optional<bool> pngShowsThrough(const std::filesystem::path &path)
{
    std::ifstream stream(path, std::ios::binary);
    std::array<uint8_t, 8> signature = {};

    if (!stream || !stream.read(reinterpret_cast<char *>(signature.data()), signature.size())
        || signature != std::array<uint8_t, 8>{0x89, 'P', 'N', 'G', 0x0d, 0x0a, 0x1a, 0x0a})
    {
        return std::nullopt;
    }

    for (int chunk = 0; chunk < 64; ++chunk)
    {
        std::array<uint8_t, 8> head = {};

        if (!stream.read(reinterpret_cast<char *>(head.data()), head.size()))
        {
            return false;
        }

        const uint32_t length = uint32_t(head[0]) << 24 | uint32_t(head[1]) << 16 | uint32_t(head[2]) << 8 | head[3];
        const std::string type(reinterpret_cast<const char *>(head.data() + 4), 4);

        if (type == "IHDR")
        {
            std::array<uint8_t, 13> data = {};

            if (length != data.size() || !stream.read(reinterpret_cast<char *>(data.data()), data.size()))
            {
                return std::nullopt;
            }

            if (data[9] == 4 || data[9] == 6)
            {
                return true;
            }

            stream.seekg(4, std::ios::cur);
            continue;
        }

        if (type == "tRNS")
        {
            return true;
        }

        if (type == "IDAT" || type == "IEND")
        {
            return false;
        }

        stream.seekg(static_cast<std::streamoff>(length) + 4, std::ios::cur);
    }

    return false;
}
}

ContactFaceDrop dropCoveredContactFaces(
    std::vector<GlbNode> &nodes,
    const Editor::EditorIndoorGeometryMetadata &metadata,
    const std::function<bool(const std::string &)> &showsThrough)
{
    ContactFaceDrop dropped;
    std::set<std::string> moving;
    std::set<std::string> portals;
    std::map<std::string, std::set<std::string>> flags;
    std::map<std::string, int> cogs;

    for (const Editor::EditorIndoorGeometryMechanismMetadata &mechanism : metadata.mechanisms)
    {
        moving.insert(mechanism.sourceNodeNames.begin(), mechanism.sourceNodeNames.end());
    }

    for (const Editor::EditorIndoorGeometryPortalMetadata &portal : metadata.portals)
    {
        portals.insert(portal.sourceNodeName);
    }

    for (const Editor::EditorIndoorGeometrySurfaceMetadata &surface : metadata.surfaces)
    {
        flags[surface.sourceNodeName].insert(surface.flags.begin(), surface.flags.end());
        cogs[surface.sourceNodeName] = std::max(cogs[surface.sourceNodeName], int(surface.cogNumber));
    }

    std::vector<PlaneFace> faces;
    std::map<std::array<long long, 3>, std::vector<size_t>> byNormal;

    for (size_t nodeIndex = 0; nodeIndex < nodes.size(); ++nodeIndex)
    {
        const GlbNode &node = nodes[nodeIndex];
        const std::set<std::string> &nodeFlags = flags[node.name];

        // Portals and faces that are not drawn are neither dropped nor covers.
        if (portals.contains(node.name) || node.name.rfind("PORTAL_", 0) == 0 || nodeFlags.contains("invisible"))
        {
            continue;
        }

        const bool steady = !moving.contains(node.name) && node.name.rfind("MECH_", 0) != 0
            && !nodeFlags.contains("untouchable") && cogs[node.name] == 0;
        const bool liquidNode = nodeFlags.contains("water") || nodeFlags.contains("lava");

        for (size_t faceIndex = 0; faceIndex < node.faces.size(); ++faceIndex)
        {
            const GlbFace &glbFace = node.faces[faceIndex];

            if (glbFace.positions.size() < 3)
            {
                continue;
            }

            PlaneFace face;
            face.node = nodeIndex;
            face.face = faceIndex;
            Point3 normal = {};

            for (const std::array<float, 3> &position : glbFace.positions)
            {
                face.points.push_back({double(position[0]), double(position[1]), double(position[2])});
            }

            for (size_t index = 0; index < face.points.size(); ++index)
            {
                const Point3 &current = face.points[index];
                const Point3 &next = face.points[(index + 1) % face.points.size()];
                normal[0] += (current[1] - next[1]) * (current[2] + next[2]);
                normal[1] += (current[2] - next[2]) * (current[0] + next[0]);
                normal[2] += (current[0] - next[0]) * (current[1] + next[1]);
            }

            const double length = std::sqrt(dotOf(normal, normal));

            if (length < 1.0e-6)
            {
                continue;
            }

            face.area = length / 2.0;
            face.low = face.points[0];
            face.high = face.points[0];

            for (int axis = 0; axis < 3; ++axis)
            {
                face.normal[axis] = normal[axis] / length;
            }

            for (const Point3 &point : face.points)
            {
                face.offset += dotOf(face.normal, point) / double(face.points.size());

                for (int axis = 0; axis < 3; ++axis)
                {
                    face.low[axis] = std::min(face.low[axis], point[axis]);
                    face.high[axis] = std::max(face.high[axis], point[axis]);
                }
            }

            face.convex = projectedPolygonConvex(face.points, face.normal);
            face.candidate = glbFace.solidContact && steady;
            face.cover = steady && !liquidNode && glbFace.attributes == 0 && !glbFace.translucency
                && !showsThrough(lowerText(glbFace.material));
            byNormal[normalKey(face.normal)].push_back(faces.size());
            faces.push_back(std::move(face));
        }
    }

    std::vector<std::vector<bool>> drop(nodes.size());

    for (size_t nodeIndex = 0; nodeIndex < nodes.size(); ++nodeIndex)
    {
        drop[nodeIndex].assign(nodes[nodeIndex].faces.size(), false);
    }

    for (size_t index = 0; index < faces.size(); ++index)
    {
        const PlaneFace &face = faces[index];

        if (!face.candidate)
        {
            continue;
        }

        const Point3 opposite = {-face.normal[0], -face.normal[1], -face.normal[2]};
        const std::map<std::array<long long, 3>, std::vector<size_t>>::const_iterator group =
            byNormal.find(normalKey(opposite));

        if (group == byNormal.end())
        {
            continue;
        }

        double covered = 0.0;

        for (const size_t other : group->second)
        {
            const PlaneFace &cover = faces[other];
            bool apart = false;

            for (int axis = 0; axis < 3; ++axis)
            {
                apart = apart || cover.high[axis] < face.low[axis] - CoplanarPlaneDistance
                    || face.high[axis] < cover.low[axis] - CoplanarPlaneDistance;
            }

            // (Two bent polygons: the clipping holds only against a convex one; such a pair is not counted.)
            if (other == index || !cover.cover || apart || dotOf(face.normal, cover.normal) > -CoplanarNormalAgreement
                || (!face.convex && !cover.convex) || !onPlaneOf(cover, face) || !onPlaneOf(face, cover))
            {
                continue;
            }

            covered += projectedOverlapArea(face.points, cover.points, face.normal);
        }

        if (covered >= face.area - std::max(1.0, 0.001 * face.area))
        {
            drop[face.node][face.face] = true;
        }
    }

    for (size_t nodeIndex = 0; nodeIndex < nodes.size(); ++nodeIndex)
    {
        std::vector<GlbFace> &nodeFaces = nodes[nodeIndex].faces;
        const std::vector<bool> &marks = drop[nodeIndex];

        if (std::find(marks.begin(), marks.end(), false) == marks.end())
        {
            continue;
        }

        std::vector<GlbFace> kept;

        for (size_t faceIndex = 0; faceIndex < nodeFaces.size(); ++faceIndex)
        {
            if (marks[faceIndex])
            {
                ++dropped.faces;
                continue;
            }

            kept.push_back(std::move(nodeFaces[faceIndex]));
        }

        nodeFaces = std::move(kept);
    }

    for (const PlaneFace &face : faces)
    {
        const std::vector<bool> &marks = drop[face.node];

        if (marks[face.face] && std::find(marks.begin(), marks.end(), false) != marks.end())
        {
            dropped.area += face.area;
        }
    }

    return dropped;
}

std::set<std::string> seeThroughTexturesIn(
    const std::vector<std::filesystem::path> &roots,
    const std::set<std::string> &textures)
{
    std::vector<std::filesystem::path> worlds;

    for (const std::filesystem::path &root : roots)
    {
        std::error_code error;

        for (std::filesystem::directory_iterator world(root / "worlds", error), end; !error && world != end;
             world.increment(error))
        {
            worlds.push_back(world->path());
        }
    }

    std::set<std::string> found;

    for (const std::string &texture : textures)
    {
        bool cooked = false;
        bool through = false;

        for (const std::filesystem::path &world : worlds)
        {
            const std::optional<bool> cookedAlpha = cookedShowsThrough(world / "textures_x4" / (texture + ".oytex"));
            cooked = cooked || cookedAlpha.has_value();
            through = through || cookedAlpha.value_or(false);
        }

        for (size_t index = 0; !cooked && !through && index < worlds.size(); ++index)
        {
            through = pngShowsThrough(worlds[index] / "textures_x2" / (texture + ".png")).value_or(false);
        }

        if (through)
        {
            found.insert(texture);
        }
    }

    return found;
}
}
