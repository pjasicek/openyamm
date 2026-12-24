#include "game/content/ContentModTables.h"
#include "engine/BoundedYaml.h"
#include "game/tables/JournalQuestEntry.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <exception>
#include <locale>
#include <map>
#include <set>
#include <sstream>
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

// A whole number as a table cell writes it: an optional minus and digits, nothing else.
bool parseInteger(const std::string &text, int64_t &value)
{
    const size_t digits = !text.empty() && text.front() == '-' ? 1 : 0;

    if (text.size() == digits || text.size() - digits > 15
        || !std::all_of(text.begin() + std::ptrdiff_t(digits), text.end(),
            [](unsigned char character) { return std::isdigit(character) != 0; }))
    {
        return false;
    }

    value = std::stoll(text);
    return true;
}

// UTF-8: every byte but a continuation byte starts a character.
size_t characterCount(const std::string &text)
{
    return size_t(std::count_if(text.begin(), text.end(),
        [](unsigned char byte) { return (byte & 0xC0) != 0x80; }));
}

std::string quoted(const std::string &value)
{
    return "'" + value + "'";
}

// The cell as the field compares it: trimmed, a number in its plain form, a count range without spaces.
std::string comparableCell(const ContentModField &field, const std::string &cell)
{
    std::string normalized;
    return checkContentModFieldValue(field, cell, normalized).empty() ? normalized : trimmed(cell);
}

int lineOf(const YAML::Node &node)
{
    const YAML::Mark mark = node.Mark();
    return mark.is_null() ? 0 : mark.line + 1;
}

// A map of field to scalar value, each field once.
bool parseFieldValues(const YAML::Node &node, const std::string &what, const std::set<std::string> &skippedKeys,
    std::vector<ContentModFieldValue> &values, std::string &errorMessage)
{
    std::set<std::string> seen;

    for (YAML::const_iterator iterator = node.begin(); iterator != node.end(); ++iterator)
    {
        const std::string field = iterator->first.IsScalar() ? iterator->first.Scalar() : std::string();

        if (skippedKeys.contains(field))
        {
            continue;
        }

        const int line = lineOf(iterator->first);

        if (field.empty())
        {
            errorMessage = "line " + std::to_string(line) + ": " + what + " has a field name that is no text";
            return false;
        }

        if (!seen.insert(field).second)
        {
            errorMessage = "line " + std::to_string(line) + ": " + what + " gives '" + field + "' twice";
            return false;
        }

        // A list of plain values reaches the field check marked as one (ContentModListMark): only a list field takes
        // it.
        if (iterator->second.IsSequence()
            && std::all_of(iterator->second.begin(), iterator->second.end(),
                [](const YAML::Node &item) { return item.IsScalar(); }))
        {
            std::string joined(1, ContentModListMark);

            for (const YAML::Node &item : iterator->second)
            {
                joined += (joined.size() > 1 ? " " : "") + item.Scalar();
            }

            values.push_back({field, joined, line});
            continue;
        }

        if (!iterator->second.IsScalar())
        {
            errorMessage = "line " + std::to_string(line) + ": '" + field + "' of " + what
                + " must be one value (text or a number) or a list of them, not a map or nothing; write \"\" to clear "
                  "a field";
            return false;
        }

        values.push_back({field, iterator->second.Scalar(), line});
    }

    return true;
}

// The row and owner of each record, and every lookup that must stay unique.
struct TableIndex
{
    struct Record
    {
        size_t rowIndex = 0;
        ContentModRowIdentity identity;
        // The game's when its mod is empty.
        ContentModSource owner;
    };

    // Ordered, so that the first of several clashing records is the same one in every run.
    std::map<std::string, Record> records;
    // Keys the shipped table itself has more than once: no patch can name one of them.
    std::set<std::string> repeatedKeys;
    // "<kind>\n<value>" to the key of the record that holds it.
    std::unordered_map<std::string, std::string> lookups;

    static std::string lookupKey(const std::pair<std::string, std::string> &lookup)
    {
        return lookup.first + '\n' + lookup.second;
    }

    void add(size_t rowIndex, ContentModRowIdentity identity, ContentModSource owner)
    {
        for (const std::pair<std::string, std::string> &lookup : identity.lookups)
        {
            lookups.emplace(lookupKey(lookup), identity.key);
        }

        const std::string key = identity.key;

        if (!records.emplace(key, Record{rowIndex, std::move(identity), std::move(owner)}).second)
        {
            repeatedKeys.insert(key);
        }
    }
};

std::string ownerText(const ContentModSource &owner)
{
    return owner.mod.empty() ? std::string("the game") : "mod " + owner.mod;
}
}

std::string ContentModSource::text() const
{
    if (mod.empty())
    {
        return "the game";
    }

    std::string result = mod;

    if (!file.empty())
    {
        result += " " + file;

        if (line > 0)
        {
            result += ":" + std::to_string(line);
        }
    }

    return result;
}

