#include "game/outdoor/OutdoorLightingData.h"

#include "game/outdoor/OutdoorMapData.h"
#include "game/render/lighting/BakedLightingFormat.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <set>

namespace OpenYAMM::Game
{
namespace
{
constexpr std::array<uint8_t, 8> LightingMagic = {'O', 'Y', 'M', 'L', 'I', 'T', '1', 0};
constexpr uint32_t LightingFormatVersion = 5;
constexpr uint32_t LightingHeaderSize = 96;
constexpr uint32_t LightingBakedSourcePages = 0x01;
constexpr uint32_t LightingKnownFlags = LightingBakedSourcePages;
constexpr uint32_t PageRecordSize = 16;
constexpr uint32_t FaceRecordSize = 24;
constexpr uint32_t VertexRecordSize = 12;
constexpr uint32_t LightRecordSize = 80;
constexpr uint16_t FaceHasLightmap = 0x01;
constexpr uint16_t FaceKnownFlags = FaceHasLightmap;
constexpr uint32_t LightStaticObjectEligible = 0x04;
constexpr uint32_t LightGlobalObject = 0x20;
constexpr uint32_t LightKnownFlags = 0x3f;

using BakedLightingFormat::readU16;
using BakedLightingFormat::readU32;
using BakedLightingFormat::readU64;
using BakedLightingFormat::readFloat;

size_t outdoorFaceCount(const OutdoorMapData &outdoorMapData)
{
    size_t result = 0;

    for (const OutdoorBModel &bModel : outdoorMapData.bmodels)
    {
        result += bModel.faces.size();
    }

    return result;
}

size_t outdoorFaceVertexCount(const OutdoorMapData &outdoorMapData)
{
    size_t result = 0;

    for (const OutdoorBModel &bModel : outdoorMapData.bmodels)
    {
        for (const OutdoorBModelFace &face : bModel.faces)
        {
            result += face.vertexIndices.size();
        }
    }

    return result;
}
}

uint64_t outdoorLightingContentHash(const std::vector<uint8_t> &bytes)
{
    return BakedLightingFormat::contentHash(bytes);
}

std::vector<uint32_t> OutdoorLightingData::decodeDirectSunPage(uint32_t sunPageIndex) const
{
    std::vector<uint32_t> pixels;
    if (sunPageIndex % 2 != 0 || sunPageIndex >= atlasPages.size()
        || sunPageIndex / 2 >= directSunPagesRle.size())
    {
        return pixels;
    }
    const OutdoorLightmapAtlasPage &page = atlasPages[sunPageIndex];
    const std::vector<uint8_t> &bytes = directSunPagesRle[sunPageIndex / 2];
    if (!BakedLightingFormat::decodeRle(bytes, 0, bytes.size(), size_t(page.width) * page.height, &pixels))
    {
        pixels.clear();
    }
    return pixels;
}

bool OutdoorLightingData::decodeLocalLightPage(uint32_t sunPageIndex, std::vector<uint32_t> &light,
    std::vector<uint32_t> &direction) const
{
    light.clear();
    direction.clear();
    if (sunPageIndex % 2 != 0 || sunPageIndex / 2 >= localLightPages.size())
    {
        return false;
    }
    const LocalLightPage &page = localLightPages[sunPageIndex / 2];
    const size_t pixelCount = size_t(page.width) * page.height;
    if (pixelCount == 0
        || !BakedLightingFormat::decodeRle(page.lightRle, 0, page.lightRle.size(), pixelCount, &light)
        || !BakedLightingFormat::decodeRle(page.directionRle, 0, page.directionRle.size(), pixelCount, &direction))
    {
        light.clear();
        direction.clear();
        return false;
    }
    return true;
}

namespace
{
uint64_t probeCellKey(int32_t x, int32_t y)
{
    return (uint64_t(uint32_t(x)) << 32) | uint32_t(y);
}
}

void OutdoorLightingData::indexProbes()
{
    // A probe the bake put inside a building sees neither sky nor sun: it would blacken any actor near a doorway or a
    // passable model (OY-137). Such probes are left out of the index, so sampling uses the open ones around them. Dark
    // maps keep theirs: a probe counts as enclosed only against the map's brightest one.
    const auto ambient = [](const Probe &probe)
    {
        return std::max({probe.sky[0], probe.sky[1], probe.sky[2]})
            + std::max({probe.sunIndirect[0], probe.sunIndirect[1], probe.sunIndirect[2]});
    };
    float brightestAmbient = 0.0f;

    for (const Probe &probe : probes)
    {
        brightestAmbient = std::max(brightestAmbient, ambient(probe));
    }

    constexpr float EnclosedAmbientShare = 0.02f;
    constexpr float EnclosedSunVisibility = 0.01f;
    probesByCell.clear();
    enclosedProbesByCell.clear();
    for (uint32_t index = 0; index < probes.size(); ++index)
    {
        const Probe &probe = probes[index];
        const int32_t x = int32_t(std::floor(probe.position[0] / 512.0f));
        const int32_t y = int32_t(std::floor(probe.position[1] / 512.0f));
        const bool enclosed =
            probe.sunVisibility < EnclosedSunVisibility && ambient(probe) < brightestAmbient * EnclosedAmbientShare;
        (enclosed ? enclosedProbesByCell : probesByCell)[probeCellKey(x, y)].push_back(index);
    }
}

bool OutdoorLightingData::nearestProbeEnclosed(const std::array<float, 3> &position) const
{
    if (!std::all_of(position.begin(), position.end(),
            [](float value) { return std::isfinite(value) && std::abs(value) < 10000000.0f; }))
    {
        return false;
    }

    const int32_t cellX = int32_t(std::floor(position[0] / 512.0f));
    const int32_t cellY = int32_t(std::floor(position[1] / 512.0f));
    float nearestOpen = std::numeric_limits<float>::max();
    float nearestEnclosed = std::numeric_limits<float>::max();

    for (int32_t y = cellY - 1; y <= cellY + 1; ++y)
    {
        for (int32_t x = cellX - 1; x <= cellX + 1; ++x)
        {
            for (const auto *pIndex : {&probesByCell, &enclosedProbesByCell})
            {
                const auto found = pIndex->find(probeCellKey(x, y));

                if (found == pIndex->end())
                {
                    continue;
                }

                float &nearest = pIndex == &probesByCell ? nearestOpen : nearestEnclosed;

                for (uint32_t index : found->second)
                {
                    float distance = 0.0f;

                    for (size_t axis = 0; axis < 3; ++axis)
                    {
                        const float delta = probes[index].position[axis] - position[axis];
                        distance += delta * delta;
                    }

                    nearest = std::min(nearest, distance);
                }
            }
        }
    }

    // Next to a wall the probe inside the building may be the nearer one: an open probe within two grid steps means
    // the point is outdoors. Checked on the stock MM6-MM8 and Amber bakes: no outdoor point within 128 units of an
    // open probe counts as enclosed.
    constexpr float OpenProbeReach = 256.0f;
    return nearestEnclosed < nearestOpen && nearestOpen > OpenProbeReach * OpenProbeReach;
}

void OutdoorLightingData::measureOpenSky()
{
    openSkyIrradiance = 0.0f;
    const size_t skyPageIndex = size_t(terrainPageIndex) + 1;

    if (!bakedSourcePages || skyPageIndex >= atlasPages.size() || atlasPages[skyPageIndex].pixelsBgra.empty())
    {
        return;
    }

    // RGBM4 texels (B, G, R, M bytes): linear light = channel / 255 * M / 255 * 4.
    std::vector<float> brightest;
    brightest.reserve(atlasPages[skyPageIndex].pixelsBgra.size());

    for (const uint32_t texel : atlasPages[skyPageIndex].pixelsBgra)
    {
        const uint32_t channel = std::max({texel & 0xffu, (texel >> 8) & 0xffu, (texel >> 16) & 0xffu});
        brightest.push_back(float(channel) / 255.0f * float(texel >> 24) / 255.0f * 4.0f);
    }

    const auto percentile = brightest.begin() + std::ptrdiff_t(brightest.size() * 9 / 10);
    std::nth_element(brightest.begin(), percentile, brightest.end());
    openSkyIrradiance = std::isfinite(*percentile) ? *percentile : 0.0f;
}

std::optional<OutdoorLightingData::Probe> OutdoorLightingData::sampleProbe(
    const std::array<float, 3> &position,
    const std::function<bool(const std::array<float, 3> &)> &visible) const
{
    if (!std::all_of(position.begin(), position.end(),
            [](float value) { return std::isfinite(value) && std::abs(value) < 10000000.0f; }))
    {
        return std::nullopt;
    }
    const int32_t cellX = int32_t(std::floor(position[0] / 512.0f));
    const int32_t cellY = int32_t(std::floor(position[1] / 512.0f));
    std::vector<std::pair<float, uint32_t>> candidates;
    for (int32_t y = cellY - 1; y <= cellY + 1; ++y)
    {
        for (int32_t x = cellX - 1; x <= cellX + 1; ++x)
        {
            const auto found = probesByCell.find(probeCellKey(x, y));
            if (found == probesByCell.end())
            {
                continue;
            }
            for (uint32_t index : found->second)
            {
                float distance = 0.0f;
                for (size_t axis = 0; axis < 3; ++axis)
                {
                    const float delta = probes[index].position[axis] - position[axis];
                    distance += delta * delta;
                }
                if (distance <= 2048.0f * 2048.0f)
                {
                    candidates.emplace_back(distance, index);
                }
            }
        }
    }
    Probe result;
    result.position = position;
    float totalWeight = 0.0f;
    size_t visibleCount = 0;
    // Test nearest candidates first, stopping at four visible probes rather than four possibly occluded ones.
    std::sort(candidates.begin(), candidates.end());
    for (const auto &[distance, index] : candidates)
    {
        if (!visible(probes[index].position))
        {
            continue;
        }
        const float weight = 1.0f / std::max(distance, 16.0f);
        for (size_t channel = 0; channel < 3; ++channel)
        {
            result.sun[channel] += probes[index].sun[channel] * weight;
            result.sky[channel] += probes[index].sky[channel] * weight;
            result.sunIndirect[channel] += probes[index].sunIndirect[channel] * weight;
        }
        result.sunVisibility += probes[index].sunVisibility * weight;
        totalWeight += weight;
        if (++visibleCount == 4)
        {
            break;
        }
    }
    if (totalWeight == 0.0f)
    {
        return std::nullopt;
    }
    for (size_t channel = 0; channel < 3; ++channel)
    {
        result.sun[channel] /= totalWeight;
        result.sky[channel] /= totalWeight;
        result.sunIndirect[channel] /= totalWeight;
    }
    result.sunVisibility /= totalWeight;
    return result;
}

bool OutdoorLightingData::selectLandShade(const std::vector<bool> &appliedGroups)
{
    const auto applied = [&](const LandShadeState &state)
    {
        return std::all_of(state.groups.begin(), state.groups.end(),
            [&](uint32_t group) { return group < appliedGroups.size() && appliedGroups[group]; });
    };
    // A state whose groups another applied state also holds gives way to it: states that overlap are never laid
    // together, the bake made the state of their groups together (loadLandShade checks it).
    const auto contains = [](const LandShadeState &outer, const LandShadeState &inner)
    {
        return outer.groups.size() > inner.groups.size()
            && std::all_of(inner.groups.begin(), inner.groups.end(), [&](uint32_t group)
                { return std::find(outer.groups.begin(), outer.groups.end(), group) != outer.groups.end(); });
    };
    std::vector<uint32_t> selection;

    for (uint32_t index = 0; index < landShadeStates.size(); ++index)
    {
        const LandShadeState &state = landShadeStates[index];

        if (applied(state) && std::none_of(landShadeStates.begin(), landShadeStates.end(),
                [&](const LandShadeState &other) { return applied(other) && contains(other, state); }))
        {
            selection.push_back(index);
        }
    }

    if (selection == landShadeSelection)
    {
        return false;
    }

    for (const auto &[index, probe] : landShadeBaseProbes)
    {
        probes[index] = probe;
    }

    for (uint32_t index : selection)
    {
        for (const auto &[probeIndex, probe] : landShadeStates[index].probes)
        {
            probes[probeIndex] = probe;
        }
    }

    // A swapped probe may open or close (indexProbes leaves out the enclosed ones).
    indexProbes();
    landShadeSelection = std::move(selection);
    ++landShadeRevision;
    return true;
}

bool OutdoorLightingData::composeLandShadePages(std::vector<uint32_t> &sun, std::vector<uint32_t> &sky,
    std::vector<uint32_t> &direct) const
{
    if (landShadeStates.empty() || terrainPageIndex >= atlasPages.size())
    {
        return false;
    }

    const uint32_t pageWidth = atlasPages[terrainPageIndex].width;
    sun = landShadeBaseSun;
    sky = landShadeBaseSky;
    direct = decodeDirectSunPage(terrainPageIndex);
    std::vector<uint32_t> patch;
    const auto lay = [&](const std::vector<uint8_t> &rle, std::vector<uint32_t> &page, const LandShadeState &state)
    {
        // The decoder appends to what it is given.
        patch.clear();

        if (page.empty() || !BakedLightingFormat::decodeRle(rle, 0, rle.size(), size_t(state.width) * state.height,
                &patch))
        {
            return;
        }

        for (uint32_t row = 0; row < state.height; ++row)
        {
            std::copy_n(patch.begin() + size_t(row) * state.width, state.width,
                page.begin() + size_t(state.y + row) * pageWidth + state.x);
        }
    };

    for (uint32_t index : landShadeSelection)
    {
        const LandShadeState &state = landShadeStates[index];
        lay(state.sunRle, sun, state);
        lay(state.skyRle, sky, state);
        lay(state.directRle, direct, state);
    }

    return true;
}

void scaleOutdoorLightingBrightness(OutdoorLightingData &lightingData, float brightnessScale)
{
    if (lightingData.hasBakedSources() || !std::isfinite(brightnessScale)
        || brightnessScale <= 0.0f || brightnessScale == 1.0f)
    {
        return;
    }

    const auto scaledChannel = [brightnessScale](uint32_t channel)
    {
        return static_cast<uint32_t>(std::clamp(std::lround(static_cast<float>(channel) * brightnessScale), 0l, 255l));
    };

    for (OutdoorLightmapAtlasPage &page : lightingData.atlasPages)
    {
        for (uint32_t &pixelBgra : page.pixelsBgra)
        {
            const uint32_t alpha = pixelBgra & 0xff000000u;
            const uint32_t red = scaledChannel((pixelBgra >> 16) & 0xffu);
            const uint32_t green = scaledChannel((pixelBgra >> 8) & 0xffu);
            const uint32_t blue = scaledChannel(pixelBgra & 0xffu);
            pixelBgra = alpha | (red << 16) | (green << 8) | blue;
        }
    }

    for (std::vector<OutdoorBModelFaceLighting> &bModelFaces : lightingData.facesByBModel)
    {
        for (OutdoorBModelFaceLighting &face : bModelFaces)
        {
            if (face.hasLightmap)
            {
                continue;
            }

            for (OutdoorBModelLightingVertex &vertex : face.vertices)
            {
                const uint32_t alpha = vertex.staticColorAbgr & 0xff000000u;
                const uint32_t red = scaledChannel((vertex.staticColorAbgr >> 16) & 0xffu);
                const uint32_t green = scaledChannel((vertex.staticColorAbgr >> 8) & 0xffu);
                const uint32_t blue = scaledChannel(vertex.staticColorAbgr & 0xffu);
                vertex.staticColorAbgr = alpha | (red << 16) | (green << 8) | blue;
            }
        }
    }
}

bool OutdoorAuthoredLight::lightsObjects() const
{
    return (flags & 0x01) != 0;
}

bool OutdoorAuthoredLight::lightsFastObjects() const
{
    return (flags & 0x02) != 0;
}

bool OutdoorAuthoredLight::staticObjectLightEligible() const
{
    return (flags & LightStaticObjectEligible) != 0;
}

bool OutdoorAuthoredLight::globalObjectLight() const
{
    return (flags & LightGlobalObject) != 0;
}

std::optional<OutdoorLightingData> OutdoorLightingDataLoader::loadFromBytes(
    const std::vector<uint8_t> &lightingBytes,
    const std::vector<uint8_t> &geometryBytes,
    const OutdoorMapData &outdoorMapData,
    std::string &errorMessage) const
{
    if (lightingBytes.size() < LightingHeaderSize
        || !std::equal(LightingMagic.begin(), LightingMagic.end(), lightingBytes.begin()))
    {
        errorMessage = "invalid outdoor lighting data magic or truncated header";
        return std::nullopt;
    }

    const uint32_t version = readU32(lightingBytes, 8);
    const uint32_t headerSize = readU32(lightingBytes, 12);
    const uint64_t geometryHash = readU64(lightingBytes, 16);
    const uint32_t sourceBModelCount = readU32(lightingBytes, 24);
    const uint32_t sourceFaceCount = readU32(lightingBytes, 28);
    const uint32_t pageCount = readU32(lightingBytes, 32);
    const uint32_t faceCount = readU32(lightingBytes, 36);
    const uint32_t vertexCount = readU32(lightingBytes, 40);
    const uint32_t lightCount = readU32(lightingBytes, 44);
    const uint32_t pageRecordsOffset = readU32(lightingBytes, 48);
    const uint32_t faceRecordsOffset = readU32(lightingBytes, 52);
    const uint32_t vertexRecordsOffset = readU32(lightingBytes, 56);
    const uint32_t lightRecordsOffset = readU32(lightingBytes, 60);
    const uint32_t pixelDataOffset = readU32(lightingBytes, 64);
    const uint32_t fileSize = readU32(lightingBytes, 68);
    const uint32_t ambientColorAbgr = readU32(lightingBytes, 72);

    if ((version != LightingFormatVersion && version != 4 && version != 3)
        || headerSize != LightingHeaderSize || fileSize != lightingBytes.size())
    {
        errorMessage = "unsupported outdoor lighting data header";
        return std::nullopt;
    }

    const uint64_t expectedFaceOffset = static_cast<uint64_t>(headerSize)
        + static_cast<uint64_t>(pageCount) * PageRecordSize;
    const uint64_t expectedVertexOffset = expectedFaceOffset + static_cast<uint64_t>(faceCount) * FaceRecordSize;
    const uint64_t expectedLightOffset = expectedVertexOffset + static_cast<uint64_t>(vertexCount) * VertexRecordSize;
    const uint64_t expectedPixelOffset = expectedLightOffset + static_cast<uint64_t>(lightCount) * LightRecordSize;

    if (pageRecordsOffset != headerSize
        || faceRecordsOffset != expectedFaceOffset
        || vertexRecordsOffset != expectedVertexOffset
        || lightRecordsOffset != expectedLightOffset
        || pixelDataOffset != expectedPixelOffset
        || expectedPixelOffset > lightingBytes.size())
    {
        errorMessage = "outdoor lighting data section offsets are invalid";
        return std::nullopt;
    }

    if (geometryHash != BakedLightingFormat::contentHash(geometryBytes))
    {
        errorMessage = "outdoor lighting data was cooked for different geometry";
        return std::nullopt;
    }

    if (sourceBModelCount != outdoorMapData.bmodels.size()
        || sourceFaceCount != outdoorFaceCount(outdoorMapData)
        || faceCount != sourceFaceCount
        || vertexCount != outdoorFaceVertexCount(outdoorMapData))
    {
        errorMessage = "outdoor lighting data source counts do not match geometry";
        return std::nullopt;
    }

    OutdoorLightingData result = {};
    result.formatVersion = version;
    result.geometryHash = geometryHash;
    result.ambientColorAbgr = ambientColorAbgr;
    result.atlasPages.reserve(pageCount);
    uint64_t expectedPagePixelOffset = pixelDataOffset;
    // The pages are decoded here: a small file of long runs must not decode to gigabytes. Shipped bakes hold at most
    // 33 million texels in all.
    constexpr uint64_t MaxAtlasPixels = 128ull * 1024 * 1024;
    uint64_t atlasPixels = 0;

    for (size_t pageIndex = 0; pageIndex < pageCount; ++pageIndex)
    {
        const size_t recordOffset = pageRecordsOffset + pageIndex * PageRecordSize;
        OutdoorLightmapAtlasPage page = {};
        page.width = readU32(lightingBytes, recordOffset);
        page.height = readU32(lightingBytes, recordOffset + 4);
        const uint32_t pagePixelOffset = readU32(lightingBytes, recordOffset + 8);
        const uint32_t pagePixelBytes = readU32(lightingBytes, recordOffset + 12);
        if (page.width == 0 || page.width > 8192
            || page.height == 0 || page.height > 8192
            || pagePixelOffset != expectedPagePixelOffset
            || pagePixelBytes == 0
            || expectedPagePixelOffset + pagePixelBytes > lightingBytes.size())
        {
            errorMessage = "outdoor lighting atlas page is invalid";
            return std::nullopt;
        }

        const size_t pixelCount = static_cast<size_t>(page.width) * page.height;
        atlasPixels += pixelCount;

        if (atlasPixels > MaxAtlasPixels)
        {
            errorMessage = "outdoor lighting atlas pages are larger than a bake makes";
            return std::nullopt;
        }

        if (!BakedLightingFormat::decodeRle(
                lightingBytes, pagePixelOffset, pagePixelBytes, pixelCount, &page.pixelsBgra))
        {
            errorMessage = "outdoor lighting atlas compression is invalid";
            return std::nullopt;
        }
        expectedPagePixelOffset += pagePixelBytes;
        result.atlasPages.push_back(std::move(page));
    }

    const uint32_t flags = readU32(lightingBytes, 76);
    if ((flags & ~LightingKnownFlags) != 0)
    {
        errorMessage = "outdoor lighting flags are invalid";
        return std::nullopt;
    }
    result.bakedSourcePages = (flags & LightingBakedSourcePages) != 0;
    if (result.bakedSourcePages)
    {
        result.terrainPageIndex = 0;
        for (size_t axis = 0; axis < 4; ++axis)
        {
            result.terrainBounds[axis] = readFloat(lightingBytes, 80 + axis * 4);
        }
        if (pageCount < 2 || pageCount % 2 != 0 || pageCount > 65534
            || result.terrainPageIndex % 2 != 0 || result.terrainPageIndex >= pageCount - 1
            || !std::all_of(result.terrainBounds.begin(), result.terrainBounds.end(),
                [](float value) { return std::isfinite(value); })
            || std::abs(result.terrainBounds[2]) < 1.0f || std::abs(result.terrainBounds[3]) < 1.0f)
        {
            errorMessage = "invalid baked outdoor terrain coverage";
            return std::nullopt;
        }
        for (size_t page = 0; page < pageCount; page += 2)
        {
            if (result.atlasPages[page].width != result.atlasPages[page + 1].width
                || result.atlasPages[page].height != result.atlasPages[page + 1].height)
            {
                errorMessage = "baked outdoor sun/sky page dimensions differ";
                return std::nullopt;
            }
        }
        size_t cursor = expectedPagePixelOffset;
        if (version >= 4)
        {
            if (lightingBytes.size() - cursor < 24)
            {
                errorMessage = "truncated baked outdoor sunlight metadata";
                return std::nullopt;
            }
            for (std::array<float, 3> *pValues : {&result.sunDirection, &result.sunDirectResponse})
            {
                for (float &value : *pValues)
                {
                    value = readFloat(lightingBytes, cursor);
                    cursor += 4;
                }
            }
            float directionLength = 0.0f;
            for (float value : result.sunDirection)
            {
                directionLength += value * value;
            }
            if (!std::isfinite(directionLength) || std::abs(directionLength - 1.0f) > 0.001f
                || result.sunDirection[2] <= 0.0f
                || !std::all_of(result.sunDirectResponse.begin(), result.sunDirectResponse.end(),
                    [](float value) { return std::isfinite(value) && value > 0.0f && value <= 4.0f; }))
            {
                errorMessage = "invalid baked outdoor sunlight metadata";
                return std::nullopt;
            }
        }
        if (lightingBytes.size() - cursor < 8)
        {
            errorMessage = "truncated baked outdoor extension";
            return std::nullopt;
        }
        const uint32_t probeCount = readU32(lightingBytes, cursor);
        const uint32_t dependencyCount = readU32(lightingBytes, cursor + 4);
        cursor += 8;
        if (probeCount > (lightingBytes.size() - cursor) / (version >= 4 ? 52 : 36) || dependencyCount > 100000)
        {
            errorMessage = "invalid baked outdoor extension counts";
            return std::nullopt;
        }
        result.probes.reserve(probeCount);
        for (uint32_t index = 0; index < probeCount; ++index)
        {
            OutdoorLightingData::Probe probe;
            for (std::array<float, 3> *pValues : {&probe.position, &probe.sun, &probe.sky})
            {
                for (float &value : *pValues)
                {
                    value = readFloat(lightingBytes, cursor);
                    cursor += 4;
                    if (!std::isfinite(value) || std::abs(value) > 10000000.0f)
                    {
                        errorMessage = "nonfinite baked outdoor probe";
                        return std::nullopt;
                    }
                }
            }
            for (const std::array<float, 3> *pValues : {&probe.sun, &probe.sky})
            {
                if (!std::all_of(pValues->begin(), pValues->end(),
                        [](float value) { return value >= 0.0f && value <= 4.0f; }))
                {
                    errorMessage = "baked outdoor probe exceeds RGBM4 lighting range";
                    return std::nullopt;
                }
            }
            if (version >= 4)
            {
                for (float &value : probe.sunIndirect)
                {
                    value = readFloat(lightingBytes, cursor);
                    cursor += 4;
                    if (!std::isfinite(value) || value < 0.0f || value > 4.0f)
                    {
                        errorMessage = "invalid baked outdoor indirect sunlight probe";
                        return std::nullopt;
                    }
                }
                probe.sunVisibility = readFloat(lightingBytes, cursor);
                cursor += 4;
                if (!std::isfinite(probe.sunVisibility) || probe.sunVisibility < 0.0f || probe.sunVisibility > 1.0f)
                {
                    errorMessage = "invalid baked outdoor sunlight visibility probe";
                    return std::nullopt;
                }
            }
            result.probes.push_back(probe);
        }
        for (uint32_t index = 0; index < dependencyCount; ++index)
        {
            if (lightingBytes.size() - cursor < 12)
            {
                errorMessage = "truncated baked outdoor dependency";
                return std::nullopt;
            }
            const uint32_t length = readU32(lightingBytes, cursor);
            const uint64_t hash = readU64(lightingBytes, cursor + 4);
            cursor += 12;
            if (length == 0 || length > 1024 || length > lightingBytes.size() - cursor)
            {
                errorMessage = "invalid baked outdoor dependency path length";
                return std::nullopt;
            }
            const std::string path(reinterpret_cast<const char *>(lightingBytes.data() + cursor), length);
            if (!BakedLightingFormat::validDependencyPath(path))
            {
                errorMessage = "invalid baked outdoor dependency path";
                return std::nullopt;
            }
            result.dependencies.push_back({path, hash});
            cursor += length;
        }
        if (version >= 5)
        {
            if (lightingBytes.size() - cursor < 4 || readU32(lightingBytes, cursor) != pageCount / 2)
            {
                errorMessage = "invalid baked outdoor direct-sun page count";
                return std::nullopt;
            }
            cursor += 4;
            result.directSunPagesRle.reserve(pageCount / 2);
            for (uint32_t pageIndex = 0; pageIndex < pageCount / 2; ++pageIndex)
            {
                if (lightingBytes.size() - cursor < 12)
                {
                    errorMessage = "truncated baked outdoor direct-sun page";
                    return std::nullopt;
                }
                const uint32_t width = readU32(lightingBytes, cursor);
                const uint32_t height = readU32(lightingBytes, cursor + 4);
                const uint32_t byteCount = readU32(lightingBytes, cursor + 8);
                cursor += 12;
                const OutdoorLightmapAtlasPage &sunPage = result.atlasPages[pageIndex * 2];
                if (width != sunPage.width || height != sunPage.height || byteCount == 0
                    || byteCount > lightingBytes.size() - cursor
                    || !BakedLightingFormat::decodeRle(
                        lightingBytes, cursor, byteCount, size_t(width) * height, nullptr))
                {
                    errorMessage = "invalid baked outdoor direct-sun page dimensions or compression";
                    return std::nullopt;
                }
                result.directSunPagesRle.emplace_back(lightingBytes.begin() + cursor,
                    lightingBytes.begin() + cursor + byteCount);
                cursor += byteCount;
            }
        }
        if (cursor != lightingBytes.size() || result.dependencies.empty())
        {
            errorMessage = "invalid baked outdoor extension payload";
            return std::nullopt;
        }
    }
    else if (expectedPagePixelOffset != lightingBytes.size())
    {
        errorMessage = "outdoor lighting atlas payload does not consume the file";
        return std::nullopt;
    }

    result.facesByBModel.resize(outdoorMapData.bmodels.size());
    size_t faceRecordIndex = 0;
    size_t expectedVertexIndex = 0;

    for (size_t bModelIndex = 0; bModelIndex < outdoorMapData.bmodels.size(); ++bModelIndex)
    {
        const OutdoorBModel &bModel = outdoorMapData.bmodels[bModelIndex];
        std::vector<OutdoorBModelFaceLighting> &faceLighting = result.facesByBModel[bModelIndex];
        faceLighting.reserve(bModel.faces.size());

        for (size_t faceIndex = 0; faceIndex < bModel.faces.size(); ++faceIndex, ++faceRecordIndex)
        {
            const size_t recordOffset = faceRecordsOffset + faceRecordIndex * FaceRecordSize;
            const uint64_t sourceKey = readU64(lightingBytes, recordOffset);
            const uint32_t storedBModelIndex = readU32(lightingBytes, recordOffset + 8);
            const uint32_t storedFaceIndex = readU32(lightingBytes, recordOffset + 12);
            const uint16_t atlasPageIndex = readU16(lightingBytes, recordOffset + 16);
            const uint16_t flags = readU16(lightingBytes, recordOffset + 18);
            const uint32_t firstVertexIndex = readU32(lightingBytes, recordOffset + 20);
            const uint64_t expectedSourceKey = (static_cast<uint64_t>(bModelIndex) << 32) | faceIndex;
            const bool hasLightmap = (flags & FaceHasLightmap) != 0;

            if (sourceKey != expectedSourceKey
                || storedBModelIndex != bModelIndex
                || storedFaceIndex != faceIndex
                || firstVertexIndex != expectedVertexIndex
                || (flags & ~FaceKnownFlags) != 0
                || (atlasPageIndex != 0xffff && atlasPageIndex >= result.atlasPages.size())
                || (hasLightmap && atlasPageIndex == 0xffff)
                || (result.bakedSourcePages && hasLightmap && atlasPageIndex % 2 != 0))
            {
                errorMessage = "outdoor lighting face identity or atlas reference is invalid";
                return std::nullopt;
            }

            OutdoorBModelFaceLighting face = {};
            face.atlasPageIndex = atlasPageIndex;
            face.hasLightmap = hasLightmap;
            face.vertices.reserve(bModel.faces[faceIndex].vertexIndices.size());
            for (size_t localVertexIndex = 0;
                 localVertexIndex < bModel.faces[faceIndex].vertexIndices.size();
                 ++localVertexIndex, ++expectedVertexIndex)
            {
                const size_t vertexOffset = vertexRecordsOffset + expectedVertexIndex * VertexRecordSize;
                if (!std::isfinite(readFloat(lightingBytes, vertexOffset))
                    || !std::isfinite(readFloat(lightingBytes, vertexOffset + 4)))
                {
                    errorMessage = "nonfinite outdoor lightmap coordinates";
                    return std::nullopt;
                }
                face.vertices.push_back({
                    readFloat(lightingBytes, vertexOffset),
                    readFloat(lightingBytes, vertexOffset + 4),
                    readU32(lightingBytes, vertexOffset + 8),
                });
            }
            faceLighting.push_back(std::move(face));
        }
    }

    result.authoredLights.reserve(lightCount);
    for (size_t lightIndex = 0; lightIndex < lightCount; ++lightIndex)
    {
        const size_t recordOffset = lightRecordsOffset + lightIndex * LightRecordSize;
        const uint32_t type = readU32(lightingBytes, recordOffset + 4);
        const uint32_t flags = readU32(lightingBytes, recordOffset + 28);
        const uint32_t reserved0 = readU32(lightingBytes, recordOffset + 68);
        const uint32_t reserved1 = readU32(lightingBytes, recordOffset + 72);
        const uint32_t reserved2 = readU32(lightingBytes, recordOffset + 76);

        if (type > static_cast<uint32_t>(OutdoorAuthoredLightType::Directional)
            || (flags & ~LightKnownFlags) != 0
            || ((flags & LightGlobalObject) != 0
                && type != static_cast<uint32_t>(OutdoorAuthoredLightType::Directional))
            || ((flags & LightGlobalObject) != 0 && (flags & LightStaticObjectEligible) != 0)
            || reserved0 != 0
            || reserved1 != 0
            || reserved2 != 0)
        {
            errorMessage = "outdoor authored light record is invalid";
            return std::nullopt;
        }

        OutdoorAuthoredLight light = {};
        light.sourceObjectIndex = readU32(lightingBytes, recordOffset);
        light.type = static_cast<OutdoorAuthoredLightType>(type);
        light.position = {
            readFloat(lightingBytes, recordOffset + 8),
            readFloat(lightingBytes, recordOffset + 12),
            readFloat(lightingBytes, recordOffset + 16),
        };
        light.radius = readFloat(lightingBytes, recordOffset + 20);
        light.effectiveColorAbgr = readU32(lightingBytes, recordOffset + 24);
        light.flags = flags;
        light.sourceRotationLt = {
            readFloat(lightingBytes, recordOffset + 32),
            readFloat(lightingBytes, recordOffset + 36),
            readFloat(lightingBytes, recordOffset + 40),
            readFloat(lightingBytes, recordOffset + 44),
        };
        light.fovDegrees = readFloat(lightingBytes, recordOffset + 48);
        light.brightnessScale = readFloat(lightingBytes, recordOffset + 52);
        light.objectBrightnessScale = readFloat(lightingBytes, recordOffset + 56);
        light.sourceColorAbgr = readU32(lightingBytes, recordOffset + 60);
        light.lightGroupCrc32 = readU32(lightingBytes, recordOffset + 64);
        result.authoredLights.push_back(light);
    }

    result.indexProbes();
    result.measureOpenSky();
    return result;
}

bool OutdoorLightingDataLoader::loadLamps(
    const std::vector<uint8_t> &lampBytes,
    size_t lightingByteCount,
    OutdoorLightingData &lightingData,
    std::string &errorMessage) const
{
    constexpr std::array<uint8_t, 8> LampMagic = {'O', 'Y', 'M', 'L', 'M', 'P', '1', 0};
    constexpr uint32_t LampHeaderSize = 40;
    constexpr size_t LampRecordSize = 32;
    lightingData.localLightPages.clear();
    lightingData.bakedLamps.clear();
    lightingData.bakedLampRadius = 0.0f;

    if (lampBytes.size() < LampHeaderSize || !std::equal(LampMagic.begin(), LampMagic.end(), lampBytes.begin())
        || readU32(lampBytes, 8) != 1 || readU32(lampBytes, 12) != LampHeaderSize)
    {
        errorMessage = "invalid outdoor lamp data header";
        return false;
    }

    const size_t pairCount = lightingData.atlasPages.size() / 2;
    const uint32_t lampCount = readU32(lampBytes, 36);

    // The pages lie over one bake's sun/sky pairs: that bake's geometry, length and pairs.
    if (!lightingData.hasBakedSources() || readU64(lampBytes, 16) != lightingData.geometryHash
        || readU64(lampBytes, 24) != lightingByteCount || readU32(lampBytes, 32) != pairCount)
    {
        errorMessage = "outdoor lamp data was baked for other lighting";
        return false;
    }

    std::vector<OutdoorLightingData::LocalLightPage> pages(pairCount);
    size_t cursor = LampHeaderSize;

    for (size_t pageIndex = 0; pageIndex < pairCount; ++pageIndex)
    {
        if (lampBytes.size() - cursor < 16)
        {
            errorMessage = "truncated outdoor lamp page";
            return false;
        }

        OutdoorLightingData::LocalLightPage &page = pages[pageIndex];
        page.width = readU32(lampBytes, cursor);
        page.height = readU32(lampBytes, cursor + 4);
        const uint32_t lightBytes = readU32(lampBytes, cursor + 8);
        const uint32_t directionBytes = readU32(lampBytes, cursor + 12);
        cursor += 16;

        if (page.width == 0 && page.height == 0 && lightBytes == 0 && directionBytes == 0)
        {
            continue;
        }

        const OutdoorLightmapAtlasPage &sunPage = lightingData.atlasPages[pageIndex * 2];
        const size_t pixelCount = size_t(page.width) * page.height;

        if (page.width == 0 || page.width > sunPage.width || page.height == 0 || page.height > sunPage.height
            || lightBytes == 0 || directionBytes == 0 || lightBytes > lampBytes.size() - cursor
            || directionBytes > lampBytes.size() - cursor - lightBytes
            || !BakedLightingFormat::decodeRle(lampBytes, cursor, lightBytes, pixelCount, nullptr)
            || !BakedLightingFormat::decodeRle(lampBytes, cursor + lightBytes, directionBytes, pixelCount, nullptr))
        {
            errorMessage = "invalid outdoor lamp page dimensions or compression";
            return false;
        }

        page.lightRle.assign(lampBytes.begin() + cursor, lampBytes.begin() + cursor + lightBytes);
        cursor += lightBytes;
        page.directionRle.assign(lampBytes.begin() + cursor, lampBytes.begin() + cursor + directionBytes);
        cursor += directionBytes;
    }

    if (lampCount > (lampBytes.size() - cursor) / LampRecordSize)
    {
        errorMessage = "invalid outdoor lamp count";
        return false;
    }

    std::vector<OutdoorLightingData::BakedLamp> lamps;
    lamps.reserve(lampCount);
    float radius = 0.0f;

    for (uint32_t lampIndex = 0; lampIndex < lampCount; ++lampIndex)
    {
        OutdoorLightingData::BakedLamp lamp;
        lamp.decorationEntity = readU32(lampBytes, cursor);

        for (size_t axis = 0; axis < 3; ++axis)
        {
            lamp.position[axis] = readFloat(lampBytes, cursor + 4 + axis * 4);
            lamp.light[axis] = readFloat(lampBytes, cursor + 20 + axis * 4);
        }

        lamp.radius = readFloat(lampBytes, cursor + 16);
        cursor += LampRecordSize;
        const auto finite = [](float value) { return std::isfinite(value) && std::abs(value) < 10000000.0f; };

        if (!std::all_of(lamp.position.begin(), lamp.position.end(), finite) || !finite(lamp.radius)
            || lamp.radius <= 0.0f || !std::all_of(lamp.light.begin(), lamp.light.end(),
                [](float value) { return std::isfinite(value) && value >= 0.0f && value <= 4.0f; }))
        {
            errorMessage = "invalid outdoor lamp";
            return false;
        }

        lamps.push_back(lamp);
        radius += lamp.radius / float(lampCount);
    }

    // The sources the lamps were baked from follow (for tools/lighting/stale_bakes.py): validated, not kept.
    if (lampBytes.size() - cursor < 4)
    {
        errorMessage = "truncated outdoor lamp dependencies";
        return false;
    }

    const uint32_t dependencyCount = readU32(lampBytes, cursor);
    cursor += 4;

    for (uint32_t index = 0; index < dependencyCount; ++index)
    {
        if (lampBytes.size() - cursor < 12)
        {
            errorMessage = "truncated outdoor lamp dependency";
            return false;
        }

        const uint32_t length = readU32(lampBytes, cursor);
        cursor += 12;

        if (length == 0 || length > 1024 || length > lampBytes.size() - cursor
            || !BakedLightingFormat::validDependencyPath(
                std::string(reinterpret_cast<const char *>(lampBytes.data() + cursor), length)))
        {
            errorMessage = "invalid outdoor lamp dependency path";
            return false;
        }

        cursor += length;
    }

    if (cursor != lampBytes.size())
    {
        errorMessage = "invalid outdoor lamp data payload";
        return false;
    }

    lightingData.localLightPages = std::move(pages);
    lightingData.bakedLamps = std::move(lamps);
    lightingData.bakedLampRadius = radius;
    return true;
}

bool OutdoorLightingDataLoader::loadLandShade(
    const std::vector<uint8_t> &landShadeBytes,
    const std::vector<uint8_t> &lightingBytes,
    OutdoorLightingData &lightingData,
    std::string &errorMessage) const
{
    constexpr std::array<uint8_t, 8> LandShadeMagic = {'O', 'Y', 'M', 'L', 'S', 'H', '1', 0};
    constexpr uint32_t LandShadeHeaderSize = 48;
    constexpr size_t ProbeRecordSize = 44;
    constexpr uint32_t MaxCount = 1000000;
    // Shipped bakes hold at most 16 groups and 18 states; the overlap check below is quadratic in the states.
    constexpr uint32_t MaxGroupCount = 256;
    constexpr uint32_t MaxStateCount = 256;
    lightingData.landShadeGroups.clear();
    lightingData.landShadeStates.clear();
    lightingData.landShadeBaseSun.clear();
    lightingData.landShadeBaseSky.clear();
    lightingData.landShadeBaseProbes.clear();
    lightingData.landShadeSelection.clear();

    if (landShadeBytes.size() < LandShadeHeaderSize
        || !std::equal(LandShadeMagic.begin(), LandShadeMagic.end(), landShadeBytes.begin())
        || readU32(landShadeBytes, 8) != 1 || readU32(landShadeBytes, 12) != LandShadeHeaderSize)
    {
        errorMessage = "invalid outdoor land-shade data header";
        return false;
    }

    const uint32_t pageIndex = lightingData.terrainPageIndex;

    // The states lie over one bake's terrain pages: that bake's geometry and bytes.
    if (!lightingData.hasBakedSources() || pageIndex + 1 >= lightingData.atlasPages.size()
        || readU64(landShadeBytes, 16) != lightingData.geometryHash
        || readU64(landShadeBytes, 24) != BakedLightingFormat::contentHash(lightingBytes)
        || readU32(landShadeBytes, 32) != lightingData.atlasPages[pageIndex].width
        || readU32(landShadeBytes, 36) != lightingData.atlasPages[pageIndex].height)
    {
        errorMessage = "outdoor land-shade data was baked for other lighting";
        return false;
    }

    const OutdoorLightmapAtlasPage &sunPage = lightingData.atlasPages[pageIndex];
    const OutdoorLightmapAtlasPage &skyPage = lightingData.atlasPages[pageIndex + 1];
    const size_t pagePixels = size_t(sunPage.width) * sunPage.height;

    if (sunPage.pixelsBgra.size() != pagePixels || skyPage.pixelsBgra.size() != pagePixels)
    {
        errorMessage = "outdoor land-shade data needs the terrain pages' pixels";
        return false;
    }

    size_t faceCount = 0;

    for (const std::vector<OutdoorBModelFaceLighting> &faces : lightingData.facesByBModel)
    {
        faceCount += faces.size();
    }

    const uint32_t groupCount = readU32(landShadeBytes, 40);
    const uint32_t stateCount = readU32(landShadeBytes, 44);
    size_t cursor = LandShadeHeaderSize;
    const auto readCount = [&](uint32_t &value)
    {
        if (landShadeBytes.size() - cursor < 4)
        {
            return false;
        }
        value = readU32(landShadeBytes, cursor);
        cursor += 4;
        return value <= MaxCount;
    };

    if (groupCount > MaxGroupCount || stateCount > MaxStateCount)
    {
        errorMessage = "outdoor land-shade data has more groups or states than a bake makes";
        return false;
    }

    std::vector<OutdoorLightingData::LandShadeGroup> groups(groupCount);

    for (OutdoorLightingData::LandShadeGroup &group : groups)
    {
        uint32_t cogCount = 0;
        uint32_t groupFaceCount = 0;

        if (!readCount(cogCount) || !readCount(groupFaceCount) || groupFaceCount == 0
            || (size_t(cogCount) + groupFaceCount) * 4 > landShadeBytes.size() - cursor)
        {
            errorMessage = "invalid outdoor land-shade group";
            return false;
        }

        // The cogs name the group for tools; the game follows its faces.
        cursor += size_t(cogCount) * 4;
        group.faceIds.reserve(groupFaceCount);

        for (uint32_t index = 0; index < groupFaceCount; ++index, cursor += 4)
        {
            group.faceIds.push_back(readU32(landShadeBytes, cursor));

            if (group.faceIds.back() >= faceCount)
            {
                errorMessage = "outdoor land-shade group names a face the map does not have";
                return false;
            }
        }
    }

    std::vector<OutdoorLightingData::LandShadeState> states(stateCount);
    std::vector<bool> swapped(lightingData.probes.size(), false);

    for (OutdoorLightingData::LandShadeState &state : states)
    {
        uint32_t memberCount = 0;

        if (!readCount(memberCount) || memberCount == 0 || size_t(memberCount) * 4 > landShadeBytes.size() - cursor)
        {
            errorMessage = "invalid outdoor land-shade state groups";
            return false;
        }

        for (uint32_t index = 0; index < memberCount; ++index, cursor += 4)
        {
            const uint32_t group = readU32(landShadeBytes, cursor);

            if (group >= groups.size() || std::find(state.groups.begin(), state.groups.end(), group)
                != state.groups.end())
            {
                errorMessage = "invalid outdoor land-shade state groups";
                return false;
            }

            state.groups.push_back(group);
        }

        if (landShadeBytes.size() - cursor < 28)
        {
            errorMessage = "truncated outdoor land-shade state";
            return false;
        }

        state.x = readU32(landShadeBytes, cursor);
        state.y = readU32(landShadeBytes, cursor + 4);
        state.width = readU32(landShadeBytes, cursor + 8);
        state.height = readU32(landShadeBytes, cursor + 12);
        const std::array<uint32_t, 3> byteCounts = {readU32(landShadeBytes, cursor + 16),
            readU32(landShadeBytes, cursor + 20), readU32(landShadeBytes, cursor + 24)};
        cursor += 28;

        if (state.width == 0 || state.height == 0 || state.x >= sunPage.width || state.y >= sunPage.height
            || state.width > sunPage.width - state.x || state.height > sunPage.height - state.y)
        {
            errorMessage = "outdoor land-shade state lies outside the terrain page";
            return false;
        }

        const std::array<std::vector<uint8_t> *, 3> patches = {&state.sunRle, &state.skyRle, &state.directRle};

        for (size_t term = 0; term < patches.size(); ++term)
        {
            std::vector<uint8_t> *pPatch = patches[term];
            const uint32_t byteCount = byteCounts[term];

            if (byteCount == 0 || byteCount > landShadeBytes.size() - cursor
                || !BakedLightingFormat::decodeRle(landShadeBytes, cursor, byteCount,
                    size_t(state.width) * state.height, nullptr))
            {
                errorMessage = "invalid outdoor land-shade patch compression";
                return false;
            }

            pPatch->assign(landShadeBytes.begin() + cursor, landShadeBytes.begin() + cursor + byteCount);
            cursor += byteCount;
        }

        uint32_t probeCount = 0;

        if (!readCount(probeCount) || size_t(probeCount) * ProbeRecordSize > landShadeBytes.size() - cursor)
        {
            errorMessage = "invalid outdoor land-shade probe count";
            return false;
        }

        for (uint32_t index = 0; index < probeCount; ++index, cursor += ProbeRecordSize)
        {
            const uint32_t probeIndex = readU32(landShadeBytes, cursor);

            if (probeIndex >= lightingData.probes.size())
            {
                errorMessage = "outdoor land-shade state names a probe the bake does not have";
                return false;
            }

            OutdoorLightingData::Probe probe = lightingData.probes[probeIndex];
            size_t offset = cursor + 4;
            bool valid = true;

            for (std::array<float, 3> *pValues : {&probe.sun, &probe.sky, &probe.sunIndirect})
            {
                for (float &value : *pValues)
                {
                    value = readFloat(landShadeBytes, offset);
                    offset += 4;
                    valid = valid && std::isfinite(value) && value >= 0.0f && value <= 4.0f;
                }
            }

            probe.sunVisibility = readFloat(landShadeBytes, offset);
            valid = valid && std::isfinite(probe.sunVisibility) && probe.sunVisibility >= 0.0f
                && probe.sunVisibility <= 1.0f;

            if (!valid)
            {
                errorMessage = "invalid outdoor land-shade probe";
                return false;
            }

            state.probes.emplace_back(probeIndex, probe);
            swapped[probeIndex] = true;
        }
    }

    if (cursor != landShadeBytes.size())
    {
        errorMessage = "invalid outdoor land-shade data payload";
        return false;
    }

    // Two states that overlap are never laid together (selectLandShade takes the state of both groups instead): that
    // state must exist, or the land would take one of them where both shaded it.
    const auto overlap = [](const OutdoorLightingData::LandShadeState &a, const OutdoorLightingData::LandShadeState &b)
    {
        return a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;
    };
    const auto sorted = [](std::vector<uint32_t> groupIndices)
    {
        std::sort(groupIndices.begin(), groupIndices.end());
        return groupIndices;
    };
    std::set<std::vector<uint32_t>> stateGroups;

    for (const OutdoorLightingData::LandShadeState &state : states)
    {
        stateGroups.insert(sorted(state.groups));
    }

    for (size_t first = 0; first < states.size(); ++first)
    {
        for (size_t second = first + 1; second < states.size(); ++second)
        {
            if (!overlap(states[first], states[second]))
            {
                continue;
            }

            std::vector<uint32_t> both = states[first].groups;
            both.insert(both.end(), states[second].groups.begin(), states[second].groups.end());
            both = sorted(both);
            both.erase(std::unique(both.begin(), both.end()), both.end());

            if (!stateGroups.contains(both))
            {
                errorMessage = "overlapping outdoor land-shade states without the state of both";
                return false;
            }
        }
    }

    lightingData.landShadeBaseSun = sunPage.pixelsBgra;
    lightingData.landShadeBaseSky = skyPage.pixelsBgra;

    for (uint32_t index = 0; index < swapped.size(); ++index)
    {
        if (swapped[index])
        {
            lightingData.landShadeBaseProbes.emplace_back(index, lightingData.probes[index]);
        }
    }

    lightingData.landShadeGroups = std::move(groups);
    lightingData.landShadeStates = std::move(states);
    return true;
}
}
