#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "game/SpriteObjectDefs.h"
#include "game/content/ContentModSetChange.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/data/GameDataLoader.h"
#include "game/events/ModLuaApi.h"
#include "game/maps/ModSaveChange.h"
#include "game/maps/SaveSections.h"
#include "game/ui/ModsPageText.h"

#include <algorithm>
#include <filesystem>
#include <optional>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
ContentModManifest manifest(const std::string &id, uint32_t firstItem, const std::string &extra = {})
{
    std::string error;
    const std::optional<ContentModManifest> parsed = parseContentModManifest(
        "format: 2\nid: " + id + "\nname: Mod " + id + "\nversion: 1.0.0\napi: '1.3'\nsave_schema: 1\nworlds: [mm6]\n"
            "idRanges:\n  items: {begin: " + std::to_string(firstItem) + ", end: " + std::to_string(firstItem + 9)
            + "}\n  qbits: {begin: " + std::to_string(firstItem + 200000) + ", end: "
            + std::to_string(firstItem + 200009) + "}\n" + extra,
        id, error);
    REQUIRE_MESSAGE(parsed.has_value(), error);
    return *parsed;
}

SavedContentMod entry(const ContentModManifest &mod, const std::string &fingerprint = std::string(64, 'a'))
{
    SavedContentMod saved;
    saved.id = mod.id;
    saved.version = mod.versionText;
    saved.saveSchema = mod.saveSchema;
    saved.fingerprint = fingerprint;
    return saved;
}

ContentModSaveRecord recordOf(const std::vector<ContentModManifest> &mods)
{
    ContentModSaveRecord record;

    for (const ContentModManifest &mod : mods)
    {
        record.mods.push_back(entry(mod));
        record.facts.push_back(savedContentModFacts(mod));
    }

    return record;
}

std::vector<ContentModManifest> numbered(size_t count)
{
    std::vector<ContentModManifest> mods;

    for (size_t index = 0; index < count; ++index)
    {
        mods.push_back(manifest("mod_" + std::to_string(index), 40000 + uint32_t(index) * 10));
    }

    return mods;
}

ContentModSetChange judge(
    const ContentModSaveRecord &saved,
    const std::vector<ContentModManifest> &mounted,
    const std::vector<DormantContentMod> &dormant = {},
    const std::vector<std::string> &refused = {},
    const std::unordered_set<uint32_t> &questBits = {})
{
    ContentModSetFacts facts;
    facts.pMounted = &mounted;
    facts.refused = refused;
    facts.pRecord = &saved;
    facts.pDormant = &dormant;
    facts.pQuestBits = &questBits;
    return judgeContentModSetChange(saved.mods, recordOf(mounted).mods, facts);
}

using Ids = std::vector<std::string>;

// The save goes on with the mounted mods, without the tables: for saves whose party has nothing of a mod.
ModSaveChangeReport change(GameSaveData &save, const std::vector<ContentModManifest> &mounted)
{
    static const MapStats Maps;
    static const ItemTable Items;
    static const CharacterDollTable Portraits;
    const ContentModSaveRecord current = recordOf(mounted);
    ModSaveChangeContext context;
    context.pCurrent = &current;
    context.pMounted = &mounted;
    context.pMaps = &Maps;
    context.pItems = &Items;
    context.pPortraits = &Portraits;
    context.bindings = [](const std::string &) { return uint64_t(0); };
    context.returnPlace = [](const std::string &, const GameSaveData &) { return ModSaveReturnPlace{"oute3.odm"}; };
    const ContentModSetChange judged = judge(save.contentMods, mounted, save.dormantMods);
    REQUIRE_FALSE(judged.problem);
    return applyModSaveChange(save, judged, context);
}

ScriptedEventTimerState stoppedTimer(uint16_t eventId, const std::string &owner)
{
    ScriptedEventTimerState timer;
    timer.definition.eventId = eventId;
    timer.definition.sourceEventId = eventId;
    timer.definition.owner = owner;
    timer.stopped = true;
    return timer;
}
}

