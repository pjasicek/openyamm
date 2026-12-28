#include "game/content/ContentModTableCatalog.h"

#include "game/content/ContentTableComposer.h"
#include "game/maps/MapIdentity.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <memory>
#include <unordered_map>

namespace OpenYAMM::Game
{
namespace
{
std::string trimmed(const std::string &value)
{
    const size_t begin = value.find_first_not_of(" \t\r\n");

    if (begin == std::string::npos)
    {
        return {};
    }

    return value.substr(begin, value.find_last_not_of(" \t\r\n") - begin + 1);
}

std::string lowerAscii(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

std::string cellOf(const ContentModRow &row, size_t column)
{
    return column < row.size() ? trimmed(row[column]) : std::string();
}

ContentModField integerField(const std::string &name, size_t column, int64_t minimum, int64_t maximum,
    const std::string &description)
{
    ContentModField field;
    field.name = name;
    field.column = column;
    field.type = ContentModFieldType::Integer;
    field.minimum = minimum;
    field.maximum = maximum;
    field.defaultValue = "0";
    field.description = description;
    return field;
}

ContentModField decimalField(const std::string &name, size_t column, int64_t minimum, int64_t maximum,
    const std::string &description)
{
    ContentModField field = integerField(name, column, minimum, maximum, description);
    field.type = ContentModFieldType::Decimal;
    return field;
}

ContentModField textField(const std::string &name, size_t column, const std::string &description)
{
    ContentModField field;
    field.name = name;
    field.column = column;
    field.type = ContentModFieldType::Text;
    field.clearable = true;
    field.description = description;
    return field;
}

// map_stats.txt: two title rows, the header in the third, the map number in the first cell (MapStats.cpp).
constexpr size_t MapStatsHeaderRow = 2;
constexpr size_t MapStatsNumberColumn = 0;
constexpr size_t MapStatsNameColumn = 1;
constexpr size_t MapStatsFileColumn = 2;
constexpr size_t MapStatsWorldColumn = 34;
constexpr size_t MapStatsColumnCount = 35;
constexpr const char *MapNumberLookup = "map number";
constexpr const char *MapFileLookup = "map file";
constexpr const char *MapStemLookup = "map stem";

std::vector<ContentModField> mapStatsFields()
{
    std::vector<ContentModField> fields;

    ContentModField number = integerField("number", MapStatsNumberColumn, 1, 32767,
        "The map's number: fixed, unique among all maps, from the mod's Map Studio project lock.");
    number.identity = true;
    number.defaultValue.clear();
    fields.push_back(number);

    ContentModField world;
    world.name = "world";
    world.column = MapStatsWorldColumn;
    world.type = ContentModFieldType::WorldId;
    world.identity = true;
    world.description = "The world the map belongs to for travel.";
    fields.push_back(world);

    ContentModField file;
    file.name = "file";
    file.column = MapStatsFileColumn;
    file.type = ContentModFieldType::MapFile;
    file.identity = true;
    file.description = "The map's file name, .odm or .blv; its stem is the map's name in keys and scripts.";
    fields.push_back(file);

    ContentModField name;
    name.name = "name";
    name.column = MapStatsNameColumn;
    name.type = ContentModFieldType::Text;
    name.required = true;
    name.display = true;
    name.description = "The name the player reads.";
    fields.push_back(name);

    fields.push_back(integerField("perception_difficulty", 5, 0, 255, "How hard hidden things are to notice, 0-20."));
    fields.push_back(integerField("refill_days", 6, -1, 100000, "Days until the map refills; 0 or -1 never."));
    fields.push_back(integerField("stealing_fine", 8, 0, 255, "The base fine for stealing here."));
    fields.push_back(integerField("lock_difficulty", 9, 0, 255, "How hard chests are to open, 0-20."));
    fields.push_back(integerField("trap_dice", 10, 0, 255, "Trap damage in d20 dice."));
    fields.push_back(integerField("treasure_level", 11, 0, 6, "The level of random treasure, 0-6."));
    fields.push_back(integerField("encounter_chance", 12, 0, 100, "Percent chance of a random encounter."));

    for (size_t encounter = 0; encounter < 3; ++encounter)
    {
        const std::string prefix = "encounter" + std::to_string(encounter + 1) + "_";
        const size_t base = 16 + encounter * 4;
        fields.push_back(integerField(prefix + "chance", 13 + encounter, 0, 100,
            "Percent of encounters that are this one."));
        fields.push_back(textField(prefix + "picture", base, "The monster picture family."));
        fields.push_back(textField(prefix + "monster", base + 1, "The monster family that appears."));
        fields.push_back(integerField(prefix + "difficulty", base + 2, 0, 5, "Its tier mix, 0-5."));
        ContentModField count;
        count.name = prefix + "count";
        count.column = base + 3;
        count.type = ContentModFieldType::CountRange;
        count.minimum = 0;
        count.maximum = 100;
        count.defaultValue = "0";
        count.description = "How many appear, as 2-5.";
        fields.push_back(count);
    }

    fields.push_back(integerField("music_track", 28, 0, 1000000, "The music track's number."));
    fields.push_back(textField("environment", 29, "The reverb environment (FOREST, CAVE, CITY, ...)."));
    return fields;
}

std::string mapStemOfKey(const std::string &key)
{
    const size_t marker = key.rfind(".map.");
    return marker == std::string::npos ? key : key.substr(marker + 5);
}
}

ContentModTableDescriptor mapStatsModTable(const std::vector<std::pair<std::string, std::string>> &worldMapFiles)
{
    // The owner of a row without a world column, as MapStats::applyWorldOwnership finds it: the one world that ships
    // the file. A file two worlds ship has no owner here, and MapStats refuses its row.
    std::shared_ptr<std::unordered_map<std::string, std::string>> pOwners =
        std::make_shared<std::unordered_map<std::string, std::string>>();

    for (const auto &[worldId, fileName] : worldMapFiles)
    {
        const std::string file = lowerAscii(trimmed(fileName));
        const std::string world = normalizeWorldId(worldId);
        const auto [owner, inserted] = pOwners->emplace(file, world);

        if (!inserted && owner->second != world)
        {
            owner->second.clear();
        }
    }

    ContentModTableDescriptor descriptor;
    descriptor.table = "map_stats";
    descriptor.sourcePath = "engine/data_tables/map_stats.txt";
    descriptor.sinceApiMinor = 0;
    descriptor.keyForm = "world.<world>.map.<file stem>";
    descriptor.textKind = "map";
    descriptor.headerRow = MapStatsHeaderRow;
    descriptor.keyColumn = MapStatsNumberColumn;
    descriptor.columnCount = MapStatsColumnCount;
    descriptor.operations = {ContentModOperation::Append, ContentModOperation::Patch};
    descriptor.fields = mapStatsFields();
    descriptor.idDomain = "maps";
    descriptor.idField = "number";
    descriptor.identify = [pOwners](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string number = cellOf(row, MapStatsNumberColumn);
        const std::string file = lowerAscii(cellOf(row, MapStatsFileColumn));

        // A data row as MapStats::isDataRow reads it: its first cell is a number.
        if (number.empty() || file.empty() || !std::all_of(number.begin(), number.end(),
                [](unsigned char character) { return std::isdigit(character) != 0; }))
        {
            return std::nullopt;
        }

        const std::string explicitWorld = cellOf(row, MapStatsWorldColumn);
        std::string world;

        if (!explicitWorld.empty())
        {
            world = normalizeWorldId(explicitWorld);
        }
        else if (const auto owner = pOwners->find(file); owner != pOwners->end() && !owner->second.empty())
        {
            world = owner->second;
        }
        else
        {
            world = inferWorldIdFromMapFileName(file, DefaultWorldId);
        }

        ContentModRowIdentity identity;
        identity.key = buildCanonicalMapId(world, file);
        identity.lookups = {
            {MapNumberLookup, std::to_string(std::stoul(number.substr(0, 9)))},
            {MapFileLookup, file},
            {MapStemLookup, normalizeMapFileStem(file)},
        };
        return identity;
    };
    descriptor.textName = mapStemOfKey;
    descriptor.clash = [](const ContentModRowIdentity &added, const ContentModRowIdentity &existing) -> std::string
    {
        // The game finds a map's overlays by name: <stem>_<name>.lua, <stem>_<name>.scene.yml. A stem that continues
        // another one with an underscore would make one map's files the other's overlays.
        const std::string addedStem = mapStemOfKey(added.key);
        const std::string existingStem = mapStemOfKey(existing.key);

        if (addedStem.starts_with(existingStem + "_") || existingStem.starts_with(addedStem + "_"))
        {
            return "the stem " + addedStem + " and the stem of " + existing.key + " differ only by an underscore "
                "suffix, which names an overlay of a map: choose a stem without that prefix";
        }

        return {};
    };
    return descriptor;
}

ContentModTableDescriptor placedMonsterNamesModTable()
{
    // english/place_mon.txt: one name per number (MonsterTable::loadUniqueNamesFromRows). The columns after the name,
    // some bosses' own numbers, are the game's: a mod does not set them.
    constexpr size_t NumberColumn = 0;
    constexpr size_t NameColumn = 1;
    static const std::string KeyPrefix = "engine:placed_name/";

    ContentModTableDescriptor descriptor;
    descriptor.table = "placed_monster_names";
    descriptor.sourcePath = "engine/data_tables/english/place_mon.txt";
    descriptor.sinceApiMinor = 0;
    descriptor.keyForm = KeyPrefix + "<number>";
    descriptor.textKind = "placed_name";
    descriptor.headerRow = 0;
    descriptor.keyColumn = NumberColumn;
    descriptor.columnCount = 2;
    descriptor.operations = {ContentModOperation::Append, ContentModOperation::Patch};
    descriptor.idDomain = "placed_monster_names";
    descriptor.idField = "number";

    ContentModField number = integerField("number", NumberColumn, 1, 32767,
        "The name's number: fixed, the number a map's actor carries, from the mod's Map Studio project lock.");
    number.identity = true;
    number.defaultValue.clear();
    descriptor.fields.push_back(number);

    ContentModField name;
    name.name = "name";
    name.column = NameColumn;
    name.type = ContentModFieldType::Text;
    name.required = true;
    name.display = true;
    name.description = "The name the player reads over the monster.";
    descriptor.fields.push_back(name);

    descriptor.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string number = cellOf(row, NumberColumn);

        if (number.empty() || number.size() > 9 || !std::all_of(number.begin(), number.end(),
                [](unsigned char character) { return std::isdigit(character) != 0; }))
        {
            return std::nullopt;
        }

        const std::string id = std::to_string(std::stoul(number));
        ContentModRowIdentity identity;
        identity.key = KeyPrefix + id;
        identity.lookups = {{"placed name number", id}};
        return identity;
    };
    descriptor.textName = [](const std::string &key)
    {
        return key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : key;
    };
    return descriptor;
}

namespace
{
// A table whose records are numbered in their first cell: the key is "engine:<kind>/<number>", the number one lookup.
struct NumberedTable
{
    std::string table;
    std::string sourcePath;
    // "qbit": the key is engine:qbit/<number>, the lookup "qbit number".
    std::string kind;
    size_t headerRow = 0;
    size_t columnCount = 0;
    std::string idDomain;
    int64_t numberMaximum = 32767;
    std::string numberDescription;
    std::vector<ContentModOperation> operations = {ContentModOperation::Append, ContentModOperation::Patch};
};

bool isWholeNumber(const std::string &text)
{
    return !text.empty() && text.size() <= 9
        && std::all_of(text.begin(), text.end(), [](unsigned char character) { return std::isdigit(character) != 0; });
}

ContentModField paragraphField(const std::string &name, size_t column, const std::string &description)
{
    ContentModField field;
    field.name = name;
    field.column = column;
    field.type = ContentModFieldType::Paragraph;
    field.required = true;
    field.display = true;
    field.description = description;
    return field;
}

ContentModField displayText(const std::string &name, size_t column, bool required, const std::string &description)
{
    ContentModField field = textField(name, column, description);
    field.display = true;
    field.required = required;
    field.clearable = !required;
    return field;
}

ContentModTableDescriptor numberedTable(const NumberedTable &spec, std::vector<ContentModField> fields)
{
    const std::string keyPrefix = "engine:" + spec.kind + "/";
    const std::string lookup = spec.kind + " number";
    ContentModTableDescriptor descriptor;
    descriptor.table = spec.table;
    descriptor.sourcePath = spec.sourcePath;
    descriptor.sinceApiMinor = 0;
    descriptor.keyForm = keyPrefix + "<number>";
    descriptor.textKind = spec.kind;
    descriptor.headerRow = spec.headerRow;
    descriptor.keyColumn = 0;
    descriptor.columnCount = spec.columnCount;
    descriptor.operations = spec.operations;
    descriptor.idDomain = spec.idDomain;
    descriptor.idField = "number";

    ContentModField number = integerField("number", 0, 1, spec.numberMaximum, spec.numberDescription);
    number.identity = true;
    number.defaultValue.clear();
    descriptor.fields.push_back(number);
    descriptor.fields.insert(descriptor.fields.end(), fields.begin(), fields.end());

    descriptor.identify = [keyPrefix, lookup](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string number = cellOf(row, 0);

        if (!isWholeNumber(number))
        {
            return std::nullopt;
        }

        const std::string id = std::to_string(std::stoul(number));
        ContentModRowIdentity identity;
        identity.key = keyPrefix + id;
        identity.lookups = {{lookup, id}};
        return identity;
    };
    descriptor.textName = [keyPrefix](const std::string &key)
    {
        return key.starts_with(keyPrefix) ? key.substr(keyPrefix.size()) : key;
    };
    return descriptor;
}
}

ContentModTableDescriptor questsModTable()
{
    // english/quests.txt (JournalQuestTable): QBit, journal text, notes, owner, required and forbidden QBits, author,
    // then the optional columns of the journal's Quests page.
    ContentModTableDescriptor descriptor =
        numberedTable({"quests", "engine/data_tables/english/quests.txt", "qbit", 0, 16, "qbits", 999999,
            "The QBit: fixed, inside the mod's idRanges qbits (custom QBits start at 10000)."},
        {paragraphField("text", 1, "The journal's line while the QBit is set (and the conditions below hold)."),
            textField("notes", 2, "A note for authors; not shown."),
            textField("required_qbits", 4, "QBits that must also be set for the line to show, as 10001, 10002."),
            textField("forbidden_qbits", 5, "QBits that hide the line when set, as 10003."),
            displayText("title", 7, false, "The quest's name in the journal; rows with one title are steps of one quest. "
                "Without it the text's start is shown."),
            textField("given_by", 8, "Who gives the quest: their npcs number, or a name. Without it, whoever has the "
                "topic that sets the QBit."),
            textField("given_in", 9, "The map file where the quest is given, as out09.odm. Without it the quest is "
                "listed once the party has taken it."),
            textField("turn_in_to", 10, "Who takes the quest: their npcs number, or a name; several with ';' between."),
            textField("turn_in_map", 11, "The map file where the quest is turned in, as out09.odm. Without it the "
                "journal says that the location is unknown. Several with ';' between, one for each of turn_in_to."),
            textField("turn_in_x", 12, "The turn-in spot's x on that map, for the journal's mark; needs turn_in_y."),
            textField("turn_in_y", 13, "The turn-in spot's y on that map."),
            textField("turn_in_z", 14, "Its height, only where an indoor map has several floors."),
            textField("links", 15, "How the quest stands to others, as 'after 10001; either 10002; closed by 61005; "
                "done q10003 a120; needs i741*4; finished' (docs/QUEST_JOURNAL.md).")});

    // The Quests page's columns came with API 1.2 (v3.30); an older game refuses them.
    for (ContentModField &field : descriptor.fields)
    {
        if (field.column >= 7)
        {
            field.sinceApiMinor = 2;
        }
    }

    // A row with condition columns shows only while its Required QBits are set (JournalQuestTable), and the game's
    // rows name their own QBit there; an added line therefore carries its own QBit first, so it shows while the QBit
    // is set, as the text field says, and not from the start of the game.
    descriptor.completeAddedRow = [](ContentModRow &row, const std::string &)
    {
        const std::string own = row.size() > 0 ? row[0] : std::string();
        std::string &required = row[4];
        std::vector<std::string> listed;
        std::string current;

        for (const char character : required + ",")
        {
            if (character == ',' || character == ';' || character == ' ')
            {
                if (!current.empty())
                {
                    listed.push_back(current);
                }

                current.clear();
                continue;
            }

            current += character;
        }

        if (own.empty() || std::find(listed.begin(), listed.end(), own) != listed.end())
        {
            return;
        }

        required = required.empty() ? own : own + ", " + required;
    };
    return descriptor;
}

ContentModTableDescriptor npcsModTable()
{
    // npc.txt (NpcDialogTable::loadNpcRows): a title row, the header, then number, name, portrait, ..., the house the
    // NPC stands in, profession, greeting, joins, six topics, notes, title.
    ContentModTableDescriptor descriptor = numberedTable({"npcs", "engine/data_tables/npc.txt", "npc", 1, 18, "npcs",
            32767, "The NPC's number: fixed, inside the mod's idRanges npcs.",
            {ContentModOperation::Append, ContentModOperation::Patch, ContentModOperation::Attach}},
        {displayText("name", 1, true, "The name the player reads."),
            integerField("portrait", 2, 0, 100000, "The portrait's number, drawn from npc<number>.png (at least four "
                "digits: npc0042, npc7001): a portrait of the game (as NPC 1's 1465), or the mod's own "
                "assets/icons_x2/npc<number>.png (126 x 146) under a number of its own idRanges npcs (an NPC's own "
                "number suits), which no other mod's range overlaps. The game refuses the mod when one of the game's "
                "portraits has that number."),
            integerField("house", 6, 0, 100000, "The house the NPC is found in (house_data number); 0 none."),
            integerField("profession", 7, 0, 1000, "The profession (npc_professions.txt); 0 none."),
            integerField("greeting", 8, 0, 100000, "The greeting (npc_greet.txt); 0 none."),
            displayText("title", 17, false, "The title under the name in dialogue.")});
    descriptor.slotGroups.push_back({"topics", {10, 11, 12, 13, 14, 15}, 1, 65535, "npc topic",
        "The six topics the NPC offers (npc_topics numbers). Attach adds one to a free place; the game's own stay.",
        true, "npc_topics", "engine:npc_topic/"});
    return descriptor;
}

ContentModTableDescriptor npcTopicsModTable()
{
    // npc_topic.txt (NpcDialogTable::loadTopicsFromRows): number, the topic's title, requires, notes, its text number.
    // Topics are 16-bit global events downstream (quest markers, ScriptedEventProgram).
    return numberedTable({"npc_topics", "engine/data_tables/npc_topic.txt", "npc_topic", 0, 7, "npc_topics", 65535,
            "The topic's number: fixed, inside the mod's idRanges npc_topics (which the mod must declare, below "
            "62000 or above 64899); it is also the global event a click runs."},
        {displayText("title", 1, true, "What the player clicks."),
            textField("notes", 3, "A note for authors; not shown."),
            integerField("text", 4, 0, 65535, "The answer shown (npc_texts number); 0 when an event speaks.")});
}

ContentModTableDescriptor npcTextsModTable()
{
    // npc_topic_text.txt (NpcDialogTable::loadTextsFromRows): number, text, notes, owner.
    return numberedTable({"npc_texts", "engine/data_tables/npc_topic_text.txt", "npc_text", 0, 4, "npc_texts", 65535,
            "The text's number: fixed, inside the mod's idRanges npc_texts."},
        {paragraphField("text", 1, "What the NPC says; line breaks are kept.")});
}

ContentModTableDescriptor housesModTable()
{
    // house_data.txt (HouseTable::loadFromRows): a title row, the header, then the houses.
    // A house's service comes from its type and the row of house_rules.txt's section for that type that type_index
    // names (HouseTable: houseRuleId). A shop's stock is kept per house number, so a mod shop that reuses a shipped
    // stock row keeps stock of its own. That the row exists is the loader's check, against the composed rules.
    // The still picture and the sounds are cells past the game's columns that only a mod's new house fills: a shipped
    // house takes them from its house_animations row, which would win over a patch, so they are not patchable.
    const auto newHouseOnly = [](ContentModField field)
    {
        field.patchable = false;
        return field;
    };
    ContentModField soundBase = newHouseOnly(integerField("sound_base", ContentModHouseSoundBaseColumn, 0, 65535,
        "The number before the house's speech sounds (sounds.txt or the mod's sounds): base + 1 greets the party on "
        "entering, + 2 says it has too little gold, + 3 and + 4 say goodbye (a shop's rude and polite, a temple's or "
        "bank's one). base + 1 must be a sound; 0 none. The game's own house voices start at 30200, 30300, ..."));
    return numberedTable({"houses", "engine/data_tables/house_data.txt", "house", 1, ContentModHouseColumnCount,
            "houses", 65535,
            "The house's number: fixed, inside the mod's idRanges houses; a map's door enters it by this number."},
        {integerField("type_index", 1, 0, 65535, "The row of house_rules.txt that gives the house its service, in "
                "the section of its type: a shop's stock (Weapon shops Standart and Special, ...), a temple's, "
                "guild's or training hall's prices, a boat's or stable's schedule. Reuse a row of the game to get "
                "its service; the stock stays the house's own. 0 for a type without rules (House)."),
            [] {
                ContentModField type = textField("type", 2, "Its service: House, Tavern, Temple, Boats, Stables, "
                    "Weapon Shop, Armor Shop, Magic Shop, Alchemist, ... (house_data.txt's Type column).");
                type.required = true;
                type.clearable = false;
                return type;
            }(),
            integerField("map", 3, 0, 100000, "The town or map number the house belongs to."),
            textField("video", 4, "The video its screen plays: a number names a row of the game's house_movies.txt "
                "(246: human poor house 1), a name a video of the game (Videos/Houses/<name>.ogv). A mod ships no "
                "video: give `picture` for a still of its own."),
            displayText("name", 5, true, "The house's name."),
            displayText("proprietor_name", 6, false, "Who keeps it."),
            displayText("proprietor_title", 7, false, "The keeper's title."),
            integerField("proprietor_picture", 8, 0, 100000, "The keeper's portrait number."),
            decimalField("price_multiplier", 12, 1, 100, "Price multiplier for goods and services, as 1.5; at most 5 "
                "for weapon, armor, magic and alchemist shops."),
            decimalField("skill_price_multiplier", 13, 1, 100, "Multiplier for learning skills, as 1.5."),
            newHouseOnly(integerField("stock_refresh_days", 15, 1, 365, "Days between shop restocks.")),
            integerField("open_hour", 18, 0, 24, "The hour it opens."),
            integerField("close_hour", 19, 0, 24, "The hour it closes (0 and 0: always open)."),
            integerField("exit_picture", 20, 0, 7, "Extra exit picture slot."),
            integerField("exit_map", 21, 0, 32767, "Destination map number."),
            integerField("exit_restriction", 22, -6, 999999, "Required QBit or negative house_exits point number."),
            displayText("enter_text", 23, false, "Text shown on entering."),
            newHouseOnly(textField("picture", ContentModHousePictureColumn, "A still picture drawn where the video "
                "plays whenever no video frame shows (no video, or one that cannot be found): an icon of the mod by "
                "its name without extension (assets/icons_x2/<picture>.png), stretched over the video area (460 x 344 "
                "at the design size), starting with the mod's id and an underscore.")),
            newHouseOnly(textField("enter_sound", ContentModHouseEnterSoundColumn, "A sound by name played on "
                "entering, beside the door and the greeting: the game's (sounds.txt) or the mod's own sounds row's "
                "name (or a required mod's).")),
            soundBase});
}

ContentModTableDescriptor itemsModTable()
{
    // items.txt (ItemTable): a blank row, the header, then item number, picture, name, value, equip stat, skill, mods,
    // material, identify difficulty, unidentified name, sprite, var A/B, paperdoll x/y, notes ... content flags.
    ContentModField equipStat = textField("equip_stat", 4, "Its kind: Weapon, Weapon2, Missile, Armor, Shield, "
        "Helm, Belt, Cloak, Gauntlets, Boots, Ring, Amulet, Gem, Gold, Reagent, Bottle, Sscroll, Book, Mscroll, Misc.");
    equipStat.required = true;
    equipStat.clearable = false;
    ContentModField picture = textField("picture", 1, "Inventory icon of the game, this mod or a required mod. "
        "For a new icon use assets/icons_x2/<mod>_<name>.png and give the stem.");
    picture.required = true;
    picture.clearable = false;
    ContentModField set = textField("set_id", 24, "Local set name in item_sets. New items only.");
    set.patchable = false;
    ContentModTableDescriptor items = numberedTable({"items", "engine/data_tables/items.txt", "item", 1, 25,
            "items", 65535,
            "The item's number: fixed, inside the mod's idRanges items."},
        {picture, displayText("name", 2, true, "Its name."),
            integerField("value", 3, 0, 100000000, "Its value in gold."), equipStat,
            textField("skill_group", 5, "The skill that uses it: Sword, Dagger, Axe, Spear, Bow, Mace, Staff, "
                "Blaster, Leather, Chain, Plate, Shield, Misc."),
            textField("mod1", 6, "Weapons: the damage dice, as 2d4; armor: the armor class."),
            textField("mod2", 7, "Weapons: the damage bonus; armor: 0."),
            textField("material", 8, "0, or the rarity: artifact, relic, special."),
            integerField("identify_difficulty", 9, 0, 1000, "How hard it is to identify and repair."),
            displayText("unidentified_name", 10, false, "Its name before it is identified."),
            integerField("sprite", 11, 0, 32767, "The object it is on the ground (object_list.txt number)."),
            integerField("equip_x", 14, -1000, 1000, "Its paperdoll offset x."),
            integerField("equip_y", 15, -1000, 1000, "Its paperdoll offset y."),
            [] {
                ContentModField description = displayText("description", 16, false,
                    "What the player reads when inspecting it, up to 700 characters.");
                // The item popup shows about 850 on a plain item, fewer below lines of bonuses.
                description.maximumLength = 700;
                return description;
            }(),
            textField("content_flags", 20, "Flags joined by |, from: QuestItem (a quest item although it has a "
                "value), NoRandom (never in random loot), NoShop (never in a shop's stock), NoDrop (cannot be "
                "dropped), EquipWithoutSkill, SkillLearning (a skill book), ExtraProjectileAtGrandmaster, "
                "ScatterBlaster. Any other flag is refused."), set});
    items.completeAddedRow = [](ContentModRow &row, const std::string &owner)
    {
        if (!row[24].empty())
        {
            row[24] = owner + ":set/" + row[24];
        }
    };
    return items;
}

const std::vector<std::string> &contentModItemContentFlags()
{
    static const std::vector<std::string> Flags = {"QuestItem", "NoRandom", "NoShop", "NoDrop", "EquipWithoutSkill",
        "SkillLearning", "ExtraProjectileAtGrandmaster", "ScatterBlaster"};
    return Flags;
}

ContentModTableDescriptor itemEffectsModTable()
{
    // A world's item_effects.txt (ItemTable::loadContentEffectRows): item id, effect profile, then the bonuses in a
    // fixed order. Sets share those columns after their two-part key and profile.
    constexpr size_t ColumnCount = 49;
    const auto bonus = [](const std::string &name, size_t column, const std::string &description)
    {
        return integerField(name, column, -1000, 1000, description + " Signed: a negative value is a penalty.");
    };
    std::vector<ContentModField> fields;
    const std::array<std::pair<const char *, const char *>, 22> Bonuses = {{
        {"might", "Might."}, {"intellect", "Intellect."}, {"personality", "Personality."},
        {"endurance", "Endurance."}, {"speed", "Speed."}, {"accuracy", "Accuracy."}, {"luck", "Luck."},
        {"max_health", "Hit points."}, {"max_sp", "Spell points."}, {"armor_class", "Armor class."},
        {"melee_attack", "Melee attack bonus."}, {"ranged_attack", "Ranged attack bonus."},
        {"melee_damage", "Melee damage."}, {"ranged_damage", "Ranged damage."},
        {"all_resistances", "Every resistance."}, {"fire_resistance", "Fire resistance."},
        {"air_resistance", "Air resistance."}, {"water_resistance", "Water resistance."},
        {"earth_resistance", "Earth resistance."}, {"mind_resistance", "Mind resistance."},
        {"body_resistance", "Body resistance."}, {"spirit_resistance", "Spirit resistance."},
    }};

    for (size_t index = 0; index < Bonuses.size(); ++index)
    {
        fields.push_back(bonus(Bonuses[index].first, 2 + index, Bonuses[index].second));
    }

    fields.push_back(textField("skill_bonuses", 24, "Skill bonuses joined by |, as Sword:3|Armsmaster:2 (a skill's "
        "name and a whole number, negative for a penalty)."));
    fields.push_back(integerField("weapon_damage", 25, -1000, 1000, "Extra damage of the weapon itself."));
    fields.push_back(integerField("recovery_reduction_ticks", 26, -1000, 1000, "Recovery time it takes off."));

    fields.push_back(bonus("health_regen_per_second", 27, "HP per second."));
    fields.push_back(bonus("spell_regen_per_second", 28, "SP per second."));
    fields.push_back(bonus("ranged_damage_pct", 34, "Additional ranged damage in percent."));
    fields.push_back(bonus("melee_damage_pct", 35, "Additional melee damage in percent."));
    fields.push_back(bonus("spell_damage_pct", 36, "Additional spell damage in percent."));
    ContentModField target = textField("formula_stat", 42, "Primary stat receiving the computed bonus.");
    target.choices = {"might", "intellect", "personality", "endurance", "speed", "accuracy", "luck"};
    fields.push_back(target);
    fields.push_back(textField("formula_source", 43, "level, a lowercase base stat or a learned skill name."));
    fields.push_back(bonus("formula_base", 44, "Fixed part of the computed bonus."));
    fields.push_back(bonus("formula_scale", 45, "Multiply the source by this before division."));
    fields.push_back(integerField("formula_divisor", 46, 1, 10000, "Positive divisor, default 1."));
    fields.back().defaultValue = "1";
    fields.push_back(integerField("formula_minimum", 47, 0, 100000, "Source needed to activate the bonus."));
    fields.push_back(integerField("formula_cap", 48, 1, 1000, "Maximum absolute bonus, default 1000."));
    fields.back().defaultValue = "1000";

    // No file and no header: the mods' records are its only rows.
    NumberedTable spec{"item_effects", "", "item_effect", NoHeaderRow, ColumnCount, "", 65535,
        "The item the bonuses belong to: one of the mod's own items (inside its idRanges items), once. Its effect "
        "profile is <mod>:item_effect/<item>, which the game gives it."};
    spec.operations = {ContentModOperation::Append};
    ContentModTableDescriptor descriptor = numberedTable(spec, fields);
    descriptor.fields.front().name = "item_id";
    descriptor.idField.clear();
    return descriptor;
}

static ContentModTableDescriptor itemSetsModTable()
{
    ContentModTableDescriptor sets = itemEffectsModTable();
    sets.table = sets.textKind = "item_sets";
    sets.keyForm = "<mod>:set/<set_id>/<required_piece_count>";
    ++sets.columnCount;
    for (ContentModField &field : sets.fields)
    {
        ++field.column;
    }
    sets.fields.front() = integerField("required_piece_count", 1, 1, 16, "Intact equipped slots needed.");
    sets.fields.front().identity = true;
    ContentModField id = textField("set_id", 0, "Local name shared by this mod's pieces.");
    id.identity = true;
    id.clearable = false;
    sets.fields.insert(sets.fields.begin(), id);
    sets.completeAddedRow = [](ContentModRow &row, const std::string &owner)
    {
        row[0] = owner + ":set/" + row[0];
        row[2] = row[0] + "/" + row[1];
    };
    sets.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        return ContentModRowIdentity{cellOf(row, 2), {}};
    };
    return sets;
}

