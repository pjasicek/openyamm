#include "game/content/ContentModSelection.h"

#include "engine/TextTable.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/events/ModLuaApi.h"

#include <algorithm>
#include <cctype>
#include <charconv>
#include <functional>
#include <map>
#include <set>
#include <sstream>
#include <tuple>

namespace OpenYAMM::Game
{
namespace
{
std::string rangeText(uint32_t begin, uint32_t end)
{
    return begin == end ? std::to_string(begin) : std::to_string(begin) + "-" + std::to_string(end);
}

std::string lowerAscii(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

bool contains(const std::vector<std::string> &values, const std::string &value)
{
    return std::find(values.begin(), values.end(), value) != values.end();
}

std::string canonicalDomain(const std::string &domain)
{
    return canonicalContentIdDomain(domain).value_or(domain);
}

struct OwnedRange
{
    std::string domain;
    uint32_t begin = 0;
    uint32_t end = 0;
};

std::vector<OwnedRange> rangesOf(const ContentModManifest &mod)
{
    std::vector<OwnedRange> ranges;

    for (const ContentModIdRange &range : mod.idRanges)
    {
        ranges.push_back({canonicalDomain(range.domain), range.begin, range.end});
    }

    return ranges;
}

// The lowest number at or above `from` that no reservation, range or claim holds, within the lookup's limits.
std::optional<uint32_t> freeNumberFrom(
    const std::string &domain,
    uint32_t from,
    const std::vector<ContentIdReservation> &reservations,
    const std::vector<ContentIdClaim> &claims)
{
    const std::optional<ContentIdLimits> limits = contentIdLimits(domain);

    if (!limits)
    {
        return std::nullopt;
    }

    uint32_t candidate = std::max(from, limits->minimum);

    while (candidate <= limits->maximum)
    {
        bool moved = false;

        for (const ContentIdReservation &reservation : reservations)
        {
            if (reservation.domain == domain && candidate >= reservation.begin && candidate <= reservation.end)
            {
                if (reservation.end >= limits->maximum)
                {
                    return std::nullopt;
                }

                candidate = reservation.end + 1;
                moved = true;
            }
        }

        if (!moved && std::any_of(claims.begin(), claims.end(), [&](const ContentIdClaim &claim)
                { return claim.domain == domain && claim.id == candidate; }))
        {
            ++candidate;
            moved = true;
        }

        if (!moved)
        {
            return candidate;
        }
    }

    return std::nullopt;
}

std::string freeNumberHint(
    const std::string &domain,
    uint32_t from,
    const std::vector<ContentIdReservation> &reservations,
    const std::vector<ContentIdClaim> &claims)
{
    const std::optional<uint32_t> free = freeNumberFrom(domain, from, reservations, claims);
    return free ? " (" + std::to_string(*free) + " is free)" : std::string();
}

// The requirement chain from `from` back to `target` among the enabled mods, as "a requires b requires a".
std::string requirementCycle(
    const std::map<std::string, const ContentModManifest *> &mods,
    const std::string &from,
    const std::string &target)
{
    std::vector<std::string> path = {from};
    std::set<std::string> visited;

    const auto walk = [&](const auto &self, const std::string &id) -> bool
    {
        const auto mod = mods.find(id);

        if (mod == mods.end() || !visited.insert(id).second)
        {
            return false;
        }

        for (const ContentModRequirement &requirement : mod->second->requirements)
        {
            path.push_back(requirement.id);

            if (requirement.id == target || self(self, requirement.id))
            {
                return true;
            }

            path.pop_back();
        }

        return false;
    };

    if (!walk(walk, from))
    {
        return {};
    }

    std::string text = target;

    for (const std::string &id : path)
    {
        text += " requires " + id;
    }

    return text;
}
}

ContentIdReservation contentIdReservation(
    const std::string &owner,
    const std::string &domain,
    uint32_t begin,
    uint32_t end)
{
    return {owner, canonicalDomain(domain), begin, end};
}

std::optional<ContentIdLimits> contentIdLimits(const std::string &domain)
{
    // A map's number, an actor's placed name and its monster are signed 16-bit in the map files (MapDeltaData.h), and
    // so is an NPC's number in the dialogue tables.
    if (domain == "maps" || domain == "placed_monster_names" || domain == "monsters" || domain == "npcs")
    {
        return ContentIdLimits{1, 32767};
    }

    // Custom QBits start at 10000 (the game's own lie below); the quests table takes up to 999999.
    if (domain == "qbits")
    {
        return ContentIdLimits{10000, 999999};
    }

    // A mod's music tracks lie above every track the game ships (ContentModMedia.h) and within map_stats' music_track.
    if (domain == "music")
    {
        return ContentIdLimits{100000, 999999};
    }

    // A mod's player bits lie above every bit a shipped world's scripts use (MM6-MM8 1-99, Xeen 10400-11377) and within
    // the bare numbers SetPlayerBit takes (event_support.lua packs one up to 65535).
    if (domain == "player_bits")
    {
        return ContentIdLimits{20000, 65535};
    }

    // Items, topics (global events), texts, houses, transport locations, decorations, sprites, sounds and the
    // others: 16-bit downstream (ItemTable sizes its entries by the largest item, quest markers keep topics as
    // uint16_t).
    if (canonicalContentIdDomain(domain) == domain)
    {
        return ContentIdLimits{1, 65535};
    }

    return std::nullopt;
}

std::vector<ContentIdClaim> contentModFixedClaims(const ContentModManifest &mod)
{
    std::vector<ContentIdClaim> claims;

    for (const ContentModTableEntry &entry : mod.tables)
    {
        const ContentModTableDescriptor *pDescriptor = findContentModTable(entry.table);

        if (entry.operation != ContentModOperation::Append || pDescriptor == nullptr || pDescriptor->idDomain.empty()
            || pDescriptor->idField.empty())
        {
            continue;
        }

        std::vector<ContentModRecord> records;
        std::string error;

        if (!parseContentModRecords(entry.text, entry.operation, mod.id, entry.path, records, error))
        {
            continue;
        }

        for (const ContentModRecord &record : records)
        {
            for (const ContentModFieldValue &value : record.values)
            {
                uint32_t id = 0;
                const char *pBegin = value.value.data();
                const char *pEnd = pBegin + value.value.size();

                if (value.field == pDescriptor->idField
                    && std::from_chars(pBegin, pEnd, id).ptr == pEnd && pBegin != pEnd)
                {
                    claims.push_back({pDescriptor->idDomain, id, mod.id, {mod.id, entry.path, value.line}});
                }
            }
        }
    }

    return claims;
}

std::vector<std::string> contentModIdProblems(
    const ContentModManifest &mod,
    const std::vector<ContentIdClaim> &claims,
    const std::vector<ContentIdReservation> &reservations,
    const std::vector<ContentIdClaim> &earlierClaims)
{
    std::vector<std::string> problems;
    const std::vector<OwnedRange> ranges = rangesOf(mod);

    for (const OwnedRange &range : ranges)
    {
        const std::string mine = range.domain + " " + rangeText(range.begin, range.end);

        if (const std::optional<ContentIdLimits> limits = contentIdLimits(range.domain);
            limits && (range.begin < limits->minimum || range.end > limits->maximum))
        {
            problems.push_back("its range " + mine + " lies outside " + rangeText(limits->minimum, limits->maximum)
                + ", the numbers the game's " + range.domain + " can hold"
                + (range.domain == "qbits" ? " (custom QBits start at 10000)" : ""));
        }

        // Topics are global events: one in the band the game gives the mods' map additions would run as both.
        if (range.domain == "npc_topics" && range.begin <= ContentModMapEventLast
            && ContentModMapEventFirst <= range.end)
        {
            problems.push_back("its range " + mine + " reaches " + rangeText(ContentModMapEventFirst,
                ContentModMapEventLast) + ", the events the game gives the mods' map additions: a topic is a global "
                "event, so keep the topics below " + std::to_string(ContentModMapEventFirst) + " or above "
                + std::to_string(ContentModMapEventLast));
        }

        // Two ranges: inclusive at both ends, whichever is listed first. The game's own records are reservations too,
        // one per run of numbers: the first of an owner says it.
        std::set<std::string> overlapped;

        for (const ContentIdReservation &reservation : reservations)
        {
            if (reservation.domain == range.domain && range.begin <= reservation.end
                && reservation.begin <= range.end && overlapped.insert(reservation.owner).second)
            {
                problems.push_back("its range " + mine + " overlaps " + rangeText(reservation.begin, reservation.end)
                    + " of " + reservation.owner + ": declare numbers outside it"
                    + freeNumberHint(range.domain, reservation.end + 1, reservations, earlierClaims));
            }
        }

        // A range over a number another mod already takes: the range reserves its holes too.
        for (const ContentIdClaim &claim : earlierClaims)
        {
            if (claim.domain == range.domain && claim.id >= range.begin && claim.id <= range.end)
            {
                problems.push_back("its range " + mine + " holds " + range.domain + " " + std::to_string(claim.id)
                    + " of " + claim.source.text() + ": the two mods cannot be on together until one is rebuilt "
                    "with other numbers");
            }
        }
    }

    std::set<std::pair<std::string, uint32_t>> seen;

    for (const ContentIdClaim &claim : claims)
    {
        const std::string mine = claim.domain + " " + std::to_string(claim.id) + " (" + claim.source.text() + ")";
        std::vector<ContentIdClaim> taken = earlierClaims;
        taken.insert(taken.end(), claims.begin(), claims.end());

        if (!seen.emplace(claim.domain, claim.id).second)
        {
            problems.push_back(mine + " is taken twice by the mod itself");
            continue;
        }

        // A mod keeps the numbers of the records it adds inside blocks it declares, so that its declared ranges are
        // every number it takes (what the registry's allocation list and other mods' checks see).
        const bool declares = std::any_of(ranges.begin(), ranges.end(),
            [&claim](const OwnedRange &range) { return range.domain == claim.domain; });
        const bool inside = std::any_of(ranges.begin(), ranges.end(), [&claim](const OwnedRange &range)
            { return range.domain == claim.domain && claim.id >= range.begin && claim.id <= range.end; });

        if (declares && !inside)
        {
            problems.push_back(mine + " lies outside the " + claim.domain + " range the mod declares: widen "
                "idRanges or use a number inside it");
        }
        else if (!declares)
        {
            problems.push_back(mine + " needs a range of the mod's own: declare idRanges " + claim.domain
                + " and number its records inside it");
        }

        if (const std::optional<ContentIdLimits> limits = contentIdLimits(claim.domain);
            limits && (claim.id < limits->minimum || claim.id > limits->maximum))
        {
            problems.push_back(mine + " lies outside " + rangeText(limits->minimum, limits->maximum)
                + ", the numbers the game's " + claim.domain + " can hold");
        }

        for (const ContentIdReservation &reservation : reservations)
        {
            if (reservation.domain == claim.domain && claim.id >= reservation.begin && claim.id <= reservation.end)
            {
                problems.push_back(mine + " lies in " + rangeText(reservation.begin, reservation.end) + " of "
                    + reservation.owner + ", which keeps every number there, used or not: use a number outside it"
                    + freeNumberHint(claim.domain, reservation.end + 1, reservations, taken));
            }
        }

        for (const ContentIdClaim &other : earlierClaims)
        {
            if (other.domain == claim.domain && other.id == claim.id)
            {
                problems.push_back(mine + " is taken by " + other.source.text() + ": the two mods cannot be on "
                    "together in any order until one is rebuilt with another number"
                    + freeNumberHint(claim.domain, claim.id + 1, reservations, taken));
            }
        }
    }

    return problems;
}

std::vector<std::string> contentModOwnedRecordProblems(
    const ContentModManifest &mod,
    const std::vector<const ContentModManifest *> &requiredMods)
{
    std::vector<std::string> problems;
    const auto owns = [](const ContentModManifest &owner, const std::string &domain, uint32_t id)
    {
        const ContentModIdRange *pRange = owner.findIdRange(domain);
        return pRange != nullptr && id >= pRange->begin && id <= pRange->end;
    };
    const auto rangeHint = [&mod](const std::string &domain)
    {
        const ContentModIdRange *pRange = mod.findIdRange(domain);
        return pRange != nullptr ? "inside its range " + rangeText(pRange->begin, pRange->end)
                                 : "inside idRanges " + domain + ", which the mod does not declare";
    };
    // The numbers of a value of a NumberList or Integer field, as the field reads them.
    const auto numbersOf = [](const ContentModField &field, const std::string &value)
    {
        std::vector<uint32_t> numbers;
        std::string normalized;

        if (!checkContentModFieldValue(field, value, normalized).empty())
        {
            return numbers;
        }

        std::istringstream stream(normalized);
        uint32_t number = 0;

        while (stream >> number)
        {
            numbers.push_back(number);
        }

        return numbers;
    };
    const auto checkQBits = [&](const std::vector<uint32_t> &qbits, const std::string &where)
    {
        for (const uint32_t qbit : qbits)
        {
            if (!owns(mod, "qbits", qbit))
            {
                problems.push_back(where + "QBit " + std::to_string(qbit) + " is not the mod's own: a mod sets and "
                    "clears its own QBits, " + rangeHint("qbits"));
            }
        }
    };

    for (const ContentModTableEntry &entry : mod.tables)
    {
        const ContentModTableDescriptor *pDescriptor = findContentModTable(entry.table);
        std::vector<ContentModRecord> records;
        std::string error;

        if (pDescriptor == nullptr
            || (entry.table != "item_effects" && entry.table != "kill_credits" && entry.table != "hand_ins"
                && entry.table != "roster")
            || !parseContentModRecords(entry.text, entry.operation, mod.id, entry.path, records, error))
        {
            continue;
        }

        for (const ContentModRecord &record : records)
        {
            for (const ContentModFieldValue &value : record.values)
            {
                const std::string where = entry.table + " " + entry.path + ":" + std::to_string(value.line) + ": ";
                const ContentModField *pField = pDescriptor->findField(value.field);

                if (pField == nullptr)
                {
                    continue;
                }

                if (value.field == "item_id")
                {
                    for (const uint32_t item : numbersOf(*pField, value.value))
                    {
                        if (!owns(mod, "items", item))
                        {
                            problems.push_back(where + "item " + std::to_string(item) + " is not the mod's own: a "
                                "mod gives bonuses to its own items, " + rangeHint("items"));
                        }
                    }
                }
                else if (value.field == "map")
                {
                    const std::string map = lowerAscii(value.value);
                    const bool ownMap = std::any_of(mod.maps.begin(), mod.maps.end(),
                        [&map](const ContentModMapEntry &candidate)
                        { return candidate.kind == ContentModMapKindNew && candidate.file == map; });

                    if (!ownMap)
                    {
                        problems.push_back(where + "map '" + value.value + "' is no new map of the mod: kill_credits "
                            "names the mod's own maps (maps: kind new); on a map of the game, give the added actor "
                            "on_killed");
                    }
                }
                else if (entry.table != "hand_ins" && entry.table != "roster"
                    && (value.field == "set_qbits" || value.field == "clear_qbits"))
                {
                    checkQBits(numbersOf(*pField, value.value), where);
                }
                else if (entry.table == "roster" && value.field == "unlock_qbit")
                {
                    std::vector<uint32_t> qbits = numbersOf(*pField, value.value);
                    std::erase(qbits, 0u);
                    checkQBits(qbits, where);
                }
                else if (entry.table == "hand_ins" && value.field == "recruit")
                {
                    // An adventurer of the mod or of a mod it requires: the game's own join their own NPCs.
                    for (const uint32_t recruit : numbersOf(*pField, value.value))
                    {
                        const bool owned = recruit == 0 || owns(mod, "roster", recruit)
                            || std::any_of(requiredMods.begin(), requiredMods.end(),
                                [&](const ContentModManifest *pRequired)
                                { return pRequired != nullptr && owns(*pRequired, "roster", recruit); });

                        if (!owned)
                        {
                            problems.push_back(where + "recruit " + std::to_string(recruit) + " is neither the mod's "
                                "own adventurer (" + rangeHint("roster") + ") nor one of a mod it requires");
                        }
                    }
                }
            }
        }
    }

    for (const ContentModMapEntry &map : mod.maps)
    {
        std::string error;
        const std::optional<std::vector<ContentModMapAddition>> additions = map.kind == ContentModMapKindOverlay
            ? parseContentModMapAdditions(map.operationsText, error) : std::nullopt;

        // A file that does not parse is the loader's to report, with its line.
        for (const ContentModMapAddition &addition : additions.value_or(std::vector<ContentModMapAddition>()))
        {
            const std::string where = map.operationsPath + ":" + std::to_string(addition.line) + ": ";

            if (addition.onKilled)
            {
                checkQBits(addition.onKilled->setQBits, where);
                checkQBits(addition.onKilled->clearQBits, where);
            }

            const bool houseOwned = addition.house == 0 || owns(mod, "houses", addition.house)
                || std::any_of(requiredMods.begin(), requiredMods.end(), [&](const ContentModManifest *pRequired)
                    { return pRequired != nullptr && owns(*pRequired, "houses", addition.house); });

            if (!houseOwned)
            {
                problems.push_back(where + "house " + std::to_string(addition.house) + " is neither the mod's own ("
                    + rangeHint("houses") + ") nor one of a mod it requires");
            }
        }
    }

    return problems;
}

const std::vector<ContentShippedIdTable> &contentShippedIdTables()
{
    static const std::vector<ContentShippedIdTable> Tables = []
    {
        std::vector<ContentShippedIdTable> tables;

        for (const std::string &name : contentModTableNames())
        {
            const ContentModTableDescriptor *pDescriptor = findContentModTable(name);
            const ContentModField *pField = pDescriptor != nullptr && !pDescriptor->idDomain.empty()
                && !pDescriptor->sourcePath.empty() ? pDescriptor->findField(pDescriptor->idField) : nullptr;

            if (pField != nullptr)
            {
                tables.push_back({pDescriptor->idDomain, pDescriptor->sourcePath, pField->column});
            }
        }

        // No mod adds an award or an autonote, but a mod's scripts write the ones in its ranges (ModLuaApi.yml).
        tables.push_back({"awards", "engine/data_tables/english/awards.txt", 0});
        tables.push_back({"autonotes", "engine/data_tables/english/autonote.txt", 0});
        return tables;
    }();
    return Tables;
}

void reserveContentShippedIds(
    const ContentShippedIdTable &table,
    const std::vector<std::vector<std::string>> &rows,
    std::vector<ContentIdReservation> &reservations,
    const std::string &owner)
{
    std::set<uint32_t> ids;

    for (const std::vector<std::string> &row : rows)
    {
        if (table.idColumn >= row.size())
        {
            continue;
        }

        const std::string &cell = row[table.idColumn];
        const size_t first = cell.find_first_not_of(" \t\r\n");
        const size_t last = cell.find_last_not_of(" \t\r\n");
        uint32_t id = 0;

        if (first == std::string::npos)
        {
            continue;
        }

        const char *pBegin = cell.data() + first;
        const char *pEnd = cell.data() + last + 1;

        if (std::from_chars(pBegin, pEnd, id).ptr == pEnd && id != 0)
        {
            ids.insert(id);
        }
    }

    const size_t slash = table.path.rfind('/');
    const std::string holder = !owner.empty() ? owner
        : "game " + (slash == std::string::npos ? table.path : table.path.substr(slash + 1));
    std::optional<ContentIdReservation> block;

    for (const uint32_t id : ids)
    {
        if (block && id == block->end + 1)
        {
            block->end = id;
            continue;
        }

        if (block)
        {
            reservations.push_back(*block);
        }

        block = contentIdReservation(holder, table.domain, id, id);
    }

    if (block)
    {
        reservations.push_back(*block);
    }
}

bool collectContentShippedIds(
    const std::function<std::optional<std::string>(const std::string &path)> &readText,
    std::vector<ContentIdReservation> &reservations,
    std::string &errorMessage,
    const std::set<std::string> &domains)
{
    for (const ContentShippedIdTable &table : contentShippedIdTables())
    {
        if (!domains.empty() && !domains.contains(table.domain))
        {
            continue;
        }

        const std::optional<std::string> text = readText(table.path);

        if (!text)
        {
            continue;
        }

        const std::optional<Engine::TextTable> parsed = Engine::TextTable::parseTabSeparated(*text);

        if (!parsed)
        {
            errorMessage = table.path + " cannot be read as a table";
            return false;
        }

        std::vector<std::vector<std::string>> rows;
        rows.reserve(parsed->getRowCount());

        for (size_t rowIndex = 0; rowIndex < parsed->getRowCount(); ++rowIndex)
        {
            rows.push_back(parsed->getRow(rowIndex));
        }

        reserveContentShippedIds(table, rows, reservations);
    }

    return true;
}

std::optional<ContentModRefusal> contentModRequirementVersionProblem(
    const ContentModRequirement &requirement,
    const ContentModVersion &installed)
{
    if (installed < requirement.minimumVersion)
    {
        return ContentModRefusal{{}, "it requires " + requirement.id + " " + requirement.versionText() + "; "
            + requirement.id + " " + installed.text() + " is installed: update " + requirement.id,
            ContentModProblemCode::RequiresVersion,
            {{"mod", requirement.id}, {"version", requirement.minimumVersion.text()},
                {"installed", installed.text()}}};
    }

    if (requirement.belowVersion && installed >= *requirement.belowVersion)
    {
        return ContentModRefusal{{}, "it requires " + requirement.id + " " + requirement.versionText() + "; "
            + requirement.id + " " + installed.text() + " is installed, which it was not made for: install a "
            "release of " + requirement.id + " below " + requirement.belowVersion->text() + ", or a release of this "
            "mod made for " + requirement.id + " " + installed.text(),
            ContentModProblemCode::RequiresVersionBelow,
            {{"mod", requirement.id}, {"version", requirement.minimumVersion.text()},
                {"below", requirement.belowVersion->text()}, {"installed", installed.text()}}};
    }

    return std::nullopt;
}

std::vector<ContentModRefusal> contentModRequirementProblems(
    const ContentModManifest &mod,
    const std::map<std::string, ContentModVersion> &installedVersions)
{
    std::vector<ContentModRefusal> problems;

    for (const ContentModRequirement &requirement : mod.requirements)
    {
        const auto installed = installedVersions.find(requirement.id);
        std::optional<ContentModRefusal> problem = installed != installedVersions.end()
            ? contentModRequirementVersionProblem(requirement, installed->second)
            : std::optional<ContentModRefusal>(ContentModRefusal{{}, "it requires " + requirement.id + " "
                + requirement.versionText() + ", which is not installed", ContentModProblemCode::RequiresMissing,
                {{"mod", requirement.id}, {"version", requirement.minimumVersion.text()}}});

        if (problem)
        {
            problem->id = mod.id;
            problems.push_back(std::move(*problem));
        }
    }

    return problems;
}

std::optional<ContentModRefusal> contentModLuaApiProblem(const ContentModManifest &mod, const ModLuaApi &api)
{
    if (!mod.luaApi.declared)
    {
        return std::nullopt;
    }

    const std::string wanted = std::to_string(mod.luaApi.major) + "." + std::to_string(mod.luaApi.minor);
    const std::optional<ContentModVersion> provided = parseContentModVersion(api.version);

    if (!provided || provided->major != mod.luaApi.major || provided->minor < mod.luaApi.minor)
    {
        const bool newer = provided && (mod.luaApi.major > provided->major
            || (mod.luaApi.major == provided->major && mod.luaApi.minor > provided->minor));
        return ContentModRefusal{{}, "its scripts need mod Lua API " + wanted + " (mod.yml lua_api) and this game "
            "has " + api.version + (newer ? ": update the game" : ": the mod needs a release for this API"),
            ContentModProblemCode::LuaApi, {{"api", wanted}, {"game", api.version}}};
    }

    for (const ContentModLuaFeature &feature : mod.luaApi.features)
    {
        const auto has = std::find_if(api.features.begin(), api.features.end(),
            [&feature](const ModLuaApiFeature &candidate) { return candidate.name == feature.name; });
        const uint32_t revision = has != api.features.end() ? has->revision : 0;

        if (revision < feature.revision)
        {
            return ContentModRefusal{{}, "its scripts need the mod Lua API feature " + feature.name
                + " at revision " + std::to_string(feature.revision) + " (mod.yml lua_api.features) and this game "
                + (revision == 0 ? "has no such feature" : "has revision " + std::to_string(revision))
                + ": update the game",
                ContentModProblemCode::LuaFeature, {{"feature", feature.name},
                    {"revision", std::to_string(feature.revision)}, {"game", std::to_string(revision)}}};
        }
    }

    return std::nullopt;
}

const ContentModRefusal *ContentModSelection::findRefusal(const std::string &id) const
{
    for (const ContentModRefusal &refusal : refused)
    {
        if (refusal.id == id)
        {
            return &refusal;
        }
    }

    return nullptr;
}

ContentModSelection resolveContentModSelection(
    const std::vector<ContentModManifest> &enabled,
    const ContentModSelectionContext &context)
{
    ContentModSelection selection;
    std::map<std::string, const ContentModManifest *> mods;
    std::map<std::string, size_t> positions;
    // The reservations, growing by the ranges of each mod that goes on.
    std::vector<ContentIdReservation> reservations = context.reservations;

    for (size_t index = 0; index < enabled.size(); ++index)
    {
        mods.emplace(enabled[index].id, &enabled[index]);
        positions.emplace(enabled[index].id, index);
    }

    // A refusal without its mod's id: the English reason and the player's code.
    const auto refusal = [](std::string reason, const char *pCode, ContentModProblemArgs args = {})
    {
        return ContentModRefusal{{}, std::move(reason), pCode, std::move(args)};
    };

    const auto requirementProblem = [&](const ContentModManifest &mod, const ContentModRequirement &requirement)
        -> std::optional<ContentModRefusal>
    {
        const std::string wanted = requirement.id + " " + (requirement.belowVersion
            ? requirement.versionText() : requirement.minimumVersion.text());
        const auto required = mods.find(requirement.id);
        const ContentModProblemArgs named = {{"mod", requirement.id}};

        if (required == mods.end())
        {
            if (contains(context.overlayModIds, requirement.id))
            {
                return refusal("it requires " + wanted + ", which is a format 1 mod: only a format 2 mod can be "
                    "required", ContentModProblemCode::RequiresKind, named);
            }

            if (contains(context.installedOffIds, requirement.id))
            {
                return refusal("it requires " + wanted + ", which is installed and off: switch it on (mods enable "
                    + requirement.id + ") and list it before " + mod.id + " in enabled.yml",
                    ContentModProblemCode::RequiresOff, named);
            }

            return refusal("it requires " + wanted + ", which is not installed", ContentModProblemCode::RequiresMissing,
                {{"mod", requirement.id}, {"version", requirement.minimumVersion.text()}});
        }

        if (required->second->isTranslationAddOn())
        {
            return refusal("it requires " + requirement.id + ", a translation add-on: gameplay never depends on a "
                "translation", ContentModProblemCode::RequiresKind, named);
        }

        if (positions.at(requirement.id) > positions.at(mod.id))
        {
            const std::string cycle = requirementCycle(mods, requirement.id, mod.id);

            if (!cycle.empty())
            {
                return refusal("its requirements form a cycle (" + cycle + "): one of the mods must drop its "
                    "requirement", ContentModProblemCode::RequiresCycle, named);
            }

            return refusal("it requires " + wanted + ", which enabled.yml lists after it: move " + requirement.id
                + " before " + mod.id, ContentModProblemCode::RequiresOrder, named);
        }

        if (const ContentModRefusal *pRefusal = selection.findRefusal(requirement.id))
        {
            return refusal("it requires " + wanted + ", which is refused (" + pRefusal->reason + ")",
                ContentModProblemCode::RequiresRefused, named);
        }

        return contentModRequirementVersionProblem(requirement, required->second->version);
    };

    // Whom the mod's numbers clash with, for the player: another mod that is on, else a block the game keeps.
    const auto idClash = [&](const ContentModManifest &mod, const std::vector<ContentIdClaim> &claims)
        -> std::optional<std::pair<const char *, ContentModProblemArgs>>
    {
        const std::vector<OwnedRange> ranges = rangesOf(mod);
        const auto ownerOf =
            [](const ContentIdReservation &reservation) -> std::pair<const char *, ContentModProblemArgs>
        {
            const size_t space = reservation.owner.find(' ');
            const std::string kind = reservation.owner.substr(0, space);
            const std::string name = space == std::string::npos ? std::string() : reservation.owner.substr(space + 1);

            if (kind == "mod")
            {
                return {ContentModProblemCode::IdClash, {{"mod", name}}};
            }

            return {ContentModProblemCode::IdReserved, {{"owner", name.empty() ? reservation.owner : name}}};
        };

        for (const OwnedRange &range : ranges)
        {
            for (const ContentIdReservation &reservation : reservations)
            {
                if (reservation.domain == range.domain && range.begin <= reservation.end
                    && reservation.begin <= range.end)
                {
                    return ownerOf(reservation);
                }
            }

            for (const ContentIdClaim &claim : selection.claims)
            {
                if (claim.domain == range.domain && claim.id >= range.begin && claim.id <= range.end)
                {
                    return std::pair<const char *, ContentModProblemArgs>{ContentModProblemCode::IdClash,
                        {{"mod", claim.mod}}};
                }
            }
        }

        for (const ContentIdClaim &claim : claims)
        {
            for (const ContentIdReservation &reservation : reservations)
            {
                if (reservation.domain == claim.domain && claim.id >= reservation.begin && claim.id <= reservation.end)
                {
                    return ownerOf(reservation);
                }
            }

            for (const ContentIdClaim &other : selection.claims)
            {
                if (other.domain == claim.domain && other.id == claim.id)
                {
                    return std::pair<const char *, ContentModProblemArgs>{ContentModProblemCode::IdClash,
                        {{"mod", other.mod}}};
                }
            }
        }

        return std::nullopt;
    };

    for (const ContentModManifest &mod : enabled)
    {
        if (mod.isTranslationAddOn())
        {
            continue;
        }

        std::optional<ContentModRefusal> problem;

        if (contains(context.packageIds, mod.id))
        {
            problem = refusal("its id is the id of one of this game's own packages: the mod needs another id",
                ContentModProblemCode::PackageId);
        }
        else if (std::string reason = contentModApiProblem(mod); !reason.empty())
        {
            problem = refusal(std::move(reason), ContentModProblemCode::Api,
                {{"api", std::to_string(mod.apiMajor) + "." + std::to_string(mod.apiMinor)},
                    {"game", std::to_string(ContentModApiMajor) + "." + std::to_string(ContentModApiMinor)}});
        }
        else if (std::string tableReason = contentModTableProblem(mod); !tableReason.empty())
        {
            problem = refusal(std::move(tableReason), ContentModProblemCode::Tables);
        }
        else if (std::optional<ContentModRefusal> luaProblem = contentModLuaApiProblem(mod, modLuaApi()))
        {
            problem = std::move(luaProblem);
        }

        for (size_t index = 0; !problem && context.worldsKnown && index < mod.worlds.size(); ++index)
        {
            if (!contains(context.worlds, mod.worlds[index]))
            {
                problem = refusal("it needs the world " + mod.worlds[index] + ", which this game does not have",
                    ContentModProblemCode::World, {{"world", mod.worlds[index]}});
            }
        }

        for (size_t index = 0; !problem && index < mod.requirements.size(); ++index)
        {
            problem = requirementProblem(mod, mod.requirements[index]);
        }

        std::vector<ContentIdClaim> claims;

        if (!problem)
        {
            claims = contentModFixedClaims(mod);
            // Every requirement is on by now, so each is in `mods`.
            std::vector<const ContentModManifest *> requiredMods;

            for (const ContentModRequirement &requirement : mod.requirements)
            {
                requiredMods.push_back(mods.at(requirement.id));
            }

            std::vector<std::string> problems =
                contentModIdProblems(mod, claims, reservations, selection.claims);
            const size_t idProblemCount = problems.size();
            const std::vector<std::string> recordProblems = contentModOwnedRecordProblems(mod, requiredMods);
            problems.insert(problems.end(), recordProblems.begin(), recordProblems.end());

            if (!problems.empty())
            {
                std::string reason = problems.front();

                for (size_t index = 1; index < problems.size(); ++index)
                {
                    reason += "; " + problems[index];
                }

                if (idProblemCount == 0)
                {
                    problem = refusal(std::move(reason), ContentModProblemCode::Records);
                }
                else if (auto clash = idClash(mod, claims))
                {
                    problem = refusal(std::move(reason), clash->first, std::move(clash->second));
                }
                else
                {
                    problem = refusal(std::move(reason), ContentModProblemCode::Ids);
                }
            }
        }

        if (!problem && selection.gameplay.size() >= SavedContentModLimit)
        {
            // A save records at most this many and its reader refuses more: with one more on, the game would write
            // saves it cannot load.
            const std::string limit = std::to_string(SavedContentModLimit);
            problem = refusal(limit + " gameplay mods are on already, and a save records no more: switch a mod off "
                "to play with this one", ContentModProblemCode::TooMany, {{"limit", limit}});
        }

        if (problem)
        {
            problem->id = mod.id;
            selection.refused.push_back(std::move(*problem));
            continue;
        }

        selection.gameplay.push_back(mod.id);
        selection.claims.insert(selection.claims.end(), claims.begin(), claims.end());

        for (const ContentModIdRange &range : mod.idRanges)
        {
            reservations.push_back(contentIdReservation("mod " + mod.id, range.domain, range.begin, range.end));
        }
    }

    // Translation add-ons after the gameplay selection: one is on when its target is, and waits otherwise.
    for (const ContentModManifest &mod : enabled)
    {
        if (!mod.isTranslationAddOn())
        {
            continue;
        }

        const ContentModProblemArgs target = {{"mod", mod.translationFor}};

        if (contains(context.packageIds, mod.id))
        {
            selection.refused.push_back({mod.id, "its id is the id of one of this game's own packages: the mod needs "
                "another id", ContentModProblemCode::PackageId, {}});
            continue;
        }

        if (const std::string apiProblem = contentModApiProblem(mod); !apiProblem.empty())
        {
            selection.refused.push_back({mod.id, apiProblem, ContentModProblemCode::Api,
                {{"api", std::to_string(mod.apiMajor) + "." + std::to_string(mod.apiMinor)},
                    {"game", std::to_string(ContentModApiMajor) + "." + std::to_string(ContentModApiMinor)}}});
            continue;
        }

        const auto targetMod = mods.find(mod.translationFor);

        if (targetMod != mods.end() && targetMod->second->isTranslationAddOn())
        {
            selection.refused.push_back({mod.id, "it translates " + mod.translationFor
                + ", which is a translation add-on itself", ContentModProblemCode::TranslatesAddOn, target});
        }
        else if (contains(selection.gameplay, mod.translationFor))
        {
            selection.translations.push_back(mod.id);
        }
        else if (targetMod != mods.end())
        {
            selection.inactive.push_back({mod.id, "it translates " + mod.translationFor + ", which is refused",
                ContentModProblemCode::WaitsRefused, target});
        }
        else if (contains(context.installedOffIds, mod.translationFor))
        {
            selection.inactive.push_back({mod.id, "it translates " + mod.translationFor + ", which is off",
                ContentModProblemCode::WaitsOff, target});
        }
        else
        {
            selection.inactive.push_back({mod.id, "it translates " + mod.translationFor + ", which is not installed",
                ContentModProblemCode::WaitsMissing, target});
        }
    }

    return selection;
}

std::optional<std::string> qualifyContentModReference(
    const std::string &reference,
    const std::string &kind,
    const ContentModReferenceScope &scope,
    std::string &errorMessage)
{
    const auto isLocalName = [](const std::string &name)
    {
        return !name.empty() && name.size() <= 64 && std::islower(static_cast<unsigned char>(name.front())) != 0
            && std::all_of(name.begin(), name.end(), [](unsigned char character)
                { return std::islower(character) != 0 || std::isdigit(character) != 0 || character == '_'; });
    };
    const size_t colon = reference.find(':');

    if (colon == std::string::npos)
    {
        if (!isLocalName(reference))
        {
            errorMessage = "'" + reference + "' is no " + kind + " name: lower case letters, digits and underscores";
            return std::nullopt;
        }

        return scope.mod + ":" + kind + "/" + reference;
    }

    const std::string owner = reference.substr(0, colon);
    const size_t slash = reference.find('/', colon + 1);
    const std::string referenceKind =
        slash == std::string::npos ? std::string() : reference.substr(colon + 1, slash - colon - 1);
    const std::string name = slash == std::string::npos ? std::string() : reference.substr(slash + 1);

    if (owner.empty() || referenceKind.empty() || name.empty() || name.find_first_of(":/") != std::string::npos)
    {
        errorMessage = "'" + reference + "' is no reference: write <owner>:<kind>/<name>, or the bare name of a "
            "record of this mod";
        return std::nullopt;
    }

    if (referenceKind != kind)
    {
        errorMessage = "'" + reference + "' names a " + referenceKind + " where a " + kind + " is expected";
        return std::nullopt;
    }

    if (contains(scope.translationAddOns, owner))
    {
        errorMessage = "'" + reference + "' names translation add-on " + owner + ", which owns no records";
        return std::nullopt;
    }

    if (owner != scope.mod && !contains(scope.packageIds, owner) && !contains(scope.requiredMods, owner))
    {
        errorMessage = "'" + reference + "' names a record of " + owner + ", which " + scope.mod
            + " does not require: add it to requires";
        return std::nullopt;
    }

    return owner + ":" + kind + "/" + name;
}

std::string contentModSaveRecordProblem(const ContentModSaveRecord &record)
{
    if (record.mods.size() > SavedContentModLimit || record.assignments.size() > SavedContentIdAssignmentLimit)
    {
        return "the save records more content mods or numbers than a game can have";
    }

    std::set<std::string> ids;

    for (const SavedContentMod &mod : record.mods)
    {
        if (!isValidContentModId(mod.id) || !ids.insert(mod.id).second || !parseContentModVersion(mod.version))
        {
            return "the save records content mod '" + mod.id + "' in a way this game does not write";
        }
    }

    std::set<std::pair<std::string, std::string>> symbols;
    std::set<std::pair<std::string, uint32_t>> numbers;

    for (const ContentIdAssignment &assignment : record.assignments)
    {
        if (!canonicalContentIdDomain(assignment.domain) || assignment.id == 0 || assignment.key.empty()
            || !symbols.emplace(assignment.domain, assignment.key).second
            || !numbers.emplace(assignment.domain, assignment.id).second)
        {
            return "the save binds " + assignment.domain + " " + assignment.key + " to "
                + std::to_string(assignment.id) + ", which no game writes";
        }
    }

    return {};
}

std::vector<SavedContentModCheck> checkSavedContentMods(
    const std::vector<SavedContentMod> &saved,
    const std::vector<SavedContentMod> &current)
{
    const auto find = [](const std::vector<SavedContentMod> &mods, const std::string &id) -> const SavedContentMod *
    {
        const auto mod = std::find_if(mods.begin(), mods.end(), [&id](const SavedContentMod &entry)
            { return entry.id == id; });
        return mod != mods.end() ? &*mod : nullptr;
    };
    std::vector<SavedContentModCheck> checks;
    bool differs = false;

    for (const SavedContentMod &mod : saved)
    {
        const SavedContentMod *pNow = find(current, mod.id);
        SavedContentModCheck check = {mod.id, mod.version, pNow != nullptr ? pNow->version : std::string(),
            SavedContentModStatus::Same};

        if (pNow == nullptr)
        {
            check.status = SavedContentModStatus::NotOn;
        }
        else if (pNow->version != mod.version)
        {
            check.status = SavedContentModStatus::OtherVersion;
        }
        else if (pNow->fingerprint != mod.fingerprint || pNow->saveSchema != mod.saveSchema)
        {
            check.status = SavedContentModStatus::OtherFiles;
        }

        differs = differs || check.status != SavedContentModStatus::Same;
        checks.push_back(std::move(check));
    }

    for (const SavedContentMod &mod : current)
    {
        if (find(saved, mod.id) == nullptr)
        {
            checks.push_back({mod.id, mod.version, mod.version, SavedContentModStatus::NotInSave});
            differs = true;
        }
    }

    // The same mods, in another order.
    if (!differs && saved != current)
    {
        for (SavedContentModCheck &check : checks)
        {
            check.status = SavedContentModStatus::Order;
        }
    }

    return checks;
}

std::string contentModSaveMismatch(const ContentModSaveRecord &saved, const ContentModSaveRecord &current)
{
    if (saved.mods == current.mods)
    {
        // Numbers bound to symbolic records are part of what the save was made with. No game assigns any yet, so a
        // save that carries some this game does not is no save of this selection.
        if (saved.assignments != current.assignments)
        {
            return "this save cannot be continued with the mods that are on: it binds "
                + std::to_string(saved.assignments.size()) + " numbers to the mods' records and this game binds "
                + std::to_string(current.assignments.size()) + " (the save was written by another build of the game)";
        }

        return {};
    }

    std::vector<std::string> problems;
    std::string order;

    for (const SavedContentModCheck &check : checkSavedContentMods(saved.mods, current.mods))
    {
        const std::string named = check.id + " " + check.version;

        switch (check.status)
        {
        case SavedContentModStatus::Same:
            break;
        case SavedContentModStatus::NotOn:
            problems.push_back("it needs mod " + named + ", which is not on: install it or switch it on, then start "
                "the game again");
            break;
        case SavedContentModStatus::OtherVersion:
            problems.push_back("it was made with mod " + named + " and " + check.currentVersion + " is on: install "
                + named + " to continue it");
            break;
        case SavedContentModStatus::OtherFiles:
            problems.push_back("mod " + named + " is not the one the save was made with: its files changed under the "
                "same version. Install the release the save was made with");
            break;
        case SavedContentModStatus::NotInSave:
            problems.push_back("it was made without mod " + check.id + ": switch " + check.id + " off to continue "
                "it, or start a new game with it");
            break;
        case SavedContentModStatus::Order:
            order += (order.empty() ? "" : ", ") + check.id;
            break;
        }
    }

    if (!order.empty())
    {
        problems.push_back("its mods were on in the order " + order + ": list them in that order in enabled.yml");
    }

    std::string text = "this save cannot be continued with the mods that are on: " + problems.front();

    for (size_t index = 1; index < problems.size(); ++index)
    {
        text += "; " + problems[index];
    }

    return text;
}

bool assignContentIds(
    const std::vector<ContentIdPool> &pools,
    const std::vector<ContentIdReservation> &reservations,
    const std::vector<ContentIdClaim> &fixedClaims,
    const std::vector<ContentIdAssignment> &saved,
    const std::vector<ContentIdSymbol> &symbols,
    std::vector<ContentIdAssignment> &assignments,
    std::vector<std::string> &problems)
{
    const size_t problemCount = problems.size();
    // Per lookup: each taken number and what holds it.
    std::map<std::string, std::map<uint32_t, std::string>> taken;
    std::map<std::string, const ContentIdPool *> poolByDomain;
    std::map<std::pair<std::string, std::string>, uint32_t> assigned;

    for (const ContentIdPool &pool : pools)
    {
        poolByDomain[pool.domain] = &pool;
    }

    for (const ContentIdClaim &claim : fixedClaims)
    {
        taken[claim.domain].emplace(claim.id, claim.source.text());
    }

    const auto groupSizeOf = [&poolByDomain](const std::string &domain) -> uint32_t
    {
        const auto pool = poolByDomain.find(domain);
        return pool != poolByDomain.end() ? std::max<uint32_t>(pool->second->groupSize, 1) : 1;
    };
    // What holds a number of the group that starts at `first`, or empty when all of it is free.
    const auto holderOf = [&](const std::string &domain, uint32_t first, uint32_t size) -> std::string
    {
        for (uint32_t id = first; id < first + size; ++id)
        {
            for (const ContentIdReservation &reservation : reservations)
            {
                if (reservation.domain == domain && id >= reservation.begin && id <= reservation.end)
                {
                    return reservation.owner + " (" + rangeText(reservation.begin, reservation.end) + ")";
                }
            }

            if (const auto holder = taken[domain].find(id); holder != taken[domain].end())
            {
                return holder->second;
            }
        }

        return {};
    };
    const auto take = [&](const std::string &domain, const std::string &key, uint32_t first, uint32_t size)
    {
        for (uint32_t id = first; id < first + size; ++id)
        {
            taken[domain].emplace(id, key);
        }

        assigned[{domain, key}] = first;
    };

    // The saved numbers first, exactly as saved.
    for (const ContentIdAssignment &binding : saved)
    {
        const uint32_t size = groupSizeOf(binding.domain);
        const std::string what = binding.domain + " " + std::to_string(binding.id) + " of " + binding.key;

        if (assigned.contains({binding.domain, binding.key}))
        {
            problems.push_back("the saved numbers name " + binding.key + " twice");
            continue;
        }

        if (binding.id == 0 || (binding.id - 1) % size != 0)
        {
            problems.push_back("the saved " + what + " is no number that lookup can hold");
            continue;
        }

        if (const std::string holder = holderOf(binding.domain, binding.id, size); !holder.empty())
        {
            problems.push_back("the saved " + what + " is taken by " + holder + " now: the save cannot be continued "
                "with this selection");
            continue;
        }

        take(binding.domain, binding.key, binding.id, size);
    }

    std::vector<ContentIdSymbol> ordered = symbols;
    std::sort(ordered.begin(), ordered.end(), [](const ContentIdSymbol &left, const ContentIdSymbol &right)
    {
        return std::tie(left.domain, left.key) < std::tie(right.domain, right.key);
    });
    std::map<std::string, uint32_t> nextFree;

    for (size_t index = 0; index < ordered.size(); ++index)
    {
        const ContentIdSymbol &symbol = ordered[index];

        if (index > 0 && ordered[index - 1].domain == symbol.domain && ordered[index - 1].key == symbol.key)
        {
            problems.push_back(symbol.domain + " " + symbol.key + " is defined twice");
            continue;
        }

        if (assigned.contains({symbol.domain, symbol.key}))
        {
            continue;
        }

        const auto pool = poolByDomain.find(symbol.domain);

        if (pool == poolByDomain.end())
        {
            problems.push_back(symbol.domain + " " + symbol.key + ": this game gives mods no numbers in that lookup");
            continue;
        }

        const uint32_t size = groupSizeOf(symbol.domain);
        // The first aligned group at or above the pool's start.
        uint32_t first = std::max(pool->second->begin, nextFree[symbol.domain]);
        first = first == 0 ? 1 : first;
        first += (size - (first - 1) % size) % size;
        bool placed = false;

        for (; first <= pool->second->end && pool->second->end - first >= size - 1; first += size)
        {
            if (holderOf(symbol.domain, first, size).empty())
            {
                take(symbol.domain, symbol.key, first, size);
                nextFree[symbol.domain] = first + size;
                placed = true;
                break;
            }
        }

        if (!placed)
        {
            problems.push_back("no free " + symbol.domain + " number is left for " + symbol.key + ": the mods' pool "
                + rangeText(pool->second->begin, pool->second->end) + " is used up. Switch a mod off");
        }
    }

    if (problems.size() != problemCount)
    {
        return false;
    }

    assignments.clear();

    for (const auto &[symbol, id] : assigned)
    {
        assignments.push_back({symbol.first, symbol.second, id});
    }

    return true;
}
}
