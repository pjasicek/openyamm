#include "doctest/doctest.h"

#include "game/outdoor/OutdoorLightingData.h"
#include "game/outdoor/OutdoorMapData.h"

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>

namespace
{
uint64_t fnv1a64(const std::vector<uint8_t> &bytes)
{
    uint64_t value = 14695981039346656037ULL;
    for (uint8_t byte : bytes)
    {
        value ^= byte;
        value *= 1099511628211ULL;
    }
    return value;
}

void appendU16(std::vector<uint8_t> &bytes, uint16_t value)
{
    bytes.push_back(static_cast<uint8_t>(value));
    bytes.push_back(static_cast<uint8_t>(value >> 8));
}

void appendU32(std::vector<uint8_t> &bytes, uint32_t value)
{
    appendU16(bytes, static_cast<uint16_t>(value));
    appendU16(bytes, static_cast<uint16_t>(value >> 16));
}

void appendU64(std::vector<uint8_t> &bytes, uint64_t value)
{
    appendU32(bytes, static_cast<uint32_t>(value));
    appendU32(bytes, static_cast<uint32_t>(value >> 32));
}

void appendFloat(std::vector<uint8_t> &bytes, float value)
{
    uint32_t bits = 0;
    std::memcpy(&bits, &value, sizeof(bits));
    appendU32(bytes, bits);
}

OpenYAMM::Game::OutdoorMapData makeMapData()
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.bmodels.resize(1);
    mapData.bmodels[0].faces.resize(1);
    mapData.bmodels[0].faces[0].vertexIndices = {0, 1, 2};
    return mapData;
}

std::vector<uint8_t> makeLightingBytes(const std::vector<uint8_t> &geometryBytes)
{
    constexpr uint32_t PageOffset = 96;
    constexpr uint32_t FaceOffset = 112;
    constexpr uint32_t VertexOffset = 136;
    constexpr uint32_t LightOffset = 172;
    constexpr uint32_t PixelOffset = 252;
    constexpr uint32_t FileSize = 257;
    const std::array<uint8_t, 8> magic = {'O', 'Y', 'M', 'L', 'I', 'T', '1', 0};
    std::vector<uint8_t> result(magic.begin(), magic.end());
    appendU32(result, 3);
    appendU32(result, 96);
    appendU64(result, fnv1a64(geometryBytes));
    appendU32(result, 1);
    appendU32(result, 1);
    appendU32(result, 1);
    appendU32(result, 1);
    appendU32(result, 3);
    appendU32(result, 1);
    appendU32(result, PageOffset);
    appendU32(result, FaceOffset);
    appendU32(result, VertexOffset);
    appendU32(result, LightOffset);
    appendU32(result, PixelOffset);
    appendU32(result, FileSize);
    appendU32(result, 0xff302010);
    result.resize(PageOffset, 0);

    appendU32(result, 1);
    appendU32(result, 1);
    appendU32(result, PixelOffset);
    appendU32(result, 5);

    appendU64(result, 0);
    appendU32(result, 0);
    appendU32(result, 0);
    appendU16(result, 0);
    appendU16(result, 1);
    appendU32(result, 0);

    for (size_t index = 0; index < 3; ++index)
    {
        appendFloat(result, 0.25f * static_cast<float>(index));
        appendFloat(result, 0.5f);
        appendU32(result, 0xffffffff);
    }

    appendU32(result, 42);
    appendU32(result, 1);
    appendFloat(result, 10.0f);
    appendFloat(result, 20.0f);
    appendFloat(result, 30.0f);
    appendFloat(result, 400.0f);
    appendU32(result, 0xff604020);
    appendU32(result, 0x23);
    for (size_t index = 0; index < 4; ++index)
    {
        appendFloat(result, index == 3 ? 1.0f : 0.0f);
    }
    appendFloat(result, 90.0f);
    appendFloat(result, 0.75f);
    appendFloat(result, 0.5f);
    appendU32(result, 0xffc08040);
    appendU32(result, 1234);
    appendU32(result, 0);
    appendU32(result, 0);
    appendU32(result, 0);
    result.push_back(0);
    appendU32(result, 0xffc0a080);
    return result;
}
}

TEST_CASE("outdoor lighting data loader validates atlas faces and authored lights")
{
    const std::vector<uint8_t> geometryBytes = {3, 1, 4, 1, 5};
    const OpenYAMM::Game::OutdoorMapData mapData = makeMapData();
    OpenYAMM::Game::OutdoorLightingDataLoader loader = {};
    std::string errorMessage;

    const std::optional<OpenYAMM::Game::OutdoorLightingData> lighting =
        loader.loadFromBytes(makeLightingBytes(geometryBytes), geometryBytes, mapData, errorMessage);

    REQUIRE_MESSAGE(lighting.has_value(), errorMessage);
    REQUIRE_EQ(lighting->atlasPages.size(), 1);
    CHECK_EQ(lighting->atlasPages[0].pixelsBgra[0], 0xffc0a080);
    REQUIRE_EQ(lighting->facesByBModel[0][0].vertices.size(), 3);
    CHECK(lighting->facesByBModel[0][0].hasLightmap);
    CHECK_EQ(lighting->facesByBModel[0][0].atlasPageIndex, 0);
    REQUIRE_EQ(lighting->authoredLights.size(), 1);
    CHECK_EQ(lighting->authoredLights[0].sourceObjectIndex, 42);
    CHECK(lighting->authoredLights[0].lightsObjects());
    CHECK(lighting->authoredLights[0].lightsFastObjects());
    CHECK_FALSE(lighting->authoredLights[0].staticObjectLightEligible());
    CHECK(lighting->authoredLights[0].globalObjectLight());
}

