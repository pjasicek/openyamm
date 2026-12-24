#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModMaw.h"
#include "game/content/RulesetDefinition.h"
#include "game/data/GameDataLoader.h"
#include "game/items/ItemRuntime.h"
#include "game/party/SkillData.h"
#include "game/rules/maw/MawItemRules.h"
#include "game/rules/maw/MawMonsterLevels.h"
#include "game/rules/maw/MawRules.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <utility>
#include <vector>

// A content mod's items, maps and monsters under the MAW ruleset (docs/modding/RULESETS_MAW.md): explicit MAW
// data in the mod's maw_items and maw_balance files, derived entries for the rest (game/content/ContentModMaw.h).
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

const std::string ModId = "pitmaw";

ContentModMawItem itemOf(uint32_t id, const std::string &equipStat, const std::string &skill, const std::string &mod1,
    const std::string &mod2 = "0", int value = 100)
{
    ContentModMawItem item;
    item.itemId = id;
    item.name = "Item " + std::to_string(id);
    item.equipStat = equipStat;
    item.skillGroup = skill;
    item.mod1 = mod1;
    item.mod2 = mod2;
    item.value = value;
    return item;
}

double coefficientOf(const std::vector<std::pair<std::string, double>> &budget, const std::string &name)
{
    const auto found = std::find_if(budget.begin(), budget.end(),
        [&name](const auto &entry) { return entry.first == name; });
    return found != budget.end() ? found->second : 0;
}

// The mod's items: a sword without MAW data (14201), an artifact greatsword (14202), a relic ring (14203), a sword and
// an artifact the mod's rulesets/maw/items.yml gives (14204, 14205).
const std::string Manifest =
    "worlds: [mm7]\n"
    "idRanges:\n"
    "  items: {begin: 14201, end: 14210}\n"
    "tables:\n"
    "  - {table: items, append: tables/items.yml}\n"
    "  - {table: item_effects, append: tables/item_effects.yml}\n";

const std::string ItemRows =
    "- {number: 14201, picture: item001, name: Pit Sword, value: 2500, equip_stat: Weapon, skill_group: Sword, "
    "mod1: 3d3, mod2: 4}\n"
    "- {number: 14202, picture: item001, name: Pit Greatsword, value: 9000, equip_stat: Weapon2, skill_group: Sword, "
    "mod1: 4d4, mod2: 6, material: artifact}\n"
    "- {number: 14203, picture: item001, name: Pit Ring, value: 9000, equip_stat: Ring, skill_group: Misc, "
    "material: relic}\n"
    "- {number: 14204, picture: item001, name: Pit Blade, value: 2500, equip_stat: Weapon, skill_group: Sword, "
    "mod1: 3d3, mod2: 4}\n"
    "- {number: 14205, picture: item001, name: Pit Fang, value: 9000, equip_stat: Weapon, skill_group: Dagger, "
    "mod1: 2d4, mod2: 2, material: artifact}\n";

const std::string EffectRows =
    "- {item_id: 14202, might: 10, skill_bonuses: \"Sword:2\"}\n"
    "- {item_id: 14203, might: 10, intellect: -5}\n"
    "- {item_id: 14205, speed: 10}\n";

const std::string MawItems =
    "bases:\n"
    "  14204: [4.75, 3, 0, 0, 0]\n"
    "artifacts:\n"
    "  14205: {drop: 0, base: weapon, slot_mult: 1, two_handed: false, dice: 2, stats: {Speed: 3}}\n";

// A mod in a temporary folder with these files, mounted as a private mod.
class MawModFixture
{
public:
    MawModFixture()
    {
        const uint64_t tickCount =
            static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
        m_modsRoot = std::filesystem::temp_directory_path() / ("openyamm_content_maw_" + std::to_string(tickCount));
        files = {{"tables/items.yml", ItemRows}, {"tables/item_effects.yml", EffectRows},
            {"rulesets/maw/items.yml", MawItems}};
    }

    ~MawModFixture()
    {
        std::filesystem::remove_all(m_modsRoot);
    }