static ContentModTableDescriptor spellsModTable()
{
    ContentModField multiplier = integerField("party_damage_percent", 36, 1, 1000,
        "Party damage per roll for an existing damage spell. 100 leaves it unchanged.");
    multiplier.defaultValue = "100";
    ContentModTableDescriptor spells = numberedTable({"spells", "engine/data_tables/spells.txt", "spell",
        0, 37, "", 65535, "Existing spell number.", {ContentModOperation::Patch}}, {multiplier});
    spells.idField.clear();
    spells.identify = [identify = spells.identify](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        // Keep persistent world effects, percent HP spells and scripted damage out of the caster roll.
        const std::string id = cellOf(row, 0);
        if (!isWholeNumber(cellOf(row, 23)) || std::stoul(row[23]) == 0
            || id == "7" || id == "8" || id == "98" || id == "139")
        {
            return std::nullopt;
        }
        return identify(row);
    };
    return spells;
}

std::string contentModItemEffectProfile(const std::string &modId, uint32_t itemId)
{
    return modId + ":item_effect/" + std::to_string(itemId);
}

ContentModTableDescriptor killCreditsModTable()
{
    static const std::string KeyPrefix = "engine:kill_credit/";
    const auto qbits = [](const std::string &name, size_t column, const std::string &description)
    {
        ContentModField field = textField(name, column, description);
        field.type = ContentModFieldType::NumberList;
        field.minimum = 1;
        field.maximum = 999999;
        return field;
    };

    ContentModTableDescriptor descriptor;
    descriptor.table = "kill_credits";
    descriptor.sinceApiMinor = 0;
    descriptor.keyForm = KeyPrefix + "<map>/<group>";
    descriptor.textKind = "kill_credit";
    descriptor.headerRow = NoHeaderRow;
    // Keyed by map and group together, which no one cell holds.
    descriptor.keyColumn = RowNumberKeyColumn;
    descriptor.columnCount = 4;
    descriptor.operations = {ContentModOperation::Append};

    ContentModField map;
    map.name = "map";
    map.column = ContentModKillCreditMapColumn;
    map.type = ContentModFieldType::MapFile;
    map.identity = true;
    map.description = "One of the mod's own new maps (maps: kind new), by its file name.";
    descriptor.fields.push_back(map);

    ContentModField group = integerField("group", ContentModKillCreditGroupColumn, 1, 32767,
        "The actor group (the group Map Studio gives the placed actors): any of them killed by the party counts.");
    group.identity = true;
    group.defaultValue.clear();
    descriptor.fields.push_back(group);
    descriptor.fields.push_back(qbits("set_qbits", ContentModKillCreditSetColumn,
        "QBits set on the kill: the mod's own (idRanges qbits), as [140010] or 140010 140011."));
    descriptor.fields.push_back(qbits("clear_qbits", ContentModKillCreditClearColumn,
        "QBits cleared on the kill: the mod's own."));

    descriptor.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string map = lowerAscii(cellOf(row, ContentModKillCreditMapColumn));
        const std::string group = cellOf(row, ContentModKillCreditGroupColumn);

        if (map.empty() || !isWholeNumber(group))
        {
            return std::nullopt;
        }

        ContentModRowIdentity identity;
        identity.key = KeyPrefix + map + "/" + std::to_string(std::stoul(group));
        return identity;
    };
    descriptor.textName = [](const std::string &key)
    {
        return key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : key;
    };
    return descriptor;
}

