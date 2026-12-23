#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/ContentModManifest.h"
#include "game/content/RulesetDefinition.h"
#include "game/data/GameDataLoader.h"
#include "game/maps/ActorModelManifest.h"
#include "game/tables/MonsterTable.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <chrono>
#include <filesystem>
#include <optional>
#include <string>
#include <utility>
#include <vector>

// A content mod's monsters (docs/plans/modding_finish/REVIEW_CONTENT.md, P4): monster_stats and
// monster_descriptors rows in complete families inside the mod's monsters range, a model binding of its own, drops,
// relations and modifiers over its own monsters.
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

const std::string ModId = "pit";

// One family of three (20002-20004), a drop of the mod's own item and the bindings; `extra` adds to the manifest.
const std::string Manifest =
    "worlds: [mm7]\n"
    "idRanges:\n"
    "  monsters: {begin: 20002, end: 20099}\n"
    "  items: {begin: 14201, end: 14210}\n"
    "tables:\n"
    "  - {table: items, append: tables/items.yml}\n"
    "  - {table: monster_stats, append: tables/monster_stats.yml}\n"
    "  - {table: monster_descriptors, append: tables/monster_descriptors.yml}\n"
    "  - {table: monster_drops, append: tables/monster_drops.yml}\n"
    "bindings:\n"
    "  - {kind: actor_models, file: models/actors.yml}\n"
    "  - {kind: relations, file: monsters/relations.yml}\n"
    "  - {kind: modifiers, file: monsters/modifiers.yml}\n";

const std::string ItemRows = "- {number: 14201, picture: item001, name: Pit Ember, value: 300, equip_stat: Misc}\n";

std::string statsRow(uint32_t number, char tier, const std::string &missile = "0")
{
    return "- {number: " + std::to_string(number) + ", name: Pit Wisp " + tier + ", picture: Pit Wisp " + tier
        + ", level: 5, hp: 30, ac: 4, experience: 100, fly: Y, move: Free, ai_type: Normal, attack1_type: Fire, "
        "attack1_damage: 2D4, attack1_missile: " + missile + "}\n";
}

std::string descriptorRow(uint32_t number, char tier)
{
    std::string row = "- {number: " + std::to_string(number) + ", internal_name: Pit Wisp " + std::string(1, tier)
        + ", height: 160, radius: 60, hit_material: Ethereal";

    for (const char *pSprite : {"sprite_standing: m529w", "sprite_walking: m529w", "sprite_attack_melee: m529a",
             "sprite_attack_ranged: m529a", "sprite_hit: m529n", "sprite_dying: m529d", "sprite_dead: \"null\"",
             "sprite_bored: m529n"})
    {
        row += std::string(", ") + pSprite;
    }

    return row + "}\n";
}

std::string familyStats(const std::string &missile = "0")
{
    return statsRow(20002, 'A', missile) + statsRow(20003, 'B', missile) + statsRow(20004, 'C', missile);
}

std::string familyDescriptors()
{
    return descriptorRow(20002, 'A') + descriptorRow(20003, 'B') + descriptorRow(20004, 'C');
}

// The game's wisp model, copied into the mod's assets/ (a cooked model and its textures).
std::string actorsYaml(const std::vector<std::string> &descriptors)
{
    std::string text = "actors:\n";

    for (const std::string &descriptor : descriptors)
    {
        text += "- descriptor: " + descriptor + "\n"
            "  model: assets/models/pit_wisp.glb\n"
            "  scale: 100\n"
            "  z_offset: 64\n"
            "  yaw_offset: -1.570796327\n"
            "  animation:\n"
            "    run: Walking\n    stride_length: 1\n"
            "  clips:\n"
            "    standing: Standing\n"
            "    walking: Walking\n"
            "    attack_melee: Attack\n"
            "    attack_ranged: Attack\n"
            "    hit: Hit\n"
            "    dying: Death\n"
            "    dead: Dead\n"
            "    fidget: Hit\n";
    }

    return text;
}

