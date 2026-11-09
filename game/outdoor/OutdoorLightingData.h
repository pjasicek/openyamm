#pragma once

#include <array>
#include <cstdint>
#include <functional>
#include <optional>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
struct OutdoorMapData;

struct OutdoorLightmapAtlasPage
{
    uint32_t width = 0;
    uint32_t height = 0;
    std::vector<uint32_t> pixelsBgra;
};

struct OutdoorBModelLightingVertex
{
    float u = 0.5f;
    float v = 0.5f;
    uint32_t staticColorAbgr = 0xffffffff;
};

struct OutdoorBModelFaceLighting
{
    uint16_t atlasPageIndex = 0xffff;
    bool hasLightmap = false;
    std::vector<OutdoorBModelLightingVertex> vertices;
};

enum class OutdoorAuthoredLightType : uint32_t
{
    Point = 0,
    Directional = 1,
};

struct OutdoorAuthoredLight
{
    uint32_t sourceObjectIndex = 0;
    OutdoorAuthoredLightType type = OutdoorAuthoredLightType::Point;
    std::array<float, 3> position = {};
    float radius = 0.0f;
    uint32_t effectiveColorAbgr = 0xffffffff;
    uint32_t flags = 0;
    std::array<float, 4> sourceRotationLt = {};
    float fovDegrees = 90.0f;
    float brightnessScale = 1.0f;
    float objectBrightnessScale = 1.0f;
    uint32_t sourceColorAbgr = 0xffffffff;
    uint32_t lightGroupCrc32 = 0;

    bool lightsObjects() const;
    bool lightsFastObjects() const;
    bool staticObjectLightEligible() const;
    bool globalObjectLight() const;
};

struct OutdoorLightingData
{
    uint32_t formatVersion = 0;
    uint64_t geometryHash = 0;
    uint32_t ambientColorAbgr = 0xffffffff;
    std::vector<OutdoorLightmapAtlasPage> atlasPages;
    // v5: one direct-only sun page per sun/sky pair. Keep it compressed until a mesh-shadow receiver needs it.
    std::vector<std::vector<uint8_t>> directSunPagesRle;
    // The lamps of the bake, from its <map>.lamps beside it (OutdoorLightingDataLoader::loadLamps; none without
    // one): the lights of the decorations that never change, summed for the surfaces so that terrain and buildings
    // take them from their lightmaps instead of looping over them as dynamic lights.
    // One page per sun/sky pair laid over that pair (the same lightmap coordinates, in no more texels: the light is
    // smooth), or none (width 0) where no lamp reaches. light: their summed undirected light (BGRM, as the sun
    // pages); direction: toward the lamp that shows in a surface there (xyz * 0.5 + 0.5 in rgb) and the share of
    // the light that comes from about that way (a). Compressed until the pages are drawn.
    struct LocalLightPage
    {
        uint32_t width = 0;
        uint32_t height = 0;
        std::vector<uint8_t> lightRle;
        std::vector<uint8_t> directionRle;
    };
    std::vector<LocalLightPage> localLightPages;
    // A decoration light that never changes, baked into localLightPages at its steady strength. light: what it adds
    // to a surface at its centre, falling off as (1 - d^2 / r^2)^2.
    struct BakedLamp
    {
        uint32_t decorationEntity = 0;
        std::array<float, 3> position = {};
        float radius = 0.0f;
        std::array<float, 3> light = {};
    };
    std::vector<BakedLamp> bakedLamps;
    // Their mean radius: how far beyond a light's centre its light reached while the lamps were dynamic lights
    // fading out with distance.
    float bakedLampRadius = 0.0f;
    std::vector<std::vector<OutdoorBModelFaceLighting>> facesByBModel;
    std::vector<OutdoorAuthoredLight> authoredLights;
    bool bakedSourcePages = false;
    uint32_t terrainPageIndex = 0;
    std::array<float, 4> terrainBounds = {};
    // v4: direction toward the baked sun and white Lambertian response at normal incidence (E / pi).
    std::array<float, 3> sunDirection = {};
    std::array<float, 3> sunDirectResponse = {};
    struct Dependency
    {
        std::string path;
        uint64_t hash = 0;
    };
    struct Probe
    {
        std::array<float, 3> position = {};
        std::array<float, 3> sun = {};
        std::array<float, 3> sky = {};
        std::array<float, 3> sunIndirect = {};
        float sunVisibility = 0.0f;
    };
    std::vector<Dependency> dependencies;
    std::vector<Probe> probes;
    std::unordered_map<uint64_t, std::vector<uint32_t>> probesByCell;
    // The land-shade states of the bake (D-241), from its <map>.landshade beside it (loadLandShade; none without one).
    // The base pages and probes are baked with every face that stands at load; a state is the terrain pages and probes
    // baked again with the faces of one or more hide groups (the cogs one run of the map's script hides together) left
    // out, over a rectangle of the terrain page. While all faces of a state's groups are hidden it lies over the base.
    struct LandShadeGroup
    {
        // Flattened face indices (the map delta's order) of the group's faces that stand at load.
        std::vector<uint32_t> faceIds;
    };
    struct LandShadeState
    {
        std::vector<uint32_t> groups;
        uint32_t x = 0;
        uint32_t y = 0;
        uint32_t width = 0;
        uint32_t height = 0;
        // The terrain sun, sky and direct-sun texels of the rectangle (the bake's BGRM run-length coding).
        std::vector<uint8_t> sunRle;
        std::vector<uint8_t> skyRle;
        std::vector<uint8_t> directRle;
        std::vector<std::pair<uint32_t, Probe>> probes;
    };
    std::vector<LandShadeGroup> landShadeGroups;
    std::vector<LandShadeState> landShadeStates;
    // What the states lie over: the base terrain sun and sky pages (atlasPages lets go of its pixels once they are
    // drawn) and the base values of every probe a state swaps.
    std::vector<uint32_t> landShadeBaseSun;
    std::vector<uint32_t> landShadeBaseSky;
    std::vector<std::pair<uint32_t, Probe>> landShadeBaseProbes;
    // The states laid over the base now, and a count of their changes (the renderer re-creates the pages on a change).
    std::vector<uint32_t> landShadeSelection;
    uint32_t landShadeRevision = 0;
    // Probes that see neither sky nor sun (indexProbes leaves them out of probesByCell): inside a building, or in a
    // walkable enclosed space such as a cave.
    std::unordered_map<uint64_t, std::vector<uint32_t>> enclosedProbesByCell;
    // The sky light an open point receives (brightest channel, linear): the 90th percentile of the terrain sky page,
    // which is mostly open ground and water. Shaders measure a point's cover against it (bakedFogCoverShade); 0 when
    // the bake has no sky page.
    float openSkyIrradiance = 0.0f;

