#include "engine/AssetFileSystem.h"
#include "engine/Localization.h"
#include "engine/ModTextCatalogs.h"
#include "engine/TextCatalog.h"
#include "game/content/ContentModHandIns.h"
#include "game/content/ContentModManifest.h"
#include "game/data/GameDataLoader.h"
#include "game/data/GameDataRepository.h"
#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/items/ItemRuntime.h"
#include "game/party/Party.h"
#include "game/tables/ItemTable.h"

#include <doctest/doctest.h>

#include <chrono>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <vector>

using namespace OpenYAMM::Engine;

namespace
{
TextCatalog catalogOf(const std::string &poText, const std::string &defaultContext = {})
{
    std::string error;
    const std::optional<PoFile> file = parsePoFile(poText, error);
    REQUIRE_MESSAGE(file.has_value(), error);
    TextCatalog catalog;
    std::vector<std::string> warnings;
    catalog.add(*file, "test.po", defaultContext, warnings);
    return catalog;
}

PoFile poOf(const std::string &poText)
{
    std::string error;
    const std::optional<PoFile> file = parsePoFile(poText, error);
    REQUIRE_MESSAGE(file.has_value(), error);
    return *file;
}

void writeTextFile(const std::filesystem::path &path, const std::string &contents)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << contents;
}

// A game with a test language "ts" (its own catalogue translates "Long Sword" and "Seal") and two content mods,
// "isle" and "cove", mounted privately, each with a catalogue for "ts".
struct ModTextFixture
{
    ModTextFixture()
        : root(std::filesystem::temp_directory_path()
               / ("openyamm_modtext_" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count())))
    {
        const std::filesystem::path assets = root / "assets_dev";
        writeTextFile(assets / "engine" / "data_tables" / "items.txt", "game-items");
        writeTextFile(assets / "languages" / "ts" / "language.yml", "name: Test\n");
        writeTextFile(assets / "languages" / "ts" / "text" / "engine.po",
                      "msgid \"Long Sword\"\nmsgstr \"Dlouhy mec\"\n\n"
                      "msgid \"Seal\"\nmsgstr \"Pecet hry\"\n\n"
                      "msgctxt \"item:3.name\"\nmsgid \"Seal\"\nmsgstr \"Tulen\"\n\n"
                      "msgctxt \"map:out01.name\"\nmsgid \"Seal\"\nmsgstr \"Tuleni zatoka\"\n");
        // The isle's own item, a text of the game's item 1 it has no right to, its topic answer, and a context-free
        // "Seal" the cove also translates.
        writeTextFile(root / "mods" / "isle" / "languages" / "ts" / "text" / "mod.po",
                      "msgctxt \"item:14002.name\"\nmsgid \"Blood Moon Seal\"\nmsgstr \"Pecet krvaveho mesice\"\n\n"
                      "msgctxt \"item:1.name\"\nmsgid \"Long Sword\"\nmsgstr \"Mec ostrova\"\n\n"
                      "msgctxt \"npc_text:61005.text\"\nmsgid \"The moon bleeds.\"\nmsgstr \"Mesic krvaci.\"\n\n"
                      "msgid \"Seal\"\nmsgstr \"Pecet ostrova\"\n");
        writeTextFile(root / "mods" / "cove" / "languages" / "ts" / "text" / "mod.po",
                      "msgid \"Seal\"\nmsgstr \"Znak zatoky\"\n");

        InstalledContentOptions options;
        options.languageId = "ts";
        options.modsRoot = root / "mods";
        REQUIRE(fs.initialize(root, assets, AssetScaleTier::X1, createUniformAssetScaleProfile(AssetScaleTier::X1),
                              "mm7", options));
        const std::vector<std::string> catalogue = {modTextCatalogPath("ts")};
        REQUIRE(fs.setPrivateMods({{"isle", catalogue, {}}, {"cove", catalogue, {}}}));
        REQUIRE(activateLanguage(fs, "ts"));
        // What GameDataRepository::bind hands over: the isle wrote items 14002 and 14003 and its answer, the cove
        // item 15002; the game's item 1 is nobody's.
        setModTexts({{"isle", ""}, {"cove", ""}}, {{"item:14002.name", "isle"}, {"item:14003.name", "isle"},
                                                   {"npc_text:61005.text", "isle"}, {"item:15002.name", "cove"}});
    }

    ~ModTextFixture()
    {
        setModTexts({}, {});
        activateLanguage(fs, EnglishLanguageId);
        std::error_code error;
        std::filesystem::remove_all(root, error);
    }

    std::filesystem::path root;
    AssetFileSystem fs;
};