TEST_CASE("mod set change: a fifth mod beside four, seven of eight, a swap, and no change at all")
{
    std::vector<ContentModManifest> mods = numbered(8);
    const std::vector<ContentModManifest> four(mods.begin(), mods.begin() + 4);
    const std::vector<ContentModManifest> five(mods.begin(), mods.begin() + 5);

    const ContentModSetChange added = judge(recordOf(four), five);
    CHECK(added.added == Ids{"mod_4"});
    CHECK(added.removed.empty());
    CHECK(added.updated.empty());
    CHECK_FALSE(added.problem);

    std::vector<ContentModManifest> seven = mods;
    seven.erase(seven.begin() + 3);
    const ContentModSetChange removed = judge(recordOf(mods), seven);
    CHECK(removed.removed == Ids{"mod_3"});
    CHECK(removed.added.empty());
    CHECK_FALSE(removed.problem);

    std::vector<ContentModManifest> swapped = seven;
    swapped.insert(swapped.begin() + 1, manifest("other", 41000));
    const ContentModSetChange swap = judge(recordOf(mods), swapped);
    CHECK(swap.removed == Ids{"mod_3"});
    CHECK(swap.added == Ids{"other"});
    CHECK_FALSE(swap.problem);

    CHECK_FALSE(judge(recordOf(mods), mods).changesSet());
    CHECK_FALSE(judge(recordOf({}), {}).changesSet());
}

TEST_CASE("mod set change: what stops one")
{
    const std::vector<ContentModManifest> mods = numbered(3);
    const auto kind = [](const ContentModSetChange &change)
    { return change.problem ? std::optional<ContentModChangeProblem>(change.problem->kind) : std::nullopt; };

    // The mods that stay are on in another order.
    CHECK(kind(judge(recordOf({mods[0], mods[1]}), {mods[1], mods[0], mods[2]})) == ContentModChangeProblem::Order);
    // One that stays has other files.
    ContentModSaveRecord otherFiles = recordOf({mods[0]});
    otherFiles.mods[0].fingerprint = std::string(64, 'b');
    CHECK(kind(judge(otherFiles, {mods[0], mods[1]})) == ContentModChangeProblem::OtherRelease);
    // The save's mod is on, and the game refused it.
    CHECK(kind(judge(recordOf({mods[0]}), {}, {}, {"mod_0"})) == ContentModChangeProblem::Refused);
    // From before the facts: nothing says what is the removed mod's. An added one needs none.
    ContentModSaveRecord old = recordOf({mods[0]});
    old.facts.clear();
    CHECK(kind(judge(old, {})) == ContentModChangeProblem::OldSave);
    CHECK_FALSE(judge(old, {mods[0], mods[1]}).problem);

    const ContentModManifest noAdd = manifest("no_add", 42000, "allow_add_to_save: false\n");
    const ContentModManifest noRemove = manifest("no_remove", 42100, "allow_remove_from_save: false\n");
    CHECK(kind(judge(recordOf({}), {noAdd})) == ContentModChangeProblem::AddForbidden);
    CHECK(kind(judge(recordOf({noRemove}), {})) == ContentModChangeProblem::RemoveForbidden);
    // It was in the save before: it may come back.
    DormantContentMod kept;
    kept.mod = entry(noAdd);
    kept.facts = savedContentModFacts(noAdd);
    const ContentModSetChange back = judge(recordOf({}), {noAdd}, {kept});
    CHECK(back.returning == Ids{"no_add"});
    CHECK_FALSE(back.problem);
    // As other files it cannot take over what is kept.
    kept.mod.fingerprint = std::string(64, 'b');
    CHECK(kind(judge(recordOf({}), {noAdd}, {kept})) == ContentModChangeProblem::OtherReturn);

    // A mod on the numbers of one that was taken out, now or earlier, and one on quest bits already used.
    const ContentModManifest clash = manifest("clash", 40005);
    CHECK(kind(judge(recordOf({mods[0]}), {clash})) == ContentModChangeProblem::Reserved);
    kept.mod = entry(mods[0]);
    kept.facts = savedContentModFacts(mods[0]);
    CHECK(kind(judge(recordOf({}), {clash}, {kept})) == ContentModChangeProblem::Reserved);
    CHECK(kind(judge(recordOf({}), {mods[0]}, {}, {}, {240001})) == ContentModChangeProblem::NumberUsed);

    for (const ContentModChangeProblem problem : {ContentModChangeProblem::OtherRelease,
             ContentModChangeProblem::Order, ContentModChangeProblem::Refused, ContentModChangeProblem::AddForbidden,
             ContentModChangeProblem::RemoveForbidden, ContentModChangeProblem::OldSave,
             ContentModChangeProblem::Reserved, ContentModChangeProblem::OtherReturn,
             ContentModChangeProblem::NumberUsed})
    {
        CHECK_FALSE(contentModChangeProblemText({problem, "a", "b", "1", "2"},
            [](const std::string &id) { return id; }).empty());
    }
}

