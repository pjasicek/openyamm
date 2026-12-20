#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/ImageAssetLoader.h"
#include "engine/models/GltfModelLoader.h"
#include "engine/render/CookedTexture.h"

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <exception>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <string_view>
#include <vector>

// Crafted model and image files a mod could ship (devdocs/modding/SECURITY.md): each is refused, never read out of
// bounds or decoded into gigabytes.

namespace
{
using namespace OpenYAMM;

void appendLittle32(std::vector<uint8_t> &bytes, uint32_t value)
{
    for (int shift = 0; shift < 32; shift += 8)
    {
        bytes.push_back(uint8_t(value >> shift));
    }
}

// A binary glTF of the JSON text and BIN chunk given (both padded to four bytes).
std::vector<uint8_t> glb(std::string json, std::vector<uint8_t> bin)
{
    while (json.size() % 4 != 0)
    {
        json += ' ';
    }
    while (bin.size() % 4 != 0)
    {
        bin.push_back(0);
    }
    std::vector<uint8_t> bytes;
    appendLittle32(bytes, 0x46546c67);
    appendLittle32(bytes, 2);
    appendLittle32(bytes, uint32_t(12 + 8 + json.size() + (bin.empty() ? 0 : 8 + bin.size())));
    appendLittle32(bytes, uint32_t(json.size()));
    appendLittle32(bytes, 0x4e4f534a);
    bytes.insert(bytes.end(), json.begin(), json.end());
    if (!bin.empty())
    {
        appendLittle32(bytes, uint32_t(bin.size()));
        appendLittle32(bytes, 0x004e4942);
        bytes.insert(bytes.end(), bin.begin(), bin.end());
    }
    return bytes;
}

// One triangle's positions, 36 bytes.
std::vector<uint8_t> triangleBin()
{
    const float positions[9] = {0, 0, 0, 1, 0, 0, 0, 1, 0};
    std::vector<uint8_t> bin(sizeof(positions));
    std::memcpy(bin.data(), positions, sizeof(positions));
    return bin;
}

std::string meshJson(const std::string &accessor, const std::string &bufferView, const std::string &buffer)
{
    return R"({"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0}],)"
        R"("meshes":[{"primitives":[{"attributes":{"POSITION":0}}]}],)"
        R"("accessors":[)" + accessor + R"(],"bufferViews":[)" + bufferView + R"(],"buffers":[)" + buffer + "]}";
}

Engine::ModelLoadResult loadModel(const std::vector<uint8_t> &bytes)
{
    return Engine::GltfModelLoader().loadBytes(bytes, "test/model.glb", nullptr);
}

std::vector<uint8_t> bmp24(int width, int height)
{
    const uint32_t rowBytes = uint32_t((width * 3 + 3) / 4 * 4);
    std::vector<uint8_t> bytes = {'B', 'M'};
    appendLittle32(bytes, 54 + rowBytes * uint32_t(height));
    appendLittle32(bytes, 0);
    appendLittle32(bytes, 54);
    appendLittle32(bytes, 40);
    appendLittle32(bytes, uint32_t(width));
    appendLittle32(bytes, uint32_t(height));
    bytes.insert(bytes.end(), {1, 0, 24, 0});
    for (int field = 0; field < 6; ++field)
    {
        appendLittle32(bytes, 0);
    }
    bytes.resize(bytes.size() + rowBytes * uint32_t(height), 0x80);
    return bytes;
}
}

TEST_CASE("asset reader hardening: a well-formed crafted model loads")
{
    const std::string json = meshJson(R"({"bufferView":0,"componentType":5126,"count":3,"type":"VEC3",)"
                                      R"("min":[0,0,0],"max":[1,1,0]})",
        R"({"buffer":0,"byteLength":36})", R"({"byteLength":36})");
    const Engine::ModelLoadResult result = loadModel(glb(json, triangleBin()));
    CHECK_MESSAGE(result, result.error);
}

TEST_CASE("asset reader hardening: a byte stride that wraps the accessor's size is refused")
{
    // 2^62 times four strides wraps to zero: cgltf_validate saw 12 bytes, the reads went 2^62 bytes past the buffer.
    const std::string json = meshJson(R"({"bufferView":0,"componentType":5126,"count":5,"type":"VEC3"})",
        R"({"buffer":0,"byteLength":36,"byteStride":4611686018427387904})", R"({"byteLength":36})");
    const Engine::ModelLoadResult result = loadModel(glb(json, triangleBin()));
    CHECK_FALSE(result);
    CHECK(result.error.find("lies outside its buffer") != std::string::npos);
}

