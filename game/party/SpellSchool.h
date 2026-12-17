#pragma once

#include <cstdint>
#include <optional>
#include <string>
#include <unordered_map>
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

// Casts As (spells.txt; devdocs/kreegan/CLASSES_AND_MAGIC.md "Casts as"): a spell whose row names another spell's id
// works by that spell's mechanic, damage, duration and mastery bonuses, under its own name, school, rank, cost,
// recovery, sound and look. The rules resolve a spell through castsAsSpellId where they decide what it does; the
// caster's skill, knowledge, cost and everything shown keep the spell's own id. Each data load registers the map
// (GameDataLoader::loadSpellTable): a spell that casts as nothing maps to itself.
void registerCastsAsSpells(std::unordered_map<uint32_t, uint32_t> castsAs);
uint32_t castsAsSpellId(uint32_t spellId);
bool castsAsAnotherSpell(uint32_t spellId);
// The spells that cast as this one, in id order (none for most).
std::vector<uint32_t> spellsCastingAs(uint32_t baseSpellId);
// The spell whose look a world effect of mechanicSpellId wears (its impact, its mark on a creature, a buff's name):
// lookSpellId when that casts as mechanicSpellId (the spell the caster cast), else mechanicSpellId.
uint32_t spellLookFor(uint32_t mechanicSpellId, uint32_t lookSpellId);
}
