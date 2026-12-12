#pragma once

#include <cstdint>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
enum class SkillMastery;

std::optional<std::string> resolveMagicSkillName(uint32_t spellId);
// The original contiguous range is used by roster counts and starter items. The book includes later additions.
std::optional<std::pair<uint32_t, uint32_t>> spellIdRangeForMagicSkill(const std::string &skillName);
std::vector<uint32_t> schoolSpellIds(uint32_t first, uint32_t last);
// Slot in the original eleven-tier school for learning, guild quality and MAW progression.
uint32_t spellTierSlot(uint32_t spellId);

// The Summoning school (144-154): no books; a Summoner knows a spell once its mastery reaches the spell's level band
// (Novice 1-3, Expert 4-6, Master 7-10, Grandmaster 11).
bool isSummoningSpell(uint32_t spellId);
// Summon Beast and Summon Fiend: the Summoning spells of the pets (phase 2), which are cast.
bool isSummonerPetSpell(uint32_t spellId);
std::optional<SkillMastery> summoningSpellMastery(uint32_t spellId);
// The Summoning spells known at this mastery, in id order.
std::vector<uint32_t> summoningSpellsKnownAt(SkillMastery mastery);

// The class ability pages (155-162: Fury 155-157, Runes 158-160, the Barbarian's solo Terrify 161 and Whirlwind 162;
// game/rules/ClassAbilities.h): one ability a mastery step, Novice, Expert and Master, known from the skill's mastery
// alone (Grandmaster strengthens them).
bool isClassAbilitySpell(uint32_t spellId);
// Every class ability spell, in id order.
const std::vector<uint32_t> &classAbilitySpellIds();
// The page place a class ability takes: its own, or for a solo page's ability the one it stands in for (Terrify in
// Cleave's, Whirlwind in Frenzy's). Any other spell: itself.
uint32_t classAbilityPageSlotSpell(uint32_t spellId);
std::optional<SkillMastery> classAbilitySpellMastery(uint32_t spellId);

// A spell known from its school's mastery alone, with no book (Summoning, the class ability pages): the skill and the
// mastery it needs.
struct MasteryKnownSpell
{
    std::string skillName;
    SkillMastery mastery;
};

std::optional<MasteryKnownSpell> masteryKnownSpell(uint32_t spellId);
}