std::string ContentModDiagnostic::text() const
{
    std::string result = source.text() + ": " + table;

    if (!key.empty())
    {
        result += " " + key;
    }

    if (!field.empty())
    {
        result += " field " + field;
    }

    result += ": " + message;

    if (other)
    {
        result += " (the other is " + other->text() + ")";
    }

    return result;
}

const ContentModField *ContentModTableDescriptor::findField(const std::string &name) const
{
    for (const ContentModField &field : fields)
    {
        if (field.name == name)
        {
            return &field;
        }
    }

    return nullptr;
}

const ContentModSlotGroup *ContentModTableDescriptor::findSlotGroup(const std::string &name) const
{
    for (const ContentModSlotGroup &group : slotGroups)
    {
        if (group.name == name)
        {
            return &group;
        }
    }

    return nullptr;
}

bool ContentModTableDescriptor::allows(ContentModOperation operation) const
{
    return std::find(operations.begin(), operations.end(), operation) != operations.end();
}

const ContentModRecordOrigin *ContentModTableProvenance::findRecord(const std::string &key) const
{
    for (const ContentModRecordOrigin &record : records)
    {
        if (record.key == key)
        {
            return &record;
        }
    }

    return nullptr;
}

const ContentModFieldOrigin *ContentModTableProvenance::findField(const std::string &key, const std::string &field)
    const
{
    for (auto origin = fields.rbegin(); origin != fields.rend(); ++origin)
    {
        if (origin->key == key && origin->field == field)
        {
            return &*origin;
        }
    }

    return nullptr;
}

std::string ContentModTableProvenance::fieldOwner(const std::string &key, const std::string &field) const
{
    if (const ContentModFieldOrigin *pOrigin = findField(key, field))
    {
        return pOrigin->source.mod;
    }

    const ContentModRecordOrigin *pRecord = findRecord(key);
    return pRecord != nullptr ? pRecord->source.mod : std::string();
}

std::map<std::string, ContentModSource> ContentModTableProvenance::writersOf(
    std::initializer_list<std::string_view> names) const
{
    std::map<std::string, ContentModSource> writers;
    for (const ContentModRecordOrigin &record : records)
    {
        writers[record.key] = record.source;
    }

    for (const ContentModFieldOrigin &field : fields)
    {
        if (field.patched && std::find(names.begin(), names.end(), field.field) != names.end())
        {
            writers[field.key] = field.source;
        }
    }

    return writers;
}

std::optional<std::string> ContentModTableProvenance::valueBeforePatches(
    const std::string &key, const std::string &field) const
{
    for (const ContentModFieldOrigin &origin : fields)
    {
        if (origin.patched && origin.key == key && origin.field == field)
        {
            return origin.previous;
        }
    }

    return std::nullopt;
}

std::string ContentModTableProvenance::textOwner(const std::string &key, const std::string &field) const
{
    const ContentModFieldOrigin *pOrigin = findField(key, field);
    return pOrigin != nullptr && pOrigin->display ? pOrigin->source.mod : std::string();
}

bool ContentModTableProvenance::empty() const
{
    return records.empty() && fields.empty();
}