ContentModTableDescriptor transportLocationsModTable()
{
    // transport_locations.txt: number, map, Monday..Sunday (x sails, - does not), days, arrival x, y, z, direction,
    // the QBit that opens it, its name.
    std::vector<ContentModField> fields;
    ContentModField map = textField("map", 1, "The map the trip arrives on (its file name).");
    map.required = true;
    map.clearable = false;
    fields.push_back(map);
    const std::array<const char *, 7> Days = {"monday", "tuesday", "wednesday", "thursday", "friday", "saturday",
        "sunday"};

    for (size_t day = 0; day < Days.size(); ++day)
    {
        ContentModField field = textField(Days[day], 2 + day, "x when the trip leaves this day, - when it does not.");
        field.defaultValue = "-";
        fields.push_back(field);
    }

    fields.push_back(integerField("days", 9, 1, 365, "How many days the trip takes."));
    fields.push_back(integerField("x", 10, -32768, 32767, "Arrival x."));
    fields.push_back(integerField("y", 11, -32768, 32767, "Arrival y."));
    fields.push_back(integerField("z", 12, -32768, 32767, "Arrival z."));
    fields.push_back(integerField("direction", 13, 0, 2047, "Arrival facing, 0-2047 (512 = north)."));
    fields.push_back(integerField("qbit", 14, 0, 999999, "The QBit that must be set to sail there; 0 always."));
    fields.push_back(displayText("name", 15, false, "The destination's name."));
    return numberedTable({"transport_locations", "engine/data_tables/transport_locations.txt", "transport_location", 0,
            16, "transport_locations", 65535, "The location's number: fixed, inside the mod's idRanges "
            "transport_locations; a boat or stable attaches it to its destinations."},
        fields);
}

ContentModTableDescriptor transportRoutesModTable(const std::string &table, const std::string &kind)
{
    // house_rules.txt's Boats or Stables section: the house's number among its type, then four destinations
    // (transport_locations numbers, repeated to fill). Composed on that section's rows alone (the loader cuts it out).
    // Append adds the row of a mod's own boat or stable, numbered inside the mod's houses range (the selection checks
    // it: contentModOwnedRecordProblems); attach adds a destination to any row.
    NumberedTable spec{table, "engine/data_tables/house_rules.txt", kind, 0, 5, "", 65535,
        "The " + kind + "'s number among its type (house_data.txt's second column, houses' type_index). A row the mod "
        "adds is numbered inside its own idRanges houses (its house's own number suits)."};
    spec.operations = {ContentModOperation::Append, ContentModOperation::Attach};
    std::vector<ContentModField> destinations;

    for (size_t index = 1; index <= 4; ++index)
    {
        ContentModField destination = integerField("destination_" + std::to_string(index), index, 0, 65535,
            index == 1 ? "Where a new " + kind + " goes first (a transport_locations number; 0 is the first of them)."
                       : "Another destination; none when left out.");
        destination.required = index == 1;
        destination.defaultValue.clear();
        destination.clearable = index != 1;
        destinations.push_back(destination);
    }

    ContentModTableDescriptor descriptor = numberedTable(spec, destinations);
    descriptor.idDomain.clear();
    descriptor.idField.clear();
    // Transport location 0 is a real destination (the first stable rides to it): a 0 is no free place here.
    descriptor.slotGroups.push_back({"destinations", {1, 2, 3, 4}, 0, 65535, "transport location",
        "Where it sails or rides (transport_locations numbers; 0 is the first of them, not an empty place). Attach "
        "takes a place that is empty or repeats an earlier destination; it fails when all four differ.", false,
        "transport_locations", "engine:transport_location/"});
    return descriptor;
}

namespace
{
// A section of house_rules.txt whose rows a mod's own houses use (`houses` type_index names the row): append only,
// numbered inside the mod's houses range (contentModOwnedRecordProblems), composed on the section's rows alone.
ContentModTableDescriptor houseRuleSectionTable(const ContentModHouseRuleSection &section, size_t columnCount,
    const std::string &numberOf, std::vector<ContentModField> fields)
{
    NumberedTable spec{section.table, "engine/data_tables/house_rules.txt", section.table, 0, columnCount, "", 65535,
        "The row's number, which the type_index of " + numberOf + " names: inside the mod's own idRanges houses (the "
        "house's own number suits); the game's rows stay the game's."};
    spec.operations = {ContentModOperation::Append};
    ContentModTableDescriptor descriptor = numberedTable(spec, fields);
    descriptor.idDomain.clear();
    descriptor.idField.clear();
    return descriptor;
}

ContentModField requiredInteger(const std::string &name, size_t column, int64_t minimum, int64_t maximum,
    const std::string &description)
{
    ContentModField field = integerField(name, column, minimum, maximum, description);
    field.required = true;
    field.defaultValue.clear();
    field.clearable = false;
    return field;
}

std::vector<ContentModField> itemKindFields(const std::string &prefix, size_t firstColumn, const std::string &kinds)
{
    std::vector<ContentModField> fields;

    for (size_t index = 0; index < 4; ++index)
    {
        fields.push_back(integerField(prefix + "item_kind_" + std::to_string(index + 1), firstColumn + index, 0, 255,
            index == 0 ? "The kinds of item it stocks, one per field (" + kinds + "; as the game's rows of the "
                "section use them); 0 none." : "Another kind; 0 none."));
    }

    return fields;
}
}

std::optional<std::pair<std::string, std::string>> stockSectionNamesForHouseType(const std::string &houseType)
{
    if (houseType == "Weapon Shop")
    {
        return std::pair<std::string, std::string>{"Weapon shops Standart", "Weapon shops Special"};
    }

    if (houseType == "Armor Shop")
    {
        return std::pair<std::string, std::string>{"Armor shops Standart", "Armor shops Special"};
    }

    if (houseType == "Magic Shop")
    {
        return std::pair<std::string, std::string>{"Magic shops Standart", "Magic shops Special"};
    }

    if (houseType == "Alchemist")
    {
        return std::pair<std::string, std::string>{"Alchem shops Standart", "Alchem shops Special"};
    }

    return std::nullopt;
}

bool isSpellbookHouseType(const std::string &houseType)
{
    return houseType == "Elemental Guild"
        || houseType == "Light Guild"
        || houseType == "Dark Guild"
        || houseType == "Self Guild"
        || houseType == "Fire Guild"
        || houseType == "Air Guild"
        || houseType == "Water Guild"
        || houseType == "Earth Guild"
        || houseType == "Spirit Guild"
        || houseType == "Mind Guild"
        || houseType == "Body Guild"
        || houseType == "Arcane Guild"
        || houseType == "Spell Shop";
}

void checkContentModHouseRules(const ContentModSource &writer, uint32_t houseId, const std::string &type,
    uint32_t typeIndex, uint32_t mapId, float priceMultiplier,
    const std::function<bool(const std::string &, uint32_t)> &hasRule, std::vector<std::string> &problems)
{
    const auto requireSection = [&](const std::string &name)
    {
        if (hasRule(name, typeIndex != 0 ? typeIndex : mapId))
        {
            return;
        }

        const auto section = std::find_if(ContentModHouseRuleSections.begin(), ContentModHouseRuleSections.end(),
            [&name](const ContentModHouseRuleSection &candidate) { return name == candidate.section; });
        const std::string table = section != ContentModHouseRuleSections.end() ? section->table : "";
        problems.push_back(writer.text() + ": house " + std::to_string(houseId) + " (" + type
            + "): type_index " + std::to_string(typeIndex) + " names no row of house_rules.txt's "
            + name + " section. Reuse an existing row or add one with " + table);
    };

    if (const auto stock = stockSectionNamesForHouseType(type))
    {
        // PriceCalculator::itemRepairPrice divides the item's value by (6 - priceMultiplier): the whole value at 5,
        // ten times it at 5.9.
        if (priceMultiplier > 5)
        {
            problems.push_back(writer.text() + ": house " + std::to_string(houseId)
                + ": price_multiplier must be at most 5 for shops that offer repairs");
        }
        requireSection(stock->first);
        requireSection(stock->second);
    }
    else if (isSpellbookHouseType(type))
    {
        requireSection("Spellbook shops");
    }
    else if (type == "Training")
    {
        requireSection("Training halls");
    }
    else if (type == "Boats" || type == "Stables")
    {
        requireSection(type);
    }
    else if (type == "Tavern" && typeIndex != 0)
    {
        requireSection("Arcomage in taverns");
    }
}

