#pragma once

#include "game/maps/SaveGame.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <bit>
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

// Tests that turn a save into an older version's cut what each later version added. These are the bytes version 214
// added to every indoor map state (docs/SAVED_MAP_STATE_IDENTITY.md): its revealed automap line keys, an empty
// list in a test's save, and its placed actor count; version 216's Summoner pets: the party's pet list (empty in a
// test's save) and every actor's pet kind and owner; version 217's Summoning spells: every character's Spirit Link,
// last pet kind and Greater Summoning, and every actor's Bulwark taunt. Version 215's layer list in the summary is no
// longer written (218), so a save turned into 215 to 217 lacks it.
namespace SaveIndoorResetCarryCuts
{
inline std::vector<uint8_t> serialize(const OpenYAMM::Game::GameSaveData &save)
{
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_reset_carry_cut_" + std::to_string(ticks) + ".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);
    std::ifstream file(path, std::ios::binary);
    std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    file.close();
    std::filesystem::remove(path);
    return bytes;
}

// The save with every indoor map state's placed actor count set to `count`, which keeps its size.
inline OpenYAMM::Game::GameSaveData withPlacedActorCounts(const OpenYAMM::Game::GameSaveData &save, uint32_t count)
{
    OpenYAMM::Game::GameSaveData marked = save;
    marked.indoorScene.placedActorCount = count;

    for (auto &[key, state] : marked.indoorSceneStates)
    {
        state.placedActorCount = count;
    }

    return marked;
}

inline std::vector<size_t> summonerPetOffsets(const OpenYAMM::Game::GameSaveData &save);

// The offsets, in `save` as it serializes, of each byte versions 214, 216 and 217 added.
inline std::vector<size_t> offsets(const OpenYAMM::Game::GameSaveData &save)
{
    const std::vector<uint8_t> first = serialize(withPlacedActorCounts(save, 0x5a5a5a5au));
    const std::vector<uint8_t> second = serialize(withPlacedActorCounts(save, 0xa5a5a5a5u));
    REQUIRE_EQ(first.size(), second.size());
    std::vector<size_t> cuts;

    for (size_t index = 0; index < first.size();)
    {
        if (first[index] == second[index])
        {
            ++index;
            continue;
        }

        // The count, and before it the line keys: an empty list, its zero length.
        REQUIRE(index >= sizeof(uint64_t));
        REQUIRE(index + sizeof(uint32_t) <= first.size());

        for (size_t offset = index - sizeof(uint64_t); offset < index; ++offset)
        {
            REQUIRE_EQ(first[offset], 0);
        }

        for (size_t offset = index - sizeof(uint64_t); offset < index + sizeof(uint32_t); ++offset)
        {
            cuts.push_back(offset);
        }

        index += sizeof(uint32_t);
    }

    const std::vector<size_t> petCuts = summonerPetOffsets(save);
    cuts.insert(cuts.end(), petCuts.begin(), petCuts.end());
    return cuts;
}

// The save with version 217's fields set to markers, which keeps its size: every character's Spirit Link, last pet
// kind and Greater Summoning, and every actor's Bulwark taunt.
inline constexpr uint32_t SummoningSpellMarker = 0x5a5a5a5au;

// Version 240 added the party's quest history: its cleared quest bits and its quest marks, two lists that are empty in a
// test's save, with the untracked flag between them, which finds them.
inline std::vector<size_t> questHistoryOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    OpenYAMM::Game::GameSaveData marked = save;
    REQUIRE(marked.party.campaign.clearedQuestBits.empty());
    REQUIRE(marked.party.questMarks.empty());
    marked.party.campaign.questHistoryUntracked = !save.party.campaign.questHistoryUntracked;
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> changed = serialize(marked);
    REQUIRE_EQ(plain.size(), changed.size());
    const auto flag = std::mismatch(plain.begin(), plain.end(), changed.begin()).first;
    REQUIRE(flag != plain.end());
    const size_t offset = size_t(flag - plain.begin());
    std::vector<size_t> cuts;

    for (size_t index = offset - sizeof(uint64_t); index <= offset + sizeof(uint64_t); ++index)
    {
        REQUIRE((index == offset || plain.at(index) == 0));
        cuts.push_back(index);
    }

    return cuts;
}