const std::vector<std::string> Family = {"Pit Wisp A", "Pit Wisp B", "Pit Wisp C"};

const std::string Relations =
    "schema: openyamm.monsterRelations.v1\n"
    "factions:\n"
    "  pit_wisps:\n"
    "    monsters: [20002-20004]\n"
    "relations:\n"
    "  - {from: pit_wisps, to: party, relation: long}\n";

const std::string Modifiers =
    "schema: openyamm.monsterModifiers.v1\n"
    "monsters:\n"
    "  20004: [never_staggers]\n";

// A mod folder of its own in a temporary folder: its table texts in the manifest, its binding files and its model on
// disk, mounted as a private mod.
class MonsterModFixture
{
public:
    MonsterModFixture()
    {
        const uint64_t tickCount =
            static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
        m_modsRoot = std::filesystem::temp_directory_path() / ("openyamm_content_monsters_" + std::to_string(tickCount));
        const std::filesystem::path models = m_sourceRoot / "assets_dev" / "worlds" / "mm8" / "models";
        const std::filesystem::path assets = m_modsRoot / ModId / "assets" / "models";
        std::filesystem::create_directories(assets / "textures");
        std::filesystem::copy_file(models / "mm8_m528.glb", assets / "pit_wisp.glb");

        for (const char *pTexture : {"52d5efa70ef00ab1c6956e038f8467b6.oytex", "67f7b5ff44cc049d1fd3b96bd2c9bb25.oytex"})
        {
            std::filesystem::copy_file(models / "textures" / pTexture, assets / "textures" / pTexture);
        }

        files = {{"tables/items.yml", ItemRows}, {"tables/monster_stats.yml", familyStats()},
            {"tables/monster_descriptors.yml", familyDescriptors()},
            {"tables/monster_drops.yml", "- {monster: 20004, item: 14201, chance: 100}\n"},
            {"models/actors.yml", actorsYaml(Family)}, {"monsters/relations.yml", Relations},
            {"monsters/modifiers.yml", Modifiers}};
    }

    ~MonsterModFixture()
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

    // The mod with these files, written and mounted on `assetFileSystem`.
    ContentModManifest mount(OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const std::string &manifest = Manifest)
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
        REQUIRE(assetFileSystem.setPrivateMods({{ModId, privateFiles, {"assets"}}}));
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

std::string joined(const std::vector<std::string> &problems)
{
    std::string all;

    for (const std::string &problem : problems)
    {
        all += problem + "\n";
    }

    return all;
}

// The problems of a preflight under Standard, empty when it passes.
std::string preflightProblems(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const ContentModManifest &mod)
{
    GameDataLoader loader;
    loader.setContentMods({mod});
    std::vector<std::string> problems;
    const bool passed = loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems);
    CHECK(passed == problems.empty());
    return passed ? std::string() : joined(problems) + (problems.empty() ? "refused without a problem" : "");
}
}

TEST_CASE("content mod monster composes into the monster table with its model binding")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    MonsterModFixture fixture;
    const ContentModManifest mod = fixture.mount(assetFileSystem);
    // Preflight builds each binding as the game does (model, clips, textures from the mod's assets/).
    const std::string problems = preflightProblems(assetFileSystem, mod);
    CHECK_MESSAGE(problems.empty(), problems);

    GameDataLoader loader;
    loader.setContentMods({mod});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    const MonsterTable &monsters = loader.getMonsterTable();
    const MonsterTable::MonsterStatsEntry *pStats = monsters.findStatsById(20003);
    const MonsterEntry *pDescriptor = monsters.findById(20003);
    REQUIRE(pStats != nullptr);
    REQUIRE(pDescriptor != nullptr);
    CHECK(pStats->name == "Pit Wisp B");
    CHECK(pStats->pictureName == "Pit Wisp B");
    CHECK(pStats->hitPoints == 30);
    CHECK(pDescriptor->internalName == "Pit Wisp B");
    CHECK(monsters.findStatsByPictureName("Pit Wisp C") != nullptr);

    loader.setActorModels(true, "");
    REQUIRE(loader.ensureActorModelManifest(assetFileSystem));
    REQUIRE(loader.actorModelManifest() != nullptr);
    const ActorModelManifest::Entry *pEntry = loader.actorModelManifest()->find("Pit Wisp B");
    REQUIRE(pEntry != nullptr);
    CHECK(pEntry->node["model"].as<std::string>() == "@mods/pit/assets/models/pit_wisp.glb");
    CHECK(loader.actorModelManifest()->bindsMonster(20002));
    // The game's own bindings stay.
    CHECK(loader.actorModelManifest()->binds("Will ' O Wisp A"));
}