std::string checkContentModFieldValue(const ContentModField &field, const std::string &value, std::string &normalized)
{
    const bool isList = !value.empty() && value.front() == ContentModListMark;

    if (field.type == ContentModFieldType::NumberList)
    {
        // Whole numbers apart by spaces or commas, as a YAML list or one text; written apart by spaces.
        std::string text = isList ? value.substr(1) : value;
        std::replace(text.begin(), text.end(), ',', ' ');
        std::istringstream stream(text);
        std::string word;
        std::vector<int64_t> numbers;

        while (stream >> word)
        {
            int64_t number = 0;

            if (!parseInteger(word, number))
            {
                return "'" + word + "' is no whole number";
            }

            if (number < field.minimum || number > field.maximum)
            {
                return "has " + word + ": each number must lie from " + std::to_string(field.minimum) + " to "
                    + std::to_string(field.maximum);
            }

            if (std::find(numbers.begin(), numbers.end(), number) != numbers.end())
            {
                return "names " + word + " twice";
            }

            numbers.push_back(number);
        }

        if (numbers.size() > 16)
        {
            return "holds more than 16 numbers";
        }

        normalized.clear();

        for (const int64_t number : numbers)
        {
            normalized += (normalized.empty() ? "" : " ") + std::to_string(number);
        }

        return normalized.empty() && !field.clearable ? "cannot be empty" : std::string();
    }

    if (isList)
    {
        normalized = trimmed(value.substr(1));
        return "takes one value, not a list";
    }

    normalized = trimmed(value);

    if (field.type == ContentModFieldType::Paragraph)
    {
        std::erase(normalized, '\r');

        if (std::any_of(normalized.begin(), normalized.end(),
                [](unsigned char character) { return character < 0x20 && character != '\n'; }))
        {
            return "holds a tab or a control character other than a line break";
        }

        if (normalized.empty())
        {
            return field.clearable ? std::string() : "cannot be empty";
        }

        return characterCount(normalized) > 4000 ? "is longer than 4000 characters" : std::string();
    }

    if (std::any_of(value.begin(), value.end(), [](unsigned char character) { return character < 0x20; }))
    {
        return "holds a tab, a line break or another control character";
    }

    if (normalized.empty())
    {
        return field.clearable ? std::string() : "cannot be empty";
    }

    if (!field.choices.empty()
        && std::find(field.choices.begin(), field.choices.end(), normalized) == field.choices.end())
    {
        std::string allowed;
        for (const std::string &word : field.choices)
        {
            allowed += (allowed.empty() ? "" : ", ") + word;
        }
        return "must be one of " + allowed;
    }

    switch (field.type)
    {
        case ContentModFieldType::Text:
            return characterCount(normalized) > field.maximumLength
                ? "is longer than " + std::to_string(field.maximumLength) + " characters" : std::string();

        case ContentModFieldType::Scale:
        {
            // Android's libc++ lacks floating-point from_chars. Keep decimal input independent of the locale.
            std::istringstream input(normalized);
            input.imbue(std::locale::classic());
            float scale = 0;
            if (normalized.front() == '+' || normalized.find_first_not_of("0123456789.eE+-") != std::string::npos
                || !(input >> scale) || !input.eof() || !(scale > 0 && scale <= 1))
            {
                return "must be a scale greater than zero and at most one";
            }
            return {};
        }

        case ContentModFieldType::Integer:
        {
            int64_t number = 0;

            if (!parseInteger(normalized, number))
            {
                return "must be a whole number (no fraction, exponent or sign other than a minus)";
            }

            if (number < field.minimum || number > field.maximum)
            {
                return "must lie from " + std::to_string(field.minimum) + " to " + std::to_string(field.maximum);
            }

            normalized = std::to_string(number);
            return {};
        }

        case ContentModFieldType::Decimal:
        {
            const size_t dot = normalized.find('.');
            const std::string whole = normalized.substr(0, dot);
            std::string decimals = dot != std::string::npos ? normalized.substr(dot + 1) : std::string();
            int64_t number = 0;
            int64_t hundredths = 0;

            if (whole.starts_with('-') || whole.size() > 9 || !parseInteger(whole, number) || decimals.size() > 2
                || (dot != std::string::npos && (decimals.starts_with('-') || !parseInteger(decimals, hundredths))))
            {
                return "must be a number with at most two decimals, such as 1.5";
            }

            hundredths = number * 100 + hundredths * (decimals.size() == 1 ? 10 : 1);

            if (hundredths < field.minimum * 100 || hundredths > field.maximum * 100)
            {
                return "must lie from " + std::to_string(field.minimum) + " to " + std::to_string(field.maximum);
            }

            decimals.erase(decimals.find_last_not_of('0') + 1);
            normalized = std::to_string(number) + (decimals.empty() ? "" : "." + decimals);
            return {};
        }

        case ContentModFieldType::CountRange:
        {
            const size_t dash = normalized.find('-');
            int64_t least = 0;
            int64_t most = 0;

            if (!parseInteger(trimmed(normalized.substr(0, dash)), least)
                || (dash != std::string::npos && !parseInteger(trimmed(normalized.substr(dash + 1)), most)))
            {
                return "must be a count or a range of counts, as 2-5";
            }

            most = dash == std::string::npos ? least : most;

            if (least < field.minimum || most > field.maximum || least > most)
            {
                return "must be a range inside " + std::to_string(field.minimum) + "-" + std::to_string(field.maximum)
                    + " with its least count first";
            }

            normalized = std::to_string(least) + "-" + std::to_string(most);
            return {};
        }

        case ContentModFieldType::MapFile:
        {
            const size_t dot = normalized.rfind('.');
            const std::string stem = normalized.substr(0, dot);
            const std::string extension = dot == std::string::npos ? std::string() : normalized.substr(dot);

            if (stem.empty() || stem.size() > 40 || (extension != ".odm" && extension != ".blv")
                || !std::all_of(stem.begin(), stem.end(),
                    [](char character)
                    {
                        return (character >= 'a' && character <= 'z') || (character >= '0' && character <= '9')
                            || character == '_';
                    }))
            {
                return "must be a map file name in lower case letters, digits and underscores ending in .odm or .blv";
            }

            return {};
        }

        case ContentModFieldType::WorldId:
            return std::all_of(normalized.begin(), normalized.end(),
                    [](char character)
                    {
                        return (character >= 'a' && character <= 'z') || (character >= '0' && character <= '9')
                            || character == '_';
                    })
                ? std::string() : "must be a world id in lower case";

        case ContentModFieldType::Paragraph:
        case ContentModFieldType::NumberList:
            return {};
    }

    return {};
}