// Version 234 added the sixth member's row of character buffs (empty in a test's save): all of its bytes, found by its
// first and last fields.
inline std::vector<size_t> sixthMemberBuffOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    using namespace OpenYAMM::Game;
    GameSaveData marked = save;
    auto &row = marked.party.characterBuffs[5];
    row.front().remainingSeconds = std::bit_cast<float>(SummoningSpellMarker);
    row.back().displaySpellId = SummoningSpellMarker;
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> changed = serialize(marked);
    REQUIRE_EQ(plain.size(), changed.size());
    const auto first = std::mismatch(plain.begin(), plain.end(), changed.begin()).first;
    const auto end = std::mismatch(plain.rbegin(), plain.rend(), changed.rbegin()).first.base();
    REQUIRE(first < end);
    REQUIRE_EQ(size_t(end - first) % CharacterBuffCount, 0);
    std::vector<size_t> cuts;

    for (auto it = first; it != end; ++it)
    {
        REQUIRE_EQ(*it, 0);
        cuts.push_back(size_t(it - plain.begin()));
    }

    // Version 240's bytes come after: a save older than 234 lacks them too.
    const std::vector<size_t> historyCuts = questHistoryOffsets(save);
    cuts.insert(cuts.end(), historyCuts.begin(), historyCuts.end());
    return cuts;
}

// Version 241 added the co-op players' shared pouch at the end of the party's record: an empty list in a test's save,
// its zero length.
inline std::vector<size_t> sharedPouchOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    REQUIRE(save.party.campaign.sharedPouch.empty());
    OpenYAMM::Game::GameSaveData withItem = save;
    withItem.party.campaign.sharedPouch.emplace_back();
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> changed = serialize(withItem);
    const auto difference = std::mismatch(plain.begin(), plain.end(), changed.begin(), changed.end()).first;
    const size_t first = size_t(difference - plain.begin());
    REQUIRE(first + sizeof(uint64_t) <= plain.size());
    std::vector<size_t> cuts;

    for (size_t offset = first; offset < first + sizeof(uint64_t); ++offset)
    {
        REQUIRE_EQ(plain[offset], 0);
        cuts.push_back(offset);
    }

    return cuts;
}

inline void eraseSharedPouch(const OpenYAMM::Game::GameSaveData &save, std::vector<uint8_t> &bytes)
{
    REQUIRE_EQ(serialize(save).size(), bytes.size());
    const std::vector<size_t> cuts = sharedPouchOffsets(save);
    bytes.erase(bytes.begin() + std::ptrdiff_t(cuts.front()), bytes.begin() + std::ptrdiff_t(cuts.back() + 1));
}

// Version 244 added Light, Dark, Physical and Magic to each character's four resistance sets and two immunity sets
// (zero in a test's save).
inline std::vector<size_t> higherResistanceOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    using namespace OpenYAMM::Game;
    GameSaveData marked = save;
    size_t characterCount = 0;
    const auto markCharacter = [&characterCount](Character &character)
    {
        for (CharacterResistanceSet *pSet : {&character.baseResistances, &character.permanentBonuses.resistances,
                 &character.temporaryEventBonuses.resistances, &character.magicalBonuses.resistances})
        {
            pSet->light = pSet->dark = pSet->physical = pSet->magic = int(SummoningSpellMarker);
        }
        for (CharacterResistanceImmunitySet *pSet : {&character.permanentImmunities, &character.magicalImmunities})
        {
            pSet->light = pSet->dark = pSet->physical = pSet->magic = true;
        }
        ++characterCount;
    };
    for (Character &member : marked.party.members)
    {
        markCharacter(member);
    }
    for (AdventurersInnMember &innMember : marked.party.adventurersInnMembers)
    {
        markCharacter(innMember.character);
    }
    for (Mm9PartyHireling &hireling : marked.party.mm9Hirelings)
    {
        markCharacter(hireling.character);
    }
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> changed = serialize(marked);
    REQUIRE_EQ(plain.size(), changed.size());
    std::vector<size_t> cuts;
    for (size_t i = 0; i < plain.size(); ++i)
    {
        if (plain[i] != changed[i])
        {
            REQUIRE_EQ(plain[i], 0);
            cuts.push_back(i);
        }
    }
    REQUIRE_EQ(cuts.size(), characterCount * (4 * 4 * sizeof(int32_t) + 2 * 4 * sizeof(bool)));
    return cuts;
}