TEST_CASE("asset reader hardening: an accessor without data cannot ask for a billion vertices")
{
    const std::string json = R"({"asset":{"version":"2.0"},"nodes":[{"mesh":0}],)"
        R"("meshes":[{"primitives":[{"attributes":{"POSITION":0}}]}],)"
        R"("accessors":[{"componentType":5126,"count":1073741824,"type":"VEC3"}]})";
    const Engine::ModelLoadResult result = loadModel(glb(json, {}));
    CHECK_FALSE(result);
    CHECK(result.error.find("more elements") != std::string::npos);
}

TEST_CASE("asset reader hardening: a data URI buffer longer than its text is refused before it is allocated")
{
    const std::string json = meshJson(R"({"bufferView":0,"componentType":5126,"count":3,"type":"VEC3"})",
        R"({"buffer":0,"byteLength":36})",
        R"({"byteLength":1099511627776,"uri":"data:application/octet-stream;base64,AAAA"})");
    const Engine::ModelLoadResult result = loadModel(glb(json, {}));
    CHECK_FALSE(result);
    CHECK(result.error.find("longer than its data") != std::string::npos);
}

TEST_CASE("asset reader hardening: a node chain deeper than the limit is refused")
{
    // Each node the child of the one before: the hierarchy walk recursed once per level (a stack overflow at about
    // a hundred thousand).
    std::string nodes;
    constexpr int Depth = 300;
    for (int index = 0; index < Depth; ++index)
    {
        nodes += (index == 0 ? "" : ",") + std::string("{")
            + (index + 1 < Depth ? R"("children":[)" + std::to_string(index + 1) + "]" : "") + "}";
    }
    const std::string json = R"({"asset":{"version":"2.0"},"nodes":[)" + nodes + "]}";
    const Engine::ModelLoadResult result = loadModel(glb(json, {}));
    CHECK_FALSE(result);
    CHECK(result.error.find("deeper") != std::string::npos);
}

TEST_CASE("asset reader hardening: a .png that is not a PNG is refused, not sniffed as another format")
{
    const std::vector<uint8_t> bytes = bmp24(2, 2);
    const Engine::ImageDecodeOptions options = {};
    CHECK_FALSE(Engine::decodeImagePixelsBgra(bytes, "mod/assets/icon.png", options));
    const std::optional<Engine::ImagePixelsBgra> bitmap = Engine::decodeImagePixelsBgra(bytes, "x/icon.bmp", options);
    REQUIRE(bitmap);
    CHECK(bitmap->width == 2);
}

TEST_CASE("asset reader hardening: images larger than the size limit are refused before they are decoded")
{
    const Engine::ImageDecodeOptions options = {};

    // A PNG whose IHDR claims 100000 by 100000 pixels.
    std::vector<uint8_t> png = {0x89, 'P', 'N', 'G', '\r', '\n', 0x1a, '\n', 0, 0, 0, 13, 'I', 'H', 'D', 'R',
        0x00, 0x01, 0x86, 0xa0, 0x00, 0x01, 0x86, 0xa0, 8, 6, 0, 0, 0, 0, 0, 0, 0};
    CHECK_FALSE(Engine::decodeImagePixelsBgra(png, "x/huge.png", options));

    // A BMP header of 100000 by 100000 pixels with no pixels behind it.
    std::vector<uint8_t> bitmap = bmp24(1, 1);
    for (const size_t offset : {size_t(18), size_t(22)})
    {
        bitmap[offset] = 0xa0;
        bitmap[offset + 1] = 0x86;
        bitmap[offset + 2] = 0x01;
        bitmap[offset + 3] = 0x00;
    }
    CHECK_FALSE(Engine::decodeImagePixelsBgra(bitmap, "x/huge.bmp", options));

    // A 900-byte PCX that claims 65536 by 65536 pixels: 16 GiB were allocated before its scanlines were read.
    std::vector<uint8_t> pcx(128 + 769, 0);
    pcx[0] = 0x0a;
    pcx[2] = 1;
    pcx[3] = 8;
    pcx[8] = pcx[9] = pcx[10] = pcx[11] = 0xff;
    pcx[65] = 1;
    pcx[66] = pcx[67] = 0xff;
    pcx[128] = 0x0c;
    CHECK_FALSE(Engine::decodeImagePixelsBgra(pcx, "x/huge.pcx", options));
    // Within the size limit, but far too short for 4097 scanlines of 4097 bytes.
    pcx[8] = pcx[10] = 0x00;
    pcx[9] = pcx[11] = 0x10;
    pcx[66] = 0x01;
    pcx[67] = 0x10;
    CHECK_FALSE(Engine::decodeImagePixelsBgra(pcx, "x/short.pcx", options));
}