OpenYAMM::Game::ItemDefinition itemOf(uint32_t itemId, const std::string &name)
{
    OpenYAMM::Game::ItemDefinition item;
    item.itemId = itemId;
    item.name = name;
    return item;
}
}

TEST_CASE("Localization: a content mod's item name comes from its own catalogue")
{
    ModTextFixture fixture;
    CHECK(OpenYAMM::Game::ItemRuntime::localizedName(itemOf(14002, "Blood Moon Seal")) == "Pecet krvaveho mesice");
    CHECK(localizeRecord("Blood Moon Seal", "item", 14002, "name") == "Pecet krvaveho mesice");
}

TEST_CASE("Localization: a content mod's text without a translation stays English")
{
    ModTextFixture fixture;
    // The isle owns item 14003 and has no entry for it; its context-free "Seal" is not this English.
    CHECK(OpenYAMM::Game::ItemRuntime::localizedName(itemOf(14003, "Moon Blade")) == "Moon Blade");
    // An owned text never falls through to the game's catalogue, which translates "Long Sword".
    CHECK(localizeOwned("Long Sword", "isle", "item:14003.name") == "Long Sword");
    CHECK(localizeOwned("Long Sword", "nobody", "item:1.name") == "Long Sword");
}

TEST_CASE("Localization: a content mod's catalogue entry for the game's text is ignored")
{
    ModTextFixture fixture;
    // The isle's PO names item 1, which the isle did not write: the game's own translation stands.
    CHECK(OpenYAMM::Game::ItemRuntime::localizedName(itemOf(1, "Long Sword")) == "Dlouhy mec");
    CHECK(localizeRecord("Long Sword", "item", 1, "name") == "Dlouhy mec");
}

TEST_CASE("Localization: two content mods translate the same English apart")
{
    ModTextFixture fixture;
    // Both mods' items are "Seal": each takes its own mod's context-free entry, the game's text its own.
    CHECK(localizeRecord("Seal", "item", 15002, "name") == "Znak zatoky");
    CHECK(localizeOwned("Seal", "isle", "item:14004.name") == "Pecet ostrova");
    CHECK(localizeRecord("Seal", "item", 2, "name") == "Pecet hry");
}

TEST_CASE("Localization: the game's own record with a translation of its own keeps it apart from equal English")
{
    ModTextFixture fixture;
    const auto check = []()
    {
        // The animal, not the stamp: item 3's entry comes before the context-free one, for that item alone.
        CHECK(localizeRecord("Seal", "item", 3, "name") == "Tulen");
        CHECK(localizeKnownRecord("Seal", "item", 3, "name") == "Tulen");
        CHECK(OpenYAMM::Game::ItemRuntime::localizedName(itemOf(3, "Seal")) == "Tulen");
        CHECK(localizeMapName("Seal", "out01.odm") == "Tuleni zatoka");
        CHECK(localizeRecord("Seal", "item", 2, "name") == "Pecet hry");
        CHECK(localizeRecord("Seal", "spell", 3, "name") == "Pecet hry");
        CHECK(localize("Seal") == "Pecet hry");
        // A ruleset that renamed the item: its new English is looked up as usual.
        CHECK(localizeRecord("Long Sword", "item", 3, "name") == "Dlouhy mec");
    };
    check();
    // The same without content mods, the usual game.
    setModTexts({}, {});
    check();
    REQUIRE(activateLanguage(fixture.fs, EnglishLanguageId));
    CHECK(localizeRecord("Seal", "item", 3, "name") == "Seal");
}