// Version 231 added every buff's display spell (PartyBuffState::displaySpellId; zero in a test's save): the party's
// buffs, the members' and the MM9 hirelings'. A save older than it lacks version 234's row, 241's pouch and
// 244's resistances too.
inline std::vector<size_t> buffDisplaySpellOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    using namespace OpenYAMM::Game;
    GameSaveData marked = save;
    for (PartyBuffState &buff : marked.party.partyBuffs)
    {
        buff.displaySpellId = SummoningSpellMarker;
    }
    for (size_t member = 0; member < 5; ++member)
    {
        for (CharacterBuffState &buff : marked.party.characterBuffs[member])
        {
            buff.displaySpellId = SummoningSpellMarker;
        }
    }
    for (Mm9PartyHireling &hireling : marked.party.mm9Hirelings)
    {
        for (CharacterBuffState &buff : hireling.buffs)
        {
            buff.displaySpellId = SummoningSpellMarker;
        }
    }
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> changed = serialize(marked);
    REQUIRE_EQ(plain.size(), changed.size());
    std::vector<size_t> cuts;
    for (size_t i = 0; i < plain.size(); ++i)
    {
        if (plain[i] != changed[i])
        {
            REQUIRE_EQ(plain[i], 0);
            cuts.push_back(i);
        }
    }
    const size_t buffCount = PartyBuffCount + (5 + save.party.mm9Hirelings.size()) * CharacterBuffCount;
    REQUIRE_EQ(cuts.size(), sizeof(uint32_t) * buffCount);
    const std::vector<size_t> rowCuts = sixthMemberBuffOffsets(save);
    cuts.insert(cuts.end(), rowCuts.begin(), rowCuts.end());
    const std::vector<size_t> pouchCuts = sharedPouchOffsets(save);
    cuts.insert(cuts.end(), pouchCuts.begin(), pouchCuts.end());
    const std::vector<size_t> resistanceCuts = higherResistanceOffsets(save);
    cuts.insert(cuts.end(), resistanceCuts.begin(), resistanceCuts.end());
    std::sort(cuts.begin(), cuts.end());
    return cuts;
}

// Version 229 added four bytes per saved map. Flip all four to locate them even for non-default settings.
inline std::vector<size_t> mapDoomfallOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    using namespace OpenYAMM::Game;
    GameSaveData marked = save;
    const auto flip = [](DoomfallOptions &options)
    {
        options.difficulty = options.difficulty ? 0 : 1;
        options.density = options.density ? 0 : 1;
        options.bosses = options.bosses ? 0 : 1;
        options.densityRewards = !options.densityRewards;
    };
    flip(marked.outdoorWorld.doomfall);
    flip(marked.indoorScene.doomfall);
    for (auto &[key, state] : marked.outdoorWorldStates)
    {
        flip(state.doomfall);
    }
    for (auto &[key, state] : marked.indoorSceneStates)
    {
        flip(state.doomfall);
    }
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> changed = serialize(marked);
    REQUIRE_EQ(plain.size(), changed.size());
    std::vector<size_t> cuts;
    for (size_t i = 0; i < plain.size(); ++i)
    {
        if (plain[i] != changed[i])
        {
            cuts.push_back(i);
        }
    }
    REQUIRE_EQ(cuts.size(), 4 * (2 + save.outdoorWorldStates.size() + save.indoorSceneStates.size()));
    // Version 231's bytes come after: a save older than 229 lacks them too.
    const std::vector<size_t> buffCuts = buffDisplaySpellOffsets(save);
    cuts.insert(cuts.end(), buffCuts.begin(), buffCuts.end());
    std::sort(cuts.begin(), cuts.end());
    return cuts;
}

