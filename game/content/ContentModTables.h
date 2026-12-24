#pragma once

#include "game/content/ContentModManifest.h"

#include <cstdint>
#include <functional>
#include <initializer_list>
#include <limits>
#include <map>
#include <optional>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
// Format 2 table contributions (docs/plans/CONTENT_MODS.md "One catalogue, a few operations"): a descriptor says
// once what a logical table's records are (their key, published fields, types and allowed operations), and one
// composition applies every enabled mod's records to the table's effective rows right before its typed reader.
// Shared by the game and Map Studio; the typed reader's own checks stay with the game.

// Where a record or a value was written.
struct ContentModSource
{
    // Empty for the game's own rows.
    std::string mod;
    std::string file;
    // From 1; 0 when unknown.
    int line = 0;

    std::string text() const;
};

struct ContentModDiagnostic
{
    std::string table;
    // The record's canonical key, when the problem has one.
    std::string key;
    std::string field;
    std::string message;
    ContentModSource source;
    // The other side of a conflict.
    std::optional<ContentModSource> other;

    // "<mod> <file>:<line>: <table> <key>: <message> (also <other>)".
    std::string text() const;
};

enum class ContentModFieldType
{
    // Text on one line.
    Text,
    // A whole number in [minimum, maximum].
    Integer,
    // "<least>-<most>", whole numbers, least not above most.
    CountRange,
    Scale,
    // A number in [minimum, maximum] with at most two decimals, written without trailing zeros (a price multiplier).
    Decimal,
    // A map's file name: lower case letters, digits and underscores, then .odm or .blv.
    MapFile,
    // A world's id.
    WorldId,
    // Text of up to 4000 characters that may hold line breaks (a topic's answer, a book).
    Paragraph,
    // Up to 16 different whole numbers in [minimum, maximum], a YAML list or text apart by spaces or commas; the cell
    // holds them apart by spaces (a hand-in's QBits).
    NumberList,
};

// The first character of a value that a record gave as a YAML list: only a NumberList field takes it.
constexpr char ContentModListMark = '\x1f';

struct ContentModField
{
    // The published name (refill_days), never a source header.
    std::string name;
    // Its cell in the source table: internal.
    size_t column = 0;
    ContentModFieldType type = ContentModFieldType::Text;
    // Part of the record's identity: given by an appended record, never patched.
    bool identity = false;
    // An appended record must give it.
    bool required = false;
    bool patchable = true;
    // An empty value is allowed.
    bool clearable = false;
    // Shown to the player: the mod that supplies it owns its translation.
    bool display = false;
    // The cell of an appended record that leaves the field out.
    std::string defaultValue;
    int64_t minimum = std::numeric_limits<int32_t>::min();
    int64_t maximum = std::numeric_limits<int32_t>::max();
    std::string description;
    std::vector<std::string> choices;
    // The most characters (not bytes) a Text field takes.
    size_t maximumLength = 200;
    // The API minor that published it: a mod that uses the field declares at least this one (contentModTableProblem),
    // so that an older game asks for an update instead of refusing the field.
    uint32_t sinceApiMinor = 0;
};

// What identifies one row: its canonical key, and the further lookups the game resolves it by, each of which must
// stay unambiguous (a map's number, its lower case file name and its bare stem).
struct ContentModRowIdentity
{
    std::string key;
    // {kind, value}: {"map number", "151"}.
    std::vector<std::pair<std::string, std::string>> lookups;
};

using ContentModRow = std::vector<std::string>;

// A group of cells of one record that hold a set of numbers (an NPC's six topics, a boat's four destinations): an
// attach record puts one number into the first free cell, without touching the others. A cell is free when it is
// empty, "-" or a repeat of an earlier cell of the group (a boat's schedule repeats its destinations to fill its
// cells), and when it is 0 in a group whose numbers start at 1 (zeroIsEmpty: an NPC has no topic 0, while transport
// location 0 is a real destination and stays).
struct ContentModSlotGroup
{
    // The published name an attach record uses ("topics").
    std::string name;
    std::vector<size_t> columns;
    int64_t minimum = 1;
    int64_t maximum = std::numeric_limits<int32_t>::max();
    // What the number names, for messages ("npc topic").
    std::string valueKind;
    std::string description;
    // Whether a cell that holds 0 is free. False where 0 names a record (transport location 0).
    bool zeroIsEmpty = true;
    // The table whose records the numbers name ("npc_topics") and the key of number n there without n
    // ("engine:npc_topic/"): a number another mod added is one the attaching mod may use only when it requires that
    // mod (GameDataLoader::checkContentModAttachments).
    std::string valueTable;
    std::string valueKeyPrefix;
};

struct ContentModTableDescriptor
{
    // When records run down columns, the expected row labels in the first column.
    std::vector<std::string> columnHeaders;
    // The logical name mods use.
    std::string table;
    // The engine table it composes into: internal.
    std::string sourcePath;
    // The API minor that published it.
    uint32_t sinceApiMinor = 0;
    // How a key reads, for messages: "world.<world>.map.<stem>".
    std::string keyForm;
    // The kind in a translation context ("map" in "map:oute3.name").
    std::string textKind;
    // The source table's header row, which is no record; NoHeaderRow (ContentTableComposer.h) for a table that has
    // none.
    size_t headerRow = 0;
    // The row's own key cell in the source table, by which the composers address it.
    size_t keyColumn = 0;
    // The number of cells an appended row gets.
    size_t columnCount = 0;
    std::vector<ContentModOperation> operations;
    std::vector<ContentModField> fields;
    // What attach records can add to (ContentModSlotGroup).
    std::vector<ContentModSlotGroup> slotGroups;
    // The lookup of the fixed number a record carries ("maps") and the field that holds it ("number"), for the
    // selection's ownership checks; empty when the table's records have no number of their own.
    std::string idDomain;
    std::string idField;
    // The identity of a data row; nullopt for titles, headers and notes.
    std::function<std::optional<ContentModRowIdentity>(const ContentModRow &row)> identify;
    // The short name of a key in a translation context (the stem of world.mm6.map.oute3).
    std::function<std::string(const std::string &key)> textName;
    // Optional: why a new record cannot stand beside an existing one although their lookups differ, or empty (a map
    // stem that another map's sidecar files would be taken for).
    std::function<std::string(const ContentModRowIdentity &added, const ContentModRowIdentity &existing)> clash;
    // Optional: writes the cells an appended row needs beyond its fields' values, after defaults are filled (a
    // journal line's own QBit in its required list).
    std::function<void(ContentModRow &row, const std::string &owner)> completeAddedRow;