bool parseContentModRecords(
    const std::string &yamlText,
    ContentModOperation operation,
    const std::string &mod,
    const std::string &file,
    std::vector<ContentModRecord> &records,
    std::string &errorMessage)
{
    errorMessage.clear();
    records.clear();

    try
    {
        const YAML::Node root = Engine::loadBoundedYaml(yamlText);

        if (!root || !root.IsSequence() || root.size() == 0)
        {
            errorMessage = "must be a list of records";
            return false;
        }

        for (const YAML::Node &node : root)
        {
            ContentModRecord record;
            record.source = {mod, file, lineOf(node)};
            const std::string where = "line " + std::to_string(record.source.line) + ": ";

            if (!node.IsMap())
            {
                errorMessage = where + "each record must be a map of fields";
                return false;
            }

            if (operation == ContentModOperation::Append)
            {
                if (!parseFieldValues(node, "the record", {}, record.values, errorMessage))
                {
                    return false;
                }

                records.push_back(std::move(record));
                continue;
            }

            if (operation == ContentModOperation::Attach)
            {
                const YAML::Node target = node["target"];

                if (!target || !target.IsScalar() || trimmed(target.Scalar()).empty() || node.size() != 2)
                {
                    errorMessage = where + "an attach record is {target: <record key>, <group>: <number>}, one group "
                        "and one number each";
                    return false;
                }

                record.target = lowerAscii(trimmed(target.Scalar()));

                if (!parseFieldValues(node, "the attach record", {"target"}, record.values, errorMessage))
                {
                    return false;
                }

                records.push_back(std::move(record));
                continue;
            }

            if (operation != ContentModOperation::Patch)
            {
                errorMessage = where + "this file's operation takes no records";
                return false;
            }

            static const std::set<std::string> PatchKeys = {"target", "expect", "set", "supersedes"};
            std::set<std::string> seen;

            for (YAML::const_iterator iterator = node.begin(); iterator != node.end(); ++iterator)
            {
                const std::string key = iterator->first.IsScalar() ? iterator->first.Scalar() : std::string();

                if (!PatchKeys.contains(key) || !seen.insert(key).second)
                {
                    errorMessage = where + "a patch has target, expect, set and supersedes, each once; '" + key
                        + "' is unknown or repeated";
                    return false;
                }
            }

            const YAML::Node target = node["target"];
            const YAML::Node expect = node["expect"];
            const YAML::Node set = node["set"];
            const YAML::Node supersedes = node["supersedes"];

            if (!target || !target.IsScalar() || trimmed(target.Scalar()).empty())
            {
                errorMessage = where + "a patch needs the target record's key";
                return false;
            }

            if (!set || !set.IsMap() || set.size() == 0 || (expect && !expect.IsMap())
                || (supersedes && !supersedes.IsScalar()))
            {
                errorMessage = where + "a patch needs set: {field: value} and expect: {field: value before the "
                    "patch}; supersedes names one mod";
                return false;
            }

            record.target = lowerAscii(trimmed(target.Scalar()));
            record.supersedes = supersedes ? trimmed(supersedes.Scalar()) : std::string();

            if (!parseFieldValues(set, "set", {}, record.values, errorMessage)
                || (expect && !parseFieldValues(expect, "expect", {}, record.expect, errorMessage)))
            {
                return false;
            }

            records.push_back(std::move(record));
        }
    }
    catch (const YAML::Exception &exception)
    {
        errorMessage = (exception.mark.is_null() ? std::string() : "line " + std::to_string(exception.mark.line + 1)
            + ": ") + exception.msg;
        return false;
    }
    catch (const std::exception &exception)
    {
        errorMessage = exception.what();
        return false;
    }

    return true;
}

std::vector<ContentModTableContribution> contentModTableContributions(
    const std::vector<ContentModManifest> &mods,
    const std::string &table)
{
    std::vector<ContentModTableContribution> contributions;

    for (const ContentModManifest &mod : mods)
    {
        for (const ContentModTableEntry &entry : mod.tables)
        {
            if (entry.table != table)
            {
                continue;
            }

            ContentModTableContribution contribution;
            contribution.mod = mod.id;
            contribution.operation = entry.operation;
            contribution.file = entry.path;
            contribution.text = entry.text;

            for (const ContentModRequirement &requirement : mod.requirements)
            {
                contribution.dependencies.push_back(requirement.id);
            }

            contributions.push_back(std::move(contribution));
        }
    }

    return contributions;
}