// Version 226 added the last party buff (Guardian Angel) and, for MAW, an optional Create Food day.
// The tests start with both empty. Find the buff by its first and last fields, and the day by its presence bit.
inline std::vector<size_t> restoredSpellOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    using namespace OpenYAMM::Game;
    GameSaveData marked = save;
    PartyBuffState &ward = marked.party.partyBuffs[size_t(PartyBuffId::GuardianAngel)];
    ward.remainingSeconds = std::bit_cast<float>(SummoningSpellMarker);
    ward.casterMemberIndex = SummoningSpellMarker;
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> withWard = serialize(marked);
    REQUIRE_EQ(plain.size(), withWard.size());
    const auto first = std::mismatch(plain.begin(), plain.end(), withWard.begin()).first;
    const auto end = std::mismatch(plain.rbegin(), plain.rend(), withWard.rbegin()).first.base();
    REQUIRE(first < end);
    std::vector<size_t> cuts;

    for (auto it = first; it != end; ++it)
    {
        REQUIRE_EQ(*it, 0);
        cuts.push_back(size_t(it - plain.begin()));
    }

    if (save.mawState)
    {
        REQUIRE_FALSE(save.party.rulesetState.createdFoodDay);
        marked = save;
        marked.party.rulesetState.createdFoodDay = 1;
        const std::vector<uint8_t> withFood = serialize(marked);
        REQUIRE_EQ(withFood.size(), plain.size() + sizeof(int32_t));
        const auto day = std::mismatch(plain.begin(), plain.end(), withFood.begin()).first;
        REQUIRE(day != plain.end());
        cuts.push_back(size_t(day - plain.begin()));
    }

    REQUIRE_FALSE(save.party.campaign.lastTemple);
    marked = save;
    marked.party.campaign.lastTemple.emplace();
    const std::vector<uint8_t> withTemple = serialize(marked);
    const auto temple = std::mismatch(plain.begin(), plain.end(), withTemple.begin()).first;
    REQUIRE(temple != plain.end());
    cuts.push_back(size_t(temple - plain.begin()));
    const std::vector<size_t> mapCuts = mapDoomfallOffsets(save);
    cuts.insert(cuts.end(), mapCuts.begin(), mapCuts.end());
    std::sort(cuts.begin(), cuts.end());
    return cuts;
}

inline void eraseRestoredSpells(const OpenYAMM::Game::GameSaveData &save, std::vector<uint8_t> &bytes)
{
    const std::vector<size_t> cuts = restoredSpellOffsets(save);

    for (auto it = cuts.rbegin(); it != cuts.rend(); ++it)
    {
        bytes.erase(bytes.begin() + std::ptrdiff_t(*it));
    }
}

inline OpenYAMM::Game::GameSaveData withSummoningSpellMarkers(const OpenYAMM::Game::GameSaveData &save)
{
    OpenYAMM::Game::GameSaveData marked = save;
    const auto markCharacter = [](OpenYAMM::Game::Character &character)
    {
        character.spiritLinkSeconds = std::bit_cast<float>(SummoningSpellMarker);
        character.spiritLinkPercent = int32_t(SummoningSpellMarker);
        character.lastSummonedPetKind = OpenYAMM::Game::SummonedPetKind::Champion;
        character.greaterSummoningSpent = true;
    };
    const auto markArcane = [](OpenYAMM::Game::GameplayActorArcaneState &arcane)
    {
        arcane.tauntRemainingSeconds = std::bit_cast<float>(SummoningSpellMarker);
        arcane.tauntActorId = SummoningSpellMarker;
    };
    const auto markOutdoor = [&markArcane](OpenYAMM::Game::OutdoorWorldRuntime::Snapshot &world)
    {
        for (OpenYAMM::Game::OutdoorWorldRuntime::MapActorState &actor : world.mapActors)
        {
            markArcane(actor.arcane);
        }
    };
    const auto markIndoor = [&markArcane](OpenYAMM::Game::IndoorSceneRuntime::Snapshot &scene)
    {
        for (OpenYAMM::Game::IndoorWorldRuntime::MapActorAiState &actor : scene.worldRuntime.mapActorAiStates)
        {
            markArcane(actor.spellEffects.arcane);
        }
    };

    for (OpenYAMM::Game::Character &member : marked.party.members)
    {
        markCharacter(member);
    }

    for (OpenYAMM::Game::AdventurersInnMember &innMember : marked.party.adventurersInnMembers)
    {
        markCharacter(innMember.character);
    }

    for (OpenYAMM::Game::Mm9PartyHireling &hireling : marked.party.mm9Hirelings)
    {
        markCharacter(hireling.character);
    }

    markOutdoor(marked.outdoorWorld);
    markIndoor(marked.indoorScene);

    for (auto &[key, state] : marked.outdoorWorldStates)
    {
        markOutdoor(state);
    }

    for (auto &[key, state] : marked.indoorSceneStates)
    {
        markIndoor(state);
    }

    return marked;
}