ContentModTableDescriptor houseRulesModTable(const std::string &table)
{
    const auto section = std::find_if(ContentModHouseRuleSections.begin(), ContentModHouseRuleSections.end(),
        [&table](const ContentModHouseRuleSection &candidate) { return table == candidate.table; });

    if (section == ContentModHouseRuleSections.end() || section->kind == ContentModHouseRuleKind::Routes)
    {
        return {};
    }

    const std::string sectionName = section->section;
    const std::string quality = "The quality of what it sells, as the game's rows of the section give it (1 the "
        "poorest; the game's shops go to 6)";

    switch (section->kind)
    {
        case ContentModHouseRuleKind::WeaponStock:
        {
            std::vector<ContentModField> fields = {requiredInteger("quality", 1, 0, 100, quality + ".")};
            const std::vector<ContentModField> kinds = itemKindFields("", 2, "1 any weapon, 2 two-handed, 3 missile, "
                "23 sword, 24 dagger, 25 axe, 26 spear, 27 bow, 28 mace, 29 club, 30 staff");
            fields.insert(fields.end(), kinds.begin(), kinds.end());
            return houseRuleSectionTable(*section, 6, "a Weapon Shop", fields);
        }
        case ContentModHouseRuleKind::ArmorStock:
        {
            const std::string armorKinds = "31 leather, 32 chain, 33 plate, 34 shield, 35 helm, 36 belt, 37 cloak, "
                "38 gauntlets, 39 boots";
            std::vector<ContentModField> fields = {requiredInteger("quality", 1, 0, 100, quality + ": the top shelf "
                "(the game's shops: helms and gauntlets).")};
            const std::vector<ContentModField> first = itemKindFields("", 2, armorKinds);
            fields.insert(fields.end(), first.begin(), first.end());
            fields.push_back(integerField("second_quality", 6, 0, 100, "The quality of the bottom shelf (the game's "
                "shops: armour and shields); 0 none."));
            const std::vector<ContentModField> second = itemKindFields("second_", 7, armorKinds);
            fields.insert(fields.end(), second.begin(), second.end());
            return houseRuleSectionTable(*section, 11, "an Armor Shop", fields);
        }
        case ContentModHouseRuleKind::Quality:
            return houseRuleSectionTable(*section, 2, sectionName.starts_with("Alchem") ? "an Alchemist" : "a Magic "
                "Shop", {requiredInteger("quality", 1, 0, 100, quality + ".")});
        case ContentModHouseRuleKind::Spellbooks:
            return houseRuleSectionTable(*section, 2, "a guild or Spell Shop", {requiredInteger("quality", 1, 0, 100,
                "Which spellbooks it sells, as the game's rows give it (the game's guilds use 1-11: higher sells "
                "books of higher circles).")});
        case ContentModHouseRuleKind::Training:
            return houseRuleSectionTable(*section, 2, "a Training hall", {requiredInteger("max_level", 1, 1, 10000,
                "The highest level it trains a character to.")});
        case ContentModHouseRuleKind::Arcomage:
            return houseRuleSectionTable(*section, 13, "a Tavern (a tavern without a row has no Arcomage)",
                {requiredInteger("tower_to_win", 1, 1, 10000, "The tower height that wins."),
                    requiredInteger("resources_to_win", 2, 1, 100000, "The resource count that wins."),
                    requiredInteger("tower_at_start", 3, 1, 10000, "Each player's tower at the start."),
                    requiredInteger("wall_at_start", 4, 0, 10000, "Each player's wall at the start."),
                    requiredInteger("quarry", 5, 0, 100, "Bricks gained each turn (the quarry)."),
                    requiredInteger("magic", 6, 0, 100, "Gems gained each turn (the magic)."),
                    requiredInteger("dungeon", 7, 0, 100, "Recruits gained each turn (the dungeon)."),
                    requiredInteger("bricks", 8, 0, 10000, "Bricks at the start."),
                    requiredInteger("gems", 9, 0, 10000, "Gems at the start."),
                    requiredInteger("recruits", 10, 0, 10000, "Recruits at the start."),
                    integerField("ai", 11, 0, 2, "How well the tavern's player plays: 0, 1 or 2 (the best)."),
                    integerField("rules_text", 12, 0, 65535, "The npc_texts number of the text that states the "
                        "victory rules: one of the mod's own npc_texts, or the game's (its taverns use 137-149); 0 "
                        "none.")});
        case ContentModHouseRuleKind::Routes:
            break;
    }

    return {};
}

std::string contentModMapWithoutContinentProblem(const std::string &modId, const std::string &mapFile, int mapId)
{
    return modId + ": its new map " + mapFile + " (" + std::to_string(mapId) + ") belongs to no continent: it has no "
        "bolster_maps row with a continent, and its world's start map is on none. Give it a row with its continent "
        "(1 Jadame, 2 Antagarich, 3 Enroth, 5 Chedian, or a world's own); Map Studio's mod pack writes one from "
        "project.yml map_stats.continent. A party defeated there would have nowhere to wake";
}

ContentModTableDescriptor bolsterMapsModTable()
{
    // bolster_maps.txt (MergedBolsterMapTable): a map's continent, monster bolstering and weather. A mod adds rows for
    // its own new maps only (the loader checks it).
    const auto marker = [](const std::string &name, size_t column, const std::string &defaultValue,
                            const std::string &description)
    {
        ContentModField field = textField(name, column, description);
        field.defaultValue = defaultValue;
        return field;
    };
    ContentModTableDescriptor descriptor = numberedTable({"bolster_maps", "engine/data_tables/bolster_maps.txt",
            "bolster_map", 0, 12, "", 32767, "The map's number: one of the mod's own new maps (map_stats)."},
        {textField("note", 1, "The map's name, for authors."),
            integerField("continent", 2, 0, 100, "The continent (continent_settings.txt): 1 Jadame, 2 Antagarich, "
                "3 Enroth, 5 Chedian; a party defeated there wakes on its death map. A new map without a row, or "
                "with 0, is on its world's continent (that of the world's start map)."),
            marker("bolster_kind", 3, "LowerToEqual", "How monsters are bolstered: LowerToEqual, 0 none."),
            marker("spells", 4, "x", "x: monsters cast bolstered spells; -: they do not."),
            marker("summons", 5, "-", "x: monsters may summon; -: they do not."),
            marker("weather", 6, "-", "x: rain or snow falls by the continent's chances; -: dry."),
            integerField("bolster_extra", 7, 0, 100, "Extra bolster levels."),
            integerField("profs_max_rarity", 8, 0, 1000, "The rarest profession street NPCs have."),
            textField("custom_sky", 9, "A sky texture of the classic sky; empty for the default."),
            marker("rain", 10, "", "-: never rain (with weather x); empty: may rain."),
            marker("snow", 11, "", "x: snow instead of rain.")});
    return descriptor;
}

ContentModTableDescriptor mapNavigationModTable()
{
    // map_navigation.txt (MapStats::applyOutdoorNavigationRows): "/ MapFile ..." as its header, then the map's file,
    // its edge box, and per edge the map past it, the days the trip takes, the heading and the arrival point.
    static const std::string KeyPrefix = "engine:map_navigation/";

    ContentModTableDescriptor descriptor;
    descriptor.table = "map_navigation";
    descriptor.sourcePath = "engine/data_tables/map_navigation.txt";
    descriptor.sinceApiMinor = 0;
    descriptor.keyForm = KeyPrefix + "<map file>";
    descriptor.textKind = "map_navigation";
    descriptor.headerRow = 0;
    descriptor.keyColumn = ContentModNavigationMapColumn;
    descriptor.columnCount = ContentModNavigationColumnCount;
    descriptor.operations = {ContentModOperation::Append};

    ContentModField map;
    map.name = "map";
    map.column = ContentModNavigationMapColumn;
    map.type = ContentModFieldType::MapFile;
    map.identity = true;
    map.description = "One of the mod's own new outdoor maps (maps: kind new, .odm), by its file name; one row each.";
    descriptor.fields.push_back(map);

    const auto bound = [](const std::string &name, size_t column, const std::string &description)
    {
        ContentModField field = integerField(name, column, -1000000, 1000000, description);
        field.required = true;
        field.defaultValue.clear();
        return field;
    };
    descriptor.fields.push_back(bound("min_x", ContentModNavigationBoundsColumn, "The west edge: the party walks no "
        "further west (x, map units; a 128-cell terrain spans -23143 to 23143)."));
    descriptor.fields.push_back(bound("max_x", ContentModNavigationBoundsColumn + 1, "The east edge, above min_x."));
    descriptor.fields.push_back(bound("min_y", ContentModNavigationBoundsColumn + 2, "The south edge."));
    descriptor.fields.push_back(bound("max_y", ContentModNavigationBoundsColumn + 3, "The north edge, above min_y."));

    for (size_t edge = 0; edge < ContentModNavigationEdges.size(); ++edge)
    {
        const std::string name = ContentModNavigationEdges[edge];
        const size_t travel = ContentModNavigationFirstEdgeColumn + edge * 3;
        const size_t arrival = ContentModNavigationFirstArrivalColumn + edge * 3;
        ContentModField destination = textField(name + "_map", travel, "The map the party travels to when it "
            "walks over the " + name + " edge: another of the mod's own new maps; 0 or left out: none, the edge "
            "only stops it.");
        destination.defaultValue = "0";
        descriptor.fields.push_back(destination);
        descriptor.fields.push_back(integerField(name + "_days", travel + 1, 0, 365, "The days the trip over the "
            + name + " edge takes."));
        descriptor.fields.push_back(integerField(name + "_heading", travel + 2, -360, 360, "The party's heading on "
            "arrival, in degrees (0 east, 90 north); 0 keeps its own."));

        for (size_t axis = 0; axis < 3; ++axis)
        {
            const std::string axisName(1, "xyz"[axis]);
            ContentModField point = integerField(name + "_" + axisName, arrival + axis, -1000000, 1000000,
                "Where the trip over the " + name + " edge arrives (" + axisName + "); x, y and z come together, and "
                "left out the party arrives at the map's start.");
            point.defaultValue.clear();
            point.clearable = true;
            descriptor.fields.push_back(point);
        }
    }

    descriptor.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string file = lowerAscii(cellOf(row, ContentModNavigationMapColumn));

        // The header ("/ MapFile ...") and notes start with / or #.
        if (file.empty() || file.front() == '/' || file.front() == '#')
        {
            return std::nullopt;
        }

        ContentModRowIdentity identity;
        identity.key = KeyPrefix + file;
        return identity;
    };
    descriptor.textName = [](const std::string &key)
    {
        return key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : key;
    };
    return descriptor;
}

ContentModTableDescriptor handInsModTable()
{
    // A mod's own table, composed on no rows of the game: one hand-in per topic (ContentModHandIns.h).
    const auto qbits = [](const std::string &name, size_t column, const std::string &description)
    {
        ContentModField field = textField(name, column, description);
        field.type = ContentModFieldType::NumberList;
        field.minimum = 1;
        field.maximum = 999999;
        return field;
    };
    std::vector<ContentModField> fields = {
        qbits("requires_qbits", 1, "QBits that must all be set, as [140001] or 140001 140002."),
        qbits("forbids_qbits", 2, "QBits none of which may be set (the quest's own done bit, so it pays once)."),
        integerField("consume_item", 3, 0, 65535, "The item the party gives up (items number); 0 none."),
        integerField("consume_count", 4, 1, 100, "How many of it."),
        integerField("reward_item", 5, 0, 65535, "The item given (items number); 0 none. It waits for room when "
            "the pack is full, as every event's item does."),
        integerField("reward_gold", 6, 0, 1000000, "Gold given."),
        integerField("reward_experience", 7, 0, 10000000, "Experience given to each member."),
        qbits("set_qbits", 8, "QBits set on success: the mod's own (idRanges qbits)."),
        qbits("clear_qbits", 9, "QBits cleared on success: the mod's own."),
        paragraphField("text", 10, "What the NPC says when the hand-in succeeds."),
        [] {
            ContentModField field = paragraphField("not_ready_text", 11, "What the NPC says when it does not "
                "(requirements unmet, the item missing); nothing when left out.");
            field.required = false;
            field.clearable = true;
            return field;
        }(),
        [] {
            ContentModField field = textField("show", 12, "When the topic is offered: always (the default), "
                "quest_state (required QBits set, forbidden ones not) or eligible (it would succeed now).");
            field.defaultValue = "always";
            return field;
        }(),
        integerField("recruit", ContentModHandInRecruitColumn, 0, 65535, "An adventurer (roster number of the mod or "
            "of a mod it requires) who joins on success, as the game's recruits do: into the party, or to the "
            "Adventurer's Inn when the party is full or Solo; the NPC who offered it leaves. The hand-in waits while "
            "the adventurer is in the party or the inn already. 0 none.")};

    // No file and no header: the mods' records are its only rows, and the first one is patched like any other.
    NumberedTable spec{"hand_ins", "", "hand_in", NoHeaderRow, ContentModHandInColumnCount, "", 65535,
        "The topic it answers (npc_topics number): a topic the same mod adds, with text 0 so that the hand-in speaks."};
    spec.operations = {ContentModOperation::Append, ContentModOperation::Patch};
    ContentModTableDescriptor descriptor = numberedTable(spec, fields);
    descriptor.fields.front().name = "topic";
    descriptor.idField.clear();
    return descriptor;
}

namespace
{
ContentModField requiredText(const std::string &name, size_t column, const std::string &description)
{
    ContentModField field = textField(name, column, description);
    field.required = true;
    field.clearable = false;
    return field;
}

ContentModField defaultedText(const std::string &name, size_t column, const std::string &defaultValue,
    const std::string &description)
{
    ContentModField field = textField(name, column, description);
    field.clearable = false;
    field.defaultValue = defaultValue;
    return field;
}

ContentModField defaultedInteger(const std::string &name, size_t column, int64_t minimum, int64_t maximum,
    int64_t defaultValue, const std::string &description)
{
    ContentModField field = integerField(name, column, minimum, maximum, description);
    field.defaultValue = std::to_string(defaultValue);
    return field;
}
}