TEST_CASE("outdoor lighting data loader rejects stale geometry")
{
    const std::vector<uint8_t> geometryBytes = {3, 1, 4, 1, 5};
    const OpenYAMM::Game::OutdoorMapData mapData = makeMapData();
    OpenYAMM::Game::OutdoorLightingDataLoader loader = {};
    std::string errorMessage;

    CHECK_FALSE(loader.loadFromBytes(makeLightingBytes(geometryBytes), {1}, mapData, errorMessage));
    CHECK(errorMessage.find("different geometry") != std::string::npos);
}

TEST_CASE("outdoor lighting brightness scaling raises lightmap and fallback RGB and preserves alpha")
{
    OpenYAMM::Game::OutdoorLightingData lighting = {};
    lighting.atlasPages.push_back({2, 1, {0xffc0a080, 0x80f0e0d0}});
    lighting.facesByBModel.resize(1);
    lighting.facesByBModel[0].resize(2);
    lighting.facesByBModel[0][0].hasLightmap = false;
    lighting.facesByBModel[0][0].vertices.push_back({0.5f, 0.5f, 0xff806040});
    lighting.facesByBModel[0][1].hasLightmap = true;
    lighting.facesByBModel[0][1].vertices.push_back({0.5f, 0.5f, 0xff604020});

    OpenYAMM::Game::scaleOutdoorLightingBrightness(lighting, 1.25f);

    REQUIRE_EQ(lighting.atlasPages.size(), 1);
    REQUIRE_EQ(lighting.atlasPages[0].pixelsBgra.size(), 2);
    CHECK_EQ(lighting.atlasPages[0].pixelsBgra[0], 0xfff0c8a0);
    CHECK_EQ(lighting.atlasPages[0].pixelsBgra[1], 0x80ffffff);
    REQUIRE_EQ(lighting.facesByBModel[0][0].vertices.size(), 1);
    CHECK_EQ(lighting.facesByBModel[0][0].vertices[0].staticColorAbgr, 0xffa07850);
    REQUIRE_EQ(lighting.facesByBModel[0][1].vertices.size(), 1);
    CHECK_EQ(lighting.facesByBModel[0][1].vertices[0].staticColorAbgr, 0xff604020);
}

namespace
{
void setU32(std::vector<uint8_t> &bytes, size_t offset, uint32_t value)
{
    for (size_t index = 0; index < 4; ++index)
    {
        bytes[offset + index] = uint8_t(value >> (index * 8));
    }
}

std::vector<uint8_t> makeBakedLightingBytes(const std::vector<uint8_t> &geometry)
{
    std::vector<uint8_t> bytes = makeLightingBytes(geometry);
    // Add a second page record, preserving the original face and light payload.
    bytes.insert(bytes.begin() + 112, 16, 0);
    setU32(bytes, 8, 3);
    setU32(bytes, 32, 2);
    for (size_t offset : {52, 56, 60, 64})
    {
        const uint32_t old = bytes[offset] | (uint32_t(bytes[offset + 1]) << 8);
        setU32(bytes, offset, old + 16);
    }
    setU32(bytes, 104, 268);
    setU32(bytes, 112, 1);
    setU32(bytes, 116, 1);
    setU32(bytes, 120, 273);
    setU32(bytes, 124, 5);
    bytes.push_back(0);
    appendU32(bytes, 0x40ffffff);
    setU32(bytes, 76, 1);
    std::vector<uint8_t> bounds;
    for (float value : {-32768.0f, 32768.0f, 65024.0f, -65024.0f})
    {
        appendFloat(bounds, value);
    }
    std::copy(bounds.begin(), bounds.end(), bytes.begin() + 80);
    appendU32(bytes, 0);
    appendU32(bytes, 1);
    const std::string path = "worlds/mm6/maps/fixture.odm";
    appendU32(bytes, uint32_t(path.size()));
    appendU64(bytes, fnv1a64(geometry));
    bytes.insert(bytes.end(), path.begin(), path.end());
    setU32(bytes, 68, uint32_t(bytes.size()));
    return bytes;
}

}