    void set(const std::string &path, const std::string &text)
    {
        for (std::pair<std::string, std::string> &file : files)
        {
            file.second = file.first == path ? text : file.second;
        }
    }

    ContentModManifest mount(OpenYAMM::Engine::AssetFileSystem &assetFileSystem,
        const std::string &manifest = Manifest + "bindings:\n  - {kind: maw_items, file: rulesets/maw/items.yml}\n")
    {
        std::vector<std::string> privateFiles;

        for (const auto &[path, text] : files)
        {
            writeContentModTestFile(m_modsRoot / ModId / path, text);
            privateFiles.push_back(path);
        }

        OpenYAMM::Engine::InstalledContentOptions options;
        options.modsRoot = m_modsRoot;
        REQUIRE(assetFileSystem.initialize(m_sourceRoot, m_sourceRoot / "assets_dev",
            OpenYAMM::Engine::AssetScaleTier::X1,
            OpenYAMM::Engine::createUniformAssetScaleProfile(OpenYAMM::Engine::AssetScaleTier::X1), "mm7", options));
        REQUIRE(assetFileSystem.setPrivateMods({{ModId, privateFiles, {}}}));
        std::string error;
        std::optional<ContentModManifest> parsed = parseContentModManifest("format: 2\nid: " + ModId
            + "\nname: Pit\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n" + manifest, ModId, error);
        REQUIRE_MESSAGE(parsed, error);

        for (ContentModTableEntry &table : parsed->tables)
        {
            for (const auto &[path, text] : files)
            {
                table.text = path == table.path ? text : table.text;
            }
        }

        return *parsed;
    }

    std::vector<std::pair<std::string, std::string>> files;

private:
    std::filesystem::path m_sourceRoot = OPENYAMM_SOURCE_DIR;
    std::filesystem::path m_modsRoot;
};

// The problems of a preflight under Standard, empty when it passes.
std::string preflightProblems(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const ContentModManifest &mod)
{
    GameDataLoader loader;
    loader.setContentMods({mod});
    std::vector<std::string> problems;
    const bool passed = loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems);
    CHECK(passed == problems.empty());
    std::string all;

    for (const std::string &problem : problems)
    {
        all += problem + "\n";
    }

    return passed ? std::string() : all + (problems.empty() ? "refused without a problem" : "");
}

// GameDataLoader::setActiveRuleset sets the skill display names process-wide; Standard's go back after each MAW test.
struct StandardSkillNamesRestorer
{
    ~StandardSkillNamesRestorer()
    {
        setSkillDisplayNameOverrides(standardRulesetDefinition().skillNames);
    }
};

std::optional<RulesetDefinition> mawRuleset(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<RulesetDefinition> rulesets;
    std::string error;
    REQUIRE_MESSAGE(loadAvailableRulesets(assetFileSystem, rulesets, error), error);
    const auto maw = std::find_if(rulesets.begin(), rulesets.end(),
        [](const RulesetDefinition &ruleset) { return ruleset.id == "maw"; });
    return maw != rulesets.end() ? std::optional<RulesetDefinition>(*maw) : std::nullopt;
}

// MAW's rules over the loader's MAW data and item table (as the game's factory builds them in play).
std::unique_ptr<MawRules> mawRulesOf(const GameDataLoader &loader, const RulesetOptions &options)
{
    REQUIRE(loader.mawMapLevels() != nullptr);
    REQUIRE(loader.mawItemData() != nullptr);
    std::unique_ptr<MawRules> pRules =
        std::make_unique<MawRules>(options, *loader.mawMapLevels(), *loader.mawItemData());
    pRules->setItemTable(&loader.getItemTable());
    return pRules;
}
}