    const ContentModField *findField(const std::string &name) const;
    const ContentModSlotGroup *findSlotGroup(const std::string &name) const;
    bool allows(ContentModOperation operation) const;
};

// One value of a record as its file gives it.
struct ContentModFieldValue
{
    std::string field;
    std::string value;
    int line = 0;
};

// One entry of an append or patch file.
struct ContentModRecord
{
    ContentModSource source;
    // Patch, attach: the key of the record it changes.
    std::string target;
    // Patch: the mod whose earlier write of the same fields this one takes over.
    std::string supersedes;
    // Append: the record's fields. Patch: `set`.
    std::vector<ContentModFieldValue> values;
    // Patch: `expect`, the values the fields have before the patch.
    std::vector<ContentModFieldValue> expect;
};

// Parses an append file (a list of records, each a map of field to value), a patch file (a list of
// {target, expect, set, supersedes}) or an attach file (a list of {target, <slot group>: number}, one group each, in
// `values`). Values are YAML scalars or lists of scalars (marked by ContentModListMark); a map or a null is refused.
// Checks the shape only: fields and values are the descriptor's to judge.
bool parseContentModRecords(
    const std::string &yamlText,
    ContentModOperation operation,
    const std::string &mod,
    const std::string &file,
    std::vector<ContentModRecord> &records,
    std::string &errorMessage);

// One mod's file for one table.
struct ContentModTableContribution
{
    std::string mod;
    // The mods it `requires`: it may patch their records and supersede their writes.
    std::vector<std::string> dependencies;
    ContentModOperation operation = ContentModOperation::Append;
    std::string file;
    std::string text;
};

// The mods' files for one logical table, in the mods' order (each mod's as its manifest lists them).
std::vector<ContentModTableContribution> contentModTableContributions(
    const std::vector<ContentModManifest> &mods,
    const std::string &table);

// A record a mod added.
struct ContentModRecordOrigin
{
    std::string key;
    ContentModSource source;
};

// A field a mod supplied: every field it patched, and the display fields of the records it added.
struct ContentModFieldOrigin
{
    std::string key;
    std::string field;
    std::string value;
    ContentModSource source;
    bool display = false;
    // The translation context of a display field: "<kind>:<name>.<field>".
    std::string textContext;
    // A patch wrote it over a cell that held `previous` (the game's value, the adding mod's or an earlier patch's);
    // false for a field its record was added with and for an attached number.
    bool patched = false;
    std::string previous;
};

// What the composition did to a table, kept for diagnostics, translations and reports.
struct ContentModTableProvenance
{
    std::string table;
    std::vector<ContentModRecordOrigin> records;
    std::vector<ContentModFieldOrigin> fields;

    const ContentModRecordOrigin *findRecord(const std::string &key) const;
    // The last write of the field, which is the one in the table.
    const ContentModFieldOrigin *findField(const std::string &key, const std::string &field) const;
    // The mod whose text a display field shows; empty when it is the game's.
    std::string textOwner(const std::string &key, const std::string &field) const;
    // The mod whose value the field of the record holds: the last to patch it, else the mod that added the record;
    // empty when the value is the game's. A record another mod patched keeps its adder for every field that patch
    // did not write.
    std::string fieldOwner(const std::string &key, const std::string &field) const;
    // Added rows and patches of the named fields, by key. The last relevant patch supplies the diagnostic source.
    std::map<std::string, ContentModSource> writersOf(std::initializer_list<std::string_view> names) const;
    // What the cell held before any mod patched it (the game's value, or the adding mod's); nullopt when no patch
    // wrote it, and the table has it as it was.
    std::optional<std::string> valueBeforePatches(const std::string &key, const std::string &field) const;
    bool empty() const;
};

// Applies the contributions (in the enabled order of their mods) to `rows`: every added record first, then every
// patch, so that a patch can reach a record another mod added. A record needs a new key and new lookups; a patch needs
// its target, a published patchable field, the expected value, and a field no other mod wrote, unless it names that
// mod in `supersedes`, requires it and expects its value. A mod reaches another mod's record only when it requires
// that mod. True with the rows composed and the provenance filled; false with every problem in `diagnostics` and the
// rows exactly as they were: half a mod is never applied.
bool composeContentModTable(
    const ContentModTableDescriptor &descriptor,
    const std::vector<ContentModTableContribution> &contributions,
    std::vector<ContentModRow> &rows,
    ContentModTableProvenance &provenance,
    std::vector<ContentModDiagnostic> &diagnostics);

// Why `value` is no value of the field, or empty; `normalized` is the cell to write.
std::string checkContentModFieldValue(const ContentModField &field, const std::string &value, std::string &normalized);
}