// The offsets, in `save` as it serializes, of each byte versions 219 to 223 added: every character's class bar, its
// class abilities' state (Whirlwind's and Enrage's too) and each of its orders' class bar condition (zero in a test's
// save).
inline std::vector<size_t> classResourceOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    OpenYAMM::Game::GameSaveData marked = save;
    const auto markCharacter = [](OpenYAMM::Game::Character &character)
    {
        const float marker = std::bit_cast<float>(SummoningSpellMarker);
        character.classResource = marker;
        character.classAbilities.cleaveBlows = uint8_t(SummoningSpellMarker);
        character.classAbilities.thunderRuneSeconds = marker;
        character.classAbilities.frenzySeconds = marker;
        character.classAbilities.frenzyTotalSeconds = marker;
        character.classAbilities.frenzyBar = marker;
        character.classAbilities.frenzyKillSeconds = marker;
        character.classAbilities.whirlwindSpinsLeft = uint8_t(SummoningSpellMarker);
        character.classAbilities.whirlwindSeconds = marker;
        character.classAbilities.enrageSeconds = marker;
        character.classAbilities.enragePercent = marker;

        for (OpenYAMM::Game::BattleOrder &order : character.battleOrders)
        {
            order.classBarAtLeastPercent = uint8_t(SummoningSpellMarker);
        }

        for (OpenYAMM::Game::BattleOrder &order : character.upkeepOrders)
        {
            order.classBarAtLeastPercent = uint8_t(SummoningSpellMarker);
        }
    };

    for (OpenYAMM::Game::Character &member : marked.party.members)
    {
        markCharacter(member);
    }

    for (OpenYAMM::Game::AdventurersInnMember &innMember : marked.party.adventurersInnMembers)
    {
        markCharacter(innMember.character);
    }

    for (OpenYAMM::Game::Mm9PartyHireling &hireling : marked.party.mm9Hirelings)
    {
        markCharacter(hireling.character);
    }

    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> markedBytes = serialize(marked);
    REQUIRE_EQ(plain.size(), markedBytes.size());
    std::vector<size_t> cuts;

    for (size_t index = 0; index < plain.size(); ++index)
    {
        if (plain[index] != markedBytes[index])
        {
            REQUIRE_EQ(plain[index], 0);
            cuts.push_back(index);
        }
    }

    return cuts;
}

// The offsets, in `save` as it serializes, of each byte version 217 added (zero in a test's save), and those of the
// later versions' per-character fields.
inline std::vector<size_t> summoningSpellOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> marked = serialize(withSummoningSpellMarkers(save));
    REQUIRE_EQ(plain.size(), marked.size());
    std::vector<size_t> cuts;

    for (size_t index = 0; index < plain.size(); ++index)
    {
        if (plain[index] != marked[index])
        {
            REQUIRE_EQ(plain[index], 0);
            cuts.push_back(index);
        }
    }

    // Version 219's bytes come later still: a save older than 217 lacks them too.
    const std::vector<size_t> classBarCuts = classResourceOffsets(save);
    cuts.insert(cuts.end(), classBarCuts.begin(), classBarCuts.end());
    return cuts;
}

// The save with every actor's pet kind and owner set to markers, which keeps its size.
inline OpenYAMM::Game::GameSaveData withPetMarkers(const OpenYAMM::Game::GameSaveData &save)
{
    OpenYAMM::Game::GameSaveData marked = save;
    const auto markOutdoor = [](OpenYAMM::Game::OutdoorWorldRuntime::Snapshot &world)
    {
        for (OpenYAMM::Game::OutdoorWorldRuntime::MapActorState &actor : world.mapActors)
        {
            actor.petKind = OpenYAMM::Game::SummonedPetKind::Champion;
            actor.petOwnerPlayer = 0xa5;
        }
    };
    const auto markIndoor = [](OpenYAMM::Game::IndoorSceneRuntime::Snapshot &scene)
    {
        if (!scene.mapDeltaData)
        {
            return;
        }

        for (OpenYAMM::Game::MapDeltaActor &actor : scene.mapDeltaData->actors)
        {
            actor.petKind = OpenYAMM::Game::SummonedPetKind::Champion;
            actor.petOwnerPlayer = 0xa5;
        }
    };
    markOutdoor(marked.outdoorWorld);
    markIndoor(marked.indoorScene);
    marked.party.petMode = OpenYAMM::Game::PetMode::Follow;

    for (auto &[key, state] : marked.outdoorWorldStates)
    {
        markOutdoor(state);
    }

    for (auto &[key, state] : marked.indoorSceneStates)
    {
        markIndoor(state);
    }

    return marked;
}

