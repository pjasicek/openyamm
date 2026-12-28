#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// Named additions a content mod makes to a map it does not own (mod.yml `maps:` with kind overlay and an operations
// file; docs/NAMED_MODS.md "Content mods"), an outdoor or an indoor map. Each is the mod's own child of the map, by
// a key of its own: nothing of the map is replaced, and no number of the map's is taken. The file is a list:
//
//   - id: crimson_boat          the addition's key in the mod, unique per map
//     add: entrance             decoration | entrance | actor | chest | item | spawn | ambient_sound
//     decoration: SHP           decoration, entrance, chest: a decoration of the game or the mod, by internal name
//     monster: Goblin A         actor: a monster by its picture name (monster_data.txt); spawn: a picture, or a
//                               family ("Goblin": its A, B and C)
//     at: [x, y, z]             or [x, y] on an outdoor map: z is the ground's (terrain or floor) when the map loads
//     facing: 90                degrees, 0 = east (+x), counter-clockwise; -90 is 270 (not for an item)
//     hint: Sail to Crimson Reach                 entrance: what the cursor reads; chest: the same, "Chest" if none
//     to: {map: crimsonreach.odm, at: [x, y, z], facing: 180}   entrance: where a click takes the party
//     to: {house: 2001}                           entrance: or the house a click enters (house_data number)
//     on_killed: {set_qbits: [140010], clear_qbits: [140011]}   actor: QBits its death by the party sets and clears;
//                                                               spawn: the death of the last of its monsters
//     items: [14001, 220]       chest: the items it holds (items.txt numbers), at most ContentModChestItemLimit
//     level: 3                  chest: random items of this treasure level (1-6), rolled when it is first opened
//     random_slots: 2           chest: how many such random slots (default 1 with level), each 1-5 items
//     trapped: true             chest: it is trapped
//     item: 14001               item: the item that lies on the ground
//     count: 3                  spawn: how many monsters (1-16, default 1)
//     radius: 256               spawn: how far round `at` the others stand (0-2048, default 256);
//                               ambient_sound: how far it is heard (64-16384, required)
//     sound: bloodmoon_isle_surf   ambient_sound: a sound by name, the mod's own (its sounds table) or the game's
//                               (a file under audio/, as Map Studio's `sounds` name it); the keys below are
//                               ambient_sound's, as a scene's ambient_sounds (docs/AMBIENT_SOUNDS.md)
//     inner_radius: 400         within this it is at full volume (0 to below radius, default 0)
//     volume: 0.8               from 0 to 1 (default 1)
//     loop: true                false: once each time the party comes within reach (default true)
//     wait: [8, 20]             a loop plays once, then waits a random time in seconds (0-3600) before the next
//     day_only: true            heard only in the day's hours; night_only: only at night (not both)
//
// A decoration that gives light (a brazier, a torch) is the addition's light. An addition to an indoor map gives z,
// and its point (each of a spawn's) must lie in a sector of the map. An ambient_sound at [x, y] on an outdoor map is
// ContentModAmbientSoundHeight over the ground; it changes no saved state (sounds are not part of the map's layout
// identity, docs/SAVED_MAP_STATE_IDENTITY.md), so a save made before the mod keeps the map's state.

struct ContentModMapTravel
{
    // Lower case.
    std::string map;
    int x = 0;
    int y = 0;
    int z = 0;
    int facingDegrees = 0;
};

// QBits a kill sets and clears, each list at most ContentModKillQBitLimit different numbers.
struct ContentModKillAction
{
    std::vector<uint32_t> setQBits;
    std::vector<uint32_t> clearQBits;
};

inline constexpr size_t ContentModKillQBitLimit = 16;

struct ContentModManifest;
struct ContentModMapAdditionSet;

uint64_t contentMapRevision(const std::vector<ContentModManifest> &mods, const std::string &file);
uint64_t contentMapPlacements(const std::vector<ContentModMapAdditionSet> &sets, uint32_t firstChest);
// What the sets add to a map that its saved state is numbered by: everything but entrances, sounds and decorations
// nobody uses, with its event, group and place among the added decorations. 0 when there is nothing of the kind, so
// that a state saved with a mod that only adds an entrance fits the map without it (game/maps/ModSaveChange.h).
uint64_t contentMapBindings(const std::vector<ContentModMapAdditionSet> &sets);