    bool hasBakedSources() const
    {
        return bakedSourcePages;
    }
    void indexProbes();
    // Lays the states of the applied groups (one flag per landShadeGroups entry) over the base: of the states whose
    // groups are all applied, those no other such state contains. Swaps their probes at once; the terrain pages follow
    // through composeLandShadePages. True when the selection changed.
    bool selectLandShade(const std::vector<bool> &appliedGroups);
    // The terrain sun, sky and direct-sun pages of the selection: the base with the selected states' rectangles. The
    // direct page stays empty for a bake without direct-sun pages. False for a bake without land-shade states.
    bool composeLandShadePages(std::vector<uint32_t> &sun, std::vector<uint32_t> &sky,
        std::vector<uint32_t> &direct) const;
    // True when the probe nearest to a point is an enclosed one: the point is in a closed space (a cave) whose own
    // probes sampleProbe skips, so the open probes it would use instead say nothing about the light there.
    bool nearestProbeEnclosed(const std::array<float, 3> &position) const;
    void measureOpenSky();
    std::vector<uint32_t> decodeDirectSunPage(uint32_t sunPageIndex) const;
    // The two layers of a pair's local light page, each empty without one.
    bool decodeLocalLightPage(uint32_t sunPageIndex, std::vector<uint32_t> &light,
        std::vector<uint32_t> &direction) const;
    std::optional<Probe> sampleProbe(
        const std::array<float, 3> &position,
        const std::function<bool(const std::array<float, 3> &)> &visible) const;
};

uint64_t outdoorLightingContentHash(const std::vector<uint8_t> &bytes);

void scaleOutdoorLightingBrightness(OutdoorLightingData &lightingData, float brightnessScale);

class OutdoorLightingDataLoader
{
public:
    std::optional<OutdoorLightingData> loadFromBytes(
        const std::vector<uint8_t> &lightingBytes,
        const std::vector<uint8_t> &geometryBytes,
        const OutdoorMapData &outdoorMapData,
        std::string &errorMessage) const;
    // Adds a bake's lamps (the bytes of its <map>.lamps, tools/lighting/baked_outdoors/FORMAT.md) to its lighting
    // data, lightingByteCount bytes long. False with an error, and no lamps, for a file that is invalid or was baked
    // for other lighting (the lamps are then dynamic lights like any other).
    bool loadLamps(
        const std::vector<uint8_t> &lampBytes,
        size_t lightingByteCount,
        OutdoorLightingData &lightingData,
        std::string &errorMessage) const;
    // Adds a bake's land-shade states (the bytes of its <map>.landshade, tools/lighting/baked_outdoors/FORMAT.md) to
    // its lighting data, read from lightingBytes. False with an error, and no states, for a file that is invalid or was
    // baked for other lighting (the land then keeps the base shade).
    bool loadLandShade(
        const std::vector<uint8_t> &landShadeBytes,
        const std::vector<uint8_t> &lightingBytes,
        OutdoorLightingData &lightingData,
        std::string &errorMessage) const;
};
}