TEST_CASE("content mod monster family with a tier missing is refused")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    MonsterModFixture fixture;
    fixture.set("tables/monster_stats.yml", statsRow(20002, 'A') + statsRow(20003, 'B'));
    fixture.set("tables/monster_descriptors.yml", descriptorRow(20002, 'A') + descriptorRow(20003, 'B'));
    fixture.set("models/actors.yml", actorsYaml({"Pit Wisp A", "Pit Wisp B"}));
    fixture.set("tables/monster_drops.yml", "- {monster: 20002, item: 14201, chance: 100}\n");
    const std::string problems = preflightProblems(assetFileSystem, fixture.mount(assetFileSystem));
    CHECK_MESSAGE(textContains(problems, "its family Pit Wisp needs Pit Wisp C as monster 20004, from the same mod"),
        problems);

    // A stats row without its descriptor row.
    MonsterModFixture half;
    half.set("tables/monster_descriptors.yml", descriptorRow(20002, 'A') + descriptorRow(20003, 'B'));
    half.set("models/actors.yml", actorsYaml({"Pit Wisp A", "Pit Wisp B"}));
    const std::string halfProblems = preflightProblems(assetFileSystem, half.mount(assetFileSystem));
    CHECK_MESSAGE(textContains(halfProblems, "monster 20004: the mod adds its monster_stats row and no "
        "monster_descriptors row"), halfProblems);

    // A family whose first number is no family's first (20003 is B's place).
    MonsterModFixture shifted;
    shifted.set("tables/monster_stats.yml", statsRow(20003, 'A') + statsRow(20004, 'B') + statsRow(20005, 'C'));
    shifted.set("tables/monster_descriptors.yml",
        descriptorRow(20003, 'A') + descriptorRow(20004, 'B') + descriptorRow(20005, 'C'));
    shifted.set("tables/monster_drops.yml", "- {monster: 20003, item: 14201, chance: 100}\n");
    shifted.set("monsters/modifiers.yml", "schema: openyamm.monsterModifiers.v1\nmonsters:\n  20003: [never_staggers]\n");
    const std::string shiftedProblems = preflightProblems(assetFileSystem, shifted.mount(assetFileSystem));
    CHECK_MESSAGE(textContains(shiftedProblems, "its picture 'Pit Wisp A' must end in ' B'"), shiftedProblems);
}