// The offsets, in `save` as it serializes, of each byte version 216 added: the party's empty pet list (its count) and
// pet mode, and every actor's pet kind and owner (zero in a test's save).
inline std::vector<size_t> summonerPetOffsets(const OpenYAMM::Game::GameSaveData &save)
{
    REQUIRE(save.party.summonedPets.empty());
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> marked = serialize(withPetMarkers(save));
    REQUIRE_EQ(plain.size(), marked.size());
    std::vector<size_t> cuts;

    for (size_t index = 0; index < plain.size(); ++index)
    {
        if (plain[index] != marked[index])
        {
            REQUIRE_EQ(plain[index], 0);
            cuts.push_back(index);
        }
    }

    // The pet list's count: where a save with one pet first differs (after the magic, version and summary size).
    OpenYAMM::Game::GameSaveData withPet = save;
    withPet.party.summonedPets.push_back(OpenYAMM::Game::SummonedPet{.kind = OpenYAMM::Game::SummonedPetKind::Beast});
    const std::vector<uint8_t> petBytes = serialize(withPet);
    constexpr size_t SummaryStart = 16;
    const auto difference =
        std::mismatch(plain.begin() + SummaryStart, plain.end(), petBytes.begin() + SummaryStart, petBytes.end());
    REQUIRE(difference.first != plain.end());
    const size_t countOffset = size_t(difference.first - plain.begin());
    REQUIRE(countOffset + sizeof(uint64_t) <= plain.size());

    for (size_t offset = countOffset; offset < countOffset + sizeof(uint64_t); ++offset)
    {
        REQUIRE_EQ(plain[offset], 0);
        cuts.push_back(offset);
    }

    // Version 217's bytes come after: a save older than 216 lacks them too.
    const std::vector<size_t> spellCuts = summoningSpellOffsets(save);
    cuts.insert(cuts.end(), spellCuts.begin(), spellCuts.end());
    const std::vector<size_t> restoredCuts = restoredSpellOffsets(save);
    cuts.insert(cuts.end(), restoredCuts.begin(), restoredCuts.end());
    return cuts;
}

// Version 242 ends the summary with whether the party is MAW's Lone hero.
inline void eraseSummaryLoneHero(std::vector<uint8_t> &bytes)
{
    constexpr size_t SizeOffset = 12;
    uint32_t size = 0;
    REQUIRE(bytes.size() >= SizeOffset + sizeof(size));
    std::memcpy(&size, bytes.data() + SizeOffset, sizeof(size));
    REQUIRE(size >= sizeof(bool));
    REQUIRE(SizeOffset + sizeof(size) + size <= bytes.size());
    size -= uint32_t(sizeof(bool));
    bytes.erase(bytes.begin() + std::ptrdiff_t(SizeOffset + sizeof(size) + size));
    std::memcpy(bytes.data() + SizeOffset, &size, sizeof(size));
}

// Before it, version 237 wrote the content mods' count (none in a test's save): cuts both, for a save stamped older.
inline void eraseSummaryContentMods(std::vector<uint8_t> &bytes)
{
    eraseSummaryLoneHero(bytes);
    constexpr size_t SizeOffset = 12;
    uint32_t size = 0;
    REQUIRE(bytes.size() >= SizeOffset + sizeof(size));
    std::memcpy(&size, bytes.data() + SizeOffset, sizeof(size));
    REQUIRE(size >= sizeof(uint32_t));
    const size_t offset = SizeOffset + sizeof(size) + size - sizeof(uint32_t);
    REQUIRE(offset + sizeof(uint32_t) <= bytes.size());
    REQUIRE(std::all_of(bytes.begin() + std::ptrdiff_t(offset),
        bytes.begin() + std::ptrdiff_t(offset + sizeof(uint32_t)), [](uint8_t value) { return value == 0; }));
    bytes.erase(bytes.begin() + std::ptrdiff_t(offset), bytes.begin() + std::ptrdiff_t(offset + sizeof(uint32_t)));
    size -= uint32_t(sizeof(uint32_t));
    std::memcpy(bytes.data() + SizeOffset, &size, sizeof(size));
}

