#include "game/coop/CoopCharacter.h"

#include "engine/Localization.h"
#include "engine/net/RendezvousProtocol.h"
#include "game/rules/ClassResources.h"

#include <algorithm>
#include <cstdint>
#include <limits>

namespace OpenYAMM::Game
{
namespace
{
// A count both games change: the guest's value and the host's change since the base on top of it.
template <typename T>
T withHostChange(T base, T host, T put)
{
    const int64_t merged = int64_t(put) + (int64_t(host) - int64_t(base));
    return T(std::clamp<int64_t>(merged, std::numeric_limits<T>::min(), std::numeric_limits<T>::max()));
}

uint64_t withHostChange(uint64_t base, uint64_t host, uint64_t put)
{
    if (host >= base)
    {
        const uint64_t gained = host - base;
        const uint64_t most = std::numeric_limits<uint64_t>::max();
        return put > most - gained ? most : put + gained;
    }

    const uint64_t lost = base - host;
    return put > lost ? put - lost : 0;
}

// A value the host changes seldom and the guest's game not at all in the same moment: the host's when the host
// changed it, else the guest's.
template <typename T>
const T &hostChangeFirst(const T &base, const T &host, const T &put)
{
    return host == base ? put : host;
}

bool sameBuff(const PartyBuffState &left, const PartyBuffState &right)
{
    return left.active() == right.active() && left.spellId == right.spellId && left.skillLevel == right.skillLevel
        && left.skillMastery == right.skillMastery && left.power == right.power
        && left.casterMemberIndex == right.casterMemberIndex && left.displaySpellId == right.displaySpellId;
}

bool sameBuff(const CharacterBuffState &left, const CharacterBuffState &right)
{
    return left.active() == right.active() && left.spellId == right.spellId && left.skillLevel == right.skillLevel
        && left.skillMastery == right.skillMastery && left.power == right.power
        && left.casterMemberIndex == right.casterMemberIndex && left.displaySpellId == right.displaySpellId;
}

// What a character carries and wears.
bool sameThings(const Character &left, const Character &right)
{
    return left.inventory == right.inventory && left.equipment == right.equipment
        && left.equipmentRuntime == right.equipmentRuntime && left.implants == right.implants
        && left.rulesetState.storedBags == right.rulesetState.storedBags;
}

void mergeMember(const Character &base, const Character &host, Character &merged)
{
    merged.health = withHostChange(base.health, host.health, merged.health);
    merged.spellPoints = withHostChange(base.spellPoints, host.spellPoints, merged.spellPoints);
    // The guest earns points on melee hits, the host awards them for arrows and spends them on finishers.
    double &combo = merged.rulesetState.runtime.comboPoints;
    combo = std::clamp(combo + host.rulesetState.runtime.comboPoints - base.rulesetState.runtime.comboPoints, 0.0, 5.0);
    // A class bar (ClassResources.h): the guest's game fills it with its blows, the host's with hits taken and its
    // drain. The hold before the drain runs on the host's clock, unless the guest's game filled the bar (a fight).
    const float putBar = merged.classResource;
    ClassResources::set(merged, putBar + (host.classResource - base.classResource));
    merged.classResourceIdleSeconds = putBar > base.classResource ? 0.0f : host.classResourceIdleSeconds;
    merged.experience = withHostChange(base.experience, host.experience, merged.experience);
    merged.skillPoints = withHostChange(base.skillPoints, host.skillPoints, merged.skillPoints);
    merged.techPoints = withHostChange(base.techPoints, host.techPoints, merged.techPoints);

    // A condition the host set or lifted since the base.
    for (size_t condition = 0; condition < merged.conditions.size(); ++condition)
    {
        if (host.conditions.test(condition) != base.conditions.test(condition))
        {
            merged.conditions.set(condition, host.conditions.test(condition));
            merged.conditionStartGameMinutes[condition] = host.conditionStartGameMinutes[condition];
            merged.conditionExpireGameMinutes[condition] = host.conditionExpireGameMinutes[condition];
        }
    }

    for (uint32_t award : host.awards)
    {
        if (!base.awards.contains(award))
        {
            merged.awards.insert(award);
        }
    }

    for (uint32_t award : base.awards)
    {
        if (!host.awards.contains(award))
        {
            merged.awards.erase(award);
        }
    }

    // The world gave, took or broke something: all the character carries and wears is as the host has it, so that
    // nothing is there twice or gone.
    if (!sameThings(base, host))
    {
        merged.inventory = host.inventory;
        merged.equipment = host.equipment;
        merged.equipmentRuntime = host.equipmentRuntime;
        merged.implants = host.implants;
        merged.rulesetState.storedBags = host.rulesetState.storedBags;
        merged.rulesetState.currentBag = host.rulesetState.currentBag;
    }

    // What an event or a house changes (a promotion, a trained level, a stat from a barrel, a learned spell or
    // skill).
    merged.level = hostChangeFirst(base.level, host.level, merged.level);
    merged.className = hostChangeFirst(base.className, host.className, merged.className);
    merged.role = hostChangeFirst(base.role, host.role, merged.role);
    merged.might = hostChangeFirst(base.might, host.might, merged.might);
    merged.intellect = hostChangeFirst(base.intellect, host.intellect, merged.intellect);
    merged.personality = hostChangeFirst(base.personality, host.personality, merged.personality);
    merged.endurance = hostChangeFirst(base.endurance, host.endurance, merged.endurance);
    merged.speed = hostChangeFirst(base.speed, host.speed, merged.speed);
    merged.accuracy = hostChangeFirst(base.accuracy, host.accuracy, merged.accuracy);
    merged.luck = hostChangeFirst(base.luck, host.luck, merged.luck);
    merged.maxHealth = hostChangeFirst(base.maxHealth, host.maxHealth, merged.maxHealth);
    merged.maxSpellPoints = hostChangeFirst(base.maxSpellPoints, host.maxSpellPoints, merged.maxSpellPoints);
    merged.knownSpellIds = hostChangeFirst(base.knownSpellIds, host.knownSpellIds, merged.knownSpellIds);
    merged.playerBits = hostChangeFirst(base.playerBits, host.playerBits, merged.playerBits);
    merged.eventVariables = hostChangeFirst(base.eventVariables, host.eventVariables, merged.eventVariables);
    merged.ageModifier = hostChangeFirst(base.ageModifier, host.ageModifier, merged.ageModifier);
    // Spells cast once a day are counted where they are cast, in the host's game; so is an Arcane Missiles channel.
    merged.armageddonCastsToday =
        hostChangeFirst(base.armageddonCastsToday, host.armageddonCastsToday, merged.armageddonCastsToday);
    merged.timeStopCastsToday =
        hostChangeFirst(base.timeStopCastsToday, host.timeStopCastsToday, merged.timeStopCastsToday);
    merged.dailySpellDay = hostChangeFirst(base.dailySpellDay, host.dailySpellDay, merged.dailySpellDay);
    // A spell's cooldown starts with the host's cast and runs on the host's clock.
    merged.spellCooldowns = host.spellCooldowns;
    merged.channelledSpellId = host.channelledSpellId;
    // The Summoning spells' state on the caster comes with the host's cast and runs on its clock.
    merged.spiritLinkSeconds = host.spiritLinkSeconds;
    merged.spiritLinkPercent = host.spiritLinkPercent;
    merged.lastSummonedPetKind = host.lastSummonedPetKind;
    merged.greaterSummoningSpent = host.greaterSummoningSpent;
    // The class abilities (ClassAbilities.h) begin with the host's cast and run on its clock; the guest's game uses
    // Cleave's blows with its own blows, strikes Whirlwind's spins and adds Frenzy's seconds for its kills. Enrage
    // comes with the host's cast too, or from the guest's game when it spent the bar itself (an Arms talent): then its
    // seconds there grew since the base.
    const ClassAbilityState put = merged.classAbilities;
    merged.classAbilities = host.classAbilities;
    merged.classAbilities.cleaveBlows =
        hostChangeFirst(base.classAbilities.cleaveBlows, host.classAbilities.cleaveBlows, put.cleaveBlows);
    merged.classAbilities.whirlwindSpinsLeft = hostChangeFirst(
        base.classAbilities.whirlwindSpinsLeft, host.classAbilities.whirlwindSpinsLeft, put.whirlwindSpinsLeft);

    if (put.enrageSeconds > base.classAbilities.enrageSeconds)
    {
        merged.classAbilities.enrageSeconds = put.enrageSeconds;
        merged.classAbilities.enragePercent = put.enragePercent;
    }

    if (const float killSeconds = put.frenzyKillSeconds - base.classAbilities.frenzyKillSeconds;
        killSeconds > 0.0f && host.classAbilities.frenzySeconds > 0.0f)
    {
        merged.classAbilities.frenzySeconds += killSeconds;
        merged.classAbilities.frenzyTotalSeconds += killSeconds;
        merged.classAbilities.frenzyKillSeconds += killSeconds;
    }

    // A skill the host taught or raised; the guest's own raises of the others stay.
    for (const auto &[name, skill] : host.skills)
    {
        const auto known = base.skills.find(name);

        if (known == base.skills.end() || known->second.level != skill.level
            || known->second.mastery != skill.mastery)
        {
            merged.skills[name] = skill;
        }
    }

    // The recovery is counted down by the host alone (a guest's party is a mirror, whose timers stand still), so the
    // guest's game sends back what it last saw of it. That is the guest's to say only where its game changed it: a
    // recovery it began (the longer of the two then holds) or cut short (by as much). Left as sent, it set the
    // host's count back with every change of the character.
    const float putRecovery = merged.recoverySecondsRemaining;
    merged.recoverySecondsRemaining = putRecovery > base.recoverySecondsRemaining
        ? std::max(host.recoverySecondsRemaining, putRecovery)
        : std::max(0.0f, host.recoverySecondsRemaining - (base.recoverySecondsRemaining - putRecovery));

    // So with what else only the host's clock runs: the timed stat bonuses, a ruleset's timed potion effects and
    // the parts of a point of regeneration. Where the guest's game changed none of them (a potion drunk there does)
    // they are as the host has them.
    for (size_t stat = 0; stat < merged.timedPrimaryStatBonuses.size(); ++stat)
    {
        const TimedPrimaryStatBonus &sent = base.timedPrimaryStatBonuses[stat];
        const TimedPrimaryStatBonus &put = merged.timedPrimaryStatBonuses[stat];

        if (put.power == sent.power && put.remainingSeconds <= sent.remainingSeconds)
        {
            merged.timedPrimaryStatBonuses[stat] = host.timedPrimaryStatBonuses[stat];
        }
    }

    if (merged.rulesetState.potionEffects == base.rulesetState.potionEffects)
    {
        merged.rulesetState.potionEffects = host.rulesetState.potionEffects;
    }

    merged.healthRegenAccumulator = host.healthRegenAccumulator;
    merged.spellRegenAccumulator = host.spellRegenAccumulator;
}

// A buff's time left is the host's to count. The guest's game says it only for a buff it began or renewed itself (a
// potion drunk there): one of another kind than the base's, or with more time left than the base had.
template <typename Buff>
bool guestBeganBuff(const Buff &base, const Buff &put)
{
    return !sameBuff(base, put) || put.remainingSeconds > base.remainingSeconds;
}
}

bool hostChangedWhatIsCarried(const Party::Snapshot &base, const Party::Snapshot &host)
{
    // The party's own pouches go with what the characters carry.
    bool changed = base.pouches != host.pouches || base.members.size() != host.members.size();

    for (size_t member = 0; !changed && member < host.members.size(); ++member)
    {
        changed = !sameThings(base.members[member], host.members[member]);
    }

    return changed;
}

Party::Snapshot mergeGuestCharacter(
    const Party::Snapshot &base,
    const Party::Snapshot &host,
    const Party::Snapshot &put)
{
    // A party of another shape than the host's is not the guest's to send.
    if (put.members.size() != host.members.size() || base.members.size() != host.members.size())
    {
        return host;
    }

    Party::Snapshot merged = put;
    merged.gold = withHostChange(base.gold, host.gold, put.gold);
    merged.bankGold = withHostChange(base.bankGold, host.bankGold, put.bankGold);
    merged.food = withHostChange(base.food, host.food, put.food);
    merged.fineGold = hostChangeFirst(base.fineGold, host.fineGold, put.fineGold);

    // A buff the host began or ended is the host's, and so is the time left of every buff the guest's game did not
    // begin itself: the host counts it down, the guest's game only sends back what it last saw.
    for (size_t buff = 0; buff < merged.partyBuffs.size(); ++buff)
    {
        if (!sameBuff(base.partyBuffs[buff], host.partyBuffs[buff])
            || !guestBeganBuff(base.partyBuffs[buff], put.partyBuffs[buff]))
        {
            merged.partyBuffs[buff] = host.partyBuffs[buff];
        }
    }

    for (size_t member = 0; member < merged.characterBuffs.size(); ++member)
    {
        for (size_t buff = 0; buff < merged.characterBuffs[member].size(); ++buff)
        {
            if (!sameBuff(base.characterBuffs[member][buff], host.characterBuffs[member][buff])
                || !guestBeganBuff(base.characterBuffs[member][buff], put.characterBuffs[member][buff]))
            {
                merged.characterBuffs[member][buff] = host.characterBuffs[member][buff];
            }
        }
    }

    const bool hostChangedThings = hostChangedWhatIsCarried(base, host);

    for (size_t member = 0; member < merged.members.size(); ++member)
    {
        if (hostChangedThings)
        {
            // All of it, in every member and pouch: a thing may have moved between them.
            merged.members[member].inventory = host.members[member].inventory;
            merged.members[member].equipment = host.members[member].equipment;
            merged.members[member].equipmentRuntime = host.members[member].equipmentRuntime;
            merged.members[member].implants = host.members[member].implants;
            merged.members[member].rulesetState.storedBags = host.members[member].rulesetState.storedBags;
            merged.members[member].rulesetState.currentBag = host.members[member].rulesetState.currentBag;
        }

        mergeMember(base.members[member], host.members[member], merged.members[member]);
    }

    if (hostChangedThings)
    {
        merged.pouches = host.pouches;
    }

    // What the ruleset keeps for the party. Its auras are the host's when the host changed them (a cast, a scroll, a
    // temple: the host does those), else the guest's, whose game ends them (a map left, a time up, a holder down).
    // The held food and the deaths are the guest's game's to count.
    const PartyRulesetState &baseRules = base.rulesetState;
    const PartyRulesetState &hostRules = host.rulesetState;

    if (hostRules.auraHolders != baseRules.auraHolders || hostRules.fixedAuraMaps != baseRules.fixedAuraMaps
        || hostRules.fixedAuraEndMinutes != baseRules.fixedAuraEndMinutes)
    {
        merged.rulesetState.auraHolders = hostRules.auraHolders;
        merged.rulesetState.fixedAuraMaps = hostRules.fixedAuraMaps;
        merged.rulesetState.fixedAuraEndMinutes = hostRules.fixedAuraEndMinutes;
    }

    merged.rulesetState.heldFood =
        withHostChange(baseRules.heldFood, hostRules.heldFood, put.rulesetState.heldFood);

    // The host's alone: these follow its world and its clock.
    merged.rulesetState.createdFoodDay = hostRules.createdFoodDay;
    merged.campaign = {};
    merged.adventurersInnMembers = host.adventurersInnMembers;
    merged.hiredNpcFollowers = host.hiredNpcFollowers;
    merged.mm9Hirelings = host.mm9Hirelings;
    // The Summoners' pets: the host's world runs them (their bodies, health and deaths), and does the player's pet
    // keys for it (ReplicaWorldCalls::petOrder).
    merged.summonedPets = host.summonedPets;
    merged.petMode = host.petMode;
    merged.itemEffectElapsedGameSeconds = host.itemEffectElapsedGameSeconds;
    merged.itemWeeklyEffectSequence = host.itemWeeklyEffectSequence;
    merged.daysWithoutRest = host.daysWithoutRest;
    merged.awakeDayIndex = host.awakeDayIndex;
    merged.lastOutdoorMapFileName = host.lastOutdoorMapFileName;
    return merged;
}

std::string coopRulesText(const RulesetSelection &ruleset)
{
    const RulesetOptions &options = ruleset.options;
    std::string text = ruleset.id;
    if (!ruleset.isStandard())
    {
        text += " " + std::string(rulesetDifficultyId(options.difficulty));
        if (options.challengeMode != RulesetChallengeMode::None)
        {
            text += " " + std::string(rulesetChallengeModeId(options.challengeMode));
        }
        if (options.soloRun)
        {
            text += " solo";
        }
    }
    if (options.scenario != AdventureScenario::Original)
    {
        text += " " + std::string(adventureScenarioId(options.scenario));
    }
    return text + options.doomfall.optionIds();
}

std::string coopRulesTag(const RulesetSelection &ruleset)
{
    const std::string text = coopRulesText(ruleset);
    if (text.size() <= Engine::MaxSessionTagLength)
    {
        return text;
    }

    // Both discovery protocols truncate at 24 bytes. A cut-off option disables the Join button even for a
    // matching game. The long form's eight settings each fit one decimal digit in the order saved below.
    const RulesetOptions &options = ruleset.options;
    return ruleset.id + "#" + std::to_string(int(options.difficulty)) + std::to_string(int(options.challengeMode))
        + std::to_string(options.soloRun) + std::to_string(int(options.scenario))
        + std::to_string(options.doomfall.difficulty) + std::to_string(options.doomfall.density)
        + std::to_string(options.doomfall.bosses) + std::to_string(options.doomfall.densityRewards);
}

std::string coopRulesFromTag(const std::string &tag)
{
    const size_t marker = tag.find('#');
    if (marker == std::string::npos || marker == 0 || tag.size() - marker != 9
        || tag.find_first_not_of("0123456789", marker + 1) != std::string::npos)
    {
        return tag;
    }
    const auto digit = [&](size_t index) { return uint8_t(tag[marker + index] - '0'); };
    RulesetSelection selection;
    selection.id = tag.substr(0, marker);
    RulesetOptions &options = selection.options;
    options.difficulty = RulesetDifficulty(digit(1));
    options.challengeMode = RulesetChallengeMode(digit(2));
    options.soloRun = digit(3) != 0;
    options.scenario = AdventureScenario(digit(4));
    options.doomfall = {digit(5), digit(6), digit(7), digit(8) != 0};
    return digit(3) <= 1 && digit(8) <= 1 && rulesetOptionsValid(options) ? coopRulesText(selection) : tag;
}

std::optional<std::string> coopRulesRefusal(const std::string &host, const std::string &guest)
{
    if (host == guest)
    {
        return std::nullopt;
    }

    // A text is the ruleset's id and then its options by their ids.
    struct Rules
    {
        std::string id;
        bool hasOptions = false;
        bool readable = true;
        RulesetOptions options;
    };
    const auto read = [](const std::string &text)
    {
        Rules rules;
        const size_t space = text.find(' ');
        rules.id = text.substr(0, space);

        if (space != std::string::npos)
        {
            std::string ids = text.substr(space + 1);
            std::replace(ids.begin(), ids.end(), ' ', ':');
            rules.hasOptions = true;
            rules.readable = applyRulesetOptionIds(ids, rules.options);
        }

        return rules;
    };
    const Rules hostRules = read(host);
    const Rules guestRules = read(guest);
    const std::string both = Engine::tr("the host plays \"{host}\" and this game \"{guest}\"",
        {{"host", host}, {"guest", guest}});

    if (hostRules.id == guestRules.id && hostRules.readable && guestRules.readable)
    {
        if (hostRules.options.scenario != guestRules.options.scenario)
        {
            return Engine::tr("The host plays \"{host}\" and this game \"{guest}\". Adventure scenarios must match.",
                {{"host", host}, {"guest", guest}});
        }
        if (hostRules.options.doomfall != guestRules.options.doomfall)
        {
            return both + ": " + Engine::tr("Doomfall settings must match");
        }
    }

    if (hostRules.id != guestRules.id || hostRules.hasOptions != guestRules.hasOptions || !hostRules.readable
        || !guestRules.readable)
    {
        return both + ": " + Engine::tr("only games of the same ruleset play together");
    }

    if (!hostRules.hasOptions)
    {
        return std::nullopt;
    }

    if (hostRules.options.soloRun != guestRules.options.soloRun)
    {
        return both + ": " + Engine::tr("a solo run and a party do not play together under these rules");
    }

    // Another difficulty, progression or challenge mode, Nightmare and the modes a game keeps for good among them:
    // the guest plays by the host's for the session.
    return std::nullopt;
}

std::optional<std::string> coopContentDifference(
    const std::vector<std::string> &host,
    const std::vector<std::string> &guest)
{
    // The rules first, in words of their own: the commonest difference, and the one a player can do something about.
    // They need not be the same text to play together (coopRulesRefusal), so the lines' comparison leaves them out.
    constexpr std::string_view RulesPrefix = "ruleset ";
    const auto rulesOf = [RulesPrefix](const std::vector<std::string> &lines)
    {
        for (const std::string &line : lines)
        {
            if (line.starts_with(RulesPrefix))
            {
                return line.substr(RulesPrefix.size());
            }
        }

        return std::string();
    };
    const auto withoutRules = [RulesPrefix](std::vector<std::string> lines)
    {
        std::erase_if(lines, [RulesPrefix](const std::string &line) { return line.starts_with(RulesPrefix); });
        return lines;
    };

    if (const std::optional<std::string> refusal = coopRulesRefusal(rulesOf(host), rulesOf(guest)))
    {
        return refusal;
    }

    const std::vector<std::string> hostLines = withoutRules(host);
    const std::vector<std::string> guestLines = withoutRules(guest);

    for (const std::string &line : hostLines)
    {
        if (std::find(guestLines.begin(), guestLines.end(), line) == guestLines.end())
        {
            return Engine::tr("the host has \"{line}\" and this game does not", {{"line", line}});
        }
    }

    for (const std::string &line : guestLines)
    {
        if (std::find(hostLines.begin(), hostLines.end(), line) == hostLines.end())
        {
            return Engine::tr("this game has \"{line}\" and the host does not", {{"line", line}});
        }
    }

    // The same lines in another order: the mods mount differently.
    return hostLines == guestLines ? std::nullopt
        : std::optional<std::string>(Engine::tr("the two games mount their mods in a different order"));
}

Party::Snapshot characterForWire(Party::Snapshot party)
{
    party.campaign = {};

    for (Character &member : party.members)
    {
        member.portraitState = PortraitId::Normal;
        member.portraitElapsedTicks = 0;
        member.portraitDurationTicks = 0;
        member.portraitSequenceCounter = 0;
        member.portraitImageIndex = 0;
    }

    return party;
}

CharacterVitals takeCharacterVitals(const Party::Snapshot &party)
{
    CharacterVitals vitals;
    vitals.members.reserve(party.members.size());

    for (const Character &member : party.members)
    {
        vitals.members.push_back({member.health, member.spellPoints, member.recoverySecondsRemaining,
            member.classResource, member.classAbilities.whirlwindSeconds,
            uint8_t(member.rulesetState.runtime.comboPoints * 2)});
    }

    for (size_t buff = 0; buff < party.partyBuffs.size(); ++buff)
    {
        vitals.partyBuffSeconds[buff] = party.partyBuffs[buff].remainingSeconds;
    }

    // The rows of the members there are: the others hold nothing.
    for (size_t member = 0; member < party.members.size() && member < party.characterBuffs.size(); ++member)
    {
        for (const CharacterBuffState &buff : party.characterBuffs[member])
        {
            vitals.characterBuffSeconds.push_back(buff.remainingSeconds);
            vitals.characterBuffSeconds.push_back(buff.periodicAccumulatorSeconds);
        }
    }

    for (const Character &member : party.members)
    {
        for (const SpellCooldown &cooldown : member.spellCooldowns)
        {
            vitals.spellCooldownSeconds.push_back(cooldown.remainingSeconds);
        }
    }

    vitals.itemEffectElapsedGameSeconds = party.itemEffectElapsedGameSeconds;

    for (const SummonedPet &pet : party.summonedPets)
    {
        vitals.pets.push_back({pet.currentHp, pet.wardHp, pet.remainingSeconds, pet.wardSeconds, pet.empowerSeconds,
            pet.bulwarkSeconds, pet.targetActorId});
    }

    for (const Character &member : party.members)
    {
        vitals.spiritLinkSeconds.push_back(member.spiritLinkSeconds);
    }

    return vitals;
}

Party::Snapshot withoutCharacterVitals(Party::Snapshot party)
{
    for (Character &member : party.members)
    {
        member.health = 0;
        member.spellPoints = 0;
        member.recoverySecondsRemaining = 0.0f;
        member.classResource = 0.0f;
        member.rulesetState.runtime.comboPoints = 0;
        // What else runs with the host's clock. A guest's game does not need these between two whole states: the
        // times it shows of them are then a little old.
        member.healthRegenAccumulator = 0.0f;
        member.spellRegenAccumulator = 0.0f;
        member.rulesetState.poisonSeconds = member.rulesetState.poisonSeconds > 0.0f ? 1.0f : 0.0f;

        for (TimedPrimaryStatBonus &bonus : member.timedPrimaryStatBonuses)
        {
            bonus.remainingSeconds = bonus.remainingSeconds > 0.0f ? 1.0f : 0.0f;
        }

        for (TimedPotionEffect &effect : member.rulesetState.potionEffects)
        {
            effect.remainingSeconds = effect.remainingSeconds > 0.0f ? 1.0f : 0.0f;
        }

        // A spell's cooldown that is there keeps a mark of it; its seconds are vitals.
        for (SpellCooldown &cooldown : member.spellCooldowns)
        {
            cooldown.remainingSeconds = 1.0f;
        }

        member.spiritLinkSeconds = 0.0f;
        // The class abilities' timers (Thunder Rune, Frenzy, Enrage) keep a mark that they run: one that began or ended
        // is no change of vitals alone. Frenzy's bar is the class bar, a vital.
        ClassAbilityState &abilities = member.classAbilities;
        abilities.thunderRuneSeconds = abilities.thunderRuneSeconds > 0.0f ? 1.0f : 0.0f;
        abilities.frenzySeconds = abilities.frenzySeconds > 0.0f ? 1.0f : 0.0f;
        abilities.frenzyTotalSeconds = abilities.frenzyTotalSeconds > 0.0f ? 1.0f : 0.0f;
        abilities.whirlwindSeconds = abilities.whirlwindSeconds > 0.0f ? 1.0f : 0.0f;
        abilities.enrageSeconds = abilities.enrageSeconds > 0.0f ? 1.0f : 0.0f;
    }

    // The pets' HP, wards, the Summoning spells' timers on them and what they fight change all the time in a fight.
    for (SummonedPet &pet : party.summonedPets)
    {
        pet.currentHp = 0;
        pet.wardHp = 0;
        pet.remainingSeconds = 0.0f;
        pet.wardSeconds = 0.0f;
        pet.empowerSeconds = 0.0f;
        pet.bulwarkSeconds = 0.0f;
        pet.targetActorId = 0;
    }

    // A buff that is there keeps a mark of it: one that began or ended is no change of vitals alone.
    for (PartyBuffState &buff : party.partyBuffs)
    {
        buff.remainingSeconds = buff.active() ? 1.0f : 0.0f;
    }

    for (auto &memberBuffs : party.characterBuffs)
    {
        for (CharacterBuffState &buff : memberBuffs)
        {
            buff.remainingSeconds = buff.active() ? 1.0f : 0.0f;
            buff.periodicAccumulatorSeconds = 0.0f;
        }
    }

    party.itemEffectElapsedGameSeconds = 0.0f;
    return party;
}

std::vector<InventoryItem> questPouchAdditions(
    const std::vector<InventoryItem> &hostPouch,
    const std::vector<InventoryItem> &ownPouch)
{
    const auto withoutPlace = [](InventoryItem item)
    {
        item.gridX = 0;
        item.gridY = 0;
        return item;
    };
    std::vector<InventoryItem> known;
    known.reserve(hostPouch.size());

    for (const InventoryItem &item : hostPouch)
    {
        known.push_back(withoutPlace(item));
    }

    std::vector<InventoryItem> additions;

    for (const InventoryItem &item : ownPouch)
    {
        const auto found = std::find(known.begin(), known.end(), withoutPlace(item));

        if (found != known.end())
        {
            known.erase(found);
            continue;
        }

        additions.push_back(item);
    }

    return additions;
}

void keepWholeStateClocks(Party::Snapshot &party, const Party::Snapshot &asSent)
{
    for (size_t member = 0; member < party.members.size() && member < asSent.members.size(); ++member)
    {
        Character &now = party.members[member];
        const Character &sent = asSent.members[member];
        now.healthRegenAccumulator = sent.healthRegenAccumulator;
        now.spellRegenAccumulator = sent.spellRegenAccumulator;
        now.rulesetState.poisonSeconds = sent.rulesetState.poisonSeconds;
        now.timedPrimaryStatBonuses = sent.timedPrimaryStatBonuses;
        now.rulesetState.potionEffects = sent.rulesetState.potionEffects;
    }
}

bool applyCharacterVitals(Party::Snapshot &party, const CharacterVitals &vitals)
{
    size_t characterBuffCount = 0;

    for (size_t member = 0; member < party.members.size() && member < party.characterBuffs.size(); ++member)
    {
        characterBuffCount += party.characterBuffs[member].size();
    }

    size_t spellCooldownCount = 0;

    for (const Character &member : party.members)
    {
        spellCooldownCount += member.spellCooldowns.size();
    }

    // The pets' and Spirit Link's: none from an older host.
    const bool summonerVitals = !vitals.pets.empty() || !vitals.spiritLinkSeconds.empty();

    if (std::ranges::any_of(vitals.members, [](const CharacterVitals::Member &m) { return m.comboHalves > 10; })
        || vitals.members.size() != party.members.size() || vitals.characterBuffSeconds.size() != characterBuffCount * 2
        || vitals.spellCooldownSeconds.size() != spellCooldownCount
        || (summonerVitals && (vitals.pets.size() != party.summonedPets.size()
            || vitals.spiritLinkSeconds.size() != party.members.size())))
    {
        return false;
    }

    for (size_t member = 0; member < party.members.size(); ++member)
    {
        party.members[member].health = vitals.members[member].health;
        party.members[member].spellPoints = vitals.members[member].spellPoints;
        party.members[member].recoverySecondsRemaining = vitals.members[member].recoverySecondsRemaining;
        party.members[member].classResource = vitals.members[member].classResource;
        party.members[member].classAbilities.whirlwindSeconds = vitals.members[member].whirlwindSeconds;
        party.members[member].rulesetState.runtime.comboPoints = vitals.members[member].comboHalves * 0.5;
    }

    for (size_t buff = 0; buff < party.partyBuffs.size(); ++buff)
    {
        party.partyBuffs[buff].remainingSeconds = vitals.partyBuffSeconds[buff];
    }

    size_t next = 0;

    for (size_t member = 0; member < party.members.size() && member < party.characterBuffs.size(); ++member)
    {
        for (CharacterBuffState &buff : party.characterBuffs[member])
        {
            buff.remainingSeconds = vitals.characterBuffSeconds[next++];
            buff.periodicAccumulatorSeconds = vitals.characterBuffSeconds[next++];
        }
    }

    next = 0;

    for (Character &member : party.members)
    {
        for (SpellCooldown &cooldown : member.spellCooldowns)
        {
            cooldown.remainingSeconds = vitals.spellCooldownSeconds[next++];
        }
    }

    party.itemEffectElapsedGameSeconds = vitals.itemEffectElapsedGameSeconds;

    if (summonerVitals)
    {
        for (size_t index = 0; index < party.summonedPets.size(); ++index)
        {
            SummonedPet &pet = party.summonedPets[index];
            const CharacterVitals::Pet &sent = vitals.pets[index];
            pet.currentHp = sent.currentHp;
            pet.wardHp = sent.wardHp;
            pet.remainingSeconds = sent.remainingSeconds;
            pet.wardSeconds = sent.wardSeconds;
            pet.empowerSeconds = sent.empowerSeconds;
            pet.bulwarkSeconds = sent.bulwarkSeconds;
            pet.targetActorId = sent.targetActorId;
        }

        for (size_t member = 0; member < party.members.size(); ++member)
        {
            party.members[member].spiritLinkSeconds = vitals.spiritLinkSeconds[member];
        }
    }

    return true;
}
}