TEST_CASE("content mod MAW: an item borrows the base of its nearest shipped peer")
{
    const std::vector<ContentModMawItem> peers = {itemOf(1, "Weapon", "Sword", "3d3"),
        itemOf(2, "Weapon", "Sword", "3d3", "3"), itemOf(3, "Weapon", "Sword", "2d6", "4"),
        itemOf(4, "Weapon", "Dagger", "3d3", "4"), itemOf(5, "Weapon2", "Sword", "3d5"),
        itemOf(10, "Armor", "Plate", "18", "0", 500), itemOf(11, "Armor", "Plate", "22", "0", 900),
        itemOf(20, "Ring", "Misc", "0", "0", 300), itemOf(21, "Ring", "Misc", "0", "0", 900)};

    // 3d3+4 (10 on average): 2 (9) and 3 (11) are as near; 2 has its dice count.
    CHECK(contentModMawBorrowedItem(itemOf(100, "Weapon", "Sword", "3d3", "4"), peers) == 2u);
    // No one-or-two-handed sword ships: the nearest sword of another slot (3d5, 9 on average: 3d3+3).
    CHECK(contentModMawBorrowedItem(itemOf(101, "Weapon1or2", "Sword", "3d5"), peers) == 2u);
    // Armour 20: 18 and 22 as near; the nearer value.
    CHECK(contentModMawBorrowedItem(itemOf(102, "Armor", "Plate", "20", "0", 850), peers) == 11u);
    CHECK(contentModMawBorrowedItem(itemOf(103, "Ring", "Misc", "0", "0", 400), peers) == 20u);
    CHECK_FALSE(contentModMawBorrowedItem(itemOf(104, "Misc", "Misc", "0"), peers).has_value());
    CHECK_FALSE(contentModMawBorrowedItem(itemOf(105, "Weapon", "Blaster", "1d4"), peers).has_value());

    const ContentModMawItemDerivation borrowed = deriveContentModMawItem(itemOf(100, "Weapon", "Sword", "3d3", "4"),
        {}, peers);
    CHECK(borrowed.origin == ContentModMawItemOrigin::Borrowed);
    CHECK(contentModMawItemText(borrowed, "Iron Sword") == "MAW: derived from 2 (Iron Sword)");
}

TEST_CASE("content mod MAW: an artifact or relic without an entry gets a budget from its bonuses")
{
    ContentModMawItem greatsword = itemOf(200, "Weapon2", "Sword", "4d4", "6");
    greatsword.artifact = true;
    const ContentModMawItemDerivation weapon =
        deriveContentModMawItem(greatsword, {{"Might", 10, false}, {"Sword", 2, true}}, {});
    REQUIRE(weapon.origin == ContentModMawItemOrigin::DerivedArtifact);
    CHECK(weapon.problem.empty());
    CHECK(weapon.artifact.base == MawArtifact::Base::Weapon);
    CHECK(weapon.artifact.twoHanded);
    CHECK(weapon.artifact.diceCount == 4);
    CHECK(weapon.artifact.rung == doctest::Approx(6));
    CHECK(weapon.artifact.slotMultiplier == doctest::Approx(2));
    CHECK(weapon.artifact.dropWeight == 0);
    // 10 stat points and 2 skill points (4 each): 3 units split 10 to 8.
    CHECK(coefficientOf(weapon.artifact.stats, "Might") == doctest::Approx(1.67));
    CHECK(coefficientOf(weapon.artifact.skills, "Sword") == doctest::Approx(1.33));

    // A relic's drawback is a negative share of the same scale.
    ContentModMawItem ring = itemOf(201, "Ring", "Misc", "0");
    ring.relic = true;
    const ContentModMawItemDerivation relic = deriveContentModMawItem(ring, {{"Might", 10, false},
        {"Intellect", -5, false}}, {});
    CHECK(relic.problem.empty());
    CHECK(relic.artifact.base == MawArtifact::Base::Flat);
    CHECK(relic.artifact.slotMultiplier == doctest::Approx(0.75));
    CHECK(coefficientOf(relic.artifact.stats, "Might") == doctest::Approx(3));
    CHECK(coefficientOf(relic.artifact.stats, "Intellect") == doctest::Approx(-1.5));

    ContentModMawItem plate = itemOf(202, "Armor", "Plate", "30");
    plate.artifact = true;
    const ContentModMawItemDerivation armour = deriveContentModMawItem(plate, {{"Endurance", 5, false}}, {});
    CHECK(armour.artifact.base == MawArtifact::Base::Armor);
    CHECK(armour.artifact.printedArmorClass == 30);
    CHECK(armour.artifact.referenceArmorClass == 30);
    CHECK(armour.artifact.slotMultiplier == doctest::Approx(1.5));
    CHECK(coefficientOf(armour.artifact.stats, "Endurance") == doctest::Approx(3));

    // What MAW cannot hold is refused with the reason.
    CHECK(textContains(deriveContentModMawItem(plate, {{"SpiritResistance", 10, false}}, {}).problem,
        "no Spirit resistance"));
    CHECK(textContains(deriveContentModMawItem(plate, {{"Luck", -3, false}}, {}).problem, "only drawbacks"));
}