TEST_CASE("mod manifests: allow_add_to_save and allow_remove_from_save")
{
    CHECK_FALSE(manifest("plain", 40000).allowAddToSave);
    CHECK(savedContentModFacts(manifest("plain", 40000)).allowRemove);
    CHECK(manifest("plain", 40000, "allow_add_to_save: false\n").allowAddToSave == false);
    std::string error;
    const std::string base = "format: 2\nid: a\nname: A\nversion: 1.0.0\nsave_schema: 1\nworlds: [mm6]\n";
    CHECK_FALSE(parseContentModManifest(base + "api: '1.3'\nallow_add_to_save: maybe\n", "a", error));
    CHECK_FALSE(parseContentModManifest(base + "api: '1.2'\nallow_remove_from_save: false\n", "a", error));
}

TEST_CASE("mod set change: an observer's timer is found again when its event number moved")
{
    const auto timer = [](uint16_t eventId, const std::string &owner)
    {
        ScriptedEventTimerDefinition definition;
        definition.scope = ScriptedEventScope::Map;
        definition.triggerKind = ScriptedEventTimerTriggerKind::Timer;
        definition.scheduleKind = ScriptedEventTimerScheduleKind::Daily;
        definition.eventId = eventId;
        definition.sourceEventId = eventId;
        definition.startHour = 12;
        definition.repeating = true;
        definition.owner = owner;
        return definition;
    };
    std::vector<ScriptedEventTimerState> saved(1);
    saved[0].definition = timer(ModLuaObserverEventFirst + 3, "bells");
    saved[0].nextAlarmGameMinutes = 1234.0;
    saved[0].stopped = true;
    const std::vector<ScriptedEventTimerDefinition> now = {
        timer(ModLuaObserverEventFirst, "other"), timer(ModLuaObserverEventFirst + 1, "bells")};

    // Without the change's mark it is matched by its number, as always.
    std::vector<ScriptedEventTimerState> plain = reconcileScriptedEventTimers(saved, now, 100.0, 0, false);
    REQUIRE(plain.size() == 2);
    CHECK_FALSE(plain[1].stopped);

    saved[0].ownerOrdinal = 1;
    std::vector<ScriptedEventTimerState> moved = reconcileScriptedEventTimers(saved, now, 100.0, 0, false);
    REQUIRE(moved.size() == 2);
    CHECK_FALSE(moved[0].stopped);
    CHECK(moved[1].stopped);
    CHECK(moved[1].ownerOrdinal == 0);
}

