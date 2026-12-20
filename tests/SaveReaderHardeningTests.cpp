#include "doctest/doctest.h"

#include "game/maps/SaveGame.h"
#include "game/maps/SaveSections.h"
#include "game/party/Party.h"
#include "tests/TestTempPath.h"

#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
void writeCount(std::vector<uint8_t> &bytes, size_t offset, uint64_t count)
{
    std::memcpy(bytes.data() + offset, &count, sizeof(count));
}
}

TEST_CASE("save reader hardening: a party of more members than the party holds is refused")
{
    Party::Snapshot party;
    party.members.resize(Party::MaxMembers);
    Party::Snapshot read;
    REQUIRE(SaveSections::decodeCharacters(SaveSections::encodeCharacters(party), read));
    CHECK_EQ(read.members.size(), Party::MaxMembers);

    // Party::characterBuffs has a row per member up to MaxMembers: a seventh member would index past it.
    party.members.resize(Party::MaxMembers + 1);
    CHECK_FALSE(SaveSections::decodeCharacters(SaveSections::encodeCharacters(party), read));

    GameSaveData data = {};
    data.party.members.resize(Party::MaxMembers + 1);
    std::string error;
    CHECK_FALSE(SaveSections::decodeGame(SaveSections::encodeGame(data), error));
}

TEST_CASE("save reader hardening: a forged member count is refused without room made for it")
{
    Party::Snapshot party;
    party.members.resize(1);
    std::vector<uint8_t> bytes = SaveSections::encodeCharacters(party);
    REQUIRE(bytes.size() > sizeof(uint64_t));
    Party::Snapshot read;

    // As many members as there are bytes left: before, room for that many characters was made up front (a large save
    // asked for gigabytes); now it is refused when the bytes run out.
    writeCount(bytes, 0, bytes.size() - sizeof(uint64_t));
    CHECK_FALSE(SaveSections::decodeCharacters(bytes, read));

    writeCount(bytes, 0, uint64_t(1) << 60);
    CHECK_FALSE(SaveSections::decodeCharacters(bytes, read));
}

TEST_CASE("save reader hardening: a save file over the size limit is refused before it is read")
{
    const std::filesystem::path path =
        OpenYAMM::Tests::processTempPath("openyamm_save_reader_hardening_large.oysav");
    {
        std::ofstream file(path, std::ios::binary | std::ios::trunc);
        file << "OYSAVE1";
    }

    // A sparse file: no disk space is used.
    std::filesystem::resize_file(path, SaveFileSizeLimit + 1);
    std::string error;
    CHECK_FALSE(loadGameDataFromPath(path, error));
    CHECK_NE(error.find("larger than"), std::string::npos);
    error.clear();
    CHECK_FALSE(loadGameSaveSummaryFromPath(path, error));
    std::filesystem::remove(path);
}
