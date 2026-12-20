#pragma once

#include "engine/TextTable.h"
#include "game/content/ContentModTables.h"

#include <doctest/doctest.h>

#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

// Shared by the tests of content mods (mod.yml format 2): the fixtures in tests/fixtures/content_mods, the game's own
// map_stats.txt as rows, and short ways to write a mod's file.
namespace OpenYAMM::Tests
{
using ContentModRows = std::vector<std::vector<std::string>>;

inline std::filesystem::path contentModFixtureRoot()
{
    return std::filesystem::path(OPENYAMM_SOURCE_DIR) / "tests" / "fixtures" / "content_mods";
}

inline std::string readContentModTestFile(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    REQUIRE_MESSAGE(file.is_open(), path.string());
    std::ostringstream text;
    text << file.rdbuf();
    return text.str();
}

inline void writeContentModTestFile(const std::filesystem::path &path, const std::string &contents)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << contents;
}

// A copy of one fixture mods folder in a temporary folder of its own, for a test that changes it.
inline std::filesystem::path copyContentModFixture(const std::string &name)
{
    const uint64_t tickCount = static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path root =
        std::filesystem::temp_directory_path() / ("openyamm_content_mods_" + std::to_string(tickCount));
    std::filesystem::create_directories(root);
    std::filesystem::copy(contentModFixtureRoot() / name, root / "mods", std::filesystem::copy_options::recursive);
    return root;
}

// The game's map_stats.txt as its loader reads it.
inline ContentModRows shippedMapStatsRows()
{
    const std::string text = readContentModTestFile(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev" / "engine" / "data_tables" / "map_stats.txt");
    const std::optional<OpenYAMM::Engine::TextTable> table = OpenYAMM::Engine::TextTable::parseTabSeparated(text);
    REQUIRE(table.has_value());
    ContentModRows rows;

    for (size_t rowIndex = 0; rowIndex < table->getRowCount(); ++rowIndex)
    {
        rows.push_back(table->getRow(rowIndex));
    }

    return rows;
}

inline OpenYAMM::Game::ContentModTableContribution contentModContribution(
    const std::string &mod,
    OpenYAMM::Game::ContentModOperation operation,
    const std::string &text,
    std::vector<std::string> dependencies = {})
{
    OpenYAMM::Game::ContentModTableContribution contribution;
    contribution.mod = mod;
    contribution.operation = operation;
    contribution.file = operation == OpenYAMM::Game::ContentModOperation::Append ? "tables/new.yml"
                                                                                  : "tables/patch.yml";
    contribution.text = text;
    contribution.dependencies = std::move(dependencies);
    return contribution;
}

// Every diagnostic's text on its own line, for a failure message and for searching.
inline std::string contentModDiagnosticText(const std::vector<OpenYAMM::Game::ContentModDiagnostic> &diagnostics)
{
    std::string text;

    for (const OpenYAMM::Game::ContentModDiagnostic &diagnostic : diagnostics)
    {
        text += diagnostic.text() + "\n";
    }

    return text;
}

inline bool textContains(const std::string &text, const std::string &part)
{
    return text.find(part) != std::string::npos;
}
}