TEST_CASE("asset reader hardening: the BMP header check before SDL_LoadBMP_IO refuses a huge declared size")
{
    // The check a save's preview image and the maps' indexed bitmaps pass before SDL allocates the surface.
    std::vector<uint8_t> bitmap = bmp24(2, 3);
    CHECK(Engine::bmpHeaderWithinLimits(bitmap));

    // 100000 pixels wide; then 100000 tall, top down (a negative height).
    std::vector<uint8_t> wide = bitmap;
    wide[18] = 0xa0;
    wide[19] = 0x86;
    wide[20] = 0x01;
    CHECK_FALSE(Engine::bmpHeaderWithinLimits(wide));
    std::vector<uint8_t> tall = bitmap;
    const uint32_t minusHundredThousand = uint32_t(-100000);
    for (size_t index = 0; index < 4; ++index)
    {
        tall[22 + index] = uint8_t(minusHundredThousand >> (8 * index));
    }
    CHECK_FALSE(Engine::bmpHeaderWithinLimits(tall));

    // No size, or not a BMP.
    CHECK_FALSE(Engine::bmpHeaderWithinLimits(std::vector<uint8_t>(bitmap.begin(), bitmap.begin() + 20)));
    std::vector<uint8_t> notBitmap = bitmap;
    notBitmap[0] = 'X';
    CHECK_FALSE(Engine::bmpHeaderWithinLimits(notBitmap));
}

// The shipped models that failed to load before the limits above, each by its path and a part of its error. Each one
// must still fail for that reason; one that loads, or fails otherwise, fails the scan.
namespace
{
struct KnownModelFailure
{
    std::string_view path;
    std::string_view error;
};

constexpr std::array<KnownModelFailure, 0> KnownModelFailures = {};
}

// Every shipped model, cooked texture and PNG still loads with the limits above. Slow (minutes): skipped in the
// shards, run by tests/fuzz/hardening_scans.sh after a limit changes and before a release.
TEST_CASE("asset reader hardening: every shipped model, cooked texture and image still loads" * doctest::skip())
{
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    const std::filesystem::path assetRoot = sourceRoot / "assets_dev";
    Engine::AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, assetRoot, Engine::AssetScaleTier::X1));
    const Engine::GltfModelLoader loader;
    const Engine::ImageDecodeOptions options = {};
    size_t models = 0;
    size_t textures = 0;
    size_t images = 0;
    size_t knownFailures = 0;

    for (const char *pFolder : {"engine", "worlds"})
    {
        for (const std::filesystem::directory_entry &entry :
            std::filesystem::recursive_directory_iterator(assetRoot / pFolder))
        {
            if (!entry.is_regular_file())
            {
                continue;
            }
            const std::string extension = entry.path().extension().string();
            const std::string virtualPath = entry.path().lexically_relative(assetRoot).generic_string();
            if (extension == ".glb")
            {
                const Engine::ModelLoadResult result = loader.load(assetFileSystem, virtualPath);
                // Every model loads (review S5#11), except the known failures below, each by its path and its error.
                const auto known = std::find_if(KnownModelFailures.begin(), KnownModelFailures.end(),
                    [&virtualPath](const KnownModelFailure &failure) { return virtualPath == failure.path; });

                const std::string message = virtualPath + ": " + (result ? "loads" : result.error);

                if (known != KnownModelFailures.end())
                {
                    // Still failing, and for its known reason; once it loads, it comes off the list.
                    CHECK_MESSAGE((!result && result.error.find(known->error) != std::string::npos), message);
                    ++knownFailures;
                }
                else
                {
                    CHECK_MESSAGE(bool(result), message);
                }

                ++models;
                continue;
            }
            if (extension != ".oytex" && extension != ".png")
            {
                continue;
            }
            std::ifstream file(entry.path(), std::ios::binary);
            const std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
            if (extension == ".png")
            {
                CHECK_MESSAGE(Engine::decodeImagePixelsBgra(bytes, virtualPath, options).has_value(), virtualPath);
                ++images;
                continue;
            }
            bool decoded = true;
            try
            {
                Engine::decodeCookedTexture(bytes);
            }
            catch (const std::exception &)
            {
                decoded = false;
            }
            CHECK_MESSAGE(decoded, virtualPath);
            ++textures;
        }
    }
    MESSAGE("models " << models << ", cooked textures " << textures << ", images " << images);
    // Each class was scanned, and every known failure was met (a path gone from the content is taken off the list).
    CHECK(models > 0);
    CHECK(textures > 0);
    CHECK(images > 0);
    CHECK(knownFailures == KnownModelFailures.size());
}