ContentModTableDescriptor monsterStatsModTable()
{
    // monster_data.txt (MonsterTable::loadStatsFromRows): a title row, the header, then number, name, picture, level,
    // hit points, armor class, experience, treasure, blood, fly, move, AI type, hostility, speed, recovery,
    // preference, special attack, two attacks, two spells, ten resistances, a death blast.
    NumberedTable spec{"monster_stats", "engine/data_tables/monster_data.txt", "monster", 1,
        ContentModMonsterStatsColumnCount, "monsters", 32767,
        "The monster's number: fixed, inside the mod's idRanges monsters. A family is three numbers in a row, A, B and "
        "C, the first one past a multiple of three (1, 4, 7, ... 20002), each with its monster_descriptors row."};
    spec.operations = {ContentModOperation::Append};
    std::vector<ContentModField> fields = {
        displayText("name", 1, true, "The name the player reads."),
        requiredText("picture", ContentModMonsterPictureColumn, "Its family and tier, as Blood Ghoul A, Blood Ghoul B "
            "and Blood Ghoul C: the internal_name of its monster_descriptors row, and the name its model binding, "
            "encounters (map_stats encounterN_picture: Blood Ghoul) and map additions use."),
        defaultedInteger("level", 3, 0, 1000, 1, "Its level."),
        [] {
            ContentModField field = integerField("hp", 4, 1, 1000000, "Its hit points.");
            field.required = true;
            return field;
        }(),
        integerField("ac", 5, 0, 1000, "Its armor class."),
        integerField("experience", 6, 0, 100000000, "The experience it gives."),
        defaultedText("treasure", 7, "0", "What it carries: 0, or chance%gold dice and an item level, as 10%5D4 "
            "or 30%2D10+L3."),
        defaultedText("fly", 9, "N", "Y when it flies, N when it walks."),
        defaultedText("move", 10, "Med", "How far it wanders: Short, Med, Long, Global, Free or Stationary."),
        defaultedText("ai_type", 11, "Normal", "How it fights: Suicide, Wimp, Normal or Aggress."),
        defaultedInteger("hostility", 12, 0, 4, 1, "How far away it turns on the party: 0 never, 1 close to 4 far."),
        defaultedInteger("speed", 13, 0, 10000, 100, "Its walking speed."),
        defaultedInteger("recovery", 14, 0, 10000, 100, "The pause between its attacks."),
        defaultedText("preference", 15, "0", "Whom it attacks first: 0 anyone, or class and sex letters as the "
            "game's rows (CP, MF, ...)."),
        defaultedText("special_attack", 16, "0", "What its blows may cause: 0, or the game's (Disease1, Paralyze, "
            "Curse, ...)."),
        defaultedText("attack1_type", 17, "Phys", "Its first attack's damage: Phys, Fire, Air, Water, Earth, Mind, "
            "Spirit, Body, Light, Dark, Ener."),
        requiredText("attack1_damage", 18, "Its first attack's damage dice, as 2D7+2."),
        defaultedText("attack1_missile", ContentModMonsterAttack1MissileColumn, "0", "0 for a blow, or the missile "
            "it shoots: a token of monster_projectiles.txt (Arrow, Fire, Rock, ...)."),
        integerField("attack2_chance", 20, 0, 100, "Percent of its attacks that are the second."),
        defaultedText("attack2_type", 21, "0", "The second attack's damage type, as attack1_type; 0 none."),
        defaultedText("attack2_damage", 22, "0", "The second attack's damage dice; 0 none."),
        defaultedText("attack2_missile", ContentModMonsterAttack2MissileColumn, "0", "0, or the second attack's "
            "missile, as attack1_missile."),
        integerField("spell1_chance", 24, 0, 100, "Percent of its turns it casts the first spell."),
        defaultedText("spell1", 25, "0", "0, or its first spell, its mastery and skill: Fire Bolt,N,3 (N, E, M, G)."),
        integerField("spell2_chance", 26, 0, 100, "Percent of its turns it casts the second spell."),
        defaultedText("spell2", 27, "0", "0, or its second spell, as spell1."),
    };
    const std::array<std::pair<const char *, size_t>, 10> Resistances = {{{"fire_resistance", 28},
        {"air_resistance", 29}, {"water_resistance", 30}, {"earth_resistance", 31}, {"mind_resistance", 32},
        {"spirit_resistance", 33}, {"body_resistance", 34}, {"light_resistance", 35}, {"dark_resistance", 36},
        {"physical_resistance", 37}}};

    for (const auto &[pName, column] : Resistances)
    {
        fields.push_back(defaultedText(pName, column, "0", "A number, or Imm for immune."));
    }

    fields.push_back(defaultedText("special", 38, "0", "0, or a blast at its death: Explode,4D10,Fire."));
    ContentModTableDescriptor descriptor = numberedTable(spec, fields);
    const std::function<std::optional<ContentModRowIdentity>(const ContentModRow &)> numbered = descriptor.identify;
    descriptor.identify = [numbered](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        std::optional<ContentModRowIdentity> identity = numbered(row);
        const std::string picture = lowerAscii(cellOf(row, ContentModMonsterPictureColumn));

        // The picture is the family's name in encounters, additions and bindings: one monster each.
        if (identity && !picture.empty())
        {
            identity->lookups.push_back({"monster picture", picture});
        }

        return identity;
    };
    return descriptor;
}

ContentModTableDescriptor monsterDescriptorsModTable()
{
    // monster_descriptors.txt (MonsterTable::loadEntriesFromRows): a title row, the header, then number, internal
    // name, size, sounds, the eight sprites of the billboard (a model binding draws a mod's monster; the sprites stay
    // the donor's, which sizes and fallbacks read), the inspect fields and the hit material.
    NumberedTable spec{"monster_descriptors", "engine/data_tables/monster_descriptors.txt", "monster", 1,
        ContentModMonsterDescriptorColumnCount, "", 32767,
        "The monster's number: the number of its monster_stats row, which the same mod adds."};
    spec.operations = {ContentModOperation::Append};
    std::vector<ContentModField> fields = {
        requiredText("internal_name", ContentModMonsterInternalNameColumn, "The monster_stats row's picture, as Blood "
            "Ghoul A: the name its model binding (actor_models) gives as descriptor."),
        defaultedInteger("height", 2, 1, 2000, 160, "Its height, for collision and aiming."),
        defaultedInteger("radius", 3, 1, 2000, 50, "Its radius, for collision."),
        defaultedInteger("movement_speed", 4, 0, 10000, 1, "The descriptor's speed (1 as the game's rows; "
            "monster_stats speed moves it)."),
        integerField("to_hit_radius", 5, 0, 2000, "How near a blow must come; 0 its radius."),
        defaultedText("tint", 6, "0x00000000", "A tint over its billboard, as 0x00000000."),
        integerField("attack_sound", 7, 0, 65535, "The sound of its attack (a sounds.txt number)."),
        integerField("death_sound", 8, 0, 65535, "The sound of its death."),
        integerField("wince_sound", 9, 0, 65535, "The sound when it is hit."),
        integerField("aware_sound", 10, 0, 65535, "The sound when it notices the party."),
    };
    const std::array<const char *, 8> Sprites = {"sprite_standing", "sprite_walking", "sprite_attack_melee",
        "sprite_attack_ranged", "sprite_hit", "sprite_dying", "sprite_dead", "sprite_bored"};

    for (size_t sprite = 0; sprite < Sprites.size(); ++sprite)
    {
        fields.push_back(requiredText(Sprites[sprite], 11 + sprite, "A sprite of the game (the donor monster's, as "
            "7m471s): its size sizes the model, and it is drawn when 3D models are off."));
    }

    fields.push_back(integerField("inspect_y_offset", 19, -1000, 1000, "The inspect portrait's vertical offset."));
    fields.push_back(defaultedInteger("inspect_attack_chance", 20, 0, 100, 100, "Percent chance the inspect "
        "portrait plays its attack."));
    fields.push_back(integerField("inspect_fidget_when_moving", 21, 0, 1, "1: the inspect portrait fidgets while "
        "it walks."));
    fields.push_back(defaultedText("hit_material", 22, "Flesh", "What a blow on it sounds like "
        "(melee_hit_materials.txt: Flesh, Bone, Metal, ...)."));
    ContentModTableDescriptor descriptor = numberedTable(spec, fields);
    const std::function<std::optional<ContentModRowIdentity>(const ContentModRow &)> numbered = descriptor.identify;
    descriptor.identify = [numbered](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        std::optional<ContentModRowIdentity> identity = numbered(row);
        const std::string internalName = lowerAscii(cellOf(row, ContentModMonsterInternalNameColumn));

        // Bindings, encounters and the model manifest find a monster by this name.
        if (identity && !internalName.empty())
        {
            identity->lookups.push_back({"monster descriptor", internalName});
        }

        return identity;
    };
    return descriptor;
}

ContentModTableDescriptor monsterDropsModTable()
{
    // monster_death_drops.txt (MonsterTable::loadDeathDropsFromRows): monster, its name, item, the item's name, the
    // chance, a note; one row per monster and item, a monster with several items repeats its number.
    static const std::string KeyPrefix = "engine:monster_drop/";

    ContentModTableDescriptor descriptor;
    descriptor.table = "monster_drops";
    descriptor.sourcePath = "engine/data_tables/monster_death_drops.txt";
    descriptor.sinceApiMinor = 0;
    descriptor.keyForm = KeyPrefix + "<monster>/<item>";
    descriptor.textKind = "monster_drop";
    descriptor.headerRow = 0;
    // Keyed by the monster and the item together, which no one cell holds.
    descriptor.keyColumn = RowNumberKeyColumn;
    descriptor.columnCount = 6;
    descriptor.operations = {ContentModOperation::Append};

    ContentModField monster = integerField("monster", ContentModMonsterDropMonsterColumn, 1, 32767,
        "The monster that drops it: one the mod adds (monster_stats), one of the game or one of a mod it requires.");
    monster.identity = true;
    monster.defaultValue.clear();
    descriptor.fields.push_back(monster);
    descriptor.fields.push_back(textField("monster_name", 1, "The monster's name, for authors; not read."));
    ContentModField item = integerField("item", ContentModMonsterDropItemColumn, 1, 65535,
        "The item it drops: one of the game, of the mod (items) or of a mod it requires.");
    item.identity = true;
    item.defaultValue.clear();
    descriptor.fields.push_back(item);
    descriptor.fields.push_back(textField("item_name", 3, "The item's name, for authors; not read."));
    ContentModField chance = integerField("chance", 4, 1, 100, "Percent chance it drops when the monster dies.");
    chance.required = true;
    descriptor.fields.push_back(chance);
    descriptor.fields.push_back(textField("description", 5, "A note for authors; not shown."));

    descriptor.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string monsterNumber = cellOf(row, ContentModMonsterDropMonsterColumn);
        const std::string itemNumber = cellOf(row, ContentModMonsterDropItemColumn);

        if (!isWholeNumber(monsterNumber) || !isWholeNumber(itemNumber))
        {
            return std::nullopt;
        }

        ContentModRowIdentity identity;
        identity.key = KeyPrefix + std::to_string(std::stoul(monsterNumber)) + "/"
            + std::to_string(std::stoul(itemNumber));
        return identity;
    };
    descriptor.textName = [](const std::string &key)
    {
        return key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : key;
    };
    return descriptor;
}

ContentModTableDescriptor soundsModTable()
{
    // sounds.txt (SoundCatalog): lines starting with '/' are notes; then the clip's name (its file without .wav), the
    // id, the load type, 3D and a comment. A mod's row is a sound of the world scope whose clip is its own
    // assets/audio/<name>.wav (SoundCatalog::appendContentModSounds).
    static const std::string KeyPrefix = "engine:sound/";

    ContentModTableDescriptor descriptor;
    descriptor.table = "sounds";
    descriptor.sourcePath = "engine/data_tables/sounds.txt";
    descriptor.sinceApiMinor = 0;
    descriptor.keyForm = KeyPrefix + "<number>";
    descriptor.textKind = "sound";
    descriptor.headerRow = 0;
    descriptor.keyColumn = ContentModSoundNumberColumn;
    descriptor.columnCount = 5;
    descriptor.operations = {ContentModOperation::Append};
    descriptor.idDomain = "sounds";
    descriptor.idField = "number";

    ContentModField number = integerField("number", ContentModSoundNumberColumn, 1, 65535,
        "The sound's number: fixed, inside the mod's idRanges sounds, from 30000 up (event scripts read a lower number "
        "as an engine sound) and clear of the game's sounds; evt.PlaySound names it.");
    number.identity = true;
    number.defaultValue.clear();
    descriptor.fields.push_back(number);
    descriptor.fields.push_back(requiredText("name", ContentModSoundNameColumn, "Its clip: the mod's "
        "assets/audio/<name>.wav, starting with the mod's id and an underscore (<mod>_bell); lower case letters, "
        "digits and underscores. actor_sounds and other clip-keyed sounds find it by this name."));
    descriptor.fields.push_back(defaultedText("positional", ContentModSoundPositionalColumn, "0", "3D when the "
        "sound comes from where it plays (a monster, a decoration), 0 when it plays flat."));

    descriptor.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string name = cellOf(row, ContentModSoundNameColumn);
        const std::string number = cellOf(row, ContentModSoundNumberColumn);

        if (name.empty() || name.front() == '/' || !isWholeNumber(number))
        {
            return std::nullopt;
        }

        ContentModRowIdentity identity;
        identity.key = KeyPrefix + std::to_string(std::stoul(number));

        // The game's rows of no clip all say "null".
        if (lowerAscii(name) != "null")
        {
            identity.lookups.push_back({"sound name", lowerAscii(name)});
        }

        return identity;
    };
    descriptor.textName = [](const std::string &key)
    {
        return key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : key;
    };
    return descriptor;
}

std::optional<uint32_t> contentModSoundNumber(const std::string &key)
{
    static const std::string KeyPrefix = "engine:sound/";
    const std::string number = key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : std::string();
    return isWholeNumber(number) ? std::optional<uint32_t>(uint32_t(std::stoul(number))) : std::nullopt;
}

ContentModTableDescriptor musicModTable()
{
    // A mod's own table, composed on no rows of the game: the game's tracks are files numbered by their name
    // (Music/<number>.mp3), which no table lists.
    static const std::string KeyPrefix = "engine:music/";

    ContentModTableDescriptor descriptor;
    descriptor.table = "music";
    descriptor.sinceApiMinor = 0;
    descriptor.keyForm = KeyPrefix + "<number>";
    descriptor.textKind = "music";
    descriptor.headerRow = NoHeaderRow;
    descriptor.keyColumn = ContentModMusicNumberColumn;
    descriptor.columnCount = 3;
    descriptor.operations = {ContentModOperation::Append};
    descriptor.idDomain = "music";
    descriptor.idField = "number";

    ContentModField number = integerField("number", ContentModMusicNumberColumn, 100000, 999999,
        "The track's number: fixed, inside the mod's idRanges music, from 100000 up (above every track the game "
        "ships). The map_stats music_track of the mod's own maps names it.");
    number.identity = true;
    number.defaultValue.clear();
    descriptor.fields.push_back(number);
    descriptor.fields.push_back(requiredText("name", ContentModMusicNameColumn, "Its file: the mod's "
        "assets/music/<name>.mp3, starting with the mod's id and an underscore (<mod>_harbour); lower case letters, "
        "digits and underscores."));
    descriptor.fields.push_back(textField("description", 2, "A note for authors; not shown."));

    descriptor.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string number = cellOf(row, ContentModMusicNumberColumn);

        if (!isWholeNumber(number))
        {
            return std::nullopt;
        }

        ContentModRowIdentity identity;
        identity.key = KeyPrefix + std::to_string(std::stoul(number));
        const std::string name = lowerAscii(cellOf(row, ContentModMusicNameColumn));

        if (!name.empty())
        {
            identity.lookups.push_back({"music name", name});
        }

        return identity;
    };
    descriptor.textName = [](const std::string &key)
    {
        return key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : key;
    };
    return descriptor;
}

