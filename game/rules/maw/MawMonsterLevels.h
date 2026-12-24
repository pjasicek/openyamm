#pragma once

#include "game/tables/MonsterTable.h"

#include <array>
#include <optional>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace OpenYAMM::Game
{
struct MapStatsEntry;
enum class MawBossAffix : uint8_t;

// The MAW ruleset's map data (rulesets/maw/data/map_levels.yml): each map's monster level band, the horizontal
// starter maps, the ranged-free starting maps and the Beyond Madness level of each map. Keyed by lowercase map file
// name.
class MawMapLevels
{
public:
    bool loadFromYaml(const std::string &text, std::string &errorMessage);
    // A world's maps from its MAW balance file (rulesets/maw/worlds/<world>/balance.yml `maps`: band,
    // horizontal_starter, madness_start, madness_level, ranged_free, excluded_affixes, story_bands, story_empty,
    // reset_unasked), after map_levels.yml. A map both list is an error.
    bool loadWorldBalance(const std::string &text, std::string &errorMessage);
    // A content mod's new map that no file lists takes a band and Beyond Madness level derived from the maps leading
    // to it (ContentModMaw.h). Nothing changes for a map already listed.
    void addDerivedMap(const std::string &mapFileName, const std::array<double, 3> &band, int madnessLevel);
    // Low, mid and high B levels (some are halves); {1, 1, 1} for a map MAW does not list. A story band (a world's
    // balance file) replaces the map's band once its quest bit is reached: the last reached one listed wins.
    std::array<double, 3> band(const std::string &mapFileName) const;
    // The quest bits story bands and emptied maps wait for, and those the party has (MawRules::updateStoryBands); true
    // when they changed.
    std::vector<uint32_t> storyBandQBits() const;
    bool setReachedStoryQBits(std::unordered_set<uint32_t> qbits);
    // Whether the map's story holds it empty (a world balance file's `story_empty: [quest bits]`, all of them
    // reached): its own load event hides every monster once the lair is burnt or the clan at peace, so a refill
    // brings nothing back and the rules offer no reset of it.
    bool storyEmptied(const std::string &mapFileName) const;
    // Whether no way into the map asks the entrance question (map_levels.yml `reset_unasked_maps`, a world balance
    // file's `reset_unasked`): the party is taken there by a passage, a talk or a flight, so nothing offers it a
    // reset and the Progress tab promises none.
    bool entersUnasked(const std::string &mapFileName) const;
    // Whether a monster counts toward the map's clearing: not one its world's balance file leaves out
    // (`completion_exclude` for all its maps and a map's own), by monster row, name, picture or family (a picture
    // without its tier letter).
    bool countsForCompletion(const std::string &mapFileName, const MonsterTable::MonsterStatsEntry &stats) const;
    // The map's native families as its world's balance file names them (`natives`: pictures without the tier letter,
    // up to three), in place of the map table's encounter pictures; null where it names none.
    const std::array<std::string, 3> *natives(const std::string &mapFileName) const;
    // A world map's density factor (its balance file's `density`: the challenge mode's factor, else the difficulty's,
    // times the map's own `density`); 1 for a map no balance file lists.
    double densityFactor(const std::string &mapFileName, const std::string &difficulty,
        const std::string &challengeMode) const;
    // Whether MAW lists the map (it has a band): the maps the Journal's Progress tab counts.
    bool lists(const std::string &mapFileName) const;
    // Whether the map's band is {1, 1, 1}, which is no level but MAW's placeholder for a map without monsters of its
    // own (the arenas, the Tutorial, the Oracle, the Merchant House of Alvar). An adventure that brings monsters there
    // gives it a real band (`band_overrides`: Rise of Baa's Oracle).
    bool placeholderBand(const std::string &mapFileName) const;
    // Hesper's Implants under MAW (a world balance file's `implants`): the stage II threshold is multiplied by
    // evolveFactor (DECISIONS H-91: 250 -> 750). MAW's per-part values are the implants table's maw_ columns.
    struct ImplantScale
    {
        double evolveFactor = 3.0;
    };
    const ImplantScale &implantScale() const;
    // A world's placed boss rows (its balance file's opt-in `bosses: {row: health multiplier}`, Hesper's hp_x;
    // DECISIONS H-86): MAW sizes a boss row like any monster of its level, so this multiplies its health once, when
    // the actor is created (ActorRulesetFacts::bossHealthMultiplier). 1 for every other row.
    double bossHealthMultiplier(int monsterId) const;
    bool isHorizontalStarterMap(const std::string &mapFileName) const;
    bool isMadnessStartingMap(const std::string &mapFileName) const;
    // A starting map where Hell's melee monsters gain no ranged attack (map_levels.yml `ranged_free_maps`, MAW's six of
    // MON:633-658; a world's balance file `ranged_free`).
    bool isRangedFreeMap(const std::string &mapFileName) const;
    // The affixes no boss of the map rolls (`excluded_affixes`: a Swapper would carry the party past a locked door).
    const std::vector<MawBossAffix> &excludedBossAffixes(const std::string &mapFileName) const;
    // Families without an encounter slot use the fixed Beyond Madness level unless explicitly excluded.
    bool usesMadnessMapLevel(int familyB) const;
    // Whether a balance file names the family (its B row) a trap of the map (`madness_traps`): monsters far above the
    // map's own, left to those who dare. Beyond Madness then pulls it only halfway to the map, as the other modes do.
    bool isMadnessTrap(const std::string &mapFileName, int familyB) const;
    // The fixed Beyond Madness level of a map, or 0 when it has none.
    int madnessLevel(const std::string &mapFileName) const;

private:
    struct StoryBand
    {
        uint32_t qbit = 0;
        std::array<double, 3> band = {};
    };

    std::unordered_map<std::string, std::array<double, 3>> m_bands;
    std::unordered_map<std::string, std::vector<StoryBand>> m_storyBands;
    std::unordered_map<std::string, std::vector<uint32_t>> m_storyEmptyQBits;
    std::unordered_map<std::string, std::array<std::string, 3>> m_natives;
    // Per balance-listed map: its own density, and its file's factors by difficulty and challenge mode.
    struct DensityFactors
    {
        double map = 1;
        std::unordered_map<std::string, double> byDifficulty;
        std::unordered_map<std::string, double> byChallengeMode;
    };
    std::unordered_map<std::string, DensityFactors> m_density;
    // Per map: the monster rows and the names, pictures or families left out of its clearing.
    std::unordered_map<std::string, std::pair<std::unordered_set<int>, std::vector<std::string>>>
        m_completionExclusions;
    std::unordered_set<uint32_t> m_reachedStoryQBits;
    std::unordered_set<std::string> m_horizontalStarterMaps;
    std::unordered_set<std::string> m_madnessStartingMaps;
    std::unordered_set<std::string> m_rangedFreeMaps;
    std::unordered_map<std::string, std::vector<MawBossAffix>> m_excludedBossAffixes;
    std::unordered_set<std::string> m_unaskedMaps;
    std::unordered_map<std::string, int> m_madnessLevels;
    ImplantScale m_implantScale;
    std::unordered_map<int, double> m_bossHealth;
    std::unordered_set<int> m_madnessMapLevelExclusions;
    std::unordered_map<std::string, std::unordered_set<int>> m_madnessTraps;
};

// What a map's monster levels depend on besides the monster table.
struct MawMonsterLevelInputs
{
    std::string mapFileName;
    // MapStats Monster1Pic..Monster3Pic.
    std::array<std::string, 3> encounterPictures;
    bool horizontalProgression = false;
    bool madness = false;
    bool austerity = false;
    // Levels banked on the other continents (getPartyLevel).
    double partyLevel = 0;
    int resetCount = 0;
    // A dimension map's power on the map: monsters sit at power x 10 + 20 over their base, without party bolster.
    std::optional<int> dimensionPower;
    // A bounty hunt's map: every monster sits at its table level plus these, whatever else applies (MON:591-593).
    std::optional<double> bountyLevel;
    // The Endless Arena's level (d42): the one being fought, else the next one; 0 counts as the first.
    int arenaLevel = 0;
};

// The levels every monster of a map gains (bolsterLevel, zzMaw-Monsters.lua:417-445): the party's banked levels less
// 4 (^1.015 in Austerity), Beyond Madness's fixed map level, +20 per reset; a dimension map's power x 10 + 20. Corpse
// gold reads it too.
double mawMapBolster(const MawMapLevels &mapLevels, const MawMonsterLevelInputs &inputs);

// Every monster's level on a map under MAW (docs/maw/BALANCE_MODEL.md §7.1-7.4, zzMaw-Monsters.lua
// recalculateMonsterTable), by monster id. Levels are not capped at 255. The Arena (d42, by the Endless Arena's level)
// and dimension maps have their own rules; bounty maps raise the levels of their monsters where they are spawned.
std::unordered_map<int, int> resolveMawMonsterLevels(
    const MonsterTable &monsterTable,
    const MawMapLevels &mapLevels,
    const MawMonsterLevelInputs &inputs);

// The monster rows MAW's level rules cover: its own (1-651) and every world's (from MawWorldMonsterRows, MM9's 9000+).
// MMMerge's later rows (652-906: the Reactor, the custom Crusaders and Mages) keep their table levels, as in MAW.
constexpr int MawMonsterRows = 651;
constexpr int MawWorldMonsterRows = 1000;
bool mawLevelsMonster(int monsterId);

// A monster's family: monsters come in A/B/C tiers and every level-related number reads the B row. The rows below
// MawWorldMonsterRows are triples by id (A at id % 3 == 1), as MAW reads them, and every one of them whose picture has
// a tier suffix agrees with it; a world's rows go by their picture's suffix ("MM9 Dragonfly A"), and one without a
// suffix (a townsperson, a named unique) is a family of its own at tier B.
struct MawMonsterFamily
{
    int monsterId = 0;
    uint8_t tier = 2;
    // The family's A, B and C rows; 0 for a tier the family lacks.
    std::array<int, 3> rows = {};

    // That tier's row; the B row where the family lacks it, and the monster itself where it has no B row.
    int row(int tierIndex) const;
};

// Without a monster table a world's row is a family of its own.
MawMonsterFamily mawMonsterFamily(const MonsterTable *pMonsterTable, int monsterId);

// The arenas (MAW's d42, 7d05 and zarena, MM9's thearena and Xeen's Warzone: each picks its fighters by the party's
// level), whose
// monsters get no bolster and whose kills in Beyond Madness pay nothing.
bool mawArenaMap(const std::string &mapFileName);

// The Endless Arena's families (monTbl): the C-tier monsters that are not wimps (less 462 and 579), by table level.
std::vector<const MonsterTable::MonsterStatsEntry *> mawArenaFamilies(const MonsterTable &monsterTable);

// The B row of the family the Endless Arena brings in a wave (arenaWaveMonster): the list in order, again from its
// start once the waves run past it. 0 without families or for a wave below 1.
int mawArenaWaveMonster(int wave, const MonsterTable &monsterTable);
}
