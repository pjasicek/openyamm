#include "game/tables/RosterTable.h"

#include "game/tables/ClassSkillTable.h"

#include <algorithm>
#include <cctype>
#include <cstdlib>
#include <optional>
#include <string_view>

namespace OpenYAMM::Game
{
namespace
{
constexpr size_t OptionalColumnsBegin = 125;
constexpr std::string_view SpellsSuffix = " spells";

struct NamedColumn
{
    std::string skillName;
    size_t column = 0;
};

std::string trimCopy(const std::string &value)
{
    size_t start = 0;

    while (start < value.size() && std::isspace(static_cast<unsigned char>(value[start])) != 0)
    {
        ++start;
    }

    size_t end = value.size();

    while (end > start && std::isspace(static_cast<unsigned char>(value[end - 1])) != 0)
    {
        --end;
    }

    return value.substr(start, end - start);
}

std::string normalizeName(const std::string &text)
{
    std::string normalized;
    normalized.reserve(text.size());

    bool previousWasSpace = true;

    for (char character : text)
    {
        const unsigned char unsignedCharacter = static_cast<unsigned char>(character);

        if (std::isspace(unsignedCharacter) != 0)
        {
            if (!previousWasSpace)
            {
                normalized.push_back(' ');
                previousWasSpace = true;
            }

            continue;
        }

        normalized.push_back(static_cast<char>(std::tolower(unsignedCharacter)));
        previousWasSpace = false;
    }

    if (!normalized.empty() && normalized.back() == ' ')
    {
        normalized.pop_back();
    }

    return normalized;
}

bool parseUnsigned(const std::string &text, uint32_t &value)
{
    const std::string trimmed = trimCopy(text);

    if (trimmed.empty() || trimmed[0] == '#')
    {
        return false;
    }

    char *pEnd = nullptr;
    const unsigned long parsed = std::strtoul(trimmed.c_str(), &pEnd, 10);

    if (pEnd == trimmed.c_str() || *pEnd != '\0')
    {
        return false;
    }

    value = static_cast<uint32_t>(parsed);
    return true;
}

RosterEntry::StartingItem decodeRosterStartingItem(uint32_t rawValue)
{
    RosterEntry::StartingItem item = {};
    item.rawValue = rawValue;
    item.itemId = rawValue % 1000u;
    item.enchantmentLevel = rawValue / 1000u;

    if (item.itemId == 0)
    {
        item.itemId = rawValue;
        item.enchantmentLevel = 0;
    }

    return item;
}

std::string resolveRosterClassName(const std::string &classToken, const ClassSkillTable *pClassSkillTable)
{
    uint32_t classId = 0;

    if (pClassSkillTable != nullptr && parseUnsigned(classToken, classId))
    {
        const std::optional<std::string> className = pClassSkillTable->classNameForId(classId);

        if (className)
        {
            return *className;
        }
    }

    return classToken;
}
}

bool RosterTable::loadFromRows(
    const std::vector<std::vector<std::string>> &rows,
    const ClassSkillTable *pClassSkillTable)
{
    m_entries.clear();
    std::vector<NamedColumn> skillColumns;
    std::vector<NamedColumn> spellColumns;

    if (rows.size() > 1)
    {
        const std::vector<std::string> &headerRow = rows[1];

        for (size_t columnIndex = 22; columnIndex < 100 && columnIndex < headerRow.size(); columnIndex += 2)
        {
            skillColumns.push_back({canonicalSkillName(headerRow[columnIndex]), columnIndex});
        }

        for (size_t columnIndex = 100; columnIndex <= 111 && columnIndex < headerRow.size(); ++columnIndex)
        {
            spellColumns.push_back({canonicalSkillName(headerRow[columnIndex]), columnIndex});
        }

        // Optional columns after the original's: "<Skill>" over a mastery and a level cell, "<School> spells" over a
        // count. A row may end before them.
        for (size_t columnIndex = OptionalColumnsBegin; columnIndex < headerRow.size(); ++columnIndex)
        {
            const std::string name = trimCopy(headerRow[columnIndex]);

            if (name.ends_with(SpellsSuffix))
            {
                spellColumns.push_back(
                    {canonicalSkillName(name.substr(0, name.size() - SpellsSuffix.size())), columnIndex});
            }
            else if (!name.empty())
            {
                skillColumns.push_back({canonicalSkillName(name), columnIndex});
            }
        }
    }

    for (const std::vector<std::string> &row : rows)
    {
        if (row.size() <= 21)
        {
            continue;
        }

        uint32_t id = 0;

        if (!parseUnsigned(row[0], id) || id == 0)
        {
            continue;
        }

        RosterEntry entry = {};
        entry.id = id;
        entry.name = row[1];
        entry.className = resolveRosterClassName(row[2], pClassSkillTable);
        entry.blurb = row.size() > 123 ? row[123] : "";

        if (entry.name.empty() || entry.name == "Placeholder")
        {
            continue;
        }

        parseUnsigned(row[3], entry.birthYear);
        parseUnsigned(row[4], entry.pictureId);
        if (row.size() > 5)
        {
            uint32_t voiceId = 0;

            if (parseUnsigned(row[5], voiceId))
            {
                entry.voiceId = static_cast<int32_t>(voiceId);
            }
        }
        parseUnsigned(row[6], entry.experience);
        parseUnsigned(row[7], entry.level);
        parseUnsigned(row[8], entry.might);
        parseUnsigned(row[9], entry.intellect);
        parseUnsigned(row[10], entry.personality);
        parseUnsigned(row[11], entry.endurance);
        parseUnsigned(row[12], entry.speed);
        parseUnsigned(row[13], entry.accuracy);
        parseUnsigned(row[14], entry.luck);
        uint32_t fireResistance = 0;
        uint32_t airResistance = 0;
        uint32_t waterResistance = 0;
        uint32_t earthResistance = 0;
        uint32_t mindResistance = 0;
        uint32_t bodyResistance = 0;
        parseUnsigned(row[15], fireResistance);
        parseUnsigned(row[16], airResistance);
        parseUnsigned(row[17], waterResistance);
        parseUnsigned(row[18], earthResistance);
        parseUnsigned(row[19], mindResistance);
        parseUnsigned(row[20], bodyResistance);
        entry.baseResistances.fire = static_cast<int>(fireResistance);
        entry.baseResistances.air = static_cast<int>(airResistance);
        entry.baseResistances.water = static_cast<int>(waterResistance);
        entry.baseResistances.earth = static_cast<int>(earthResistance);
        entry.baseResistances.mind = static_cast<int>(mindResistance);
        entry.baseResistances.body = static_cast<int>(bodyResistance);
        parseUnsigned(row[21], entry.skillPoints);
        if (row.size() > 112)
        {
            parseUnsigned(row[112], entry.unlockQuestBitId);
        }
        entry.level = std::max<uint32_t>(1, entry.level);

        for (const NamedColumn &skillColumn : skillColumns)
        {
            const size_t masteryColumn = skillColumn.column;
            const size_t levelColumn = masteryColumn + 1;

            if (levelColumn >= row.size() || skillColumn.skillName.empty())
            {
                continue;
            }

            const SkillMastery mastery = parseSkillMasteryToken(row[masteryColumn]);
            uint32_t level = 0;

            if (mastery == SkillMastery::None || !parseUnsigned(row[levelColumn], level) || level == 0)
            {
                continue;
            }

            CharacterSkill skill = {};
            skill.name = skillColumn.skillName;
            skill.level = level;
            skill.mastery = mastery;
            entry.skills[skill.name] = std::move(skill);
        }

        for (const NamedColumn &spellColumn : spellColumns)
        {
            const size_t columnIndex = spellColumn.column;

            if (columnIndex >= row.size() || spellColumn.skillName.empty())
            {
                continue;
            }

            uint32_t knownSpellCount = 0;

            if (!parseUnsigned(row[columnIndex], knownSpellCount) || knownSpellCount == 0)
            {
                continue;
            }

            entry.knownSpellCounts[spellColumn.skillName] = knownSpellCount;
        }

        if (row.size() > 113)
        {
            for (size_t columnIndex = 113; columnIndex < std::min<size_t>(123, row.size()); ++columnIndex)
            {
                uint32_t itemId = 0;

                if (parseUnsigned(row[columnIndex], itemId) && itemId != 0)
                {
                    RosterEntry::StartingItem item = decodeRosterStartingItem(itemId);
                    entry.startingItems.push_back(item);
                    entry.startingInventoryItemIds.push_back(item.itemId);
                }
            }
        }

        m_entries[entry.id] = std::move(entry);
    }

    return !m_entries.empty();
}

const RosterEntry *RosterTable::get(uint32_t rosterId) const
{
    const std::unordered_map<uint32_t, RosterEntry>::const_iterator it = m_entries.find(rosterId);

    if (it == m_entries.end())
    {
        return nullptr;
    }

    return &it->second;
}

const RosterEntry *RosterTable::findByName(const std::string &name) const
{
    const std::string normalizedName = normalizeName(name);

    if (normalizedName.empty())
    {
        return nullptr;
    }

    for (const auto &[rosterId, entry] : m_entries)
    {
        (void)rosterId;

        if (normalizeName(entry.name) == normalizedName)
        {
            return &entry;
        }
    }

    return nullptr;
}

std::vector<const RosterEntry *> RosterTable::getEntriesSortedById() const
{
    std::vector<const RosterEntry *> entries;
    entries.reserve(m_entries.size());

    for (const auto &[id, entry] : m_entries)
    {
        static_cast<void>(id);
        entries.push_back(&entry);
    }

    std::sort(
        entries.begin(),
        entries.end(),
        [](const RosterEntry *pLeft, const RosterEntry *pRight)
        {
            if (pLeft == nullptr || pRight == nullptr)
            {
                return pLeft != nullptr;
            }

            return pLeft->id < pRight->id;
        });
    return entries;
}
}