ContentModTableDescriptor loadingPicturesModTable()
{
    // A mod's own table, composed on no rows of the game, one row per map and picture.
    static const std::string KeyPrefix = "engine:loading_picture/";

    ContentModTableDescriptor descriptor;
    descriptor.table = "loading_pictures";
    descriptor.sinceApiMinor = 0;
    descriptor.keyForm = KeyPrefix + "<map>/<picture>";
    descriptor.textKind = "loading_picture";
    descriptor.headerRow = NoHeaderRow;
    // Keyed by map and picture together, which no one cell holds.
    descriptor.keyColumn = RowNumberKeyColumn;
    descriptor.columnCount = 3;
    descriptor.operations = {ContentModOperation::Append};

    ContentModField map;
    map.name = "map";
    map.column = ContentModLoadingPictureMapColumn;
    map.type = ContentModFieldType::MapFile;
    map.identity = true;
    map.description = "One of the mod's own new maps (maps: kind new), by its file name.";
    descriptor.fields.push_back(map);

    ContentModField picture = requiredText("picture", ContentModLoadingPictureNameColumn, "The loading picture: an "
        "icon of the mod by its name without extension (assets/icons_x2/<picture>.png, cooked by tools/cook_mod.py), "
        "starting with the mod's id and an underscore. A map with several shows one of them at random.");
    picture.identity = true;
    descriptor.fields.push_back(picture);
    descriptor.fields.push_back(textField("description", 2, "A note for authors; not shown."));

    descriptor.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string map = lowerAscii(cellOf(row, ContentModLoadingPictureMapColumn));
        const std::string picture = lowerAscii(cellOf(row, ContentModLoadingPictureNameColumn));

        if (map.empty() || picture.empty())
        {
            return std::nullopt;
        }

        ContentModRowIdentity identity;
        identity.key = KeyPrefix + map + "/" + picture;
        return identity;
    };
    descriptor.textName = [](const std::string &key)
    {
        return key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : key;
    };
    return descriptor;
}

ContentModTableDescriptor decorationsModTable()
{
    // decoration_data.txt (DecorationTable::loadRows): a title row, the header, then number, internal name, hint,
    // type, radius, height, light radius and colour, sound, flags, sprite, comments, map aliases. A map entity places
    // a decoration as decoration_list_id = number - 1, or by its internal name.
    NumberedTable spec{"decorations", "engine/data_tables/decoration_data.txt", "decoration", 1, 15, "decorations",
        65535, "The decoration's number: fixed, inside the mod's idRanges decorations and past the engine table's last "
        "row; a map entity places it as decoration_list_id = number - 1."};
    spec.operations = {ContentModOperation::Append};
    std::vector<ContentModField> fields = {
        requiredText("name", ContentModDecorationNameColumn, "Its internal name, by which maps, map additions and "
            "model bindings name it: the mod's id and an underscore first (<mod>_altar)."),
        displayText("hint", 2, false, "What the player reads when pointing at it; nothing when left out."),
        integerField("type", 3, 0, 0, "Always 0, as every row of the game; may be left out."),
        defaultedInteger("radius", 4, 0, 32767, 32, "Its collision radius; 0 walks through it."),
        defaultedInteger("height", 5, 0, 65535, 64, "Its collision height."),
        integerField("light_radius", 6, 0, 32767, "How far it lights; 0 gives no light."),
        integerField("light_red", 7, 0, 255, "Its light's red, 0-255."),
        integerField("light_green", 8, 0, 255, "Its light's green, 0-255."),
        integerField("light_blue", 9, 0, 255, "Its light's blue, 0-255."),
        integerField("sound", 10, 0, 32767, "A sound of the game it plays where it stands; 0 none."),
        defaultedText("flags", 11, "0", "0, or flags joined by commas, from: MoveThrough, DontDraw, FlickerSlow, "
            "FlickerAverage, FlickerFast, Marker, SlowLoop, EmitFire, EmitSmoke, SoundOnDawn, SoundOnDusk."),
        [] {
            ContentModField sprite = integerField("sprite", ContentModDecorationSpriteColumn, 1, 65535, "Its sprite: "
                "a number inside the mod's idRanges sprites, for this decoration alone. The game gives it a "
                "placeholder frame; the mod's decoration_models binding draws the decoration as its model.");
            sprite.required = true;
            sprite.defaultValue.clear();
            return sprite;
        }(),
        textField("notes", 13, "A note for authors; not read."),
    };
    ContentModTableDescriptor descriptor = numberedTable(spec, fields);
    const std::function<std::optional<ContentModRowIdentity>(const ContentModRow &)> numbered = descriptor.identify;
    descriptor.identify = [numbered](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        std::optional<ContentModRowIdentity> identity = numbered(row);
        const std::string name = lowerAscii(cellOf(row, ContentModDecorationNameColumn));

        // Maps, additions, events (SetSprite) and model bindings find a decoration by this name.
        if (identity && !name.empty())
        {
            identity->lookups.push_back({"decoration name", name});
        }

        return identity;
    };
    return descriptor;
}

ContentModTableDescriptor characterDataModTable()
{
    // character_data.txt (CharacterDollTable::loadCharacterRows): the header, then number, paperdoll type, class,
    // voice, sex, offered at the start, body offset, background, the doll's layers (body, head, three left hands, the
    // right hand's fingers, two cells no reader uses, two right hands), the portrait frames' prefix, two default
    // attacks, the NPC picture, the race, notes and the world.
    NumberedTable spec{"character_data", "engine/data_tables/character_data.txt", "character", 0,
        ContentModCharacterColumnCount, "characters", 65535,
        "The portrait's number: fixed, inside the mod's idRanges characters, clear of the game's rows (1-89, 5001-5024, "
        "9001-9059); a roster row's picture is this number minus one."};
    const auto layer = [](const std::string &name, size_t column, const std::string &description)
    {
        return requiredText(name, column, description + " An icon of the game (the doll's own layer, as 7pc07bod) or "
            "the mod's own <mod>_... icon.");
    };
    std::vector<ContentModField> fields = {
        [] {
            ContentModField field = integerField("doll_type", ContentModCharacterDollTypeColumn, 0, 5, "The body "
                "layout, which every worn item is fitted to: 0 human male, 1 human female, 2 minotaur, 3 troll, 4 "
                "dwarf, 5 dragon. Take the doll type of the row whose layers it reuses.");
            field.required = true;
            return field;
        }(),
        integerField("class", 2, 0, 1000, "The class the portrait picker suggests (class number)."),
        [] {
            ContentModField field = integerField("voice", ContentModCharacterVoiceColumn, 0, 1000, "Its voice set "
                "(character_voices.txt), as the row whose face it resembles: 52 for 7pc07.");
            field.required = true;
            return field;
        }(),
        [] {
            ContentModField field = integerField("sex", 4, 0, 1, "0 male, 1 female.");
            field.required = true;
            return field;
        }(),
        defaultedText("available_at_start", ContentModCharacterAvailableColumn, "-", "x: party creation offers the "
            "portrait; -: only a recruit wears it."),
        integerField("body_x", 6, -1000, 1000, "The body's x on the doll canvas: the donor row's."),
        integerField("body_y", 7, -1000, 1000, "The body's y on the doll canvas: the donor row's."),
        layer("background", ContentModCharacterBackgroundColumn, "The character screen's background behind the doll."),
        layer("body", ContentModCharacterBodyColumn, "The doll's body layer."),
        defaultedText("head", ContentModCharacterHeadColumn, "none", "A separate head layer, or none (most rows)."),
        layer("left_hand_closed", 11, "The left hand holding a weapon."),
        layer("left_hand_hold", 12, "The left hand holding a shield or a second weapon."),
        layer("left_hand_open", 13, "The empty left hand."),
        layer("right_hand_fingers", 14, "The right hand's fingers over a held weapon."),
        layer("right_hand_open", 17, "The empty right hand."),
        layer("right_hand_hold", 18, "The right hand holding a weapon."),
        requiredText("face_prefix", ContentModCharacterFacePrefixColumn, "Its portrait frames' prefix: the mod's own "
            "<mod>_<name>, whose frames <prefix>01.png ... <prefix>56.png (118 x 158, transparent) are in the mod's "
            "assets/icons_x2/ (frame 01 at least: a missing frame shows frame 01), or a game row's prefix (7pc07-)."),
        integerField("melee_attack", 20, 0, 1000, "The default melee attack (the game's rows: 0)."),
        integerField("ranged_attack", 21, 0, 1000, "The default ranged attack (the game's rows: 0)."),
        integerField("npc_picture", 22, 0, 100000, "The NPC portrait it shows where the game draws NPC pictures (the "
            "Adventurer's Inn); 0 none."),
        integerField("race", 23, 0, 100, "Its race: 0 human, 7 elf, 8 goblin, 9 dwarf, 10 undead, ... as the game's "
            "rows."),
        textField("notes", 24, "A note for authors; not read."),
        [] {
            ContentModField field;
            field.name = "world";
            field.column = ContentModCharacterWorldColumn;
            field.type = ContentModFieldType::WorldId;
            field.clearable = true;
            field.description = "The world whose portrait list shows it at party creation (mm6, mm7, mm8); without one "
                "it is in the Custom list.";
            return field;
        }(),
    };
    // Several of the game's rows share a face (the undead 73 and 74 wear 60's and 61's), so the prefix is no lookup.
    return numberedTable(spec, fields);
}

namespace
{
// The skills of roster.txt in their column order, two cells each (mastery B/E/M/G, then the level) from column 22.
constexpr std::array<const char *, 39> RosterSkills = {"staff", "sword", "dagger", "axe", "spear", "bow", "mace",
    "blaster", "shield", "leather", "chain", "plate", "fire", "air", "water", "earth", "spirit", "mind", "body", "light",
    "dark", "dark_elf", "vampire", "dragon", "identify_item", "merchant", "repair", "body_building", "meditation",
    "perception", "regeneration", "disarm_trap", "dodging", "unarmed", "identify_monster", "armsmaster", "stealing",
    "alchemy", "learning"};
// The magic schools whose known spell counts follow, from column 100.
constexpr std::array<const char *, 12> RosterSpellSchools = {"fire", "air", "water", "earth", "spirit", "mind", "body",
    "light", "dark", "dark_elf", "vampire", "dragon"};
// The skills newer than MM8's, two cells each from ContentModRosterFirstOptionalColumn, then the spell counts of the
// newer schools whose spells are learned one by one, as roster.txt's header names them. Fury, Runes and Summoning know
// theirs from the mastery.
constexpr std::array<const char *, 18> RosterOptionalSkills = {"arcane", "summoning", "fury", "runes", "throwing",
    "energy_guns", "energy_blades", "shield_tech", "hacking", "cover", "mana_shield", "enlightenment", "retaliation",
    "implants", "hellfire", "void", "brood", "dominion"};
constexpr std::array<const char *, 5> RosterOptionalSpellSchools = {"arcane", "hellfire", "void", "brood", "dominion"};
static_assert(ContentModRosterFirstOptionalColumn + RosterOptionalSkills.size() * 2 + RosterOptionalSpellSchools.size()
    == ContentModRosterColumnCount);
}

ContentModTableDescriptor rosterModTable()
{
    // roster.txt (RosterTable::loadFromRows): a title row, the header, then number, name, class, birth year, picture,
    // voice, experience, level, seven stats, six resistances, skill points, 39 skills of two cells, twelve spell counts,
    // the QBit that sends the adventurer to the Adventurer's Inn, ten items, the blurb, an end mark, the optional
    // columns.
    NumberedTable spec{"roster", "engine/data_tables/roster.txt", "roster", 1, ContentModRosterColumnCount, "roster",
        65535, "The adventurer's number: fixed, inside the mod's idRanges roster, clear of the game's (1-50, Xeen "
        "401-499). A hand-in's recruit names it; the party keeps it while the adventurer travels with it."};
    std::vector<ContentModField> fields = {
        displayText("name", 1, true, "The adventurer's name."),
        requiredText("class", ContentModRosterClassColumn, "The class, by its name in the game's class table (Archer, "
            "Ranger, Cleric, ...)."),
        defaultedInteger("birth_year", 3, 0, 100000, 1150, "The year of birth; the age follows from the calendar."),
        [] {
            ContentModField field = integerField("picture", ContentModRosterPictureColumn, 0, 65534, "Its portrait: a "
                "character_data row's number minus one (character 7001: picture 7000), of the mod, of a mod it requires "
                "or of the game. The row gives the face frames, the doll and the voice.");
            field.required = true;
            return field;
        }(),
        integerField("voice", ContentModRosterVoiceColumn, 0, 1000, "Its voice set; the character_data row's when the "
            "same."),
        integerField("experience", 6, 0, 100000000, "Its experience."),
        defaultedInteger("level", 7, 1, 200, 1, "Its level."),
    };
    const std::array<std::pair<const char *, size_t>, 14> Numbers = {{{"might", 8}, {"intellect", 9},
        {"personality", 10}, {"endurance", 11}, {"speed", 12}, {"accuracy", 13}, {"luck", 14}, {"fire_resistance", 15},
        {"air_resistance", 16}, {"water_resistance", 17}, {"earth_resistance", 18}, {"mind_resistance", 19},
        {"body_resistance", 20}, {"skill_points", 21}}};

    for (const auto &[pName, column] : Numbers)
    {
        fields.push_back(integerField(pName, column, 0, 1000, std::string("Its ") + pName + "."));
    }

    for (size_t skill = 0; skill < RosterSkills.size(); ++skill)
    {
        const std::string name = RosterSkills[skill];
        const size_t column = ContentModRosterFirstSkillColumn + skill * 2;
        ContentModField mastery = textField(name + "_mastery", column, "B, E, M or G: its mastery of " + name + " "
            "(with " + name + "_level).");
        fields.push_back(mastery);
        fields.push_back(integerField(name + "_level", column + 1, 0, 100, "Its level of " + name + "; 0 unlearned."));
    }

    for (size_t school = 0; school < RosterSpellSchools.size(); ++school)
    {
        fields.push_back(integerField(std::string(RosterSpellSchools[school]) + "_spells", 100 + school, 0, 11,
            std::string("How many spells of the ") + RosterSpellSchools[school] + " school it knows, first ones "
            "first."));
    }

    fields.push_back(integerField("unlock_qbit", ContentModRosterUnlockQBitColumn, 0, 999999, "A QBit of the mod's "
        "own: once set, the adventurer waits at the Adventurer's Inn (the game's way); 0 when only a recruit brings "
        "it."));

    for (size_t item = 0; item < 10; ++item)
    {
        fields.push_back(integerField("item" + std::to_string(item + 1), ContentModRosterFirstItemColumn + item, 0,
            6999, "An item it carries: a game item number below 1000, plus 1000 per enchantment level (1-6); 0 none."));
    }

    fields.push_back(displayText("blurb", 123, false, "What the Adventurer's Inn says about it."));
    // The optional columns came with API 1.3; an older game refuses them.
    const size_t firstOptionalField = fields.size();

    for (size_t skill = 0; skill < RosterOptionalSkills.size(); ++skill)
    {
        const std::string name = RosterOptionalSkills[skill];
        const size_t column = ContentModRosterFirstOptionalColumn + skill * 2;
        fields.push_back(textField(name + "_mastery", column, "B, E, M or G: its mastery of " + name + " (with " + name
            + "_level)."));
        fields.push_back(integerField(name + "_level", column + 1, 0, 100, "Its level of " + name + "; 0 unlearned."));
    }

    for (size_t school = 0; school < RosterOptionalSpellSchools.size(); ++school)
    {
        const std::string name = RosterOptionalSpellSchools[school];
        fields.push_back(integerField(name + "_spells", ContentModRosterFirstOptionalColumn
            + RosterOptionalSkills.size() * 2 + school, 0, 11, "How many spells of the " + name
            + " school it knows, first ones first."));
    }

    for (size_t field = firstOptionalField; field < fields.size(); ++field)
    {
        fields[field].sinceApiMinor = 3;
    }

    return numberedTable(spec, fields);
}