// Version 243 ends the summary's ruleset with the loot filter's "keep gear that raises a skill". Nothing older tests cut
// comes before it in the save but the ruleset's own fields, so its place is that in `save` as it serializes.
inline void eraseLootFilterSkillBonus(const OpenYAMM::Game::GameSaveData &save, std::vector<uint8_t> &bytes)
{
    OpenYAMM::Game::GameSaveData marked = save;
    bool &flag = marked.ruleset.options.preferences.lootFilter.keepSkillBonuses;
    flag = !flag;
    const std::vector<uint8_t> plain = serialize(save);
    const std::vector<uint8_t> changed = serialize(marked);
    REQUIRE_EQ(plain.size(), changed.size());
    const auto difference = std::mismatch(plain.begin(), plain.end(), changed.begin()).first;
    REQUIRE(difference != plain.end());
    const std::ptrdiff_t offset = difference - plain.begin();
    REQUIRE_EQ(bytes.at(size_t(offset)), *difference);
    bytes.erase(bytes.begin() + offset);
    constexpr size_t SizeOffset = 12;
    uint32_t size = 0;
    std::memcpy(&size, bytes.data() + SizeOffset, sizeof(size));
    size -= uint32_t(sizeof(bool));
    std::memcpy(bytes.data() + SizeOffset, &size, sizeof(size));
}

// Remove the last fields of the summary's ruleset, before the name, preview and playthrough; and the content mods'
// count after them, since such a save is older than version 237, and version 243's byte, which is not in `count`.
inline void eraseRulesetTail(
    const OpenYAMM::Game::GameSaveData &save, std::vector<uint8_t> &bytes, uint32_t count)
{
    eraseLootFilterSkillBonus(save, bytes);
    eraseSummaryContentMods(bytes);
    constexpr size_t SizeOffset = 12;
    uint32_t size = 0;
    std::memcpy(&size, bytes.data() + SizeOffset, sizeof(size));
    const size_t tail = 3 * sizeof(uint64_t) + save.saveName.size() + save.previewBmp.size()
        + save.playthroughId.size() + sizeof(double);
    REQUIRE(size >= tail + count);
    size -= count;
    const size_t offset = SizeOffset + sizeof(size) + size - tail;
    REQUIRE(offset + count <= bytes.size());
    bytes.erase(bytes.begin() + std::ptrdiff_t(offset), bytes.begin() + std::ptrdiff_t(offset + count));
    std::memcpy(bytes.data() + SizeOffset, &size, sizeof(size));
}

// Before version 225, neither the four Doomfall bytes nor the version 228 scenario byte existed.
inline void eraseDoomfall(const OpenYAMM::Game::GameSaveData &save, std::vector<uint8_t> &bytes)
{
    eraseRulesetTail(save, bytes, 5);
}

// Cuts versions 216, 217, 225 and 228 from `bytes`, which must still be `save` as it serializes (a save turned into
// version 214 without indoor map states).
inline void eraseSummonerPets(const OpenYAMM::Game::GameSaveData &save, std::vector<uint8_t> &bytes)
{
    REQUIRE_EQ(serialize(save).size(), bytes.size());
    std::vector<size_t> cuts = summonerPetOffsets(save);
    std::sort(cuts.rbegin(), cuts.rend());

    for (const size_t offset : cuts)
    {
        bytes.erase(bytes.begin() + std::ptrdiff_t(offset));
    }
    eraseDoomfall(save, bytes);
}

// Cuts them from `bytes`, which must still be `save` as it serializes.
inline void erase(const OpenYAMM::Game::GameSaveData &save, std::vector<uint8_t> &bytes)
{
    REQUIRE_EQ(serialize(save).size(), bytes.size());
    std::vector<size_t> cuts = offsets(save);
    std::sort(cuts.rbegin(), cuts.rend());

    for (const size_t offset : cuts)
    {
        bytes.erase(bytes.begin() + std::ptrdiff_t(offset));
    }
    eraseDoomfall(save, bytes);
}
}