TEST_CASE("content mod MAW: a new map takes the band of the map it is reached from")
{
    const std::map<std::string, ContentModMawMapLevel> listed = {{"out09.odm", {{24, 27, 30}, 3}},
        {"7out01.odm", {{4, 4, 4}, 0}}, {"7d12.blv", {{40, 44, 48}, 0}}};
    const auto lookup = [&listed](const std::string &map) -> std::optional<ContentModMawMapLevel>
    {
        const auto found = listed.find(map);
        return found != listed.end() ? std::optional(found->second) : std::nullopt;
    };
    // The isle from Evenmorn's boat, its dungeon from the isle (and back), a second isle from two maps, a map with no
    // way in.
    const std::vector<ContentModMawArrival> arrivals = {{"out09.odm", "isle.odm"}, {"isle.odm", "dungeon.blv"},
        {"dungeon.blv", "isle.odm"}, {"7d12.blv", "far.odm"}, {"out09.odm", "far.odm"}};
    const std::vector<ContentModMawMapDerivation> derived = deriveContentModMawMaps(
        {"isle.odm", "dungeon.blv", "far.odm", "lost.odm"}, lookup, arrivals, "7out01.odm");
    REQUIRE(derived.size() == 4);
    CHECK(derived[0].from == "out09.odm");
    CHECK(derived[0].level.band[1] == doctest::Approx(27));
    CHECK(derived[0].level.madnessLevel == 3);
    CHECK(contentModMawMapText(derived[0]) == "MAW: derived from out09.odm (24/27/30, madness 3)");
    CHECK(derived[1].from == "isle.odm");
    CHECK(derived[1].level.band[2] == doctest::Approx(30));
    // The lower of its two ways in.
    CHECK(derived[2].from == "out09.odm");
    CHECK(derived[3].from.empty());
    CHECK(derived[3].starterMap == "7out01.odm");
    CHECK(derived[3].level.band[0] == doctest::Approx(4));

    CHECK(contentModScriptMapMoves("evt.MoveToMap(-2, 7, 1, 0, 0, 0, 0, 0, \"Bloodmoon.blv\")\n"
                                   "evt.MoveToMap{x = 0, y = 0, z = 0, name = 'out09.odm'}\n")
        == std::vector<std::string>{"bloodmoon.blv"});
}

