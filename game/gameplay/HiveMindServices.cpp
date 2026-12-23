#include "game/gameplay/HiveMindServices.h"

#include "engine/Localization.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/MasteryTeacherDialog.h"
#include "game/items/InventoryItemUseRuntime.h"
#include "game/items/PriceCalculator.h"
#include "game/party/Party.h"
#include "game/party/SpellSchool.h"
#include "game/rules/GameRules.h"
#include "game/tables/ClassSkillTable.h"
#include "game/tables/HouseTable.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game::HiveMindServices
{
namespace
{
constexpr int MinutesPerDay = 24 * 60;

const Character *merchantMember(const Party &party)
{
    if (const Character *pRulesMerchant = PriceCalculator::rulesMerchantMember(party))
    {
        return pRulesMerchant;
    }

    const Character *pMerchant = party.bestSharedSkillMember(SharedSkill::Merchant);
    return pMerchant != nullptr ? pMerchant : party.activeMember();
}

std::string skillName(const std::string &skill)
{
    return Engine::localize(displaySkillName(skill), "skill");
}

std::string rankName(SkillMastery mastery)
{
    return Engine::localize(masteryDisplayName(mastery), "mastery");
}

std::string className(const Character &member)
{
    return Engine::localize(displayClassName(member.className), "class");
}

SkillMastery nextRank(SkillMastery mastery)
{
    return mastery >= SkillMastery::Grandmaster ? SkillMastery::None : SkillMastery(int(mastery) + 1);
}

// The best rank the class line ever reaches in the skill (the promoted class's included).
SkillMastery lineCap(const Party &party, const Character &member, const ClassSkillTable &classSkillTable,
    const std::string &skill)
{
    const SkillMastery now = party.rules().skills.masteryCap(member, skill,
        classSkillTable.getEffectiveCap(member.className, member.raceId, skill));
    const SkillMastery promoted = classSkillTable.getHighestPromotionCap(member.className, skill);
    return std::max(now, promoted);
}

void shortOf(const Gold &gold, Offer &offer)
{
    if (gold.total() < offer.price)
    {
        offer.state = OfferState::Short;
        offer.reason = Engine::tr("Short {gold} gold", {{"gold", formatGold(offer.price - gold.total())}});
    }
    else
    {
        offer.state = OfferState::Available;
    }
}

Offer skillOffer(const Party &party, size_t memberIndex, const Character &member, const std::string &skill,
    const HiveMindTable &table, const ClassSkillTable &classSkillTable, const NpcDialogTable &npcDialogTable,
    const Gold &gold)
{
    Offer offer;
    offer.skill = skill;
    const CharacterSkill *pSkill = member.findSkill(skill);

    if (pSkill == nullptr)
    {
        offer.kind = OfferKind::Skill;
        offer.mastery = SkillMastery::Normal;
        HouseEntry guild;
        guild.priceMultiplier = table.skillPriceMultiplier();
        offer.price = PriceCalculator::skillLearningPrice(merchantMember(party), guild, true);

        if (!party.canMemberLearnSkill(memberIndex, skill))
        {
            offer.state = OfferState::Never;
            offer.reason = Engine::tr("Not for a {class}", {{"class", className(member)}});
            return offer;
        }

        shortOf(gold, offer);
        return offer;
    }

    offer.kind = OfferKind::Rank;
    offer.mastery = nextRank(pSkill->mastery);

    if (offer.mastery == SkillMastery::None)
    {
        offer.mastery = pSkill->mastery;
        offer.state = OfferState::Known;
        return offer;
    }

    if (lineCap(party, member, classSkillTable, skill) < offer.mastery)
    {
        // The skill's last rank for this line is reached: shown as known.
        offer.mastery = pSkill->mastery;
        offer.state = OfferState::Known;
        return offer;
    }

    SkillMasteryTrainingRequest request;
    request.skillName = skill;
    request.targetMastery = offer.mastery;
    request.checkGold = false;
    const std::optional<MasteryTeacherEvaluation> evaluation =
        evaluateSkillMasteryTraining(request, party, memberIndex, classSkillTable, npcDialogTable);
    offer.price = evaluation ? evaluation->cost : 0;

    if (evaluation && evaluation->approved)
    {
        shortOf(gold, offer);
        return offer;
    }

    offer.state = OfferState::Later;
    const SkillMastery classCap = party.rules().skills.masteryCap(member, skill,
        classSkillTable.getEffectiveCap(member.className, member.raceId, skill));
    const uint32_t requiredLevel = party.rules().skills.masteryRequiredLevel(skill, offer.mastery);

    if (classCap < offer.mastery)
    {
        offer.reason = Engine::tr("Needs the promotion");
    }
    else if (pSkill->level < requiredLevel)
    {
        offer.reason = Engine::tr("Needs {skill} {level}", {{"skill", skillName(skill)}, {"level", requiredLevel}});
    }
    else
    {
        offer.reason = evaluation ? evaluation->displayText : Engine::tr("Not yet");
    }

    return offer;
}

Offer spellOffer(const Party &party, const Character &member, uint32_t spellId, const HiveMindTable &table,
    const ClassSkillTable &classSkillTable, const Gold &gold)
{
    Offer offer;
    offer.kind = OfferKind::Spell;
    offer.spellId = spellId;
    const std::optional<std::string> school = resolveMagicSkillName(spellId);
    offer.skill = school.value_or(std::string());
    offer.mastery = std::max(SkillMastery::Normal, InventoryItemUseRuntime::requiredMasteryForSpell(spellId));
    const std::optional<std::pair<uint32_t, uint32_t>> range =
        school ? spellIdRangeForMagicSkill(*school) : std::nullopt;
    offer.price = table.spellPrice(range && spellId >= range->first ? spellId - range->first : 0);

    if (member.knowsSpell(spellId))
    {
        offer.state = OfferState::Known;
        return offer;
    }

    if (!school || lineCap(party, member, classSkillTable, *school) < offer.mastery)
    {
        offer.state = OfferState::Never;
        offer.reason = Engine::tr("Not for a {class}", {{"class", className(member)}});
        return offer;
    }

    switch (InventoryItemUseRuntime::checkSpellbookLearn(member, spellId))
    {
        case SpellbookLearnCheck::ClassReadsNoBooks:
            offer.state = OfferState::Later;
            offer.reason = Engine::tr("Comes with the rank");
            return offer;

        case SpellbookLearnCheck::NoSkill:
            offer.state = OfferState::Later;
            offer.reason = Engine::tr("Needs {skill}", {{"skill", skillName(*school)}});
            return offer;

        case SpellbookLearnCheck::MasteryTooLow:
            offer.state = OfferState::Later;
            offer.reason = Engine::tr("Needs {rank} {skill}",
                {{"rank", rankName(offer.mastery)}, {"skill", skillName(*school)}});
            return offer;

        case SpellbookLearnCheck::AlreadyKnown:
            offer.state = OfferState::Known;
            return offer;

        case SpellbookLearnCheck::CanLearn:
            break;
    }

    shortOf(gold, offer);
    return offer;
}

// Pays a price from the purse, the Hoard covering what the purse lacks.
bool pay(Party &party, int price, GoldReason reason)
{
    if (partyGold(party).total() < price)
    {
        return false;
    }

    drawFromHoard(party, price);
    party.addGold(-price, reason);
    return true;
}

float trainingMinutes(float gameMinutes)
{
    // A week, to the next dawn (5 am) and four hours more: a training hall's round (HouseInteraction).
    int minuteOfDay = int(std::floor(gameMinutes)) % MinutesPerDay;
    minuteOfDay += minuteOfDay < 0 ? MinutesPerDay : 0;
    int untilDawn = 5 * 60 - minuteOfDay;
    untilDawn += untilDawn <= 0 ? MinutesPerDay : 0;
    return 7.0f * MinutesPerDay + float(untilDawn) + 4.0f * 60.0f;
}

bool carriesItem(const Party &party, uint32_t itemId, uint32_t count)
{
    return party.inventoryItemCount(itemId) >= int(count);
}

bool hasFollower(const Party &party, uint32_t npcId)
{
    return party.hasHiredNpcFollower(npcId);
}

bool setBit(Party &party, uint32_t qbit, bool value)
{
    if (qbit == 0 || party.campaign().hasQuestBit(qbit) == value)
    {
        return false;
    }

    party.campaign().setQuestBit(qbit, value);
    return true;
}

bool given(const Party &party, const HiveMindDirective &directive)
{
    return party.campaign().hasQuestBit(directive.qbit) || party.campaign().hasQuestBit(directive.doneQBit);
}
}

Gold partyGold(const Party &party)
{
    return {party.gold(), party.bankGold()};
}

int drawFromHoard(Party &party, int price)
{
    const int lacking = std::min(price - party.gold(), party.bankGold());
    return lacking > 0 ? party.withdrawBankGold(lacking) : 0;
}

void returnToHoard(Party &party, int amount)
{
    if (amount > 0)
    {
        party.depositGoldToBank(amount);
    }
}

size_t purgedCities(const Party &party, const HiveMindTable &table)
{
    return size_t(std::count_if(table.purgeQBits().begin(), table.purgeQBits().end(),
        [&party](uint32_t qbit) { return party.campaign().hasQuestBit(qbit); }));
}

uint32_t trainingLimit(const Party &party, const HiveMindTable &table)
{
    return table.trainingLimit(party.rules().monsters.scriptInfo(0).rulesetId, purgedCities(party, table));
}

bool silenced(const Party &party, const HiveMindTable &table)
{
    return table.silenceQBit() != 0 && party.campaign().hasQuestBit(table.silenceQBit());
}

std::vector<Offer> mindOffers(const Party &party, size_t memberIndex, const HiveMindMind &mind,
    const HiveMindTable &table, const ClassSkillTable &classSkillTable, const NpcDialogTable &npcDialogTable)
{
    std::vector<Offer> offers;
    const Character *pMember = party.member(memberIndex);

    if (pMember == nullptr)
    {
        return offers;
    }

    const Gold gold = partyGold(party);

    for (const std::string &skill : mind.skills)
    {
        offers.push_back(
            skillOffer(party, memberIndex, *pMember, skill, table, classSkillTable, npcDialogTable, gold));
    }

    for (uint32_t spellId : mind.spells)
    {
        offers.push_back(spellOffer(party, *pMember, spellId, table, classSkillTable, gold));
    }

    return offers;
}

MindSummary summarizeMind(const Party &party, size_t memberIndex, const HiveMindMind &mind,
    const std::vector<Offer> &offers)
{
    MindSummary summary;
    const Character *pMember = party.member(memberIndex);

    for (const Offer &offer : offers)
    {
        summary.available += offer.state == OfferState::Available ? 1 : 0;

        if (offer.state != OfferState::Never)
        {
            summary.glow = std::max(summary.glow, offer.state == OfferState::Available ? MindGlow::Glowing
                : offer.state == OfferState::Known ? summary.glow : MindGlow::Quiet);
        }

        if (offer.kind == OfferKind::Spell && offer.state == OfferState::Known)
        {
            ++summary.strands;
            summary.bestRank = std::max(summary.bestRank, offer.mastery);
        }
    }

    // A skill's strands: one per rank the member holds in it.
    for (const std::string &skill : mind.skills)
    {
        const CharacterSkill *pSkill = pMember != nullptr ? pMember->findSkill(skill) : nullptr;

        if (pSkill != nullptr && pSkill->mastery != SkillMastery::None)
        {
            summary.strands += size_t(pSkill->mastery);
            summary.bestRank = std::max(summary.bestRank, pSkill->mastery);
        }
    }

    return summary;
}

bool learnOffer(Party &party, size_t memberIndex, const Offer &offer, const HiveMindTable &table,
    const ClassSkillTable &classSkillTable, const NpcDialogTable &npcDialogTable, std::string &message)
{
    const Character *pMember = party.member(memberIndex);

    if (pMember == nullptr)
    {
        return false;
    }

    // The offer as it stands now: gold or skills may have changed since it was shown.
    const Gold gold = partyGold(party);
    const Offer current = offer.kind == OfferKind::Spell
        ? spellOffer(party, *pMember, offer.spellId, table, classSkillTable, gold)
        : skillOffer(party, memberIndex, *pMember, offer.skill, table, classSkillTable, npcDialogTable, gold);

    if (current.state != OfferState::Available || current.kind != offer.kind || current.mastery != offer.mastery)
    {
        message = current.reason.empty() ? Engine::tr("That cannot be learned now.") : current.reason;
        return false;
    }

    const std::string name = pMember->displayName();

    switch (current.kind)
    {
        case OfferKind::Skill:
        {
            if (!pay(party, current.price, GoldReason::Guild))
            {
                return false;
            }

            party.learnMemberSkill(memberIndex, current.skill);
            message = Engine::tr("{name} learns {skill}.", {{"name", name}, {"skill", skillName(current.skill)}});
            return true;
        }

        case OfferKind::Rank:
        {
            SkillMasteryTrainingRequest request;
            request.skillName = current.skill;
            request.targetMastery = current.mastery;
            request.requiredGold = uint32_t(current.price);
            // The teacher's own path: the price is in the purse once the Hoard has covered the rest.
            const int drawn = drawFromHoard(party, current.price);

            if (!applySkillMasteryTraining(request, party, memberIndex, classSkillTable, npcDialogTable, message))
            {
                returnToHoard(party, drawn);
                return false;
            }

            return true;
        }

        case OfferKind::Spell:
        {
            if (!pay(party, current.price, GoldReason::Guild))
            {
                return false;
            }

            party.member(memberIndex)->learnSpell(current.spellId);
            message = Engine::tr("{name} learns a new spell.", {{"name", name}});
            return true;
        }
    }

    return false;
}

TrainingQuote trainingQuote(const Party &party, size_t memberIndex, const HiveMindTable &table)
{
    TrainingQuote quote;
    const Character *pMember = party.member(memberIndex);

    if (pMember == nullptr)
    {
        return quote;
    }

    quote.level = pMember->level;
    quote.limit = trainingLimit(party, table);
    HouseEntry hall;
    hall.priceMultiplier = party.rules().skills.trainingPriceMultiplier(*pMember, table.trainingPriceMultiplier());
    quote.price = PriceCalculator::trainingPrice(pMember, merchantMember(party), hall);
    quote.experienceToSpare = int64_t(pMember->experience)
        - int64_t(party.rules().experience.experienceForNextLevel(pMember->level));

    if (quote.limit > 0 && pMember->level >= quote.limit)
    {
        quote.reason = Engine::tr("The Queen trains you to level {level} until another city falls.",
            {{"level", quote.limit}});
    }
    else if (quote.experienceToSpare < 0)
    {
        quote.reason = Engine::tr("You need {experience} more experience to train to level {level}.",
            {{"experience", -quote.experienceToSpare}, {"level", pMember->level + 1}});
    }
    else if (!GameMechanics::canAct(*pMember))
    {
        quote.reason = Engine::tr("{name} cannot train like this.", {{"name", pMember->displayName()}});
    }
    else if (partyGold(party).total() < quote.price)
    {
        quote.reason = Engine::tr("Short {gold} gold", {{"gold", formatGold(quote.price - partyGold(party).total())}});
    }
    else
    {
        quote.allowed = true;
    }

    return quote;
}

bool trainActiveMember(Party &party, const HiveMindTable &table, IGameplayWorldRuntime *pWorldRuntime,
    std::string &message)
{
    const TrainingQuote quote = trainingQuote(party, party.activeMemberIndex(), table);

    if (!quote.allowed)
    {
        message = quote.reason;
        return false;
    }

    const int drawn = drawFromHoard(party, quote.price);
    uint32_t newLevel = 0;
    uint32_t skillPoints = 0;

    if (!party.trainActiveMember(quote.limit, newLevel, skillPoints))
    {
        returnToHoard(party, drawn);
        message = Engine::tr("Training is not available right now.");
        return false;
    }

    party.addGold(-quote.price, GoldReason::Training);
    party.restAndHealAll();

    // With other players in the world the clock is everyone's: training takes no time, as in a hall.
    if (pWorldRuntime != nullptr && !pWorldRuntime->sharedWithOtherPlayers())
    {
        const float minutes =
            party.rules().experience.trainingDurationMinutes(trainingMinutes(pWorldRuntime->gameMinutes()));
        pWorldRuntime->advanceGameMinutes(minutes);
        party.advanceTimedStates(minutes * 60.0f);
    }

    message = Engine::tr("{name} is now level {level} and has earned {points} skill points!",
        {{"name", party.activeMember()->displayName()}, {"level", newLevel}, {"points", skillPoints}});
    return true;
}

bool objectiveDone(const Party &party, const HiveMindObjective &objective)
{
    if (objective.itemId != 0)
    {
        return carriesItem(party, objective.itemId, objective.count);
    }

    if (objective.followerNpcId != 0)
    {
        return hasFollower(party, objective.followerNpcId);
    }

    if (objective.autonote != 0)
    {
        return party.campaign().hasAutonote(objective.autonote);
    }

    return objectiveProgress(party, objective) >= objective.need;
}

uint32_t objectiveProgress(const Party &party, const HiveMindObjective &objective)
{
    if (objective.itemId != 0)
    {
        return uint32_t(std::max(0, party.inventoryItemCount(objective.itemId)));
    }

    if (objective.followerNpcId != 0)
    {
        return hasFollower(party, objective.followerNpcId) ? 1 : 0;
    }

    if (objective.autonote != 0)
    {
        return party.campaign().hasAutonote(objective.autonote) ? 1 : 0;
    }

    return uint32_t(std::count_if(objective.qbits.begin(), objective.qbits.end(),
        [&party](uint32_t qbit) { return party.campaign().hasQuestBit(qbit); }));
}

DirectiveState directiveState(const Party &party, const HiveMindDirective &directive)
{
    if (party.campaign().hasQuestBit(directive.doneQBit) && !directive.repeatable)
    {
        return DirectiveState::Done;
    }

    if (!given(party, directive))
    {
        return DirectiveState::Hidden;
    }

    const bool ready = std::all_of(directive.objectives.begin(), directive.objectives.end(),
        [&party](const HiveMindObjective &objective) { return objectiveDone(party, objective); });
    return ready ? DirectiveState::Ready : DirectiveState::Open;
}

bool anyDirectiveToReport(const Party &party, const HiveMindTable &table)
{
    return std::any_of(table.directives().begin(), table.directives().end(),
        [&party](const HiveMindDirective &directive)
        {
            return directive.handIn == HiveMindHandIn::Report
                && directiveState(party, directive) == DirectiveState::Ready;
        });
}

DirectiveResult reportDirective(Party &party, const HiveMindTable &table, const HiveMindDirective &directive,
    uint32_t continentId)
{
    DirectiveResult result;

    if (directiveState(party, directive) != DirectiveState::Ready)
    {
        result.message = directiveState(party, directive) == DirectiveState::Done
            ? Engine::tr("That is done.")
            : Engine::tr("That is not done yet.");
        return result;
    }

    // A repeatable hand-in pays once per count of its first item objective carried (eggs).
    int times = 1;

    if (directive.handIn == HiveMindHandIn::Secretary)
    {
        if (directive.repeatable)
        {
            for (const HiveMindObjective &objective : directive.objectives)
            {
                if (objective.itemId != 0)
                {
                    times = std::max(1, party.inventoryItemCount(objective.itemId) / int(objective.count));
                    break;
                }
            }
        }

        for (const HiveMindObjective &objective : directive.objectives)
        {
            if (objective.itemId != 0)
            {
                party.removeItem(objective.itemId, objective.count * uint32_t(times));
            }

            if (objective.followerNpcId != 0)
            {
                result.followersTaken.push_back(objective.followerNpcId);
            }
        }
    }

    const int gold = directive.reward.gold * times;

    if (gold != 0)
    {
        party.addGold(gold, GoldReason::Event);
    }

    if (directive.reward.experience > 0 && party.memberCount() > 0)
    {
        const int64_t experience = party.rules().experience.eventExperience(
            party, int64_t(directive.reward.experience) * times, continentId, party.memberCount());

        for (size_t memberIndex = 0; memberIndex < party.memberCount(); ++memberIndex)
        {
            party.addExperienceToMember(memberIndex, experience, ExperienceReason::Event);
        }
    }

    // At the Secretary the items come from her hand; a report's wait in the mailbox (takeDueMail).
    if (directive.handIn == HiveMindHandIn::Secretary)
    {
        for (uint32_t itemId : directive.reward.items)
        {
            party.grantItem(itemId);
        }

        setBit(party, directive.reward.mailQBit, true);
    }

    if (!directive.promoteTo.empty())
    {
        const ClassSkillTable *pClassSkillTable = party.classSkillTable();

        for (size_t memberIndex = 0; memberIndex < party.memberCount(); ++memberIndex)
        {
            const Character *pMember = party.member(memberIndex);

            const std::string memberClass = pMember != nullptr ? canonicalClassName(pMember->className) : "";

            if (pMember == nullptr
                || std::none_of(directive.promoteFrom.begin(), directive.promoteFrom.end(),
                    [&memberClass](const std::string &from) { return canonicalClassName(from) == memberClass; }))
            {
                continue;
            }

            const std::string promoteTo = canonicalClassName(directive.promoteTo);
            const std::optional<std::string> target = pClassSkillTable != nullptr
                ? pClassSkillTable->promotionTargetClassName(pMember->className, promoteTo)
                : std::optional<std::string>(promoteTo);

            if (target && *target != pMember->className)
            {
                party.setMemberClassName(memberIndex, *target);
            }
        }
    }

    if (!directive.repeatable)
    {
        setBit(party, directive.qbit, false);
    }

    setBit(party, directive.doneQBit, true);
    result.succeeded = true;
    result.message = !directive.doneLine.empty() ? Engine::localize(directive.doneLine)
        : Engine::tr("Done. What you earned is yours.");
    return result;
}

std::vector<std::string> updateDirectives(Party &party, const HiveMindTable &table, const std::string &mapFileName)
{
    std::vector<std::string> lines;
    const bool newGame = table.startedQBit() != 0 && setBit(party, table.startedQBit(), true);
    std::string map = mapFileName;
    std::transform(map.begin(), map.end(), map.begin(), [](unsigned char c) { return char(std::tolower(c)); });
    const size_t dot = map.rfind('.');
    const std::string stem = dot != std::string::npos ? map.substr(0, dot) : map;

    for (const HiveMindDirective &directive : table.directives())
    {
        if (given(party, directive))
        {
            continue;
        }

        const HiveMindDirective *pBefore = directive.after.empty() ? nullptr : table.findDirective(directive.after);
        const bool due = (directive.start && newGame)
            || (pBefore != nullptr && party.campaign().hasQuestBit(pBefore->doneQBit))
            || std::find(directive.maps.begin(), directive.maps.end(), stem) != directive.maps.end();

        if (due && setBit(party, directive.qbit, true) && !directive.givenLine.empty())
        {
            lines.push_back(Engine::localize(directive.givenLine));
        }
    }

    return lines;
}

std::vector<uint32_t> takeDueMail(Party &party, const HiveMindTable &table)
{
    std::vector<uint32_t> items;

    for (const HiveMindDirective &directive : table.directives())
    {
        if (directive.handIn == HiveMindHandIn::Report && directive.reward.mailQBit != 0
            && party.campaign().hasQuestBit(directive.doneQBit) && setBit(party, directive.reward.mailQBit, true))
        {
            items.insert(items.end(), directive.reward.items.begin(), directive.reward.items.end());
        }
    }

    return items;
}

bool replaceItem(Party &party, uint32_t fromItemId, uint32_t toItemId)
{
    if (fromItemId == 0 || toItemId == 0)
    {
        return false;
    }

    const auto replaceIn = [fromItemId, toItemId](std::vector<InventoryItem> &items)
    {
        for (InventoryItem &item : items)
        {
            if (item.objectDescriptionId == fromItemId)
            {
                item.objectDescriptionId = toItemId;
                return true;
            }
        }

        return false;
    };

    for (size_t memberIndex = 0; memberIndex < party.memberCount(); ++memberIndex)
    {
        Character &member = *party.member(memberIndex);

        if (replaceIn(member.inventory))
        {
            return true;
        }

        for (auto &[bag, items] : member.rulesetState.storedBags)
        {
            if (replaceIn(items))
            {
                return true;
            }
        }
    }

    for (size_t pouch = 0; pouch < ItemPouchCount; ++pouch)
    {
        if (replaceIn(party.pouchItemsMutable(ItemPouch(pouch))))
        {
            return true;
        }
    }

    static constexpr EquipmentSlot Slots[] = {EquipmentSlot::OffHand, EquipmentSlot::MainHand, EquipmentSlot::Bow,
        EquipmentSlot::Armor, EquipmentSlot::Helm, EquipmentSlot::Belt, EquipmentSlot::Cloak,
        EquipmentSlot::Gauntlets, EquipmentSlot::Boots, EquipmentSlot::Amulet, EquipmentSlot::Ring1,
        EquipmentSlot::Ring2, EquipmentSlot::Ring3, EquipmentSlot::Ring4, EquipmentSlot::Ring5, EquipmentSlot::Ring6};

    for (size_t memberIndex = 0; memberIndex < party.memberCount(); ++memberIndex)
    {
        for (EquipmentSlot slot : Slots)
        {
            std::optional<InventoryItem> item = party.equippedItem(memberIndex, slot);

            if (item && item->objectDescriptionId == fromItemId)
            {
                item->objectDescriptionId = toItemId;
                return party.replaceEquippedItem(memberIndex, slot, *item);
            }
        }
    }

    return false;
}

std::string formatGold(int64_t value)
{
    std::string digits = std::to_string(value < 0 ? -value : value);
    std::string result;

    for (size_t index = 0; index < digits.size(); ++index)
    {
        if (index > 0 && (digits.size() - index) % 3 == 0)
        {
            result += ',';
        }

        result += digits[index];
    }

    return value < 0 ? "-" + result : result;
}
}