TEST_CASE("mod set change: a mod taken out of a save and put back, and the save's file between")
{
    OpenYAMM::Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(OPENYAMM_SOURCE_DIR, std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev",
        OpenYAMM::Engine::AssetScaleTier::X1));
    GameDataLoader loader;
    REQUIRE(loader.loadCommonForGameplay(assets));
    const std::vector<ContentModManifest> with = {manifest("stays", 40000), manifest("goes", 40100,
        "  maps: {begin: 9690, end: 9690}\n  npcs: {begin: 7301, end: 7309}\nmaps:\n"
        "  - {world: mm6, file: goes_cave.blv, kind: new}\n")};
    const std::vector<ContentModManifest> without = {with[0]};

    Party party;
    party.seed(Party::createDefaultSeed());
    GameSaveData save;
    save.party = party.snapshot();
    save.contentMods = recordOf(with);
    save.contentMods.facts[1].maps[0].canonicalId = "mm6:goes_cave";
    save.contentMods.facts[1].itemNames[40101] = "Odd Key";
    save.mapFileName = "goes_cave.blv";
    save.currentSceneKind = SceneKind::Indoor;
    save.hasIndoorSceneState = true;
    save.indoorScene.mapDeltaData.emplace();
    // The party's own sword, dropped in the cave.
    MapDeltaSpriteObject dropped = {};
    dropped.attributes = SpriteAttrDroppedByPlayer;
    dropped.heldItem.emplace();
    dropped.heldItem->objectDescriptionId = 2;
    save.indoorScene.mapDeltaData->spriteObjects.push_back(dropped);
    save.indoorScene.mapLayoutIdentity = 77;
    save.outdoorWorldStates["mm6:oute3"].mapLayoutIdentity = 99;

    const auto item = [](uint32_t id)
    {
        InventoryItem made;
        made.objectDescriptionId = id;
        return made;
    };
    Character &member = save.party.members.at(0);
    member.inventory = {item(40101), item(40001), item(2)};
    member.equipment.ring1 = 40102;
    member.equipmentRuntime.ring1.identified = true;
    member.lloydsBeacons.at(0).emplace();
    member.lloydsBeacons.at(0)->mapName = "goes_cave.blv";
    save.heldInventoryItemActive = true;
    save.heldInventoryItem = item(40103);
    save.party.campaign.questBits.insert(240101);
    save.party.campaign.npcTopicOverrides[7301][1] = 5;
    save.party.campaign.npcHouseOverrides[7302] = 9;

    const auto change = [&](GameSaveData &data, const std::vector<ContentModManifest> &mounted)
    {
        const ContentModSaveRecord current = recordOf(mounted);
        ModSaveChangeContext context;
        context.pCurrent = &current;
        context.pMounted = &mounted;
        context.pMaps = &loader.getMapStats();
        context.pItems = &loader.getItemTable();
        context.pPortraits = &loader.getCharacterDollTable();
        context.bindings = [](const std::string &) { return uint64_t(0); };
        context.returnPlace = [](const std::string &, const GameSaveData &)
        { return ModSaveReturnPlace{"oute3.odm", std::array<int32_t, 3>{1, 2, 3}, 0}; };
        const ContentModSetChange judged = judge(data.contentMods, mounted, data.dormantMods);
        REQUIRE_FALSE(judged.problem);
        return applyModSaveChange(data, judged, context);
    };
    const ModSaveChangeReport out = change(save, without);
    REQUIRE(out.movedTo);
    CHECK(save.mapFileName == "oute3.odm");
    CHECK(save.currentSceneKind == SceneKind::Outdoor);
    CHECK_FALSE(save.hasIndoorSceneState);
    CHECK(save.contentMods.mods == recordOf(without).mods);
    CHECK(out.storedItems.size() == 3);
    CHECK(out.questsPutAway);
    CHECK(out.beaconsCleared);
    // Quest bits stay where they are; the mod that stays keeps its things.
    CHECK(save.party.campaign.questBits.contains(240101));
    const Character &after = save.party.members.at(0);
    REQUIRE(after.inventory.size() == 2);
    CHECK(after.inventory[0].objectDescriptionId == 40001);
    CHECK(after.equipment.ring1 == 0);
    CHECK_FALSE(save.heldInventoryItemActive);
    CHECK(save.party.campaign.npcTopicOverrides.empty());
    REQUIRE(save.party.waitingGivenItems.size() == 1);
    CHECK(save.party.waitingGivenItems[0].objectDescriptionId == 2);
    CHECK(save.outdoorWorldStates.at("mm6:oute3").mapLayoutIdentity == 99);
    CHECK(out.resetMaps.empty());

    // Through the file and back.
    const std::filesystem::path path = std::filesystem::temp_directory_path()
        / ("openyamm_mod_set_change_" + std::to_string(uintptr_t(&save)) + ".oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    std::optional<GameSaveData> read = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(read.has_value(), error);
    REQUIRE(read->dormantMods.size() == 1);
    CHECK(read->contentMods == save.contentMods);
    CHECK(read->dormantMods[0].facts == save.dormantMods[0].facts);
    CHECK(read->dormantMods[0].items.size() == 3);
    CHECK(read->dormantMods[0].mapStates == save.dormantMods[0].mapStates);

    const ModSaveChangeReport in = change(*read, with);
    CHECK(in.returningItems.size() == 3);
    CHECK(read->contentMods.mods == recordOf(with).mods);
    CHECK(read->party.campaign.npcTopicOverrides.at(7301).at(1) == 5);
    CHECK(read->party.campaign.npcHouseOverrides.at(7302) == 9);
    REQUIRE(read->indoorSceneStates.contains("mm6:goes_cave"));
    const IndoorSceneRuntime::Snapshot &cave = read->indoorSceneStates.at("mm6:goes_cave");
    CHECK(cave.mapLayoutIdentity == 77);
    CHECK((cave.mapDeltaData->spriteObjects.at(0).attributes & SpriteAttrRemoved) != 0);
    // The items are handed out by the game; until then they are kept.
    CHECK(read->dormantMods.at(0).items.size() == 3);
}