TEST_CASE("content mod MAW: a mod's MAW files give only its own items, maps and monsters")
{
    std::vector<uint32_t> ids;
    const std::vector<std::string> itemProblems = contentModMawItemProblems("rulesets/maw/items.yml",
        "bases:\n  14201: [2, 3, 0, 0, 0]\n  5: [1, 1, 0, 0, 0]\n", {14201}, ids);
    REQUIRE(itemProblems.size() == 1);
    CHECK(textContains(itemProblems[0], "item 5 is not one the mod adds"));
    CHECK(textContains(contentModMawItemProblems("items.yml", "emerald_steps: {1: 2}\n", {}, ids).front(),
        "'emerald_steps' is not for a mod"));

    ContentModManifest mod;
    mod.id = ModId;
    mod.idRanges = {{"monsters", 20002, 20099}};
    ContentModMapEntry isle;
    isle.world = "mm7";
    isle.file = "isle.odm";
    isle.kind = std::string(ContentModMapKindNew);
    mod.maps = {isle};
    std::vector<std::string> maps;
    const std::vector<std::string> balanceProblems = contentModMawBalanceProblems(mod, "balance.yml",
        "maps:\n  isle.odm: {band: [10, 12, 14]}\n  out09.odm: {band: [1, 1, 1]}\nbosses:\n  20004: 2\n  51: 3\n"
        "band_overrides: {}\n", {20004}, maps);
    CHECK(maps == std::vector<std::string>{"isle.odm", "out09.odm"});
    REQUIRE(balanceProblems.size() == 3);
    CHECK(textContains(balanceProblems[0], "map out09.odm is not a new map of the mod"));
    CHECK(textContains(balanceProblems[1], "monster 51"));
    CHECK(textContains(balanceProblems[2], "'band_overrides' is not for a mod"));
    mod.apiMajor = 1;
    mod.apiMinor = 2;
    const std::vector<std::string> affixProblems = contentModMawBalanceProblems(mod, "balance.yml",
        "maps:\n  isle.odm: {band: [10, 12, 14], excluded_affixes: [Swapper, Omnipotent], excluded_affix: []}\n", {},
        maps);
    REQUIRE(affixProblems.size() == 2);
    CHECK(textContains(affixProblems[1], "map isle.odm: 'excluded_affix' is no key of a map"));
    CHECK(textContains(affixProblems[0], "map isle.odm: excluded_affixes: 'Omnipotent' is no affix a boss rolls"));
    mod.apiMinor = 1;
    CHECK(textContains(contentModMawBalanceProblems(mod, "balance.yml",
        "maps:\n  isle.odm: {band: [10, 12, 14], excluded_affixes: [Swapper]}\n", {}, maps).front(),
        "excluded_affixes needs content API 1.2"));
}

