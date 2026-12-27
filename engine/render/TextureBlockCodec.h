#pragma once

#include <bgfx/bgfx.h>

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string_view>

namespace OpenYAMM::Engine
{
// GPU texture encodings of cooked runtime files (sprite atlas pages, model textures): block-compressed, but for R8.
// Stable on-disk ids; never serialize bgfx's enum ordinals.
enum class TextureBlockCodec : uint64_t
{
    Bc7 = 1,
    Bc4 = 2,
    Bc5 = 3,
    Etc2Rgba = 4,
    EacR = 5,
    EacRg = 6,
    Bc1 = 7,
    Etc2Rgb = 8,
    // 4x4 blocks of 16 bytes (8 bits per texel), LDR: the android profile of colour textures.
    Astc4x4 = 9,
    // Uncompressed, one byte per texel: palette indices of indexed sprite atlases, which must stay exact.
    R8 = 10
};

// Throws for an unknown codec id.
bgfx::TextureFormat::Enum textureBlockFormat(TextureBlockCodec codec);
// Bytes of one level: whole 4x4 blocks, so a 1x1 or 2x2 level still takes one block (R8: one byte per texel).
size_t textureBlockBytes(TextureBlockCodec codec, int width, int height);
std::string_view textureBlockCodecName(TextureBlockCodec codec);
std::optional<TextureBlockCodec> parseTextureBlockCodec(std::string_view name);
}