TEST_CASE("mod set change: a save without mods gains nothing but an empty list")
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.outdoorWorldStates["oute3.odm"].modBaseIdentity = 5;
    const std::vector<uint8_t> bytes = SaveSections::encodeGame(save);
    save.outdoorWorldStates["oute3.odm"].modBaseIdentity = 0;
    // What only mods need is not written for it.
    CHECK(SaveSections::encodeGame(save) == bytes);
}

TEST_CASE("mod set change: a map keeps its state or starts afresh by its own revision, not by the save's")
{
    const std::string revisionTwo = "scripts: [{file: events/stays.lua, map: oute3.odm}]\n"
        "map_state_revisions: {oute3.odm: 2}\n";
    const ContentModManifest other = manifest("other", 41000);
    const std::vector<ContentModManifest> updated = {manifest("stays", 40000, revisionTwo)};
    const uint64_t now = contentMapRevision(updated, "oute3.odm");
    REQUIRE(now != 0);

    GameSaveData save;
    save.mapFileName = "oute1.odm";
    save.contentMods = recordOf(updated);
    save.outdoorWorldStates["oute3.odm"].mapLayoutIdentity = 99;
    save.outdoorWorldStates["oute3.odm"].modRevision = now;
    GameSaveData pending = save;
    CHECK(change(save, {updated[0], other}).resetMaps.empty());
    CHECK(save.outdoorWorldStates.at("oute3.odm").mapLayoutIdentity == 99);

    // Updated and saved elsewhere: the rebuild is still to come, whatever else is added.
    pending.outdoorWorldStates.at("oute3.odm").modRevision = 0;
    CHECK(change(pending, {updated[0], other}).resetMaps == Ids{"oute3.odm"});
    CHECK(pending.outdoorWorldStates.at("oute3.odm").mapLayoutIdentity != 99);
}

TEST_CASE("mod set change: a mod's own map with a revision comes back as it was left")
{
    const std::string cave = "  maps: {begin: 9690, end: 9690}\nmaps:\n"
        "  - {world: mm6, file: goes_cave.blv, kind: new}\n";
    const std::vector<ContentModManifest> with = {
        manifest("goes", 40100, cave + "map_state_revisions: {goes_cave.blv: 2}\n")};
    GameSaveData save;
    save.mapFileName = "oute1.odm";
    save.contentMods = recordOf(with);
    IndoorSceneRuntime::Snapshot &state = save.indoorSceneStates["goes_cave.blv"];
    state.mapLayoutIdentity = 77;
    state.modRevision = contentMapRevision(with, "goes_cave.blv");
    change(save, {});
    CHECK(save.indoorSceneStates.empty());
    CHECK(change(save, with).resetMaps.empty());
    CHECK(save.indoorSceneStates.at("goes_cave.blv").mapLayoutIdentity == 77);
}

