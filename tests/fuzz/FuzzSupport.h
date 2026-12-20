#pragma once

// Helpers shared by the file reader fuzz targets (README.md).

#include <cstdint>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>

namespace OpenYAMM::Fuzz
{
// A shipped file the target needs beside its input (the map a companion file belongs to), under assets_dev unless
// the environment variable `override` names another path.
inline std::filesystem::path assetPath(const char *pRelativePath, const char *pOverride)
{
    const char *pValue = pOverride != nullptr ? std::getenv(pOverride) : nullptr;

    if (pValue != nullptr && pValue[0] != '\0')
    {
        return pValue;
    }

    return std::filesystem::path(OPENYAMM_FUZZ_ASSETS_DIR) / pRelativePath;
}

// The whole file; stops the target when it is missing, so a run never fuzzes against nothing.
inline std::vector<uint8_t> readRequiredFile(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);

    if (!file)
    {
        std::cerr << "fuzz target: cannot read " << path.string() << '\n';
        std::abort();
    }

    return std::vector<uint8_t>(std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>());
}

inline void writeLittleEndian(std::vector<uint8_t> &bytes, size_t offset, uint64_t value, size_t byteCount)
{
    for (size_t index = 0; index < byteCount && offset + index < bytes.size(); ++index)
    {
        bytes[offset + index] = uint8_t(value >> (8 * index));
    }
}

inline uint64_t fnv1a64(const std::vector<uint8_t> &bytes)
{
    uint64_t value = 14695981039346656037ULL;

    for (const uint8_t byte : bytes)
    {
        value ^= byte;
        value *= 1099511628211ULL;
    }

    return value;
}
}