struct ContentModMapAddition
{
    std::string id;
    // One of ContentModMapAdditionDecoration, ...Entrance, ...Actor, ...Chest, ...Item and ...Spawn.
    std::string kind;
    std::string decoration;
    std::string monster;
    int x = 0;
    int y = 0;
    int z = 0;
    // False for `at: [x, y]`: the map takes z from the ground under x, y when it loads (an outdoor map only).
    bool hasZ = true;
    // From 0 to 359: a negative facing is turned into this range when read.
    int facingDegrees = 0;
    // An entrance's or a chest's (a chest without one reads "Chest").
    std::string hint;
    // An entrance: where a click takes the party, or `house`.
    std::optional<ContentModMapTravel> travel;
    // An entrance with to: {house}: the house a click enters; 0 for the others.
    uint32_t house = 0;
    // An actor or a spawn with on_killed.
    std::optional<ContentModKillAction> onKilled;
    // A chest: the items it holds; an item: the one item.
    std::vector<uint32_t> items;
    // A chest: the treasure level of its random slots (0: none) and how many there are.
    int treasureLevel = 0;
    uint32_t randomSlots = 0;
    bool trapped = false;
    // A spawn: how many monsters, and how far round `at` all but the first stand; an ambient sound: its outer radius.
    uint32_t count = 1;
    int radius = 0;
    // An ambient sound (WorldAmbientSound's fields): its sound's name in lower case and how it plays.
    std::string sound;
    int innerRadius = 0;
    float volume = 1.0f;
    bool loop = true;
    float waitMinSeconds = 0.0f;
    float waitMaxSeconds = 0.0f;
    bool dayOnly = false;
    bool nightOnly = false;
    int line = 0;
};

inline constexpr const char *ContentModMapAdditionDecoration = "decoration";
inline constexpr const char *ContentModMapAdditionEntrance = "entrance";
inline constexpr const char *ContentModMapAdditionActor = "actor";
inline constexpr const char *ContentModMapAdditionChest = "chest";
inline constexpr const char *ContentModMapAdditionItem = "item";
inline constexpr const char *ContentModMapAdditionSpawn = "spawn";
inline constexpr const char *ContentModMapAdditionAmbientSound = "ambient_sound";
// An ambient sound's reach, its longest wait, its height over an outdoor map's ground when `at` is [x, y], and the
// keys (WorldAmbientSound::key, AmbientSound<key> of a map script's switch) the additions' sounds take on a map, in the
// order of the mods and of their additions, above the keys the map's own sounds have.
inline constexpr int ContentModAmbientSoundRadiusMinimum = 64;
inline constexpr int ContentModAmbientSoundRadiusLimit = 16384;
inline constexpr uint32_t ContentModAmbientSoundWaitLimit = 3600;
inline constexpr int ContentModAmbientSoundHeight = 64;
inline constexpr uint32_t ContentModAmbientSoundKeyFirst = 70000;
// The most additions one mod makes to one map.
inline constexpr size_t ContentModMapAdditionLimit = 256;
// The most items a chest addition names, the most monsters a spawn places and how far round its point they stand.
inline constexpr size_t ContentModChestItemLimit = 30;
inline constexpr uint32_t ContentModSpawnCountLimit = 16;
inline constexpr int ContentModSpawnRadiusLimit = 2048;
inline constexpr int ContentModSpawnDefaultRadius = 256;
// The highest treasure level a chest's random slots roll (items.txt's random levels 1-6).
inline constexpr int ContentModChestLevelLimit = 6;
// Where an outdoor map's terrain ends: an addition or an entrance's destination on one lies within this of the centre.
inline constexpr int ContentModOutdoorTerrainLimit = 22528;
// The map event numbers the game gives the content mods' entrances and kill hooks on a map, in the order of the mods
// and of their additions: a band no shipped map or global script uses, checked when the map's script loads. An
// npc_topics range of a mod may not reach it (topics are global events).
inline constexpr uint16_t ContentModMapEventFirst = 62000;
inline constexpr uint16_t ContentModMapEventLast = 64899;
// The actor groups the game gives added actors with on_killed, in the same order: above the groups shipped maps use
// and within the 1-32767 the group functions of the event scripts take.
inline constexpr uint32_t ContentModMapGroupFirst = 30000;
inline constexpr uint32_t ContentModMapGroupLast = 32767;