TEST_CASE("mod set change: a stopped timer stays stopped on another mod's map and inside a map instance")
{
    const ContentModManifest owner = manifest("a_map", 40100, "  maps: {begin: 9690, end: 9690}\nmaps:\n"
        "  - {world: mm6, file: goes_cave.blv, kind: new}\n");
    const ContentModManifest script = manifest("b_script", 40000);
    GameSaveData save;
    save.mapFileName = "oute1.odm";
    save.contentMods = recordOf({owner, script});
    save.indoorSceneStates["goes_cave.blv"].timers = {stoppedTimer(5101, "b_script")};

    // The script goes first, then the map; both come back at once, the script's record before the map's.
    change(save, {owner});
    CHECK(save.indoorSceneStates.at("goes_cave.blv").timers.empty());
    change(save, {});
    change(save, {owner, script});
    REQUIRE(save.indoorSceneStates.at("goes_cave.blv").timers.size() == 1);
    CHECK(save.indoorSceneStates.at("goes_cave.blv").timers[0].stopped);

    // The map comes back alone, its script later.
    change(save, {});
    change(save, {owner});
    CHECK(save.indoorSceneStates.at("goes_cave.blv").timers.empty());
    change(save, {owner, script});
    CHECK(save.indoorSceneStates.at("goes_cave.blv").timers.size() == 1);

    GameSaveData rift;
    rift.mapFileName = "oute3.odm";
    rift.mapInstanceId = "rift";
    rift.currentSceneKind = SceneKind::Outdoor;
    rift.hasOutdoorRuntimeState = true;
    rift.contentMods = recordOf({script});
    rift.outdoorWorld.timers = {stoppedTimer(5101, "b_script")};
    change(rift, {});
    CHECK(rift.outdoorWorld.timers.empty());
    change(rift, {script});
    CHECK(rift.outdoorWorld.timers.size() == 1);
}

TEST_CASE("mod set change: a save remembers any number of removed mods, and one with bytes left over is refused")
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.dormantMods.resize(300);

    for (size_t index = 0; index < save.dormantMods.size(); ++index)
    {
        save.dormantMods[index].mod.id = "gone_" + std::to_string(index);
        save.dormantMods[index].facts.mod = save.dormantMods[index].mod.id;
    }

    std::string error;
    std::vector<uint8_t> bytes = SaveSections::encodeGame(save);
    const std::optional<GameSaveData> read = SaveSections::decodeGame(bytes, error);
    REQUIRE_MESSAGE(read.has_value(), error);
    CHECK(read->dormantMods.size() == 300);
    bytes.push_back(0);
    CHECK_FALSE(SaveSections::decodeGame(bytes, error).has_value());
}

TEST_CASE("mod set change: a decoration the party uses numbers a map's state, a plain one does not")
{
    ContentModMapAdditionSet set;
    set.mod = "a";
    set.additions.resize(1);
    set.additions[0].kind = ContentModMapAdditionDecoration;
    set.numberedDecorations = {false};
    CHECK(contentMapBindings({set}) == 0);
    set.numberedDecorations = {true};
    CHECK(contentMapBindings({set}) != 0);
}

namespace
{
// Release `version` of the mod whose topics lie at `first` to `first` + 9, the first two of them records.
ContentModManifest talking(const std::string &id, const std::string &version, uint32_t first,
    const std::string &extra = {})
{
    std::string error;
    const std::string topics = "- {number: " + std::to_string(first) + ", title: Ore, text: 0}\n- {number: "
        + std::to_string(first + 1) + ", title: Toll, text: 0}\n";
    std::optional<ContentModManifest> parsed = parseContentModManifest("format: 2\nid: " + id + "\nname: Mod " + id
            + "\nversion: '" + version + "'\napi: '1.3'\nsave_schema: 1\nworlds: [mm6]\nidRanges:\n  npc_topics: "
            "{begin: " + std::to_string(first) + ", end: " + std::to_string(first + 9) + "}\n"
            "tables: [{table: npc_topics, append: tables/topics.yml}]\n" + extra, id, error);
    REQUIRE_MESSAGE(parsed.has_value(), error);
    parsed->tables.at(0).text = topics;
    return *parsed;
}

ContentModSaveRecord ownedRecord(const std::vector<ContentModManifest> &mods)
{
    ContentModSaveRecord record = recordOf(mods);

    for (const ContentModManifest &mod : mods)
    {
        for (const ContentIdClaim &claim : contentModFixedClaims(mod))
        {
            record.owners.push_back({claim.domain, mod.id, claim.id});
        }
    }

    return record;
}

const std::string Moved =
    "compatible_from: '1.0'\nrenumbered: {npc_topics: [{begin: 61201, end: 61210, to: 60201}]}\n";
}