// Check related fields together after applying patches. The game skips incomplete records.
static std::string rowProblem(const ContentModTableDescriptor &descriptor, const ContentModRow &row)
{
    const auto set = [&](size_t column)
    {
        const std::string value = cellOf(row, column);
        return !value.empty() && value != "0";
    };
    if (descriptor.table == "house_exits")
    {
        bool gap = false;
        for (size_t i = 1; i < 19; i += 3)
        {
            const bool x = !cellOf(row, i).empty();
            if ((gap && x) || x != !cellOf(row, i + 1).empty() || x != !cellOf(row, i + 2).empty())
            {
                return "supply consecutive x, y and z triples starting at point 1";
            }
            gap = !x;
        }
    }
    else if (descriptor.table == "houses" && (set(20) != set(21) || (set(22) && !set(20))))
    {
        return "an extra exit needs both exit_picture and exit_map";
    }
    else if (descriptor.table == "quests")
    {
        JournalQuestEntry entry;
        return readQuestPageColumns(row, entry);
    }
    else if (descriptor.table == "outdoor_travels")
    {
        for (size_t i = 1; i <= 10; i += 3)
        {
            if (!set(i) && (set(i + 1) || set(i + 2)))
            {
                return "a travel side or duration needs a destination map";
            }
        }
    }
    else if (descriptor.table == "object_list" && cellOf(row, 0).starts_with("//"))
    {
        return "object names starting with // are comments";
    }
    else if (descriptor.table == "character_voices")
    {
        for (const ContentModField &field : descriptor.fields)
        {
            if (field.type == ContentModFieldType::Integer && field.name != "number" && set(field.column))
            {
                return {};
            }
        }
        return "a voice set needs at least one sound";
    }
    return {};
}