TEST_CASE("Localization: _ModText speaks the owning mod's translation")
{
    ModTextFixture fixture;
    std::ifstream stream(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/scripts/common/event_support.lua");
    REQUIRE(stream.good());
    const std::string support((std::istreambuf_iterator<char>(stream)), std::istreambuf_iterator<char>());
    const std::string lua = OpenYAMM::Game::contentModTopicsLua(
        {{"isle", 61001, "The cult", "The moon bleeds.", 61005}, {"cove", 61009, "Tides", "The moon bleeds.", 0}},
        {});
    std::string error;
    std::optional<OpenYAMM::Game::ScriptedEventProgram> program =
        OpenYAMM::Game::ScriptedEventProgram::loadFromLuaText(support + lua, "@mod_text_test.lua",
                                                              OpenYAMM::Game::ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());

    OpenYAMM::Game::Party party;
    OpenYAMM::Game::PartySeed seed;
    seed.members.emplace_back();
    party.seed(seed);
    OpenYAMM::Game::EventRuntime eventRuntime;
    OpenYAMM::Game::EventRuntimeState runtimeState;
    eventRuntime.executeNpcTopicEventById(std::nullopt, program, 61001, runtimeState, &party);
    CHECK(runtimeState.messages == std::vector<std::string>{"Mesic krvaci."});

    // The same English of the cove, which has no entry for it, stays English.
    runtimeState.messages.clear();
    eventRuntime.executeNpcTopicEventById(std::nullopt, program, 61009, runtimeState, &party);
    CHECK(runtimeState.messages == std::vector<std::string>{"The moon bleeds."});
}

TEST_CASE("Localization: mod catalogue precedence, add-on conflicts and refused entries")
{
    ModTextCatalogs catalogs;
    std::vector<std::string> warnings;
    catalogs.add("isle", "", poOf("msgctxt \"item:14002.name\"\nmsgid \"Seal\"\nmsgstr \"Bundled\"\n\n"
                                  "msgctxt \"item:14003.name\"\nmsgid \"Blade\"\nmsgstr \"Bundled blade\"\n\n"
                                  "msgid \"Sold {item}.\"\nmsgstr \"Prodano.\"\n"),
                 "isle.po", warnings);
    // The placeholder lost: refused, with its file and line.
    REQUIRE(warnings.size() == 1);
    CHECK(warnings.front().starts_with("isle.po:9: refused"));
    CHECK(catalogs.find("isle", {}, "Sold {item}.") == nullptr);

    // One add-on's entry comes before the bundled one.
    warnings.clear();
    catalogs.add("isle", "isle_cs", poOf("msgctxt \"item:14003.name\"\nmsgid \"Blade\"\nmsgstr \"Add-on blade\"\n"),
                 "isle_cs.po", warnings);
    CHECK(warnings.empty());
    REQUIRE(catalogs.find("isle", "item:14003.name", "Blade") != nullptr);
    CHECK(*catalogs.find("isle", "item:14003.name", "Blade") == "Add-on blade");

    // Two add-ons disagree: both reported, neither used, the bundled entry stands; other entries survive.
    catalogs.add("isle", "isle_a", poOf("msgctxt \"item:14002.name\"\nmsgid \"Seal\"\nmsgstr \"A\"\n"), "a.po",
                 warnings);
    catalogs.add("isle", "isle_b", poOf("msgctxt \"item:14002.name\"\nmsgid \"Seal\"\nmsgstr \"B\"\n"), "b.po",
                 warnings);
    REQUIRE(warnings.size() == 1);
    CHECK(warnings.front().find("b.po:2") != std::string::npos);
    CHECK(warnings.front().find("a.po:2") != std::string::npos);
    REQUIRE(catalogs.find("isle", "item:14002.name", "Seal") != nullptr);
    CHECK(*catalogs.find("isle", "item:14002.name", "Seal") == "Bundled");
    CHECK(*catalogs.find("isle", "item:14003.name", "Blade") == "Add-on blade");

    // A duplicate key of one package and a plural entry are refused.
    warnings.clear();
    catalogs.add("cove", "", poOf("msgid \"Tide\"\nmsgstr \"Priliv\"\n\nmsgid \"Tide\"\nmsgstr \"Again\"\n\n"
                                  "msgid \"{count} wave\"\nmsgid_plural \"{count} waves\"\nmsgstr[0] \"{count} x\"\n"),
                 "cove.po", warnings);
    CHECK(warnings.size() == 2);
    CHECK(*catalogs.find("cove", "item:15002.name", "Tide") == "Priliv");
    // Another owner's entries are not this owner's.
    CHECK(catalogs.find("isle", {}, "Tide") == nullptr);
}

TEST_CASE("Localization: a translation add-on translates in play but composes nothing and is no save content")
{
    ModTextFixture fixture;
    writeTextFile(fixture.root / "mods" / "isle_ts" / "languages" / "ts" / "text" / "mod.po",
                  "msgctxt \"item:14002.name\"\nmsgid \"Blood Moon Seal\"\nmsgstr \"Pecet z doplnku\"\n");
    const std::vector<std::string> catalogue = {modTextCatalogPath("ts")};
    REQUIRE(fixture.fs.setPrivateMods({{"isle", catalogue, {}}, {"isle_ts", catalogue, {}}}));

    std::string error;
    const std::optional<OpenYAMM::Game::ContentModManifest> isle = OpenYAMM::Game::parseContentModManifest(
        "format: 2\nid: isle\nname: Isle\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n", "isle", error);
    REQUIRE_MESSAGE(isle, error);
    const std::optional<OpenYAMM::Game::ContentModManifest> addOn = OpenYAMM::Game::parseContentModManifest(
        "format: 2\nid: isle_ts\nname: Isle TS\nversion: \"1.0\"\napi: \"1.0\"\ntranslation_for: isle\n", "isle_ts",
        error);
    REQUIRE_MESSAGE(addOn, error);
    // An add-on brings no table, map, script or binding of its own (the manifest reader refuses them).
    CHECK(addOn->tables.empty());
    CHECK(addOn->maps.empty());

    // What loadGameData does: the loader gets the gameplay mods alone, so the add-on composes nothing and the save's
    // record (and with it the fingerprint check) holds only the isle.
    OpenYAMM::Game::GameDataLoader loader;
    loader.setContentMods({*isle});
    REQUIRE(loader.contentMods().size() == 1);
    REQUIRE(loader.contentModSaveRecord().mods.size() == 1);
    CHECK(loader.contentModSaveRecord().mods.front().id == "isle");
    // An add-on handed to a loader all the same stays out of the record.
    OpenYAMM::Game::GameDataLoader careless;
    careless.setContentMods({*isle, *addOn});
    REQUIRE(careless.contentModSaveRecord().mods.size() == 1);
    CHECK(careless.contentModSaveRecord().mods.front().id == "isle");

    // The repository hands the add-on to the interface language; a gameplay mod given as a translation is ignored.
    OpenYAMM::Game::GameDataRepository repository;
    repository.setContentModTranslations({*addOn, *isle});
    repository.bind(loader);
    CHECK(localizeOwned("Blood Moon Seal", "isle", "item:14002.name") == "Pecet z doplnku");

    // Cleared with the game data: the bundled catalogue stands again.
    repository.clear();
    repository.bind(loader);
    CHECK(localizeOwned("Blood Moon Seal", "isle", "item:14002.name") == "Pecet krvaveho mesice");
}

TEST_CASE("Localization: qps marks a content mod's text without a catalogue")
{
    ModTextFixture fixture;
    REQUIRE(activateLanguage(fixture.fs, PseudoLanguageId));
    const std::string pseudo = localizeRecord("Moon Blade", "item", 14003, "name");
    CHECK(pseudo.front() == '[');
    CHECK(pseudo.back() == ']');
}

TEST_CASE("Localization: a .po file reads contexts, plurals, escapes and flags")
{
    const std::string text = "# translator comment\n"
                             "msgid \"\"\n"
                             "msgstr \"\"\n"
                             "\"Content-Type: text/plain; charset=UTF-8\\n\"\n"
                             "\"Plural-Forms: nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && "
                             "(n%100<10 || n%100>=20) ? 1 : 2);\\n\"\n"
                             "\n"
                             "#: game/ui/Shop.cpp:10\n"
                             "msgid \"Not enough gold.\"\n"
                             "msgstr \"Недостаточно золота.\"\n"
                             "\n"
                             "msgctxt \"map:7out01\"\n"
                             "msgid \"Refreshing!\"\n"
                             "msgstr \"\"\n"
                             "\"Освежает!\"\n"
                             "\n"
                             "msgid \"{count} day\"\n"
                             "msgid_plural \"{count} days\"\n"
                             "msgstr[0] \"{count} день\"\n"
                             "msgstr[1] \"{count} дня\"\n"
                             "msgstr[2] \"{count} дней\"\n"
                             "\n"
                             "#, fuzzy\n"
                             "msgid \"Door\"\n"
                             "msgstr \"Дверь\"\n"
                             "\n"
                             "msgid \"Line\\none\\t\\\"quoted\\\" \\\\ \\f00000\"\n"
                             "msgstr \"x\"\n"
                             "\n"
                             "#~ msgid \"Gone\"\n"
                             "#~ msgstr \"Ушло\"\n";

    std::string error;
    const std::optional<PoFile> file = parsePoFile(text, error);
    REQUIRE_MESSAGE(file.has_value(), error);
    CHECK(file->pluralForms.starts_with("nplurals=3"));
    REQUIRE(file->entries.size() == 5);
    CHECK(file->entries[0].english == "Not enough gold.");
    CHECK(file->entries[0].translations.front() == "Недостаточно золота.");
    CHECK(file->entries[1].context == "map:7out01");
    CHECK(file->entries[1].translations.front() == "Освежает!");
    CHECK(file->entries[2].englishPlural == "{count} days");
    CHECK(file->entries[2].translations.size() == 3);
    CHECK(file->entries[3].fuzzy);
    CHECK(file->entries[4].english == "Line\none\t\"quoted\" \\ \f00000");
}

TEST_CASE("Localization: malformed .po text is refused with its line")
{
    std::string error;
    CHECK_FALSE(parsePoFile("msgid \"a\"\nmsgid \"b\"\nmsgstr \"c\"\n", error).has_value());
    CHECK(error.starts_with("line 2"));
    CHECK_FALSE(parsePoFile("msgid \"unterminated\nmsgstr \"x\"\n", error).has_value());
    CHECK_FALSE(parsePoFile("msgstr \"no msgid\"\n", error).has_value());
    CHECK_FALSE(parsePoFile("msgid \"a\"\nmsgstr[0] \"no plural\"\n", error).has_value());
    CHECK_FALSE(parsePoFile("msgid \"a\"\n", error).has_value());
}

TEST_CASE("Localization: plural rules follow the Plural-Forms formula")
{
    std::string error;
    const std::optional<PluralRule> russian = PluralRule::parse(
        "nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);",
        error);
    REQUIRE_MESSAGE(russian.has_value(), error);
    CHECK(russian->formCount() == 3);
    CHECK(russian->form(1) == 0);
    CHECK(russian->form(21) == 0);
    CHECK(russian->form(11) == 2);
    CHECK(russian->form(3) == 1);
    CHECK(russian->form(14) == 2);
    CHECK(russian->form(25) == 2);

    const std::optional<PluralRule> chinese = PluralRule::parse("nplurals=1; plural=0;", error);
    REQUIRE(chinese.has_value());
    CHECK(chinese->form(5) == 0);

    const std::optional<PluralRule> french = PluralRule::parse("nplurals=2; plural=(n > 1);", error);
    REQUIRE(french.has_value());
    CHECK(french->form(0) == 0);
    CHECK(french->form(2) == 1);

    CHECK(PluralRule::english().form(1) == 0);
    CHECK(PluralRule::english().form(0) == 1);

    CHECK_FALSE(PluralRule::parse("nplurals=2; plural=n+;", error).has_value());
    CHECK_FALSE(PluralRule::parse("nplurals=2; plural=n;", error).has_value());
    CHECK_FALSE(PluralRule::parse("plural=0;", error).has_value());
}

TEST_CASE("Localization: a translation must keep its English's placeholders and codes")
{
    CHECK(translationMismatch("Sold {item} for {price} gold.", "За {price} золотых продано: {item}.").empty());
    CHECK_FALSE(translationMismatch("Sold {item} for {price} gold.", "Продано {item}.").empty());
    CHECK_FALSE(translationMismatch("Sold {item}.", "Продано {предмет}.").empty());
    CHECK(translationMismatch("%s hits %s for %d damage", "%s бьёт %s на %d урона").empty());
    CHECK_FALSE(translationMismatch("%s hits %s for %d damage", "%d урона: %s бьёт %s").empty());
    CHECK(translationMismatch("Welcome, %01!", "Добро пожаловать, %01!").empty());
    CHECK_FALSE(translationMismatch("Welcome, %01!", "Добро пожаловать!").empty());
    CHECK(translationMismatch("\f02016Gold\f00000", "\f02016Золото\f00000").empty());
    CHECK_FALSE(translationMismatch("\f02016Gold\f00000", "Золото").empty());
    // A percent sign before a word is not a printf value.
    CHECK(translationMismatch("50% chance", "шанс 50 %").empty());
    CHECK(translationMismatch("Damage {add*2} and {skill:1}", "Урон {add*2}, {skill:1}").empty());
}

TEST_CASE("Localization: a catalogue refuses entries that lose a placeholder and keeps the rest")
{
    std::string error;
    const std::optional<PoFile> file = parsePoFile("msgid \"Sold {item}.\"\n"
                                                   "msgstr \"Продано.\"\n"
                                                   "\n"
                                                   "msgid \"Door\"\n"
                                                   "msgstr \"Дверь\"\n",
                                                   error);
    REQUIRE(file.has_value());
    TextCatalog catalog;
    std::vector<std::string> warnings;
    catalog.add(*file, "ru.po", {}, warnings);
    CHECK(catalog.size() == 1);
    REQUIRE(warnings.size() == 1);
    CHECK(warnings.front().find("ru.po:1") != std::string::npos);
    CHECK(catalog.find({}, "Sold {item}.") == nullptr);
    REQUIRE(catalog.find({}, "Door") != nullptr);
}

TEST_CASE("Localization: contexts, world files and plurals in a catalogue")
{
    const TextCatalog catalog = catalogOf("msgid \"\"\n"
                                          "msgstr \"Plural-Forms: nplurals=1; plural=0;\\n\"\n"
                                          "\n"
                                          "msgid \"Celeste\"\n"
                                          "msgstr \"天界\"\n"
                                          "\n"
                                          "msgctxt \"map:7d25\"\n"
                                          "msgid \"Door\"\n"
                                          "msgstr \"大门\"\n"
                                          "\n"
                                          "msgid \"{count} day\"\n"
                                          "msgid_plural \"{count} days\"\n"
                                          "msgstr[0] \"{count} 天\"\n",
                                          "world:mm7");

    CHECK(catalog.find({}, "Celeste") == nullptr);
    REQUIRE(catalog.find("world:mm7", "Celeste") != nullptr);
    CHECK(*catalog.find("world:mm7", "Celeste") == "天界");
    REQUIRE(catalog.find("map:7d25", "Door") != nullptr);
    CHECK(catalog.find("world:mm7", "Door") == nullptr);
    REQUIRE(catalog.findPlural("world:mm7", "{count} day", 7) != nullptr);
    CHECK(*catalog.findPlural("world:mm7", "{count} day", 7) == "{count} 天");
    // A world's text shown in another world: found through its file, entries with their own context are not.
    REQUIRE(catalog.findInWorldFiles("Celeste") != nullptr);
    CHECK(*catalog.findInWorldFiles("Celeste") == "天界");
    CHECK(catalog.findInWorldFiles("Door") == nullptr);
}

TEST_CASE("Localization: a translation may drop or repeat the leader's pronouns, and no other story code")
{
    const std::string english = "%31 told %32 companions what %33 saw on %30.";
    CHECK(translationMismatch(english, "%31 vyprávěl na %30, co viděl.").empty());
    CHECK(translationMismatch(english, "%33 %31 %32 %32 %30").empty());
    // One the English lacks would print a pronoun nobody meant; the name and the date have to stay.
    CHECK_FALSE(translationMismatch(english, "%31 %32 %33 %34 %30").empty());
    CHECK_FALSE(translationMismatch(english, "%32 %33 %30").empty());
    CHECK_FALSE(translationMismatch(english, "%31 %32 %33").empty());
    CHECK_FALSE(translationMismatch("It passes to %35.", "Es geht über.").empty());
}

TEST_CASE("Localization: placeholders are filled by name and unknown braces stay")
{
    const std::vector<TextArgument> arguments = {{"item", "Long Sword"}, {"price", 150}};
    CHECK(formatText("Sold {item} for {price} gold.", arguments) == "Sold Long Sword for 150 gold.");
    CHECK(formatText("{price} gold for {item}", arguments) == "150 gold for Long Sword");
    CHECK(formatText("Damage {add*2} for {item}", arguments) == "Damage {add*2} for Long Sword");
    CHECK(formatText("No braces", arguments) == "No braces");
    CHECK(formatText("{unclosed", arguments) == "{unclosed");
}

TEST_CASE("Localization: the pseudo-language marks, accents and lengthens but keeps codes")
{
    const std::string pseudo = pseudoLocalize("Settings");
    CHECK(pseudo.front() == '[');
    CHECK(pseudo.back() == ']');
    CHECK(pseudo.find("S\xc3\xa9tt\xc3\xadngs") == std::string::npos);
    CHECK(pseudo.find("S\xc3\xa9tt\xc3\xad\xc3\xb1gs") != std::string::npos);
    CHECK(pseudo.find("\xc2\xb7") != std::string::npos);

    const std::string coded = pseudoLocalize("Sold {item} for %d gold to %01\f02016");
    CHECK(coded.find("{item}") != std::string::npos);
    CHECK(coded.find("%d") != std::string::npos);
    CHECK(coded.find("%01") != std::string::npos);
    CHECK(coded.find("\f02016") != std::string::npos);
    CHECK(translationMismatch("Sold {item} for %d gold to %01\f02016", coded).empty());
    CHECK(pseudoLocalize("").empty());
}

TEST_CASE("Localization: with no language active every text stays English")
{
    REQUIRE(activeLanguageId() == EnglishLanguageId);
    CHECK(tr("Not enough gold.") == "Not enough gold.");
    CHECK(tr("Sold {item} for {price} gold.", {{"item", "Dagger"}, {"price", 5}}) == "Sold Dagger for 5 gold.");
    CHECK(trc("button", "Close") == "Close");
    CHECK(trn("{count} day", "{count} days", 1, {{"count", 1}}) == "1 day");
    CHECK(trn("{count} day", "{count} days", 3, {{"count", 3}}) == "3 days");
    CHECK(localize("Refreshing!", "map:oute3") == "Refreshing!");
    // The original tables' Windows-1252 bytes pass through unchanged.
    CHECK(localize("Caf\xe9") == "Caf\xe9");
    CHECK(validLanguageId("zh-cn"));
    CHECK_FALSE(validLanguageId("../en"));
    CHECK_FALSE(validLanguageId(""));
}
