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
