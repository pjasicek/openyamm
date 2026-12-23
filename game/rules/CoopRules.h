#pragma once

#include <cstdint>

namespace OpenYAMM::Game
{
// What the players of a co-op session share. A session has all of it (SessionCoopRules) and a game alone none, so that
// it never asks further. Only the console's `coop rule` turns one off, for tests; the guests are told by
// Message::SessionRules.
struct CoopRules
{
    // A party uses the best Repair, Identify Item, Identify Monster and Merchant among all the players (LentSkill).
    bool sharedSkills = false;
    // A Cover skill also protects the other players' parties.
    bool coverOthers = false;
    // The players may put things into the world's shared pouch. Off, what lies in it can still be taken and sold.
    bool sharedPouch = false;

    bool operator==(const CoopRules &) const = default;
};

constexpr CoopRules SessionCoopRules = {.sharedSkills = true, .coverOthers = true, .sharedPouch = true};

// The party-wide skills that CoopRules::sharedSkills shares. The numbers travel in Message::SessionRules.
enum class SharedSkill : uint8_t
{
    RepairItem = 0,
    IdentifyItem = 1,
    IdentifyMonster = 2,
    Merchant = 3,
    // Merchant once more, of the member best at a ruleset's shop services where these count another way than its
    // prices (ItemRules::shopServiceMerchantValue): not always the same member. Nobody has it in other rulesets.
    ServiceMerchant = 4,
};

constexpr uint8_t SharedSkillCount = 5;

// The best holder of a shared skill among the other players' parties, with all that the rules read of him.
struct LentSkill
{
    SharedSkill skill = SharedSkill::RepairItem;
    uint16_t level = 0;
    uint8_t mastery = 0;
    // What items and followers add to the level (Character::skillBonus).
    int16_t bonus = 0;
    // Merchant alone: Character::merchantBonus, glamourPower and glamourMastery.
    int32_t merchantBonus = 0;
    int32_t glamourPower = 0;
    uint8_t glamourMastery = 0;

    bool operator==(const LentSkill &) const = default;
};
}