// One mod's additions to one map, with each one's decoration or monster id, the map event each was given and the
// actor group each was given (0 where none).
struct ContentModMapAdditionSet
{
    std::string mod;
    std::vector<ContentModMapAddition> additions;
    std::vector<uint16_t> decorationIds;
    // An actor's monster id, 0 for the others; filled when the monster table loads (checkContentMapActors).
    std::vector<int16_t> monsterIds;
    // An entrance's or a chest's event (its click) and an actor's or a spawn's with on_killed (its kill hook); 0 for
    // the others.
    std::vector<uint16_t> eventIds;
    // An actor or a spawn with on_killed: the group its placed actors carry, which its kill hook checks; 0 for the
    // others.
    std::vector<uint32_t> groupIds;
    // The map's file name in lower case (the context of its texts in the mod's catalogue).
    std::string map;
    // Each addition's actors' monster ids, one per point of contentModAdditionPoints (an actor's one, a spawn's each,
    // a family's tier by contentModSpawnTier); empty for the others. Filled with monsterIds.
    std::vector<std::vector<int16_t>> actorMonsterIds;
    // Whether an addition is a decoration the party uses (a barrel, a crystal, a camp fire): the map's state keeps what
    // is left of it by its place among them.
    std::vector<bool> numberedDecorations;
};

// The additions of an operations file, or nullopt with the reason (its line first).
std::optional<std::vector<ContentModMapAddition>> parseContentModMapAdditions(
    const std::string &text, std::string &errorMessage);

// Whether the addition takes a map event: an entrance or a chest (its click), or an actor or a spawn with on_killed
// (its kill hook).
bool contentModMapAdditionNeedsEvent(const ContentModMapAddition &addition);

// Where an addition's actors stand, as x, y: an actor at `at`; a spawn's first monster at `at` and the others evenly
// round it at `radius`, the second east of it. Any other addition: `at`.
std::vector<std::array<int, 2>> contentModAdditionPoints(const ContentModMapAddition &addition);

// The tier ('A', 'B' or 'C') of the spawn's monster `index` when it names a family: fixed by the mod, the addition and
// the index (about six A, three B and one C in ten), so the map's layout is the same at each load.
char contentModSpawnTier(const std::string &mod, const std::string &additionId, size_t index);

// The context of an addition's hint in the mod's catalogue (Engine::localizeOwned): map_addition:<map stem>/<id>.hint.
std::string contentModMapAdditionHintContext(const std::string &mapFile, const std::string &additionId);

// Numbers one map's sets, in their order (the mods' order): an event of the band to each addition that needs one, and
// a group of the group band to each actor with on_killed; eventIds and groupIds get one entry per addition. The
// problems name the mod and addition that found its band full; their additions keep 0.
std::vector<std::string> numberContentModMapAdditions(std::vector<ContentModMapAdditionSet> &sets);

// Degrees (0 = east, counter-clockwise; negative ones too) as the map's 2048 units of a turn, from 0 to 2047: what an
// actor's yaw and evt.MoveToMap take.
int contentModYawUnits(int degrees);
// The same degrees from 0 to 359: what a map's decoration keeps as its facing (the scene files' and the renderers'
// unit), so -90 is 270.
int contentModFacingDegrees(int degrees);
// Whether any set holds an addition: a map without one is loaded as if no mod were on.
bool contentModHasMapAdditions(const std::vector<ContentModMapAdditionSet> &sets);

// A kill credit: when an actor of `group` on the map dies by the party, its QBits are set and cleared. From an actor
// addition's on_killed (its group from numberContentModMapAdditions) or from a kill_credits row for a mod's own map.
struct ContentModKillCredit
{
    std::string mod;
    // What the hook's title and messages call it: the addition's id, or "<map> group <n>".
    std::string label;
    uint16_t eventId = 0;
    uint32_t group = 0;
    ContentModKillAction action;
    // Its QBits wait until every actor of the group is dead (a spawn's), not the first death.
    bool wholeGroup = false;
};

// The entrances' and chests' handlers and the kill hooks as the map's script language (RegisterEvent with
// evt.MoveToMap, evt.EnterHouse or evt.OpenChest, RegisterMonsterKilledHook with SetQBit and ClearQBit), from their
// checked fields: the generated text carries an author's text only as quoted strings, its hints through _ModText (the
// mod's catalogue). Each first stops the script with the mod's name when the map's own script already has its event.
// The chests open the map's chests from `firstChest` on, in the order of the sets and their additions (the numbers
// the map load gave them, MapAssetInfo::contentModFirstChest).
std::string contentModMapAdditionsLua(const std::vector<ContentModMapAdditionSet> &sets, uint32_t firstChest = 0);
// The same kill hooks for kill credits a caller numbered itself (a mod's own map).
std::string contentModKillCreditsLua(const std::vector<ContentModKillCredit> &credits);

// A Lua string literal of `text`: quotes and backslashes escaped, control characters as three-digit escapes.
std::string contentModLuaString(const std::string &text);
}
