#include "game/gameplay/GameplayLootFilter.h"

#include "game/gameplay/CombatLog.h"
#include "game/party/Party.h"
#include "game/rules/GameRules.h"
#include "game/rules/ItemRules.h"
#include "game/tables/ItemTable.h"

#include <algorithm>

namespace OpenYAMM::Game
{
int meanPartyLevel(const Party *pParty)
{
    if (pParty == nullptr || pParty->members().empty())
    {
        return 0;
    }

    int total = 0;

    for (const Character &member : pParty->members())
    {
        total += int(member.level);
    }

    return total / int(pParty->members().size());
}

FilteredLoot filterDroppedLoot(
    InventoryItem &item,
    const ItemDefinition &definition,
    const Party *pParty,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable,
    bool generated)
{
    const ItemRules &rules = gameRulesFor(pParty).items;
    const RulesetLootFilter *pFilter = rules.lootFilter();
    // Only random drops, never placed rewards. An explicit ruleset filter takes precedence.
    const bool modFilter = generated && pParty && !pParty->modLootFilter.rules.empty()
        && (!pFilter || (pFilter->preset == RulesetLootFilterPreset::Off && !pFilter->goldKinds))
        && definition.value > 0 && definition.rarity == ItemRarity::Common && definition.setId.empty()
        && definition.effectProfile.empty() && !ItemRules::sparedByLootFilter(definition) && item.artifactId == 0;
    std::optional<LootFilterFacts> facts;
    if (pFilter)
    {
        facts = rules.lootFilterFacts(item, definition);
    }
    else if (modFilter && !item.standardEnchantId && !item.specialEnchantId)
    {
        facts.emplace();
        facts->type = lootItemType(definition.equipStat, definition.skillGroup);
        facts->rarity = 1;
    }
    if (modFilter)
    {
        pFilter = &pParty->modLootFilter;
    }

    if (!facts)
    {
        return {};
    }

    const int partyLevel = meanPartyLevel(pParty);
    const int value = rules.filteredLootGold(item, definition, pStandardTable, pSpecialTable);
    if (modFilter && value <= 0)
    {
        return {};
    }
    const int gold = std::max(1, value);

    if (RecentLootDrops *pRecent = rules.recentLootDrops())
    {
        pRecent->add({*facts, partyLevel, gold});
    }

    FilteredLoot result;
    result.verdict = evaluateLootFilter(*pFilter, *facts, partyLevel);

    if (result.verdict == LootFilterVerdict::Ground)
    {
        item.rulesetFields.lootFiltered = 1;
    }
    else if (result.verdict == LootFilterVerdict::Gold)
    {
        result.gold = uint32_t(gold);

        if (CombatLog *pLog = boundCombatLog())
        {
            CombatLogEntry entry;
            entry.kind = CombatLogKind::Loot;
            entry.target = definition.name;
            entry.rarity = lootFilterRarityName(facts->rarity);
            entry.amount = gold;

            // nameColor is 0xRRGGBB; the panel's colours are ABGR.
            if (const std::optional<uint32_t> color = rules.nameColor(item))
            {
                entry.rarityColor =
                    0xff000000u | ((*color & 0xffu) << 16) | (*color & 0xff00u) | ((*color >> 16) & 0xffu);
            }

            pLog->add(std::move(entry), false);
        }
    }

    return result;
}
}