TEST_CASE("content mod MAW: the game plays a mod's items by MAW's rules")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    MawModFixture fixture;
    const ContentModManifest mod = fixture.mount(assetFileSystem);
    const std::string problems = preflightProblems(assetFileSystem, mod);
    CHECK_MESSAGE(problems.empty(), problems);
    const std::optional<RulesetDefinition> maw = mawRuleset(assetFileSystem);
    REQUIRE(maw);

    GameDataLoader loader;
    const StandardSkillNamesRestorer restoreStandardSkillNames;
    loader.setContentMods({mod});
    loader.setActiveRuleset(*maw);
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    std::unique_ptr<MawRules> pRules = mawRulesOf(loader, maw->defaultOptions());
    REQUIRE(pRules != nullptr);
    const std::map<std::string, std::string> &report = loader.contentModMawReport();
    const ItemTable &items = loader.getItemTable();

    // The plain sword borrows a shipped sword's base: the same damage at levels 5 and 40 (item power 1 and 8).
    const std::string swordOrigin = report.at("item:14201");
    REQUIRE(swordOrigin.starts_with("MAW: derived from "));
    const uint32_t peerId = uint32_t(std::stoul(swordOrigin.substr(std::string("MAW: derived from ").size())));
    const ItemDefinition *pSword = items.get(14201);
    const ItemDefinition *pPeer = items.get(peerId);
    REQUIRE(pSword != nullptr);
    REQUIRE(pPeer != nullptr);
    CHECK(pPeer->equipStat == "Weapon");
    CHECK(pPeer->skillGroup == "Sword");

    for (const uint16_t power : {uint16_t(1), uint16_t(8)})
    {
        ItemRulesetFields fields;
        fields.itemPower = power;
        const std::optional<MawWeaponDamage> own = pRules->itemRules().weaponDamage(*pSword, fields, power * 5);
        const std::optional<MawWeaponDamage> peer = pRules->itemRules().weaponDamage(*pPeer, fields, power * 5);
        REQUIRE(own);
        REQUIRE(peer);
        CHECK(own->minimum == peer->minimum);
        CHECK(own->maximum == peer->maximum);
        CHECK(pRules->itemRules().levelRequirement(*pSword, fields)
            == pRules->itemRules().levelRequirement(*pPeer, fields));
    }

    // An explicit entry wins over the derivation.
    CHECK(report.at("item:14204") == "MAW: explicit");
    REQUIRE(pRules->itemData().baseItem(14204) != nullptr);
    CHECK(pRules->itemData().baseItem(14204)->rung == doctest::Approx(4.75));
    CHECK(report.at("item:14205") == "MAW: explicit");
    REQUIRE(pRules->itemData().artifact(14205) != nullptr);
    CHECK(coefficientOf(pRules->itemData().artifact(14205)->stats, "Speed") == doctest::Approx(3));

    // The artifact's bonuses grow with the party's level, explicit and derived alike; the relic's drawback too.
    const ItemDefinition *pGreatsword = items.get(14202);
    const ItemDefinition *pRing = items.get(14203);
    const ItemDefinition *pFang = items.get(14205);
    REQUIRE(pGreatsword != nullptr);
    REQUIRE(pRing != nullptr);
    REQUIRE(pFang != nullptr);
    CHECK(ItemRuntime::isArtifact(*pGreatsword));
    CHECK(ItemRuntime::isArtifact(*pRing));
    REQUIRE(pRules->itemData().artifact(14202) != nullptr);
    REQUIRE(pRules->itemData().artifact(14203) != nullptr);
    const auto bonusesAt = [&](MawRules &rules, const ItemDefinition &item, double level)
    {
        rules.state().continentLevels = {};
        rules.state().continentLevels[1] = level;
        return rules.itemRules().artifactBonuses(*rules.itemData().artifact(item.itemId), item, {});
    };
    const MawArtifactBonuses greatswordLow = bonusesAt(*pRules, *pGreatsword, 10);
    const MawArtifactBonuses greatswordHigh = bonusesAt(*pRules, *pGreatsword, 200);
    REQUIRE(greatswordLow.stats.size() == 1);
    REQUIRE(greatswordHigh.skills.size() == 1);
    CHECK(greatswordHigh.stats[0].second > greatswordLow.stats[0].second);
    CHECK(greatswordHigh.skills[0].first == "Sword");
    CHECK(greatswordHigh.skills[0].second >= greatswordLow.skills[0].second);
    CHECK(bonusesAt(*pRules, *pFang, 200).stats[0].second > bonusesAt(*pRules, *pFang, 10).stats[0].second);
    const MawArtifactBonuses ring = bonusesAt(*pRules, *pRing, 200);
    REQUIRE(ring.stats.size() == 2);
    CHECK(ring.stats[0].second > 0);
    CHECK(ring.stats[1].second < 0);
    CHECK(ring.stats[1].second < bonusesAt(*pRules, *pRing, 10).stats[1].second);
    // A derived greatsword is a top-rung two-handed weapon at the party's level.
    REQUIRE(pRules->itemRules().weaponDamage(*pGreatsword, {}, 0));

    // Austerity's budget curve applies to them as to MAW's own artifacts: the same share of a shipped artifact's.
    RulesetOptions austerityOptions = maw->defaultOptions();
    austerityOptions.challengeMode = RulesetChallengeMode::Austerity;
    std::unique_ptr<MawRules> pAusterity = mawRulesOf(loader, austerityOptions);
    REQUIRE(pAusterity != nullptr);
    const ItemDefinition *pScepter = items.get(509);
    REQUIRE(pScepter != nullptr);
    const int scepter = bonusesAt(*pRules, *pScepter, 200).stats[0].second;
    const int scepterAusterity = bonusesAt(*pAusterity, *pScepter, 200).stats[0].second;
    const int fang = bonusesAt(*pRules, *pFang, 200).stats[0].second;
    const int fangAusterity = bonusesAt(*pAusterity, *pFang, 200).stats[0].second;
    CHECK(scepterAusterity != scepter);
    CHECK(double(fangAusterity) / fang == doctest::Approx(double(scepterAusterity) / scepter).epsilon(0.05));
}

