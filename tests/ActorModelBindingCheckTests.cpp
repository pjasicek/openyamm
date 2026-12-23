#include "engine/TextTable.h"
#include "game/maps/ActorModelBindingCheck.h"
#include "game/maps/ActorModelManifest.h"
#include "game/tables/MonsterTable.h"

#include "doctest/doctest.h"

#include <algorithm>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <span>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
std::string readSourceBytes(const std::string &relativePath)
{
    std::ifstream file(std::filesystem::path(OPENYAMM_SOURCE_DIR) / relativePath, std::ios::binary);
    REQUIRE_MESSAGE(file.good(), relativePath);
    return std::string(std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>());
}

// A complete binding: every clip role, a cast clip and an event on two attack clips.
YAML::Node completeEntry()
{
    return YAML::Load(
        "descriptor: Pit Wisp A\n"
        "model: assets/models/pit_wisp.glb\n"
        "scale: 100\n"
        "animation:\n"
        "  run: Walking\n"
        "  stride_length: 1.5\n"
        "  cast: Attack\n"
        "  events:\n"
        "    attack_melee: {impact: 0.5}\n"
        "    cast: {impact: 0.5}\n"
        "clips: {standing: Standing, walking: Walking, attack_melee: Attack, attack_ranged: Attack, hit: Hit,\n"
        "  dying: Death, dead: Dead, fidget: Hit}\n");
}
}

TEST_CASE("actor model roles: a spellcaster needs its cast clip and an event needs its clip")
{
    const ActorModelMonster fighter;
    const ActorModelMonster caster{.wimp = false, .castsSpells = true};
    const ActorModelMonster wimp{.wimp = true, .castsSpells = false};
    CHECK(actorModelRoleProblem(completeEntry(), fighter) == "");
    CHECK(actorModelRoleProblem(completeEntry(), caster) == "");

    YAML::Node noCast = completeEntry();
    noCast["animation"].remove("cast");
    CHECK(actorModelRoleProblem(noCast, fighter).find("cast has an event but no clip") != std::string::npos);
    noCast["animation"]["events"].remove("cast");
    CHECK(actorModelRoleProblem(noCast, fighter) == "");
    CHECK(actorModelRoleProblem(noCast, caster).find("needs a cast clip") != std::string::npos);
    // A spellcaster without any animation block.
    noCast.remove("animation");
    CHECK(actorModelRoleProblem(noCast, caster).find("needs a cast clip") != std::string::npos);

    // Only a wimp omits an attack clip, and then has no event on it.
    YAML::Node noMelee = completeEntry();
    noMelee["clips"].remove("attack_melee");
    CHECK(actorModelRoleProblem(noMelee, fighter).find("clips needs attack_melee") != std::string::npos);
    CHECK(actorModelRoleProblem(noMelee, wimp).find("attack_melee has an event but no clip") != std::string::npos);
    noMelee["animation"]["events"].remove("attack_melee");
    CHECK(actorModelRoleProblem(noMelee, wimp) == "");
    noMelee["clips"].remove("hit");
    CHECK(actorModelRoleProblem(noMelee, wimp).find("clips needs hit") != std::string::npos);

    // Events of a script clip and of a pose, and of neither.
    YAML::Node events = completeEntry();
    events["animation"]["events"]["roar"]["effect"]["id"] = "x";
    CHECK(actorModelRoleProblem(events, fighter).find("unknown role roar") != std::string::npos);
    events["script_clips"]["roar"] = "Hit";
    events["animation"]["events"]["hit"]["effect"]["id"] = "x";
    CHECK(actorModelRoleProblem(events, fighter).find("two events play the clip Hit") != std::string::npos);
    events["script_clips"]["roar"] = "Roar";
    CHECK(actorModelRoleProblem(events, fighter) == "");
}

TEST_CASE("actor model values: what the loader reads as a map or a number is one")
{
    const ActorModelMonster fighter;
    const auto problem = [&fighter](const std::string &path, const std::string &value)
    {
        YAML::Node entry = completeEntry();
        const size_t dot = path.find('.');

        if (dot == std::string::npos)
        {
            entry[path] = YAML::Load(value);
        }
        else
        {
            entry[path.substr(0, dot)][path.substr(dot + 1)] = YAML::Load(value);
        }

        return actorModelRoleProblem(entry, fighter);
    };
    const auto names = [](const std::string &text, const std::string &part)
    {
        CHECK_MESSAGE(text.find(part) != std::string::npos, text);
    };
    names(problem("script_clips", "[Hit, Walking]"), "script_clips must be a map");
    names(problem("animation.events", "[attack_melee]"), "animation events must be a map");
    names(problem("animation.events", "{attack_melee: 0.75}"), "attack_melee must be a map");
    names(problem("animation.events", "{attack_melee: {release: hand}}"), "attack_melee takes no release");
    names(problem("animation.events", "{hit: {impact: 0.5}}"), "hit takes no impact");
    names(problem("animation.stride_length", "0"), "needs stride_length");
    names(problem("animation.sprint", "Walking"), "needs sprint_stride_length");
    names(problem("animation.look", "{max_yaw_degrees: 30}"), "look needs nodes");
    names(problem("scale", ".inf"), "positive scale");
    // Left empty, they are absent.
    CHECK(problem("script_clips", "~") == "");
    CHECK(problem("animation.events", "~") == "");
    CHECK(problem("animation.events", "{attack_melee: ~}") == "");
    // The sparkles in place of the round charge glow.
    CHECK(problem("animation.events", "{attack_melee: {glow: [hand], glow_effect: 'openyamm:fx/x'}}") == "");

    names(problem("animation.events", "{cast: {glow_effect: 'openyamm:fx/x'}}"), "glow_effect needs glow");

    CHECK(actorModelTimingProblem(completeEntry()) == "");
    names(actorModelTimingProblem(YAML::Load("{attack_timing: sprites}")), "attack_timing must be");
    names(actorModelTimingProblem(YAML::Load("{gait: fast}")), "gait must be");
}