TEST_CASE("mod renumbering: what mod.yml may say")
{
    const std::string base = "format: 2\nid: isle\nname: Isle\nversion: '1.6'\nsave_schema: 1\nworlds: [mm6]\n"
        "idRanges: {npc_topics: {begin: 60201, end: 60210}, items: {begin: 40000, end: 40009}}\n";
    const std::string current = base + "api: '1.3'\n";
    const std::string floor = "compatible_from: '1.0'\n";
    std::string error;
    const std::optional<ContentModManifest> mod = parseContentModManifest(current + Moved, "isle", error);
    REQUIRE_MESSAGE(mod.has_value(), error);
    CHECK(mod->renumberedId("npc_topics", 61201) == 60201u);
    CHECK(mod->renumberedId("npc_topics", 61210) == 60210u);
    CHECK_FALSE(mod->renumberedId("npc_topics", 61211));
    CHECK_FALSE(mod->renumberedId("items", 61201));
    // A mod that moved twice.
    CHECK(parseContentModManifest(current + floor + "renumbered: {npc_topics: [{begin: 61201, end: 61205, to: 60201}, "
        "{begin: 59001, end: 59005, to: 60201}]}\n", "isle", error));

    CHECK_FALSE(parseContentModManifest(base + "api: '1.2'\n" + Moved, "isle", error));
    CHECK(error == "renumbered requires api 1.3");
    CHECK_FALSE(parseContentModManifest(current + Moved.substr(Moved.find('\n') + 1), "isle", error));

    for (const char *pBad : {"{items: [{begin: 41000, end: 41009, to: 40000}]}", "{npc_topics: []}", "[]",
             "{npc_topics: {begin: 61201, end: 61210, to: 60201}}", "{npc_topics: [{begin: 61201, end: 61210}]}",
             "{npc_topics: [{begin: 61210, end: 61201, to: 60201}]}",
             // Past the end of the mod's own block, below it, and a block that is old and new at once.
             "{npc_topics: [{begin: 61201, end: 61211, to: 60201}]}",
             "{npc_topics: [{begin: 61201, end: 61210, to: 60200}]}",
             "{npc_topics: [{begin: 60195, end: 60204, to: 60201}]}",
             "{npc_topics: [{begin: 61201, end: 61205, to: 60201}, {begin: 61205, end: 61206, to: 60207}]}"})
    {
        CAPTURE(pBad);
        CHECK_FALSE(parseContentModManifest(current + floor + "renumbered: " + pBad + "\n", "isle", error));
        CHECK_FALSE(error.empty());
    }
}

