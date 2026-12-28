#pragma once

#include "game/content/ContentModSetChange.h"
#include "game/maps/SaveGame.h"

#include <array>
#include <cstdint>
#include <functional>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
class CharacterDollTable;
class ItemTable;
class MapStats;

// Changes a save so that it goes on with other content mods than it was made with
// (docs/plans/MOD_ADD_REMOVE_SAVES.md): what belongs to a mod that is gone is put away in the save
// (GameSaveData::dormantMods), and what was put away of a mod that is back returns. Only a load the player confirmed
// calls it, on the copy read from the file, and only when judgeContentModSetChange found such a difference: no other
// load comes here.

// Where a party that stood on a map of a removed mod goes on.
struct ModSaveReturnPlace
{
    std::string mapFileName;
    // Without one the map's own start point.
    std::optional<std::array<int32_t, 3>> position;
    int32_t directionYawUnits = 0;
};

struct ModSaveChangeContext
{
    // The mods that are on: their record for this save (GameDataRepository::contentModSaveRecord) and manifests.
    const ContentModSaveRecord *pCurrent = nullptr;
    const std::vector<ContentModManifest> *pMounted = nullptr;
    // The tables with those mods.
    const MapStats *pMaps = nullptr;
    const ItemTable *pItems = nullptr;
    const CharacterDollTable *pPortraits = nullptr;
    const std::unordered_map<std::string, uint32_t> *pPackageSchemas = nullptr;
    // contentMapBindings of a map's file with the mods that are on.
    std::function<uint64_t(const std::string &mapFile)> bindings;
    // The world's return place for the save's progress; asked only when the party stands on a removed mod's map.
    std::function<ModSaveReturnPlace(const std::string &worldId, const GameSaveData &save)> returnPlace;
};

// What was done, for the player's list before the load and the log.
struct ModSaveChangeReport
{
    struct Item
    {
        std::string name;
        uint32_t count = 1;
    };

    // The map the party was taken off, by its mod's id, and where it goes on.
    std::string leftMod;
    std::optional<ModSaveReturnPlace> movedTo;
    std::vector<Item> storedItems;
    std::vector<Item> returningItems;
    std::vector<std::string> changedPortraits;
    std::vector<std::string> returnedPortraits;
    std::vector<std::string> dismissedFollowers;
    // Quest bits of a removed mod the party has set stay in the save and mean nothing until it is back.
    bool questsPutAway = false;
    // The files of visited maps that start afresh when they are next entered.
    std::vector<std::string> resetMaps;
    bool beaconsCleared = false;
};

// Gives the save the numbers a newer release of its mods has for what earlier ones numbered otherwise (`renumbered` in
// mod.yml), for each mod whose older release in the save the one that is on takes over. Before anything judges the
// save, on the copy read from the file. Returns how many records of the mods it renumbered.
size_t renumberSavedMods(
    GameSaveData &save,
    const std::vector<SavedContentMod> &current,
    const std::vector<ContentModManifest> &mounted);

ModSaveChangeReport applyModSaveChange(
    GameSaveData &save,
    const ContentModSetChange &change,
    const ModSaveChangeContext &context);

// The ids of the items the party has: worn, in bags and pouches, with members at the inn, in the player's hand and
// still to be handed out.
std::vector<uint32_t> partyItemIds(const GameSaveData &save);
}