TEST_CASE("outdoor lighting v3 accepts separate source pages and validates the extension")
{
    const std::vector<uint8_t> geometry = {1, 2, 3};
    const OpenYAMM::Game::OutdoorMapData mapData = makeMapData();
    OpenYAMM::Game::OutdoorLightingDataLoader loader;
    std::string error;
    std::vector<uint8_t> bytes = makeBakedLightingBytes(geometry);
    const std::optional<OpenYAMM::Game::OutdoorLightingData> data =
        loader.loadFromBytes(bytes, geometry, mapData, error);
    REQUIRE_MESSAGE(data, error);
    CHECK(data->hasBakedSources());
    CHECK(data->atlasPages.size() == 2);
    CHECK(data->terrainBounds[3] == -65024.0f);
    REQUIRE(data->dependencies.size() == 1);
    CHECK(data->dependencies.front().hash == OpenYAMM::Game::outdoorLightingContentHash(geometry));

    SUBCASE("legacy brightness scaling cannot corrupt RGBM encoding")
    {
        OpenYAMM::Game::OutdoorLightingData scaled = *data;
        OpenYAMM::Game::scaleOutdoorLightingBrightness(scaled, 2.0f);
        CHECK(scaled.atlasPages[0].pixelsBgra == data->atlasPages[0].pixelsBgra);
        CHECK(scaled.atlasPages[1].pixelsBgra == data->atlasPages[1].pixelsBgra);
    }
    SUBCASE("dependency paths cannot escape a package")
    {
        const std::string original = "worlds/mm6/maps/fixture.odm";
        const auto found = std::search(bytes.begin(), bytes.end(), original.begin(), original.end());
        REQUIRE(found != bytes.end());
        *(found + 7) = '.';
        *(found + 8) = '.';
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("probe payloads reject negative illumination")
    {
        std::vector<uint8_t> probe;
        for (float value : {0.0f, 0.0f, 128.0f, -1.0f, 0.0f, 0.0f, 0.2f, 0.2f, 0.2f})
        {
            appendFloat(probe, value);
        }
        setU32(bytes, 278, 1);
        bytes.insert(bytes.begin() + 286, probe.begin(), probe.end());
        setU32(bytes, 68, uint32_t(bytes.size()));
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
        CHECK(error.find("RGBM4") != std::string::npos);
    }
    SUBCASE("unknown format flags are rejected")
    {
        setU32(bytes, 76, 2);
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("truncated extension is rejected")
    {
        bytes.pop_back();
        setU32(bytes, 68, uint32_t(bytes.size()));
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("mismatched paired dimensions are rejected")
    {
        setU32(bytes, 112, 2);
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("unexpected trailing payload is rejected")
    {
        bytes.push_back(0);
        setU32(bytes, 68, uint32_t(bytes.size()));
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("invalid floating point bounds are rejected")
    {
        setU32(bytes, 80, 0x7fc00000);
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
}

TEST_CASE("outdoor lighting v3 decodes strict compressed RGBM pages")
{
    const std::vector<uint8_t> geometry = {1, 2, 3};
    const OpenYAMM::Game::OutdoorMapData mapData = makeMapData();
    OpenYAMM::Game::OutdoorLightingDataLoader loader;
    std::string error;
    std::vector<uint8_t> bytes = makeBakedLightingBytes(geometry);

    const std::optional<OpenYAMM::Game::OutdoorLightingData> data =
        loader.loadFromBytes(bytes, geometry, mapData, error);
    REQUIRE_MESSAGE(data, error);
    CHECK(data->formatVersion == 3);
    REQUIRE(data->atlasPages.size() == 2);
    CHECK(data->atlasPages[0].pixelsBgra[0] == 0xffc0a080);
    CHECK(data->atlasPages[1].pixelsBgra[0] == 0x40ffffff);

    bytes[268] = 0x81;
    CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    CHECK(error.find("compression") != std::string::npos);
}

TEST_CASE("outdoor lighting rejects obsolete format versions")
{
    const std::vector<uint8_t> geometry = {1, 2, 3};
    const OpenYAMM::Game::OutdoorMapData mapData = makeMapData();
    OpenYAMM::Game::OutdoorLightingDataLoader loader;
    std::string error;
    std::vector<uint8_t> bytes = makeLightingBytes(geometry);

    for (uint32_t version : {1U, 2U})
    {
        setU32(bytes, 8, version);
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
        CHECK(error.find("unsupported") != std::string::npos);
    }
}

TEST_CASE("outdoor lighting probes interpolate visible neighbors without light leaking through walls")
{
    OpenYAMM::Game::OutdoorLightingData data;
    data.probes = {
        {{0, 0, 128}, {1, 0, 0}, {0.2f, 0.2f, 0.2f}, {0.1f, 0.0f, 0.0f}, 1.0f},
        {{128, 0, 128}, {0, 1, 0}, {0.4f, 0.4f, 0.4f}, {0.0f, 0.2f, 0.0f}, 0.0f},
    };
    data.indexProbes();
    const auto visible = [](const std::array<float, 3> &) { return true; };
    const std::optional<OpenYAMM::Game::OutdoorLightingData::Probe> mixed =
        data.sampleProbe({64, 0, 128}, visible);
    REQUIRE(mixed);
    CHECK(mixed->sun[0] == doctest::Approx(0.5));
    CHECK(mixed->sun[1] == doctest::Approx(0.5));
    CHECK(mixed->sunVisibility == doctest::Approx(0.5));
    CHECK(mixed->sunIndirect[0] == doctest::Approx(0.05));
    CHECK(mixed->sunIndirect[1] == doctest::Approx(0.1));
    const std::optional<OpenYAMM::Game::OutdoorLightingData::Probe> sheltered =
        data.sampleProbe({64, 0, 128}, [](const std::array<float, 3> &p) { return p[0] < 64; });
    REQUIRE(sheltered);
    CHECK(sheltered->sun[0] == doctest::Approx(1));
    CHECK(sheltered->sun[1] == doctest::Approx(0));
    CHECK(sheltered->sunVisibility == doctest::Approx(1.0));
    CHECK_FALSE(data.sampleProbe({64, 0, 128}, [](const std::array<float, 3> &) { return false; }));
    CHECK_FALSE(data.sampleProbe({10000, 0, 128}, visible));

    SUBCASE("four occluded neighbors do not hide a farther visible probe")
    {
        data.probes = {
            {{0, 0, 0}}, {{16, 0, 0}}, {{32, 0, 0}}, {{48, 0, 0}},
            {{64, 0, 384}, {1, 1, 1}, {0.35f, 0.35f, 0.35f}},
        };
        data.indexProbes();
        const std::optional<OpenYAMM::Game::OutdoorLightingData::Probe> aboveFloor =
            data.sampleProbe({32, 0, 128}, [](const std::array<float, 3> &p) { return p[2] > 128; });
        REQUIRE(aboveFloor);
        CHECK(aboveFloor->sun[0] == doctest::Approx(1));
        CHECK(aboveFloor->sky[0] == doctest::Approx(0.35));
    }

    SUBCASE("a probe baked inside a building does not darken a monster that sees it (OY-137)")
    {
        data.probes = {
            {{0, 0, 128}, {0, 0, 0}, {0.001f, 0.001f, 0.001f}, {0, 0, 0}, 0.0f},
            {{256, 0, 128}, {1, 1, 1}, {0.4f, 0.4f, 0.4f}, {0.1f, 0.1f, 0.1f}, 1.0f},
        };
        data.indexProbes();
        const std::optional<OpenYAMM::Game::OutdoorLightingData::Probe> lit = data.sampleProbe({16, 0, 128}, visible);
        REQUIRE(lit);
        CHECK(lit->sky[0] == doctest::Approx(0.4));
        CHECK(lit->sunVisibility == doctest::Approx(1.0));
    }
}

TEST_CASE("outdoor lighting v4 validates measured direct and indirect model sunlight")
{
    const std::vector<uint8_t> geometry = {1, 2, 3};
    const OpenYAMM::Game::OutdoorMapData mapData = makeMapData();
    OpenYAMM::Game::OutdoorLightingDataLoader loader;
    std::string error;
    std::vector<uint8_t> bytes = makeBakedLightingBytes(geometry);
    std::vector<uint8_t> sunlight;
    for (float value : {0.0f, 0.0f, 1.0f, 0.8f, 0.8f, 0.8f})
    {
        appendFloat(sunlight, value);
    }
    bytes.insert(bytes.begin() + 278, sunlight.begin(), sunlight.end());
    setU32(bytes, 8, 4);
    setU32(bytes, 302, 1);
    std::vector<uint8_t> probe;
    for (float value : {0.0f, 0.0f, 128.0f, 0.6f, 0.6f, 0.6f, 0.2f, 0.2f, 0.2f,
             0.1f, 0.08f, 0.04f, 0.625f})
    {
        appendFloat(probe, value);
    }
    bytes.insert(bytes.begin() + 310, probe.begin(), probe.end());
    setU32(bytes, 68, uint32_t(bytes.size()));
    const std::optional<OpenYAMM::Game::OutdoorLightingData> data =
        loader.loadFromBytes(bytes, geometry, mapData, error);
    REQUIRE_MESSAGE(data, error);
    CHECK(data->sunDirection[2] == doctest::Approx(1.0f));
    CHECK(data->sunDirectResponse[0] == doctest::Approx(0.8f));
    REQUIRE(data->probes.size() == 1);
    CHECK(data->probes[0].sunIndirect[0] == doctest::Approx(0.1f));
    CHECK(data->probes[0].sunVisibility == doctest::Approx(0.625f));
    SUBCASE("nonunit direction is rejected")
    {
        setU32(bytes, 286, 0);
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("invalid visibility is rejected")
    {
        setU32(bytes, 358, 0x40000000);
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("negative indirect energy is rejected")
    {
        setU32(bytes, 346, 0xbf800000);
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
}

TEST_CASE("outdoor lighting v5 validates direct-only pages and decodes them only for receivers")
{
    const std::vector<uint8_t> geometry = {1, 2, 3};
    const OpenYAMM::Game::OutdoorMapData mapData = makeMapData();
    OpenYAMM::Game::OutdoorLightingDataLoader loader;
    std::string error;
    std::vector<uint8_t> bytes = makeBakedLightingBytes(geometry);
    std::vector<uint8_t> sunlight;
    for (float value : {0.0f, 0.0f, 1.0f, 0.8f, 0.8f, 0.8f})
    {
        appendFloat(sunlight, value);
    }
    bytes.insert(bytes.begin() + 278, sunlight.begin(), sunlight.end());
    setU32(bytes, 8, 5);
    const size_t directOffset = bytes.size();
    appendU32(bytes, 1);
    appendU32(bytes, 1);
    appendU32(bytes, 1);
    appendU32(bytes, 5);
    bytes.push_back(0x80);
    appendU32(bytes, 0x20c0a080);
    setU32(bytes, 68, uint32_t(bytes.size()));
    const std::optional<OpenYAMM::Game::OutdoorLightingData> data =
        loader.loadFromBytes(bytes, geometry, mapData, error);
    REQUIRE_MESSAGE(data, error);
    REQUIRE(data->directSunPagesRle.size() == 1);
    CHECK(data->directSunPagesRle[0].size() == 5);
    CHECK(data->decodeDirectSunPage(0) == std::vector<uint32_t>{0x20c0a080});
    CHECK(data->atlasPages[0].pixelsBgra[0] == 0xffc0a080);
    CHECK(data->atlasPages[1].pixelsBgra[0] == 0x40ffffff);
    CHECK(data->decodeDirectSunPage(1).empty());
    CHECK(data->decodeDirectSunPage(2).empty());
    SUBCASE("page counts must match sun and sky pairs")
    {
        setU32(bytes, directOffset, 2);
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("dimensions must match the original sun page")
    {
        setU32(bytes, directOffset + 4, 2);
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("compressed spans cannot exceed the declared page")
    {
        bytes[directOffset + 16] = 0x81;
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
    SUBCASE("truncated compressed bytes are rejected")
    {
        bytes.pop_back();
        setU32(bytes, 68, uint32_t(bytes.size()));
        CHECK_FALSE(loader.loadFromBytes(bytes, geometry, mapData, error));
    }
}

TEST_CASE("outdoor lamps lie over the pages of the bake they were made for")
{
    const std::vector<uint8_t> geometry = {1, 2, 3};
    const OpenYAMM::Game::OutdoorMapData mapData = makeMapData();
    OpenYAMM::Game::OutdoorLightingDataLoader loader;
    std::string error;
    std::vector<uint8_t> bytes = makeBakedLightingBytes(geometry);
    std::optional<OpenYAMM::Game::OutdoorLightingData> data = loader.loadFromBytes(bytes, geometry, mapData, error);
    REQUIRE_MESSAGE(data, error);

    // The bake's one sun/sky pair: a light texel and a direction texel; two lamps; one source.
    const std::array<uint8_t, 8> magic = {'O', 'Y', 'M', 'L', 'M', 'P', '1', 0};
    std::vector<uint8_t> lamps(magic.begin(), magic.end());
    appendU32(lamps, 1);
    appendU32(lamps, 40);
    appendU64(lamps, fnv1a64(geometry));
    appendU64(lamps, bytes.size());
    appendU32(lamps, 1);
    appendU32(lamps, 2);
    const size_t pageOffset = lamps.size();
    appendU32(lamps, 1);
    appendU32(lamps, 1);
    appendU32(lamps, 5);
    appendU32(lamps, 5);
    lamps.push_back(0x80);
    appendU32(lamps, 0x80402010);
    lamps.push_back(0x00);
    appendU32(lamps, 0xc0ff8080);
    const size_t lampsOffset = lamps.size();
    for (uint32_t entity : {7u, 9u})
    {
        appendU32(lamps, entity);
        for (float value : {100.0f, 200.0f, 300.0f, float(entity) * 1000.0f, 1.2f, 0.4f, 0.1f})
        {
            appendFloat(lamps, value);
        }
    }
    const size_t dependenciesOffset = lamps.size();
    const std::string source = "worlds/mm6/maps/fixture.lighting";
    appendU32(lamps, 1);
    appendU32(lamps, uint32_t(source.size()));
    appendU64(lamps, 42);
    lamps.insert(lamps.end(), source.begin(), source.end());

    REQUIRE_MESSAGE(loader.loadLamps(lamps, bytes.size(), *data, error), error);
    REQUIRE(data->localLightPages.size() == 1);
    REQUIRE(data->bakedLamps.size() == 2);
    CHECK(data->bakedLamps[1].decorationEntity == 9);
    CHECK(data->bakedLamps[1].position[2] == doctest::Approx(300.0f));
    CHECK(data->bakedLamps[1].radius == doctest::Approx(9000.0f));
    CHECK(data->bakedLamps[1].light[0] == doctest::Approx(1.2f));
    CHECK(data->bakedLampRadius == doctest::Approx(8000.0f));
    std::vector<uint32_t> light;
    std::vector<uint32_t> direction;
    REQUIRE(data->decodeLocalLightPage(0, light, direction));
    CHECK(light == std::vector<uint32_t>{0x80402010});
    CHECK(direction == std::vector<uint32_t>{0xc0ff8080});
    CHECK_FALSE(data->decodeLocalLightPage(1, light, direction));
    CHECK_FALSE(data->decodeLocalLightPage(2, light, direction));

    const auto rejected = [&](const std::vector<uint8_t> &changed)
    {
        // A file that is not used leaves the bake without lamps.
        return !loader.loadLamps(changed, bytes.size(), *data, error) && data->bakedLamps.empty()
            && data->localLightPages.empty();
    };
    SUBCASE("a pair no lamp reaches has no page")
    {
        lamps.erase(lamps.begin() + pageOffset, lamps.begin() + lampsOffset);
        std::vector<uint8_t> none(16, 0);
        lamps.insert(lamps.begin() + pageOffset, none.begin(), none.end());
        REQUIRE_MESSAGE(loader.loadLamps(lamps, bytes.size(), *data, error), error);
        CHECK(data->localLightPages[0].width == 0);
        CHECK_FALSE(data->decodeLocalLightPage(0, light, direction));
        CHECK(data->bakedLamps.size() == 2);
    }
    SUBCASE("lamps of a bake of another length are not used")
    {
        CHECK_FALSE(loader.loadLamps(lamps, bytes.size() + 1, *data, error));
        CHECK(error.find("other lighting") != std::string::npos);
        CHECK(data->bakedLamps.empty());
    }
    SUBCASE("lamps of other geometry are not used")
    {
        setU32(lamps, 16, 0);
        CHECK(rejected(lamps));
    }
    SUBCASE("the pairs must be the bake's")
    {
        setU32(lamps, 32, 2);
        CHECK(rejected(lamps));
    }
    SUBCASE("a lamp page is no larger than its sun page")
    {
        setU32(lamps, pageOffset, 2);
        CHECK(rejected(lamps));
    }
    SUBCASE("compressed spans cannot exceed the declared page")
    {
        lamps[pageOffset + 16] = 0x81;
        CHECK(rejected(lamps));
    }
    SUBCASE("a lamp count beyond the file is rejected")
    {
        setU32(lamps, 36, 300);
        CHECK(rejected(lamps));
    }
    SUBCASE("a lamp without a radius is rejected")
    {
        setU32(lamps, lampsOffset + 16, 0);
        CHECK(rejected(lamps));
    }
    SUBCASE("a source path cannot escape a package")
    {
        lamps[dependenciesOffset + 16 + 7] = '.';
        lamps[dependenciesOffset + 16 + 8] = '.';
        CHECK(rejected(lamps));
    }
    SUBCASE("unexpected trailing payload is rejected")
    {
        lamps.push_back(0);
        CHECK(rejected(lamps));
    }
    SUBCASE("a later version is not read as this one")
    {
        setU32(lamps, 8, 2);
        CHECK(rejected(lamps));
    }
}

namespace
{
// A run of `count` copies of one BGRM texel, as the bake codes it.
std::vector<uint8_t> repeatedTexels(uint32_t texel, uint32_t count)
{
    std::vector<uint8_t> bytes;
    bytes.push_back(uint8_t(0x80 | (count - 1)));
    appendU32(bytes, texel);
    return bytes;
}

OpenYAMM::Game::OutdoorLightingData::LandShadeState landShadeState(std::vector<uint32_t> groups,
    std::array<uint32_t, 4> rect, uint32_t texel)
{
    OpenYAMM::Game::OutdoorLightingData::LandShadeState state;
    state.groups = std::move(groups);
    state.x = rect[0];
    state.y = rect[1];
    state.width = rect[2];
    state.height = rect[3];
    state.sunRle = repeatedTexels(texel, rect[2] * rect[3]);
    state.skyRle = repeatedTexels(texel + 1, rect[2] * rect[3]);
    state.directRle = repeatedTexels(texel + 2, rect[2] * rect[3]);
    return state;
}
}

TEST_CASE("D-241: land-shade states lie over the base while their groups are hidden, overlapping ones as one")
{
    using OpenYAMM::Game::OutdoorLightingData;
    OutdoorLightingData data;
    data.bakedSourcePages = true;
    data.atlasPages.resize(2);
    for (OpenYAMM::Game::OutdoorLightmapAtlasPage &page : data.atlasPages)
    {
        page.width = 4;
        page.height = 4;
    }
    data.directSunPagesRle = {repeatedTexels(0x30, 16)};
    data.landShadeBaseSun.assign(16, 0x10);
    data.landShadeBaseSky.assign(16, 0x20);
    data.probes.resize(3);
    for (OutdoorLightingData::Probe &probe : data.probes)
    {
        probe.sunVisibility = 1.0f;
        probe.sky = {0.5f, 0.5f, 0.5f};
    }
    data.landShadeBaseProbes = {{1, data.probes[1]}};
    data.landShadeGroups.resize(3);
    // Groups 0 and 1 shade the same land: their states overlap, and the state of both stands for them together.
    data.landShadeStates = {landShadeState({0}, {0, 0, 3, 3}, 0xa0), landShadeState({1}, {1, 1, 3, 3}, 0xb0),
        landShadeState({0, 1}, {0, 0, 4, 4}, 0xc0), landShadeState({2}, {3, 0, 1, 1}, 0xd0)};
    OutdoorLightingData::Probe unshaded = data.probes[1];
    unshaded.sunVisibility = 0.25f;
    data.landShadeStates[0].probes = {{1, unshaded}};

    std::vector<uint32_t> sun;
    std::vector<uint32_t> sky;
    std::vector<uint32_t> direct;
    CHECK_FALSE(data.selectLandShade({false, false, false}));
    CHECK(data.landShadeRevision == 0);
    REQUIRE(data.composeLandShadePages(sun, sky, direct));
    CHECK(sun == std::vector<uint32_t>(16, 0x10));
    CHECK(direct == std::vector<uint32_t>(16, 0x30));

    CHECK(data.selectLandShade({true, false, false}));
    CHECK(data.landShadeSelection == std::vector<uint32_t>{0});
    CHECK(data.probes[1].sunVisibility == doctest::Approx(0.25f));
    REQUIRE(data.composeLandShadePages(sun, sky, direct));
    CHECK(sun[0] == 0xa0);
    CHECK(sun[2 * 4 + 2] == 0xa0);
    CHECK(sun[3 * 4 + 3] == 0x10);
    CHECK(sky[1] == 0xa1);
    CHECK(direct[2 * 4] == 0xa2);
    CHECK(direct[3 * 4] == 0x30);
    CHECK_FALSE(data.selectLandShade({true, false, false}));
    CHECK(data.landShadeRevision == 1);

    // Both hidden: never the sum of the two, the state of both.
    CHECK(data.selectLandShade({true, true, true}));
    CHECK(data.landShadeSelection == std::vector<uint32_t>{2, 3});
    CHECK(data.probes[1].sunVisibility == doctest::Approx(1.0f));
    REQUIRE(data.composeLandShadePages(sun, sky, direct));
    CHECK(sun[0] == 0xc0);
    CHECK(sun[3 * 4 + 3] == 0xc0);
    CHECK(sun[3] == 0xd0);

    CHECK(data.selectLandShade({false, true, false}));
    REQUIRE(data.composeLandShadePages(sun, sky, direct));
    CHECK(sun[0] == 0x10);
    CHECK(sun[1 * 4 + 1] == 0xb0);

    CHECK(data.selectLandShade({false, false, false}));
    REQUIRE(data.composeLandShadePages(sun, sky, direct));
    CHECK(sun == std::vector<uint32_t>(16, 0x10));
    CHECK(sky == std::vector<uint32_t>(16, 0x20));
    CHECK(data.landShadeRevision == 4);
}

TEST_CASE("D-241: land-shade states load only over the bake they were made for")
{
    const std::vector<uint8_t> geometry = {1, 2, 3};
    const OpenYAMM::Game::OutdoorMapData mapData = makeMapData();
    OpenYAMM::Game::OutdoorLightingDataLoader loader;
    std::string error;
    const std::vector<uint8_t> bytes = makeBakedLightingBytes(geometry);
    std::optional<OpenYAMM::Game::OutdoorLightingData> data = loader.loadFromBytes(bytes, geometry, mapData, error);
    REQUIRE_MESSAGE(data, error);

    // One group (cog 7, the map's one face) and one state over the 1 x 1 terrain page; no probes.
    const std::array<uint8_t, 8> magic = {'O', 'Y', 'M', 'L', 'S', 'H', '1', 0};
    std::vector<uint8_t> shade(magic.begin(), magic.end());
    appendU32(shade, 1);
    appendU32(shade, 48);
    appendU64(shade, fnv1a64(geometry));
    appendU64(shade, fnv1a64(bytes));
    appendU32(shade, 1);
    appendU32(shade, 1);
    appendU32(shade, 1);
    appendU32(shade, 1);
    const size_t groupOffset = shade.size();
    for (uint32_t value : {1u, 1u, 7u, 0u})
    {
        appendU32(shade, value);
    }
    const size_t stateOffset = shade.size();
    for (uint32_t value : {1u, 0u, 0u, 0u, 1u, 1u, 5u, 5u, 5u})
    {
        appendU32(shade, value);
    }
    for (uint32_t texel : {0x11u, 0x22u, 0x33u})
    {
        const std::vector<uint8_t> patch = repeatedTexels(texel, 1);
        shade.insert(shade.end(), patch.begin(), patch.end());
    }
    appendU32(shade, 0);

    REQUIRE_MESSAGE(loader.loadLandShade(shade, bytes, *data, error), error);
    REQUIRE(data->landShadeGroups.size() == 1);
    CHECK(data->landShadeGroups[0].faceIds == std::vector<uint32_t>{0});
    REQUIRE(data->landShadeStates.size() == 1);
    CHECK(data->landShadeBaseSun == data->atlasPages[0].pixelsBgra);
    CHECK(data->landShadeBaseSky == data->atlasPages[1].pixelsBgra);
    CHECK(data->selectLandShade({true}));
    std::vector<uint32_t> sun;
    std::vector<uint32_t> sky;
    std::vector<uint32_t> direct;
    REQUIRE(data->composeLandShadePages(sun, sky, direct));
    CHECK(sun == std::vector<uint32_t>{0x11});
    CHECK(sky == std::vector<uint32_t>{0x22});
    // A v3 bake has no direct-sun page to lay the third patch over.
    CHECK(direct.empty());

    const auto rejected = [&](const std::vector<uint8_t> &changed)
    {
        // A file that is not used leaves the base shade.
        return !loader.loadLandShade(changed, bytes, *data, error) && data->landShadeStates.empty()
            && data->landShadeGroups.empty();
    };
    SUBCASE("states of other lighting bytes are not used")
    {
        std::vector<uint8_t> otherLighting = bytes;
        otherLighting.back() ^= 1;
        CHECK_FALSE(loader.loadLandShade(shade, otherLighting, *data, error));
        CHECK(error.find("other lighting") != std::string::npos);
    }
    SUBCASE("states of another terrain page size are not used")
    {
        setU32(shade, 32, 2);
        CHECK(rejected(shade));
    }
    SUBCASE("a group names faces of the map")
    {
        setU32(shade, groupOffset + 12, 1);
        CHECK(rejected(shade));
    }
    SUBCASE("a state lies inside the terrain page")
    {
        setU32(shade, stateOffset + 8, 1);
        CHECK(rejected(shade));
    }
    SUBCASE("a state names a group of the file")
    {
        setU32(shade, stateOffset + 4, 1);
        CHECK(rejected(shade));
    }
    SUBCASE("a patch codes exactly its rectangle")
    {
        shade[stateOffset + 36] = 0x81;
        CHECK(rejected(shade));
    }
    SUBCASE("a probe the bake does not have is rejected")
    {
        setU32(shade, shade.size() - 4, 1);
        appendU32(shade, 0);
        for (size_t index = 0; index < 10; ++index)
        {
            appendFloat(shade, 0.5f);
        }
        CHECK(rejected(shade));
    }
    SUBCASE("two overlapping states need the state of both")
    {
        // A second group and a second state over the same texel, without a state of both groups.
        std::vector<uint8_t> two(shade.begin(), shade.begin() + stateOffset);
        setU32(two, 40, 2);
        setU32(two, 44, 2);
        for (uint32_t value : {1u, 1u, 8u, 0u})
        {
            appendU32(two, value);
        }
        std::vector<uint8_t> secondState(shade.begin() + stateOffset, shade.end());
        two.insert(two.end(), secondState.begin(), secondState.end());
        setU32(secondState, 4, 1);
        two.insert(two.end(), secondState.begin(), secondState.end());
        CHECK(rejected(two));
    }
    SUBCASE("unexpected trailing payload is rejected")
    {
        shade.push_back(0);
        CHECK(rejected(shade));
    }
}

TEST_CASE("outdoor lighting probes of closed spaces tell the torch a cave from a roof and a low ceiling")
{
    using namespace OpenYAMM::Game;
    // A closed building from x = 0 to 1536 on open ground, with the probes of the bake: 128 units apart, at 96, 384 and
    // 1152 over the ground. Lit where they stand outside the building.
    float roof = 0.0f;
    const auto inside = [&roof](const std::array<float, 3> &point)
    {
        return point[0] > 0.0f && point[0] < 1536.0f && point[2] < roof;
    };
    const auto build = [&](float height)
    {
        roof = height;
        OutdoorLightingData lighting;
        for (int step = -8; step <= 20; ++step)
        {
            for (float z : {96.0f, 384.0f, 1152.0f})
            {
                OutdoorLightingData::Probe probe;
                probe.position = {float(step) * 128.0f + 64.0f, 0.0f, z};
                const bool open = !inside(probe.position);
                probe.sky = open ? std::array<float, 3>{0.35f, 0.35f, 0.35f} : std::array<float, 3>{};
                probe.sunVisibility = open ? 1.0f : 0.0f;
                lighting.probes.push_back(probe);
            }
        }
        lighting.indexProbes();
        return lighting;
    };
    // Without a probe in sight the value is the fallback's: over the tall cave every probe near is under the roof.
    const auto sunVisibility = [&](const OutdoorLightingData &lighting, const std::array<float, 3> &eye)
    {
        const std::optional<OutdoorLightingData::Probe> probe = lighting.sampleProbe(eye,
            [&](const std::array<float, 3> &point) { return inside(point) == inside(eye); }, true);
        CHECK((probe || eye[2] > 1152.0f));
        return probe ? probe->sunVisibility : 1.0f;
    };

    // A low ceiling (the probes at 384 are over the roof, close to the eye), a hall, and a cave over all three.
    for (float height : {320.0f, 800.0f, 2000.0f})
    {
        CAPTURE(height);
        const OutdoorLightingData lighting = build(height);
        CHECK(sunVisibility(lighting, {768.0f, 0.0f, 176.0f}) == doctest::Approx(0.0));
        CHECK(sunVisibility(lighting, {20.0f, 0.0f, 176.0f}) == doctest::Approx(0.0));
        // On the roof, in flight over it and beside the wall the closed probes may be the nearest, but not in sight.
        CHECK(sunVisibility(lighting, {768.0f, 0.0f, height + 176.0f}) == doctest::Approx(1.0));
        CHECK(sunVisibility(lighting, {768.0f, 0.0f, height + 700.0f}) == doctest::Approx(1.0));
        CHECK(sunVisibility(lighting, {-20.0f, 0.0f, 176.0f}) == doctest::Approx(1.0));
        // Lighting keeps leaving the closed probes out, even with nothing between (OY-137).
        const std::optional<OutdoorLightingData::Probe> lit = lighting.sampleProbe({768.0f, 0.0f, 176.0f},
            [](const std::array<float, 3> &) { return true; });
        CHECK((!lit || lit->sunVisibility == doctest::Approx(1.0)));
    }
}
