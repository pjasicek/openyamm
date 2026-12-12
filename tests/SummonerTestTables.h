#pragma once

#include "engine/TextTable.h"

#include "doctest/doctest.h"

#include <filesystem>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

namespace OpenYAMM::Tests
{
// A monster table (monster_data.txt or monster_descriptors.txt) as the game composes it for the Summoner: the engine's
// rows, then the Summoner layer's own (the Fiend's rows, assets_dev/engine/layers/summoner/layer.yml).
inline std::vector<std::vector<std::string>> summonerMonsterTableRows(const std::string &tableName)
{
    const std::filesystem::path root = std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine";
    const std::string stem = tableName.substr(0, tableName.rfind('.'));
    std::vector<std::vector<std::string>> rows;

    for (const std::filesystem::path &path :
         {root / "data_tables" / tableName, root / "layers/summoner" / (stem + ".append.txt")})
    {
        std::ifstream file(path);
        REQUIRE_MESSAGE(file.good(), path.string());
        std::stringstream text;
        text << file.rdbuf();
        const std::optional<Engine::TextTable> table = Engine::TextTable::parseTabSeparated(text.str());
        REQUIRE(table.has_value());

        for (size_t index = 0; index < table->getRowCount(); ++index)
        {
            rows.push_back(table->getRow(index));
        }
    }

    return rows;
}
}