// The rules and the shipped bindings change apart: a new event key must reach both the loader and the rules.
TEST_CASE("actor model rules accept every shipped binding")
{
    size_t entries = 0;

    for (const char *pRoot : {"assets_dev/worlds", "assets_dev/engine/layers"})
    {
        const std::filesystem::path root = std::filesystem::path(OPENYAMM_SOURCE_DIR) / pRoot;

        for (const std::filesystem::directory_entry &folder : std::filesystem::directory_iterator(root))
        {
            std::filesystem::path path = folder.path() / "models" / "actors.yml";

            if (!std::filesystem::exists(path))
            {
                path = folder.path() / "actors.yml";
            }

            if (!std::filesystem::exists(path))
            {
                continue;
            }

            const YAML::Node document = YAML::LoadFile(path.string());
            CHECK_MESSAGE(actorModelTimingProblem(document) == "", path.string());

            for (const YAML::Node &entry : document["actors"])
            {
                // Which monsters fight or cast is the monster table's: here the rest of the rules.
                const std::string problem = actorModelRoleProblem(entry, ActorModelMonster{.wimp = true});
                CHECK_MESSAGE(problem == "", path.string(), ": ", entry["descriptor"].as<std::string>(""), ": ",
                    problem);
                ++entries;
            }
        }
    }

    CHECK(entries > 1000);
}

TEST_CASE("actor model clips: each named clip is one of the model's, by the names in its file")
{
    const std::string glb = readSourceBytes(
        "tests/scenarios/mods/fixtures/content_monster/fc_pit/assets/models/pit_wisp.glb");
    std::string error;
    const std::optional<ActorModelNames> names = readActorModelNames(
        std::span<const uint8_t>(reinterpret_cast<const uint8_t *>(glb.data()), glb.size()), error);
    REQUIRE_MESSAGE(names, error);
    const auto hasClip = [&names](const std::string &clip)
    {
        return std::find(names->clips.begin(), names->clips.end(), clip) != names->clips.end();
    };
    YAML::Node entry = completeEntry();
    CHECK(actorModelClipProblem(entry, hasClip) == "");
    entry["animation"]["sprint"] = "Gallop";
    CHECK(actorModelClipProblem(entry, hasClip) == "animation sprint: the model has no clip Gallop");
    entry["clips"]["hit"] = "Flinch";
    CHECK(actorModelClipProblem(entry, hasClip) == "clips hit: the model has no clip Flinch");
    entry["animation"].remove("run");
    CHECK(actorModelClipProblem(entry, hasClip) == "animation needs its run clip");

    const std::vector<uint8_t> text = {'n', 'o', ' ', 'g', 'l', 'b'};
    CHECK_FALSE(readActorModelNames(text, error));

    CHECK(modActorModelEntryProblem(entry) == "");
    entry["scale_reference"] = "Goblin A";
    CHECK(modActorModelEntryProblem(entry).find("scale_reference") != std::string::npos);
}

TEST_CASE("actor model rules read a monster_data row as the monster table does")
{
    const std::optional<OpenYAMM::Engine::TextTable> table = OpenYAMM::Engine::TextTable::parseTabSeparated(
        readSourceBytes("assets_dev/engine/data_tables/monster_data.txt"));
    REQUIRE(table);
    std::vector<std::vector<std::string>> rows;

    for (size_t index = 0; index < table->getRowCount(); ++index)
    {
        rows.push_back(table->getRow(index));
    }

    MonsterTable monsters;
    REQUIRE(monsters.loadStatsFromRows(rows));
    size_t casters = 0;
    size_t wimps = 0;

    for (const std::vector<std::string> &row : rows)
    {
        const MonsterTable::MonsterStatsEntry *pStats =
            row.size() > 2 ? monsters.findStatsByPictureName(row[2]) : nullptr;

        // Two rows may share a picture: only the one the table finds by it.
        if (pStats == nullptr || row[0] != std::to_string(pStats->id))
        {
            continue;
        }

        const ActorModelMonster expected = actorModelMonster(monsters, row[2]);
        const ActorModelMonster read = actorModelMonsterOfRow(row);
        CHECK_MESSAGE(read.wimp == expected.wimp, row[2]);
        CHECK_MESSAGE(read.castsSpells == expected.castsSpells, row[2]);
        casters += expected.castsSpells ? 1 : 0;
        wimps += expected.wimp ? 1 : 0;
    }

    CHECK(casters > 100);
    CHECK(wimps > 10);
}
