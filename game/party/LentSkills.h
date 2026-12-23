#pragma once

#include "game/rules/CoopRules.h"

#include <string>
#include <vector>

namespace OpenYAMM::Game
{
struct Character;
class Party;

// The skills the players of a co-op session share (CoopRules::sharedSkills): what a party lends, and the holder of a
// lent skill as the borrowing party's rules meet him.

// The skill's canonical name (Character::findSkill).
const std::string &sharedSkillName(SharedSkill skill);

// The party's best member at each shared skill who can act, by the party's rules; a skill nobody has is left out.
std::vector<LentSkill> skillsToLend(const Party &party);

// Puts a skill another party lends into the list a party borrows, where it is better than the one there.
void addLentSkill(std::vector<LentSkill> &skills, const LentSkill &skill, const Party &borrower);

// A character with the lent skill and nothing else, so that every formula that reads a member reads the lender's.
Character lentSkillHolder(const LentSkill &skill);
}