const std::vector<std::string> &contentModDecorationFlags()
{
    // The words DecorationTable::loadRows reads in a row's Flags cell.
    static const std::vector<std::string> Flags = {"MoveThrough", "DontDraw", "FlickerSlow", "FlickerAverage",
        "FlickerFast", "Marker", "SlowLoop", "EmitFire", "EmitSmoke", "SoundOnDawn", "SoundOnDusk"};
    return Flags;
}

std::optional<uint32_t> contentModDecorationNumber(const std::string &key)
{
    static const std::string KeyPrefix = "engine:decoration/";
    const std::string number = key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : std::string();
    return isWholeNumber(number) ? std::optional<uint32_t>(uint32_t(std::stoul(number))) : std::nullopt;
}

std::optional<std::pair<uint32_t, uint32_t>> contentModMonsterDropKey(const std::string &key)
{
    static const std::string KeyPrefix = "engine:monster_drop/";
    const size_t slash = key.find('/', KeyPrefix.size());

    if (!key.starts_with(KeyPrefix) || slash == std::string::npos)
    {
        return std::nullopt;
    }

    const std::string monster = key.substr(KeyPrefix.size(), slash - KeyPrefix.size());
    const std::string item = key.substr(slash + 1);

    if (!isWholeNumber(monster) || !isWholeNumber(item))
    {
        return std::nullopt;
    }

    return std::pair<uint32_t, uint32_t>{uint32_t(std::stoul(monster)), uint32_t(std::stoul(item))};
}

std::optional<uint32_t> contentModCharacterNumber(const std::string &key)
{
    static const std::string KeyPrefix = "engine:character/";
    const std::string number = key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : std::string();
    return isWholeNumber(number) ? std::optional<uint32_t>(uint32_t(std::stoul(number))) : std::nullopt;
}

std::optional<uint32_t> contentModRosterNumber(const std::string &key)
{
    static const std::string KeyPrefix = "engine:roster/";
    const std::string number = key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : std::string();
    return isWholeNumber(number) ? std::optional<uint32_t>(uint32_t(std::stoul(number))) : std::nullopt;
}

std::optional<uint32_t> contentModMonsterNumber(const std::string &key)
{
    static const std::string KeyPrefix = "engine:monster/";
    const std::string number = key.starts_with(KeyPrefix) ? key.substr(KeyPrefix.size()) : std::string();
    return isWholeNumber(number) ? std::optional<uint32_t>(uint32_t(std::stoul(number))) : std::nullopt;
}

namespace
{
// Additional engine tables. Rows keyed by an existing item, house or map refer to that record, and
// do not claim its number a second time.
ContentModField choice(ContentModField field, std::vector<std::string> values)
{
    field.choices = std::move(values);
    return field;
}

ContentModTableDescriptor mapFileTable(const std::string &table, size_t columns)
{
    ContentModTableDescriptor result;
    result.table = table;
    result.sourcePath = "engine/data_tables/" + table + ".txt";
    result.operations = {ContentModOperation::Append, ContentModOperation::Patch};
    result.columnCount = columns;
    const std::string prefix = "engine:" + table + "/";
    result.keyForm = prefix + "<map file>";
    ContentModField map = requiredText("map", 0, "Destination or source map file, including its extension.");
    map.type = ContentModFieldType::MapFile;
    map.identity = true;
    result.fields = {map};
    result.identify = [prefix](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string file = lowerAscii(cellOf(row, 0));
        if (!file.ends_with(".odm") && !file.ends_with(".blv"))
        {
            return std::nullopt;
        }
        return ContentModRowIdentity{prefix + file, {}};
    };
    return result;
}

void addJournalAndTravelTables(std::vector<ContentModTableDescriptor> &tables)
{
    tables.push_back(numberedTable({"awards", "engine/data_tables/english/awards.txt", "award", 0, 4,
        "awards", 65535, "Award bit."}, {paragraphField("text", 1, "Award text."),
        integerField("sort", 2, -32768, 32767, "Display priority.")}));
    tables.push_back(numberedTable({"autonotes", "engine/data_tables/english/autonote.txt", "autonote", 0, 4,
        "autonotes", 65535, "Autonote bit."}, {paragraphField("text", 1, "Journal text."),
        choice(defaultedText("category", 2, "Misc", "Journal tab. Stat is fountains, Teacher is trainers."),
            {"Misc", "Potion", "Stat", "Obelisk", "Seer", "Teacher"})}));
    tables.push_back(numberedTable({"scrolls", "engine/data_tables/english/scroll.txt", "scroll", 0, 4,
        "", 65535, "Readable item number."}, {paragraphField("text", 1, "Message on the scroll.")}));
    ContentModField again = paragraphField("again", 2, "Greeting after the first visit.");
    again.required = false;
    again.clearable = true;
    tables.push_back(numberedTable({"npc_greetings", "engine/data_tables/npc_greet.txt", "npc_greeting", 0, 5,
        "npc_greetings", 65535, "Greeting number used by npcs.greeting."},
        {paragraphField("first", 1, "First greeting."), again}));
    tables.push_back(numberedTable({"transitions", "engine/data_tables/english/trans.txt", "transition", 0, 3,
        "transitions", 65535, "Entrance text number."}, {paragraphField("text", 1, "Transition description.")}));
    ContentModTableDescriptor transitions = mapFileTable("transition_map_texts", 3);
    transitions.fields.push_back(requiredInteger("transition", 1, 1, 65535, "Transition text number."));
    tables.push_back(std::move(transitions));

    ContentModTableDescriptor exits = mapFileTable("house_exits", 19);
    exits.headerRow = 3;
    for (size_t i = 0; i < 18; ++i)
    {
        const std::string name = std::string(1, "xyz"[i % 3]) + "_" + std::to_string(1 + i / 3);
        ContentModField point = integerField(name, i + 1, -1000000, 1000000, "Arrival coordinate.");
        point.required = i < 3;
        point.defaultValue.clear();
        exits.fields.push_back(point);
    }
    tables.push_back(std::move(exits));

    ContentModTableDescriptor travel = mapFileTable("outdoor_travels", 19);
    size_t column = 1;
    for (const std::string side : {"up", "down", "left", "right"})
    {
        ContentModField destination = textField(side + "_map", column++, "Outdoor destination file.");
        destination.type = ContentModFieldType::MapFile;
        travel.fields.push_back(destination);
        travel.fields.push_back(choice(textField(side + "_side", column++, "Arrival edge."),
            {"up", "down", "left", "right"}));
        travel.fields.push_back(integerField(side + "_days", column++, 0, 365, "Days on the road."));
    }
    travel.fields.push_back(choice(textField("straight", 13, "Keep the party's lateral position."), {"x"}));
    tables.push_back(std::move(travel));
}

void addEquipmentTables(std::vector<ContentModTableDescriptor> &tables)
{
    std::vector<ContentModField> weights;
    for (size_t i = 1; i <= 6; ++i)
    {
        weights.push_back(integerField("level_" + std::to_string(i), i + 1, 0, 10000, "Treasure weight."));
    }
    tables.push_back(numberedTable({"random_items", "engine/data_tables/random_items.txt", "random_item",
        2, 8, "", 65535, "Item number."}, weights));

    for (const std::string table : {"item_visuals", "item_placements", "complex_item_pictures",
             "complex_item_picture_offsets"})
    {
        const bool placement = table == "item_placements";
        const bool inventory = table == "item_visuals";
        const bool offsets = table == "complex_item_picture_offsets";
        const std::string source = placement ? "item_visuals" : table;
        const std::string prefix = "engine:" + table + "/";
        ContentModTableDescriptor d;
        d.table = table;
        d.sourcePath = "engine/data_tables/" + source + ".txt";
        d.operations = {ContentModOperation::Append, ContentModOperation::Patch};
        d.keyForm = prefix + "<item>" + (placement ? "/<doll>/<slot>" : offsets ? "/<portrait>" : "");
        d.columnCount = placement || inventory ? 10 : offsets ? 4 : 16;
        d.keyColumn = 1;
        d.headerRow = placement || inventory ? 2 : offsets ? 0 : 1;
        d.fields = {requiredInteger("item", 1, 1, 65535, "Item number.")};
        d.fields.front().identity = true;
        if (placement)
        {
            d.fields.push_back(requiredInteger("doll", 2, 0, 5, "Doll type."));
            d.fields.push_back(choice(requiredText("slot", 3, "Equipment slot."),
                {"OffHand", "MainHand", "Bow", "Armor", "Helm", "Belt", "Cloak", "Gauntlets",
                    "Boots", "Amulet", "Ring1", "Ring2", "Ring3", "Ring4", "Ring5", "Ring6"}));
            d.fields[1].identity = d.fields[2].identity = true;
        }
        if (offsets)
        {
            d.fields.push_back(requiredInteger("portrait", 0, 0, 65535, "Character portrait number."));
            d.fields.back().identity = true;
        }
        if (inventory)
        {
            d.fields.push_back(requiredInteger("cells_x", 6, 1, 14, "Inventory width."));
            d.fields.push_back(requiredInteger("cells_y", 7, 1, 9, "Inventory height."));
            for (const std::string name : {"inventory_scale", "jewelry_scale"})
            {
                ContentModField scale = defaultedText(name, d.fields.size() + 5, "1", "Draw scale in (0, 1].");
                scale.type = ContentModFieldType::Scale;
                d.fields.push_back(scale);
            }
        }
        else
        {
            const size_t first = offsets ? 2 : 4;
            for (size_t i = 0; i < (placement || offsets ? 2u : 12u); ++i)
            {
                std::string name = i % 2 ? "y" : "x";
                if (!placement && !offsets)
                {
                    name += "_" + std::to_string(i / 2);
                }
                d.fields.push_back(integerField(name, first + i, -4096, 4096, "Logical pixels."));
            }
        }
        const std::string kind = inventory ? "inventory" : placement ? "placement" : "";
        d.completeAddedRow = [kind, offsets](ContentModRow &row, const std::string &)
        {
            if (!offsets)
            {
                row[0] = kind.empty() ? row[1] : kind;
            }
        };
        d.identify = [prefix, kind, offsets, placement](const ContentModRow &row)
            -> std::optional<ContentModRowIdentity>
        {
            const std::string item = cellOf(row, 1);
            const std::string first = cellOf(row, 0);
            if (!isWholeNumber(item) || (kind.empty() ? !isWholeNumber(first) : first != kind))
            {
                return std::nullopt;
            }
            std::string key = prefix + std::to_string(std::stoul(item));
            if (placement)
            {
                key += "/" + cellOf(row, 2) + "/" + lowerAscii(cellOf(row, 3));
            }
            if (offsets)
            {
                key += "/" + first;
            }
            return ContentModRowIdentity{key, {}};
        };
        tables.push_back(std::move(d));
    }
}

void addHouseAndObjectTables(std::vector<ContentModTableDescriptor> &tables)
{
    tables.push_back(numberedTable({"house_movies", "engine/data_tables/house_movies.txt", "house_movie", 0, 5,
        "house_movies", 65535, "Movie number."}, {requiredText("video", 1, "House video stem.")}));
    tables.push_back(numberedTable({"house_animations", "engine/data_tables/house_animations.txt", "house_animation",
        0, 10, "", 65535, "House number."}, {integerField("movie", 1, 0, 65535, "Movie number."),
        displayText("name", 2, false, "Building name."), textField("video", 4, "Video stem, overrides movie."),
        textField("enter_sound", 5, "Sound name."), integerField("room_sound", 6, 0, 65535, "Room sound."),
        integerField("sound_base", 7, 0, 65535, "Voice base."),
        integerField("portrait", 8, 0, 100000, "Proprietor portrait.")}));

    ContentModTableDescriptor objects = numberedTable({"object_list", "engine/data_tables/object_list.txt",
        "object", 0, 13, "objects", 32767, "Object number."}, {requiredText("name", 0, "Object name."),
        requiredText("sprite", 1, "Sprite name."), integerField("radius", 3, 0, 32767, "Collision radius."),
        integerField("height", 4, 0, 32767, "Collision height."),
        integerField("lifetime", 5, 0, 32767, "Lifetime in ticks."),
        integerField("speed", 6, 0, 32767, "Initial speed."),
        integerField("sprite_id", 7, 0, 65535, "Sprite number."),
        integerField("trail_color", 8, 0, 4294967295, "Packed trail colour."),
        integerField("red", 9, 0, 255, "Red."), integerField("green", 10, 0, 255, "Green."),
        integerField("blue", 11, 0, 255, "Blue."), defaultedText("flags", 12, "0", "Object flags.")});
    objects.fields.front().column = objects.keyColumn = 2;
    objects.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string id = cellOf(row, 2);
        if (!isWholeNumber(id) || id == "0")
        {
            return std::nullopt;
        }
        return ContentModRowIdentity{"engine:object/" + std::to_string(std::stoul(id)), {}};
    };
    tables.push_back(std::move(objects));

    ContentModTableDescriptor missiles;
    missiles.table = "monster_projectiles";
    missiles.sourcePath = "engine/data_tables/monster_projectiles.txt";
    missiles.keyForm = "engine:monster_projectile/<lowercase token>";
    missiles.columnCount = 3;
    missiles.operations = {ContentModOperation::Append, ContentModOperation::Patch};
    missiles.fields = {requiredText("token", 0, "Missile name."),
        requiredInteger("object", 1, 1, 32767, "Flying object."),
        integerField("impact_object", 2, 0, 32767, "Impact object.")};
    missiles.fields.front().identity = true;
    missiles.identify = [](const ContentModRow &row) -> std::optional<ContentModRowIdentity>
    {
        const std::string token = lowerAscii(cellOf(row, 0));
        if (token.find_first_not_of("-0123456789") == std::string::npos || !isWholeNumber(cellOf(row, 1)))
        {
            return std::nullopt;
        }
        return ContentModRowIdentity{"engine:monster_projectile/" + token, {}};
    };
    tables.push_back(std::move(missiles));
}