static bool composeRows(
    const ContentModTableDescriptor &descriptor,
    const std::vector<ContentModTableContribution> &contributions,
    std::vector<ContentModRow> &rows,
    ContentModTableProvenance &provenance,
    std::vector<ContentModDiagnostic> &diagnostics)
{
    const size_t diagnosticCount = diagnostics.size();
    ContentModTableProvenance composedProvenance;
    composedProvenance.table = descriptor.table;

    const auto report = [&](const ContentModSource &source, const std::string &key, const std::string &field,
                            const std::string &message, std::optional<ContentModSource> other = std::nullopt)
    {
        diagnostics.push_back({descriptor.table, key, field, message, source, std::move(other)});
    };

    TableIndex index;

    for (size_t rowIndex = 0; rowIndex < rows.size(); ++rowIndex)
    {
        if (std::optional<ContentModRowIdentity> identity = descriptor.identify(rows[rowIndex]))
        {
            index.add(rowIndex, std::move(*identity), {});
        }
    }

    // Each contribution's records, parsed once; a file that does not parse or an operation the table does not take
    // fails the table.
    struct ParsedContribution
    {
        const ContentModTableContribution *pContribution = nullptr;
        std::vector<ContentModRecord> records;
    };

    std::vector<ParsedContribution> parsed;

    for (const ContentModTableContribution &contribution : contributions)
    {
        const ContentModSource fileSource = {contribution.mod, contribution.file, 0};

        if (!descriptor.allows(contribution.operation))
        {
            report(fileSource, {}, {}, std::string("the table takes no ") + contentModOperationName(contribution.operation)
                + " records");
            continue;
        }

        ParsedContribution entry;
        entry.pContribution = &contribution;
        std::string error;

        if (!parseContentModRecords(contribution.text, contribution.operation, contribution.mod, contribution.file,
                entry.records, error))
        {
            report(fileSource, {}, {}, error);
            continue;
        }

        parsed.push_back(std::move(entry));
    }

    // Added records first, every mod's, so that a patch reaches a record whichever mod is listed first.
    std::vector<ContentModRow> addedRows;

    for (const ParsedContribution &entry : parsed)
    {
        if (entry.pContribution->operation != ContentModOperation::Append)
        {
            continue;
        }

        for (const ContentModRecord &record : entry.records)
        {
            ContentModRow row(descriptor.columnCount);
            std::set<std::string> given;
            bool valid = true;
            std::vector<ContentModFieldOrigin> displayFields;

            for (const ContentModFieldValue &value : record.values)
            {
                const ContentModSource source = {record.source.mod, record.source.file, value.line};
                const ContentModField *pField = descriptor.findField(value.field);
                std::string normalized;

                if (pField == nullptr)
                {
                    report(source, {}, value.field, "the table has no such field");
                    valid = false;
                    continue;
                }

                const std::string problem = checkContentModFieldValue(*pField, value.value, normalized);

                if (!problem.empty())
                {
                    report(source, {}, value.field, quoted(value.value) + " " + problem);
                    valid = false;
                    continue;
                }

                row[pField->column] = normalized;
                given.insert(pField->name);

                if (pField->display)
                {
                    displayFields.push_back({{}, pField->name, normalized, source, true, {}});
                }
            }

            for (const ContentModField &field : descriptor.fields)
            {
                if (given.contains(field.name))
                {
                    continue;
                }

                if (field.required || field.identity)
                {
                    report(record.source, {}, field.name, "a new record needs this field");
                    valid = false;
                }
                else
                {
                    row[field.column] = field.defaultValue;
                }
            }

            if (!valid)
            {
                continue;
            }

            if (descriptor.completeAddedRow)
            {
                descriptor.completeAddedRow(row, record.source.mod);
            }

            std::optional<ContentModRowIdentity> identity = descriptor.identify(row);

            if (!identity)
            {
                report(record.source, {}, {}, "the record's fields give it no key (" + descriptor.keyForm + ")");
                continue;
            }

            if (const auto existing = index.records.find(identity->key); existing != index.records.end())
            {
                report(record.source, identity->key, {}, "a record with this key exists already, from "
                    + ownerText(existing->second.owner) + ": a mod adds a record once, under a key of its own",
                    existing->second.owner);
                continue;
            }

            bool unique = true;

            for (const std::pair<std::string, std::string> &lookup : identity->lookups)
            {
                const auto holder = index.lookups.find(TableIndex::lookupKey(lookup));

                if (holder == index.lookups.end())
                {
                    continue;
                }

                const TableIndex::Record &other = index.records.at(holder->second);
                report(record.source, identity->key, {}, lookup.first + " " + lookup.second + " is taken by "
                    + holder->second + " of " + ownerText(other.owner) + ": choose another", other.owner);
                unique = false;
            }

            for (auto existing = index.records.begin(); unique && descriptor.clash && existing != index.records.end();
                 ++existing)
            {
                const std::string reason = descriptor.clash(*identity, existing->second.identity);

                if (!reason.empty())
                {
                    report(record.source, identity->key, {}, reason, existing->second.owner);
                    unique = false;
                }
            }

            if (!unique)
            {
                continue;
            }

            for (ContentModFieldOrigin &origin : displayFields)
            {
                origin.key = identity->key;
                origin.textContext = descriptor.textKind + ":" + descriptor.textName(identity->key) + "." + origin.field;
                composedProvenance.fields.push_back(std::move(origin));
            }

            composedProvenance.records.push_back({identity->key, record.source});
            index.add(rows.size() + addedRows.size(), std::move(*identity), record.source);
            addedRows.push_back(std::move(row));
        }
    }

    // Patch by the row index of the complete identity. A single cell is not unique for composite keys.
    std::vector<ContentModRow> working = rows;
    working.insert(working.end(), addedRows.begin(), addedRows.end());
    // "<key>\n<field>" to its writer.
    std::map<std::string, ContentModSource> writers;

    for (const ParsedContribution &entry : parsed)
    {
        if (entry.pContribution->operation != ContentModOperation::Patch)
        {
            continue;
        }

        const std::vector<std::string> &dependencies = entry.pContribution->dependencies;
        const auto dependsOn = [&dependencies](const std::string &mod)
        {
            return std::find(dependencies.begin(), dependencies.end(), mod) != dependencies.end();
        };

        for (const ContentModRecord &record : entry.records)
        {
            const auto target = index.records.find(record.target);

            if (target == index.records.end())
            {
                report(record.source, record.target, {}, "the table has no record with this key ("
                    + descriptor.keyForm + "); a patch changes an existing record");
                continue;
            }

            if (index.repeatedKeys.contains(record.target))
            {
                report(record.source, record.target, {}, "the key names more than one row of the game's table");
                continue;
            }

            const TableIndex::Record &targetRecord = target->second;
            const std::string &owner = targetRecord.owner.mod;

            if (!owner.empty() && owner != record.source.mod && !dependsOn(owner))
            {
                report(record.source, record.target, {}, "the record belongs to mod " + owner
                    + ": add it to this mod's requires to patch it", targetRecord.owner);
                continue;
            }

            if (!record.supersedes.empty() && !dependsOn(record.supersedes))
            {
                report(record.source, record.target, {}, "supersedes names mod " + record.supersedes
                    + ", which this mod does not list in requires");
                continue;
            }

            // The whole record applies or none of it.
            struct Write
            {
                const ContentModField *pField = nullptr;
                std::string value;
                ContentModSource source;
            };

            std::vector<Write> writes;
            bool valid = true;

            for (const ContentModFieldValue &expected : record.expect)
            {
                if (std::none_of(record.values.begin(), record.values.end(),
                        [&expected](const ContentModFieldValue &value) { return value.field == expected.field; }))
                {
                    report({record.source.mod, record.source.file, expected.line}, record.target, expected.field,
                        "expect names a field that set does not change");
                    valid = false;
                }
            }

            for (const ContentModFieldValue &value : record.values)
            {
                const ContentModSource source = {record.source.mod, record.source.file, value.line};
                const ContentModField *pField = descriptor.findField(value.field);
                std::string normalized;

                if (pField == nullptr)
                {
                    report(source, record.target, value.field, "the table has no such field");
                    valid = false;
                    continue;
                }

                if (pField->identity || !pField->patchable)
                {
                    report(source, record.target, value.field, pField->identity
                        ? "the field is part of the record's identity and cannot be patched"
                        : "the field cannot be patched");
                    valid = false;
                    continue;
                }

                const std::string problem = checkContentModFieldValue(*pField, value.value, normalized);

                if (!problem.empty())
                {
                    report(source, record.target, value.field, quoted(value.value) + " " + problem);
                    valid = false;
                    continue;
                }

                const auto expected = std::find_if(record.expect.begin(), record.expect.end(),
                    [&value](const ContentModFieldValue &candidate) { return candidate.field == value.field; });

                if (expected == record.expect.end())
                {
                    report(source, record.target, value.field, "expect must give the value the field has before the "
                        "patch");
                    valid = false;
                    continue;
                }

                const std::string writerKey = record.target + '\n' + value.field;
                const auto writer = writers.find(writerKey);
                const ContentModRow &current = working[targetRecord.rowIndex];
                const std::string actual = descriptor.table == "spells" && cellOf(current, pField->column).empty()
                    ? pField->defaultValue : comparableCell(*pField, cellOf(current, pField->column));

                if (writer != writers.end())
                {
                    if (writer->second.mod == record.source.mod)
                    {
                        report(source, record.target, value.field, "this mod sets the field twice", writer->second);
                        valid = false;
                        continue;
                    }

                    if (record.supersedes != writer->second.mod)
                    {
                        report(source, record.target, value.field, "mod " + writer->second.mod + " sets this field too "
                            "(to " + quoted(actual) + "): two mods cannot write one field. Switch one off, or let "
                            "this patch name the other in supersedes, require it and expect its value",
                            writer->second);
                        valid = false;
                        continue;
                    }
                }

                if (comparableCell(*pField, expected->value) != actual)
                {
                    const std::string origin = writer != writers.end() ? ", set by mod " + writer->second.mod
                                                                       : std::string();
                    report({record.source.mod, record.source.file, expected->line}, record.target, value.field,
                        "expected " + quoted(trimmed(expected->value)) + " but the field holds " + quoted(actual)
                        + origin + ": the patch was written for another value",
                        writer != writers.end() ? std::optional<ContentModSource>(writer->second) : std::nullopt);
                    valid = false;
                    continue;
                }

                writes.push_back({pField, normalized, source});
            }

            if (!valid)
            {
                continue;
            }

            for (const Write &write : writes)
            {
                working[targetRecord.rowIndex].resize(
                    std::max(working[targetRecord.rowIndex].size(), write.pField->column + 1));
                std::string previous = std::move(working[targetRecord.rowIndex][write.pField->column]);
                working[targetRecord.rowIndex][write.pField->column] = write.value;
                writers[record.target + '\n' + write.pField->name] = write.source;
                composedProvenance.fields.push_back({record.target, write.pField->name, write.value, write.source,
                    write.pField->display, write.pField->display
                        ? descriptor.textKind + ":" + descriptor.textName(record.target) + "." + write.pField->name
                        : std::string(), true, std::move(previous)});
            }
        }
    }

    // Then the attachments, in the mods' order: each number into the first free cell of its group. Two mods attaching
    // to one record take different cells; the order of the mods decides which.
    for (const ParsedContribution &entry : parsed)
    {
        if (entry.pContribution->operation != ContentModOperation::Attach)
        {
            continue;
        }

        const std::vector<std::string> &dependencies = entry.pContribution->dependencies;

        for (const ContentModRecord &record : entry.records)
        {
            const auto target = index.records.find(record.target);

            if (target == index.records.end() || index.repeatedKeys.contains(record.target))
            {
                report(record.source, record.target, {}, target == index.records.end()
                    ? "the table has no record with this key (" + descriptor.keyForm + "); attach adds to an existing "
                      "record"
                    : "the key names more than one row of the game's table");
                continue;
            }

            const TableIndex::Record &targetRecord = target->second;
            const std::string &owner = targetRecord.owner.mod;

            if (!owner.empty() && owner != record.source.mod
                && std::find(dependencies.begin(), dependencies.end(), owner) == dependencies.end())
            {
                report(record.source, record.target, {}, "the record belongs to mod " + owner
                    + ": add it to this mod's requires to attach to it", targetRecord.owner);
                continue;
            }

            const ContentModFieldValue &value = record.values.front();
            const ContentModSource source = {record.source.mod, record.source.file, value.line};
            const ContentModSlotGroup *pGroup = descriptor.findSlotGroup(value.field);
            int64_t number = 0;

            if (pGroup == nullptr)
            {
                std::string groups;

                for (const ContentModSlotGroup &group : descriptor.slotGroups)
                {
                    groups += (groups.empty() ? "" : ", ") + group.name;
                }

                report(source, record.target, value.field, "the table has no such group to attach to (it has: "
                    + (groups.empty() ? std::string("none") : groups) + ")");
                continue;
            }

            if (!parseInteger(trimmed(value.value), number) || number < pGroup->minimum || number > pGroup->maximum)
            {
                report(source, record.target, value.field, quoted(value.value) + " must be a " + pGroup->valueKind
                    + " number from " + std::to_string(pGroup->minimum) + " to " + std::to_string(pGroup->maximum));
                continue;
            }

            ContentModRow &row = working[targetRecord.rowIndex];
            const std::string text = std::to_string(number);
            std::set<std::string> held;
            std::optional<size_t> freeColumn;

            for (const size_t column : pGroup->columns)
            {
                const std::string cell = cellOf(row, column);
                int64_t cellNumber = 0;
                const bool empty = cell.empty() || cell == "-"
                    || (pGroup->zeroIsEmpty && parseInteger(cell, cellNumber) && cellNumber == 0);
                const std::string canonical = empty ? std::string() : (parseInteger(cell, cellNumber)
                    ? std::to_string(cellNumber) : cell);

                if (!freeColumn && (empty || held.contains(canonical)))
                {
                    freeColumn = column;
                }

                if (!empty)
                {
                    held.insert(canonical);
                }
            }

            if (held.contains(text))
            {
                report(source, record.target, value.field, "the " + pGroup->valueKind + " " + text + " is in "
                    + pGroup->name + " already");
                continue;
            }

            if (!freeColumn)
            {
                report(source, record.target, value.field, pGroup->name + " has no free place left (it holds "
                    + std::to_string(pGroup->columns.size()) + "): attach to another record");
                continue;
            }

            row.resize(std::max(row.size(), *freeColumn + 1));
            row[*freeColumn] = text;
            composedProvenance.fields.push_back({record.target, pGroup->name, text, source, false, {}});
        }
    }

    const auto checkRow = [&](const std::string &key, const ContentModSource &source)
    {
        const ContentModRow &row = working[index.records.at(key).rowIndex];
        if (const std::string problem = rowProblem(descriptor, row); !problem.empty())
        {
            report(source, key, {}, problem);
        }
    };
    for (const ContentModRecordOrigin &record : composedProvenance.records)
    {
        checkRow(record.key, record.source);
    }
    std::set<std::string> checked;
    for (const ContentModFieldOrigin &field : composedProvenance.fields)
    {
        if (field.patched && checked.insert(field.key).second && index.records.at(field.key).owner.mod.empty())
        {
            checkRow(field.key, field.source);
        }
    }

    if (diagnostics.size() != diagnosticCount)
    {
        return false;
    }

    rows = std::move(working);
    provenance = std::move(composedProvenance);
    return true;
}