TEST_CASE("content mod MAW: a foreign id is refused at preflight under Standard")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    MawModFixture fixture;
    fixture.set("rulesets/maw/items.yml", MawItems + "  500: {drop: 0, base: weapon, dice: 3, stats: {Might: 3}}\n");
    const std::string foreign = preflightProblems(assetFileSystem, fixture.mount(assetFileSystem));
    CHECK(textContains(foreign, "item 500 is not one the mod adds"));
    CHECK(textContains(foreign, "(under MAW)"));
}

TEST_CASE("content mod MAW: an artifact bonus MAW cannot hold is refused at preflight under Standard")
{
    OpenYAMM::Engine::AssetFileSystem spiritFileSystem;
    MawModFixture spirit;
    spirit.set("tables/item_effects.yml", EffectRows + "- {item_id: 14206, spirit_resistance: 10}\n");
    spirit.set("tables/items.yml", ItemRows + "- {number: 14206, picture: item001, name: Pit Cloak, value: 900, "
        "equip_stat: Cloak, skill_group: Misc, mod1: 6, material: artifact}\n");
    CHECK(textContains(preflightProblems(spiritFileSystem, spirit.mount(spiritFileSystem)), "no Spirit resistance"));
}

TEST_CASE("content mod MAW: a mod monster on a mod map gets the band's level like a shipped one")
{
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    // A mod family (ids past the shipped rows), as checkContentModMonsters admits it: A, B and C of one picture.
    std::vector<std::vector<std::string>> rows;

    for (const auto &[id, tier] : {std::pair(20002, 'A'), std::pair(20003, 'B'), std::pair(20004, 'C')})
    {
        const std::string name = std::string("Pit Wisp ") + tier;
        rows.push_back({std::to_string(id), name, name, "5", "30", "4", "100", "0", "0", "Y", "Free", "Normal", "1",
            "100", "100", "0", "0", "Fire", "2D4", "0"});
    }

    MonsterTable monsters;
    REQUIRE(monsters.loadStatsFromRows(rows));

    const std::string text = readContentModTestFile(sourceRoot / "assets_dev/engine/rulesets/maw/data/map_levels.yml");
    MawMapLevels mapLevels;
    std::string error;
    REQUIRE_MESSAGE(mapLevels.loadFromYaml(text, error), error);
    const std::vector<ContentModMawMapDerivation> derived = deriveContentModMawMaps({"pitisle.odm"},
        [&mapLevels](const std::string &map) -> std::optional<ContentModMawMapLevel>
        {
            return mapLevels.lists(map)
                ? std::optional(ContentModMawMapLevel{mapLevels.band(map), mapLevels.madnessLevel(map)})
                : std::nullopt;
        },
        {{"out09.odm", "pitisle.odm"}}, "7out01.odm");
    REQUIRE(derived.size() == 1);
    mapLevels.addDerivedMap(derived[0].map, derived[0].level.band, derived[0].level.madnessLevel);

    MawMonsterLevelInputs inputs;
    inputs.encounterPictures = {"Pit Wisp", "", ""};
    inputs.mapFileName = "pitisle.odm";
    const std::unordered_map<int, int> onIsle = resolveMawMonsterLevels(monsters, mapLevels, inputs);
    inputs.mapFileName = "out09.odm";
    const std::unordered_map<int, int> onEvenmorn = resolveMawMonsterLevels(monsters, mapLevels, inputs);
    inputs.mapFileName = "unlisted.odm";
    const std::unordered_map<int, int> unlisted = resolveMawMonsterLevels(monsters, mapLevels, inputs);
    REQUIRE(onIsle.contains(20003));
    CHECK(onIsle.at(20003) == onEvenmorn.at(20003));
    CHECK(onIsle.at(20003) > unlisted.at(20003));
}