ContentModTableDescriptor characterVoicesModTable()
{
    // One logical record per voice column. Blank and unused reaction rows retain their positions.
    constexpr const char *Rows[] = {
        "", "Disarmed", "Disarmed", "Closed1", "Closed2", "FailedDisarm1", "FailedDisarm2", "ChooseMe1",
        "ChooseMe2", "BadItem1", "BadItem2", "GoodItem1", "GoodItem2", "CantIdent1", "CantIdent2", "Repaired1",
        "Repaired2", "CantRep1", "CantRep2", "WeakMonster1", "WeakMonster2", "BigMonster1", "BigMonster2",
        "CantIdMon1", "CantIdMon2", "QuickSpell1", "QuickSpell2", "Hungry1", "Hungry2", "SoftInjure1",
        "SoftInjure1", "HardInjured1", "HardInjured2", "Dying1", "Dying2", "Drunk1", "Drunk2", "Insane1",
        "Insane2", "Poison1", "Poison2", "Cursed1", "Cursed2", "Fall1", "Fall2", "CantRestHere1",
        "CantRestHere2", "NeedMoreGold1", "NeedMoreGold2", "InventoryFull1", "InventoryFull2", "PotionMixed1",
        "PotionMixed2", "FailMixing1", "FailMixing2", "NeedAKey1", "NeedAKey2", "LearnSpell1", "LearnSpell2",
        "CantLearn1", "CantLearn2", "CantEquip1", "CantEquip2", "Hello1", "Hello2", "Hello3", "Hello4",
        "Hello5", "Hello6", "", "", "", "", "Win!1", "Win!2", "Heh1", "Heh2", "LastStanding1", "LastStanding2",
        "Leave1", "Leave2", "Enter1", "Enter2", "Yes1", "Yes2", "Thanks1", "Thanks2", "Indignant", "Indignant",
        "", "", "", "", "Move!1", "Move!2", "", "", "", "", "", "", "", "Disarmed", "Closed2", "FailedDisarm2",
        "ChooseMe2", "BadItem2", "GoodItem2", "CantIdent2", "Repaired2", "CantRep2", "WeakMonster2",
        "BigMonster2", "CantIdMon2", "QuickSpell2", "SoftInjure1", "SoftInjure1", "SoftInjure1", "SoftInjure1",
        "HardInjured2", "CantRestHere2", "NeedMoreGold2", "NeedAKey2", "LearnSpell2", "CantLearn2",
        "CantEquip2", "Win!2", "Heh2", "Enter2", "Yes2", "Indignant", "Move!2", "Name", "World", "", "Man",
        "Woman", "Dragon", "Undead Man", "Undead Woman", "Undead Dragon", "", ""
    };
    std::vector<ContentModField> fields;
    std::unordered_map<std::string, size_t> occurrences;
    for (size_t i = 1; i < std::size(Rows); ++i)
    {
        const std::string cue = Rows[i];
        if (cue.empty())
        {
            continue;
        }
        std::string name = lowerAscii(cue);
        std::replace(name.begin(), name.end(), ' ', '_');
        std::erase(name, '!');
        const size_t occurrence = ++occurrences[name];
        if (occurrence > 1)
        {
            name += "_" + std::to_string(occurrence);
        }
        if (cue == "Name")
        {
            fields.push_back(displayText(name, i, true, "Voice name."));
        }
        else if (cue == "World")
        {
            fields.push_back(textField(name, i, "World for the voice picker."));
        }
        else if (cue == "Man" || cue == "Woman" || cue == "Dragon" || cue.starts_with("Undead "))
        {
            fields.push_back(choice(textField(name, i, "Eligible for " + cue + "."), {"x"}));
        }
        else
        {
            fields.push_back(integerField(name, i, 0, 65535, "Sound number for " + cue + "."));
        }
    }
    ContentModTableDescriptor d = numberedTable({"character_voices", "engine/data_tables/character_voices.txt",
        "voice", 0, std::size(Rows), "voices", 1000, "Voice set number."}, fields);
    d.columnHeaders.assign(std::begin(Rows), std::end(Rows));
    return d;
}

const std::vector<ContentModTableDescriptor> &contentModTables()
{
    static const std::vector<ContentModTableDescriptor> Tables = []
    {
        std::vector<ContentModTableDescriptor> tables = {mapStatsModTable(), placedMonsterNamesModTable(),
            questsModTable(), npcsModTable(), npcTopicsModTable(), npcTextsModTable(), housesModTable(),
            itemsModTable(), transportLocationsModTable(), transportRoutesModTable("boat_routes", "boat"),
            transportRoutesModTable("stable_routes", "stable"), bolsterMapsModTable(), handInsModTable(),
            itemEffectsModTable(), itemSetsModTable(), spellsModTable(), killCreditsModTable(),
            monsterStatsModTable(), monsterDescriptorsModTable(),
            monsterDropsModTable(), soundsModTable(), decorationsModTable(), characterDataModTable(),
            rosterModTable(), musicModTable(), loadingPicturesModTable(), mapNavigationModTable()};
        addJournalAndTravelTables(tables);
        addEquipmentTables(tables);
        addHouseAndObjectTables(tables);
        tables.push_back(characterVoicesModTable());

        for (const ContentModHouseRuleSection &section : ContentModHouseRuleSections)
        {
            if (section.kind != ContentModHouseRuleKind::Routes)
            {
                tables.push_back(houseRulesModTable(section.table));
            }
        }

        return tables;
    }();

    return Tables;
}
}

const ContentModTableDescriptor *findContentModTable(const std::string &table)
{
    for (const ContentModTableDescriptor &descriptor : contentModTables())
    {
        if (descriptor.table == table)
        {
            return &descriptor;
        }
    }

    return nullptr;
}

std::vector<std::string> contentModTableNames()
{
    std::vector<std::string> names;
    names.reserve(contentModTables().size());

    for (const ContentModTableDescriptor &descriptor : contentModTables())
    {
        names.push_back(descriptor.table);
    }

    return names;
}

const ContentModTableDescriptor *findContentModTableOfWorldFile(const std::string &contributionPath)
{
    const auto fileName = [](const std::string &path)
    {
        std::string name = path.substr(path.rfind('/') == std::string::npos ? 0 : path.rfind('/') + 1);
        std::transform(name.begin(), name.end(), name.begin(),
            [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
        return name;
    };
    const std::string wanted = fileName(contributionPath);

    for (const std::string &table : contentModTableNames())
    {
        const ContentModTableDescriptor *pDescriptor = findContentModTable(table);

        if (pDescriptor != nullptr && !pDescriptor->idDomain.empty() && !pDescriptor->sourcePath.empty()
            && fileName(pDescriptor->sourcePath) == wanted)
        {
            return pDescriptor;
        }
    }

    return nullptr;
}

namespace
{
// Why one of the item records' content_flags is no flag the game reads, or empty.
std::string contentFlagsProblem(const ContentModManifest &manifest, const ContentModTableEntry &entry)
{
    std::vector<ContentModRecord> records;
    std::string error;

    // A file that does not parse is the composition's to report, with its line.
    if (!parseContentModRecords(entry.text, entry.operation, manifest.id, entry.path, records, error))
    {
        return {};
    }

    const std::vector<std::string> &known = contentModItemContentFlags();

    for (const ContentModRecord &record : records)
    {
        for (const ContentModFieldValue &value : record.values)
        {
            if (value.field != "content_flags" || value.value.starts_with(ContentModListMark))
            {
                continue;
            }

            size_t begin = 0;

            while (begin <= value.value.size())
            {
                const size_t bar = std::min(value.value.find('|', begin), value.value.size());
                const std::string flag = trimmed(value.value.substr(begin, bar - begin));
                begin = bar + 1;

                if (flag.empty() || std::find(known.begin(), known.end(), flag) != known.end())
                {
                    continue;
                }

                std::string list;

                for (const std::string &name : known)
                {
                    list += (list.empty() ? "" : ", ") + name;
                }

                return "table 'items' " + entry.path + ":" + std::to_string(value.line) + ": content_flags '" + flag
                    + "' is no flag this game reads (" + list + ")";
            }
        }
    }

    return {};
}

// Why one of the monster_stats records' fly, move or ai_type is no word the monster table reads, or empty: the table
// would read any other word as its default (MonsterTable::loadStatsFromRows) and the monster would act unlike its row.
std::string monsterWordsProblem(const ContentModManifest &manifest, const ContentModTableEntry &entry)
{
    std::vector<ContentModRecord> records;
    std::string error;

    if (!parseContentModRecords(entry.text, entry.operation, manifest.id, entry.path, records, error))
    {
        return {};
    }

    const std::array<std::pair<const char *, std::vector<std::string>>, 3> Words = {{
        {"fly", {"Y", "N"}},
        {"move", {"Short", "Med", "Long", "Global", "Free", "Stationary"}},
        {"ai_type", {"Suicide", "Wimp", "Normal", "Aggress"}},
    }};

    for (const ContentModRecord &record : records)
    {
        for (const ContentModFieldValue &value : record.values)
        {
            for (const auto &[pField, words] : Words)
            {
                const std::string word = lowerAscii(trimmed(value.value));

                if (value.field != pField || std::any_of(words.begin(), words.end(),
                        [&word](const std::string &known) { return lowerAscii(known) == word; }))
                {
                    continue;
                }

                std::string list;

                for (const std::string &known : words)
                {
                    list += (list.empty() ? "" : ", ") + known;
                }

                return "table 'monster_stats' " + entry.path + ":" + std::to_string(value.line) + ": " + pField + " '"
                    + value.value + "' is none of " + list;
            }
        }
    }

    return {};
}

// Why one of the roster or character_data records gives a word its table does not read, or empty: a skill's mastery
// other than B, E, M and G would leave the skill unlearned, a portrait offered at the start other than x or - would not
// be offered.
std::string adventurerWordsProblem(const ContentModManifest &manifest, const ContentModTableEntry &entry)
{
    std::vector<ContentModRecord> records;
    std::string error;

    if (!parseContentModRecords(entry.text, entry.operation, manifest.id, entry.path, records, error))
    {
        return {};
    }

    for (const ContentModRecord &record : records)
    {
        for (const ContentModFieldValue &value : record.values)
        {
            const std::string word = trimmed(value.value);
            const bool mastery = entry.table == "roster" && value.field.ends_with("_mastery");
            const bool offered = entry.table == "character_data" && value.field == "available_at_start";

            if (mastery && !word.empty() && word != "B" && word != "E" && word != "M" && word != "G")
            {
                return "table 'roster' " + entry.path + ":" + std::to_string(value.line) + ": " + value.field + " '"
                    + value.value + "' is none of B, E, M, G";
            }

            if (offered && word != "x" && word != "-")
            {
                return "table 'character_data' " + entry.path + ":" + std::to_string(value.line)
                    + ": available_at_start '" + value.value + "' is neither x nor -";
            }
        }
    }

    return {};
}
}

// The API minor whose games take the field's value: later than the field for a price with decimals and a text over the
// 200 bytes (4000 in a paragraph) of v3.29.
static uint32_t neededApiMinor(const ContentModField &field, const std::string &value)
{
    const bool newer = field.type == ContentModFieldType::Decimal ? value.find('.') != std::string::npos
        : field.type == ContentModFieldType::Text                 ? value.size() > 200
        : field.type == ContentModFieldType::Paragraph            ? value.size() > 4000
                                                                  : false;
    return std::max(field.sinceApiMinor, newer ? 2u : 0u);
}

// A field, or a value of it, newer than the API the mod declares.
static std::string newerFieldProblem(
    const ContentModManifest &manifest,
    const ContentModTableEntry &entry,
    const ContentModTableDescriptor &descriptor)
{
    if (manifest.apiMajor != ContentModApiMajor || manifest.apiMinor >= ContentModApiMinor)
    {
        return {};
    }

    std::vector<ContentModRecord> records;
    std::string error;

    if (!parseContentModRecords(entry.text, entry.operation, manifest.id, entry.path, records, error))
    {
        return {};
    }

    for (const ContentModRecord &record : records)
    {
        for (const ContentModFieldValue &value : record.values)
        {
            const ContentModField *pField = descriptor.findField(value.field);

            if (pField != nullptr && neededApiMinor(*pField, trimmed(value.value)) > manifest.apiMinor)
            {
                return "table '" + entry.table + "' " + entry.path + ":" + std::to_string(value.line) + ": "
                    + value.field + (pField->sinceApiMinor > manifest.apiMinor ? "" : " with this value")
                    + " needs content API " + std::to_string(ContentModApiMajor) + "."
                    + std::to_string(neededApiMinor(*pField, trimmed(value.value))) + " or later; the mod declares "
                    + std::to_string(manifest.apiMajor) + "." + std::to_string(manifest.apiMinor);
            }
        }
    }

    return {};
}

std::string contentModTableProblem(const ContentModManifest &manifest)
{
    for (const ContentModTableEntry &entry : manifest.tables)
    {
        const ContentModTableDescriptor *pDescriptor = findContentModTable(entry.table);

        if (pDescriptor == nullptr)
        {
            return "table '" + entry.table + "' is not one this game lets mods contribute to";
        }

        if (!pDescriptor->allows(entry.operation))
        {
            return "table '" + entry.table + "' takes no " + contentModOperationName(entry.operation) + " records";
        }

        if (manifest.apiMajor == ContentModApiMajor && manifest.apiMinor < pDescriptor->sinceApiMinor)
        {
            return "table '" + entry.table + "' needs content API " + std::to_string(ContentModApiMajor) + "."
                + std::to_string(pDescriptor->sinceApiMinor) + " or later; the mod declares "
                + std::to_string(manifest.apiMajor) + "." + std::to_string(manifest.apiMinor);
        }

        if (std::string problem = newerFieldProblem(manifest, entry, *pDescriptor); !problem.empty())
        {
            return problem;
        }

        if (entry.table == "items")
        {
            if (std::string problem = contentFlagsProblem(manifest, entry); !problem.empty())
            {
                return problem;
            }
        }

        if (entry.table == "monster_stats")
        {
            if (std::string problem = monsterWordsProblem(manifest, entry); !problem.empty())
            {
                return problem;
            }
        }

        if (entry.table == "roster" || entry.table == "character_data")
        {
            if (std::string problem = adventurerWordsProblem(manifest, entry); !problem.empty())
            {
                return problem;
            }
        }
    }

    return {};
}
}