bool composeContentModTable(
    const ContentModTableDescriptor &descriptor,
    const std::vector<ContentModTableContribution> &contributions,
    std::vector<ContentModRow> &rows,
    ContentModTableProvenance &provenance,
    std::vector<ContentModDiagnostic> &diagnostics)
{
    if (descriptor.columnHeaders.empty())
    {
        return composeRows(descriptor, contributions, rows, provenance, diagnostics);
    }

    // Voice set N lives at physical column N+1, including gaps. Check the reaction names before transposing.
    std::vector<ContentModRow> voices;
    for (size_t i = 0; i < descriptor.columnHeaders.size(); ++i)
    {
        const std::string &label = descriptor.columnHeaders[i];
        if (i >= rows.size() || (!label.empty() && cellOf(rows[i], 0) != label))
        {
            diagnostics.push_back({descriptor.table, {}, {}, "unexpected voice row " + std::to_string(i + 1), {}});
            return false;
        }
    }
    for (size_t column = 1; column < rows.front().size(); ++column)
    {
        if (cellOf(rows.front(), column).empty())
        {
            continue;
        }
        if (cellOf(rows.front(), column) != std::to_string(column - 1))
        {
            diagnostics.push_back({descriptor.table, {}, {}, "unexpected voice column " + std::to_string(column), {}});
            return false;
        }
        ContentModRow &voice = voices.emplace_back();
        for (const ContentModRow &row : rows)
        {
            voice.push_back(cellOf(row, column));
        }
    }
    const size_t original = voices.size();
    if (!composeRows(descriptor, contributions, voices, provenance, diagnostics))
    {
        return false;
    }
    for (size_t index = 0; index < voices.size(); ++index)
    {
        const ContentModRow &voice = voices[index];
        const size_t column = std::stoul(voice.front()) + 1;
        for (size_t i = 0; i < voice.size(); ++i)
        {
            if (index >= original || cellOf(rows[i], column) != voice[i])
            {
                rows[i].resize(std::max(rows[i].size(), column + 1));
                rows[i][column] = voice[i];
            }
        }
    }
    return true;
}
}