TEST_CASE("content mod monster outside the mod's monsters range is refused")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    MonsterModFixture fixture;
    fixture.set("tables/monster_stats.yml",
        statsRow(20101, 'A') + statsRow(20102, 'B') + statsRow(20103, 'C'));
    fixture.set("tables/monster_descriptors.yml",
        descriptorRow(20101, 'A') + descriptorRow(20102, 'B') + descriptorRow(20103, 'C'));
    fixture.set("tables/monster_drops.yml", "- {monster: 20101, item: 14201, chance: 100}\n");
    fixture.set("monsters/modifiers.yml", "schema: openyamm.monsterModifiers.v1\nmonsters: {}\n");
    fixture.set("monsters/relations.yml", "schema: openyamm.monsterRelations.v1\nfactions: {}\nrelations: []\n");
    const std::string problems = preflightProblems(assetFileSystem, fixture.mount(assetFileSystem));
    CHECK_MESSAGE(textContains(problems, "monster 20101: it lies outside the mod's idRanges monsters"), problems);

    // A binding to a monster of the game is refused too: a mod draws its own monsters only.
    MonsterModFixture foreign;
    foreign.set("models/actors.yml", actorsYaml({"Pit Wisp A", "Pit Wisp B", "Pit Wisp C", "Ghoul A"}));
    const std::string foreignProblems = preflightProblems(assetFileSystem, foreign.mount(assetFileSystem));
    CHECK_MESSAGE(textContains(foreignProblems, "Ghoul A is not a monster the mod adds"), foreignProblems);

    // So is a monster it does not bind, and a missile no projectile has.
    MonsterModFixture unbound;
    unbound.set("tables/monster_stats.yml", familyStats("Plasma"));
    unbound.set("models/actors.yml", actorsYaml({"Pit Wisp A", "Pit Wisp B"}));
    const std::string unboundProblems = preflightProblems(assetFileSystem, unbound.mount(assetFileSystem));
    CHECK_MESSAGE(textContains(unboundProblems, "monster 20004 'Pit Wisp C' has no model"), unboundProblems);
    CHECK_MESSAGE(textContains(unboundProblems, "the missile 'Plasma' is no token of monster_projectiles.txt"),
        unboundProblems);
}

TEST_CASE("content mod monster model that would fail its map's load is refused before play")
{
    const auto problemsWith = [](const std::string &stats, const std::string &models)
    {
        OpenYAMM::Engine::AssetFileSystem assetFileSystem;
        MonsterModFixture fixture;
        fixture.set("tables/monster_stats.yml", stats);
        fixture.set("models/actors.yml", models);
        return preflightProblems(assetFileSystem, fixture.mount(assetFileSystem));
    };
    const auto replaced = [](std::string text, const std::string &from, const std::string &to)
    {
        const size_t at = text.find(from);
        REQUIRE(at != std::string::npos);
        return text.replace(at, from.size(), to);
    };
    const std::string models = actorsYaml(Family);

    // Pit Wisp A casts, and its model names no cast clip.
    const std::string caster =
        replaced(familyStats(), "attack1_type: Fire", "spell1_chance: 20, spell1: \"Fire Bolt,N,3\", attack1_type: Fire");
    const std::string noCast = problemsWith(caster, models);
    CHECK_MESSAGE(textContains(noCast, "Pit Wisp A: the monster casts a spell, so animation needs a cast clip"), noCast);
    const std::string withCast = problemsWith(caster, replaced(models, "run: Walking", "run: Walking\n    cast: Attack"));
    CHECK_MESSAGE(withCast.empty(), withCast);

    const std::string event = problemsWith(familyStats(),
        replaced(models, "run: Walking", "run: Walking\n    events: {cast: {impact: 0.2}}"));
    CHECK_MESSAGE(textContains(event, "cast has an event but no clip"), event);

    const std::string reference = problemsWith(familyStats(),
        replaced(models, "scale: 100", "scale: 100\n  scale_reference: Goblin A"));
    CHECK_MESSAGE(textContains(reference, "Pit Wisp A: scale_reference sizes a model"), reference);
}

TEST_CASE("content mod relation row gives the mod's monsters their faction and stance")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    MonsterModFixture fixture;
    GameDataLoader loader;
    loader.setContentMods({fixture.mount(assetFileSystem)});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    const MonsterRelationAddOns &relations = loader.getMonsterTable().relationAddOns();
    REQUIRE(relations.factionOf(20003) >= 0);
    CHECK(relations.factionName(relations.factionOf(20003)) == "pit_wisps");
    CHECK(relations.relationToParty(20002) == std::optional<int>(4));

    // A row over a monster outside the mod's range is refused.
    MonsterModFixture outside;
    outside.set("monsters/relations.yml", "schema: openyamm.monsterRelations.v1\nfactions:\n  pit_wisps:\n"
        "    monsters: [454-456]\nrelations:\n  - {from: pit_wisps, to: party, relation: long}\n");
    const std::string problems = preflightProblems(assetFileSystem, outside.mount(assetFileSystem));
    CHECK_MESSAGE(textContains(problems, "pit monsters/relations.yml"), problems);
}

