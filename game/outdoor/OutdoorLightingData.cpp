#include "game/outdoor/OutdoorLightingData.h"

#include "game/outdoor/OutdoorMapData.h"
#include "game/render/lighting/BakedLightingFormat.h"

#include <algorithm>
#include <array>
#include <cmath>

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
    for (uint32_t index = 0; index < probes.size(); ++index)
    {
        const Probe &probe = probes[index];

        if (probe.sunVisibility < EnclosedSunVisibility && ambient(probe) < brightestAmbient * EnclosedAmbientShare)
        {
            continue;
        }

        const int32_t x = int32_t(std::floor(probe.position[0] / 512.0f));
        const int32_t y = int32_t(std::floor(probe.position[1] / 512.0f));
        probesByCell[probeCellKey(x, y)].push_back(index);
    }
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
}
