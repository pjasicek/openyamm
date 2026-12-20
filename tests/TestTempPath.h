#pragma once

#include <filesystem>
#include <random>
#include <string>

// A file or folder in the temporary folder that only this test process uses: several test runs at once (parallel
// shards, two agents' runs) never write the same name. `name` keeps its extension: "openyamm_x.oysav" becomes
// "openyamm_x_<token>.oysav", the token the same for the whole process.
namespace OpenYAMM::Tests
{
inline const std::string &processTempToken()
{
    static const std::string token = []
    {
        std::random_device device;
        return std::to_string(device()) + std::to_string(device() & 0xffffu);
    }();
    return token;
}

inline std::filesystem::path processTempPath(const std::string &name)
{
    const std::filesystem::path path(name);
    const std::string stem = path.stem().string();
    const std::string extension = path.extension().string();
    return std::filesystem::temp_directory_path() / (stem + "_" + processTempToken() + extension);
}
}