TEST_CASE("mod renumbering: a save of an older release goes on with the new numbers")
{
    const ContentModManifest old = talking("isle", "1.5", 61201);
    const ContentModManifest now = talking("isle", "1.6", 60201, Moved);
    const std::vector<ContentModManifest> mounted = {now};
    const ContentModSaveRecord current = ownedRecord(mounted);

    GameSaveData save;
    save.contentMods = ownedRecord({old});
    REQUIRE(save.contentMods.owners.size() == 2);
    CampaignState::Snapshot &campaign = save.party.campaign;
    // The mod's topic, one of the game's and one no record of the save's was.
    campaign.npcTopicOverrides[7][0] = 61202;
    campaign.npcTopicOverrides[7][1] = 100;
    campaign.npcTopicOverrides[7][2] = 61209;
    campaign.clearedQuestBits = {{150001, 61201}, {150002, 0}};
    EventRuntimeState &town = save.outdoorWorldStates["mm6:oute3"].eventRuntimeState.emplace();
    town.npcTopicOverrides[7][0] = 61201;
    EventRuntimeState &cave = save.indoorScene.eventRuntimeState.emplace();
    cave.dialogueState.currentOffer.emplace();
    cave.dialogueState.currentOffer->topicId = 61202;

    // Without the renumbering the save is refused, whatever compatible_from says.
    ContentModManifest silent = now;
    silent.renumbered.clear();
    GameSaveData refused = save;
    CHECK(renumberSavedMods(refused, current.mods, {silent}) == 0);
    CHECK_FALSE(contentModSaveMismatch(refused.contentMods, current, {silent}).empty());

    CHECK(renumberSavedMods(save, current.mods, mounted) == 2);
    CHECK(contentModSaveMismatch(save.contentMods, current, mounted).empty());
    CHECK(contentModSaveRecordProblem(save.contentMods).empty());
    CHECK(save.contentMods.facts.at(0).owns("npc_topics", 60201));
    CHECK_FALSE(save.contentMods.facts.at(0).owns("npc_topics", 61201));
    CHECK(campaign.npcTopicOverrides.at(7).at(0) == 60202);
    CHECK(campaign.npcTopicOverrides.at(7).at(1) == 100);
    CHECK(campaign.npcTopicOverrides.at(7).at(2) == 61209);
    CHECK(campaign.clearedQuestBits.at(150001) == 60201);
    CHECK(campaign.clearedQuestBits.at(150002) == 0);
    CHECK(town.npcTopicOverrides.at(7).at(0) == 60201);
    CHECK(cave.dialogueState.currentOffer->topicId == 60202);

    // Once more changes nothing: neither the renumbered save nor one of a release the update does not cover.
    CHECK(renumberSavedMods(save, current.mods, mounted) == 0);
    GameSaveData tooOld;
    tooOld.contentMods = ownedRecord({talking("isle", "0.9", 61201)});
    CHECK(renumberSavedMods(tooOld, current.mods, mounted) == 0);
    CHECK(tooOld.contentMods.owners.at(0).id == 61201);

    // A save from before the owners were kept.
    GameSaveData early;
    early.contentMods.mods = save.contentMods.mods;
    early.party.campaign.npcTopicOverrides[7][0] = 61205;
    CHECK(renumberSavedMods(early, current.mods, mounted) == 10);
    CHECK(early.party.campaign.npcTopicOverrides.at(7).at(0) == 60205);
}

TEST_CASE("mod renumbering: another mod that has the old numbers by now keeps them")
{
    // Two releases on, beside a mod that took the numbers the first one left.
    const ContentModManifest before = talking("isle", "1.6", 60201, Moved);
    const ContentModManifest now = talking("isle", "1.7", 60201, Moved);
    const ContentModManifest other = talking("halflings", "2.2", 61201);
    const std::vector<ContentModManifest> mounted = {now, other};
    const ContentModSaveRecord current = ownedRecord(mounted);
    GameSaveData save;
    save.contentMods = ownedRecord({before, other});
    save.party.campaign.npcTopicOverrides[7][0] = 61201;
    CHECK(renumberSavedMods(save, current.mods, mounted) == 0);
    CHECK(save.party.campaign.npcTopicOverrides.at(7).at(0) == 61201);
    CHECK(contentModSaveMismatch(save.contentMods, current, mounted).empty());
}

TEST_CASE("mod renumbering: a mod that was taken out comes back with its new numbers")
{
    const std::vector<ContentModManifest> mounted = {talking("isle", "1.6", 60201, Moved)};
    const ContentModManifest old = talking("isle", "1.5", 61201);
    GameSaveData states;
    states.outdoorWorldStates["mm6:isle"].eventRuntimeState.emplace().npcTopicOverrides[7][0] = 61202;
    GameSaveData save;
    DormantContentMod &kept = save.dormantMods.emplace_back();
    kept.mod = entry(old);
    kept.facts = savedContentModFacts(old);
    kept.npcOverrides.push_back({DormantContentMod::NpcOverrideKind::Topic, 7, 0, 61201});
    kept.npcOverrides.push_back({DormantContentMod::NpcOverrideKind::House, 7, 0, 61201});
    kept.mapStates = SaveSections::encodeMapStates(states);
    kept.mapStatesVersion = SaveSections::saveVersion();

    CHECK(renumberSavedMods(save, recordOf(mounted).mods, mounted) == 10);
    CHECK(kept.facts.owns("npc_topics", 60201));
    CHECK(kept.npcOverrides.at(0).value == 60201);
    CHECK(kept.npcOverrides.at(1).value == 61201);
    GameSaveData back;
    REQUIRE(SaveSections::decodeMapStates(kept.mapStates, kept.mapStatesVersion, back));
    CHECK(back.outdoorWorldStates.at("mm6:isle").eventRuntimeState->npcTopicOverrides.at(7).at(0) == 60202);
}