TEST_CASE("content mod modifiers row applies to its own monster")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    MonsterModFixture fixture;
    GameDataLoader loader;
    loader.setContentMods({fixture.mount(assetFileSystem)});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    const MonsterModifierSet *pModifiers = loader.getMonsterTable().modifiers().find(20004);
    REQUIRE(pModifiers != nullptr);
    CHECK(pModifiers->neverStaggers);
    CHECK(loader.getMonsterTable().modifiers().find(20003) == nullptr);

    // Without a monsters range the mod's add-ons name no monster of its own.
    MonsterModFixture rangeless;
    rangeless.files = {{"tables/items.yml", ItemRows}, {"monsters/modifiers.yml", Modifiers}};
    const std::string manifest =
        "worlds: [mm7]\n"
        "idRanges:\n"
        "  items: {begin: 14201, end: 14210}\n"
        "tables:\n"
        "  - {table: items, append: tables/items.yml}\n"
        "bindings:\n"
        "  - {kind: modifiers, file: monsters/modifiers.yml}\n";
    const std::string problems = preflightProblems(assetFileSystem, rangeless.mount(assetFileSystem, manifest));
    CHECK_MESSAGE(textContains(problems, "modifiers name the mod's own monsters, which need idRanges monsters"),
        problems);
}

TEST_CASE("content mod drop row names a mod item")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    MonsterModFixture fixture;
    // Two drops of one monster compose (the key is the monster and the item); one drops a shipped item off a shipped
    // monster.
    fixture.set("tables/monster_drops.yml", "- {monster: 20004, item: 14201, chance: 100}\n"
        "- {monster: 20004, item: 220, chance: 25}\n"
        "- {monster: 454, item: 14201, chance: 5}\n");
    GameDataLoader loader;
    loader.setContentMods({fixture.mount(assetFileSystem)});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    const std::vector<MonsterTable::MonsterDeathDropEntry> &drops = loader.getMonsterTable().deathDropsForMonsterId(20004);
    REQUIRE(drops.size() == 2);
    CHECK(drops[0].itemId == 14201);
    CHECK(drops[0].chancePercent == 100);
    CHECK(drops[1].itemId == 220);
    CHECK(loader.getItemTable().get(14201) != nullptr);
    bool ghoulDrop = false;

    for (const MonsterTable::MonsterDeathDropEntry &drop : loader.getMonsterTable().deathDropsForMonsterId(454))
    {
        ghoulDrop = ghoulDrop || drop.itemId == 14201;
    }

    CHECK(ghoulDrop);

    // An item no table has is refused.
    MonsterModFixture unknown;
    unknown.set("tables/monster_drops.yml", "- {monster: 20004, item: 14209, chance: 100}\n");
    const std::string problems = preflightProblems(assetFileSystem, unknown.mount(assetFileSystem));
    CHECK_MESSAGE(textContains(problems, "monster_drops 20004/14209: no item has the number 14209"), problems);
}

TEST_CASE("content mod encounter names a family with all three tiers")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    MonsterModFixture fixture;
    // The mod's wisps join a map's encounters; a family no table has would spawn nothing there.
    fixture.files.emplace_back("tables/maps.yml", "- target: world.mm7.map.out09\n"
        "  expect: {encounter1_picture: Skeleton Warrior, encounter2_picture: Ghost}\n"
        "  set: {encounter1_picture: Pit Wisp, encounter2_picture: Pit Imp}\n");
    std::string manifest = Manifest;
    manifest.insert(manifest.find("bindings:"), "  - {table: map_stats, patch: tables/maps.yml}\n");
    const std::string problems = preflightProblems(assetFileSystem, fixture.mount(assetFileSystem, manifest));
    CHECK_MESSAGE(textContains(problems, "encounter2 names the family 'Pit Imp', which has no monster 'Pit Imp A'"),
        problems);
    CHECK_FALSE(textContains(problems, "'Pit Wisp'"));
}
