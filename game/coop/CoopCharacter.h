#pragma once

#include "game/content/RulesetOptions.h"
#include "game/party/Party.h"

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// A guest's character has two writers. Its player's own game does what the player does with it (blows and their
// recovery, potions, the bags, skill points) on its copy and sends the result; the host does what the world does to
// it (a monster's hit, a reward, loot, another player's heal). This puts a result the guest's game sent together with
// what the host's world did meanwhile.
//
// base is the character as the guest's game last had it from the host, host as the host has it now, put as the
// guest's game has it now. The answer is put, with the world's part of the difference between base and host:
//   - hit points, spell points, a class bar, experience, skill points, gold, bank gold and food take the host's change
//     on top;
//   - a condition, a buff or an award the host changed is the host's;
//   - if the host changed what the character carries or wears, all of that is the host's, as are the level, the class
//     and the stats when the host changed them (a promotion, an event);
//   - what the ruleset keeps for the party (PartyRulesetState): its auras are the host's when the host changed them;
//   - what only the host's clock runs is the host's (a guest's party is a mirror, whose timers stand still, so its
//     game sends back what it last saw): the recovery, unless the guest's game began one or cut it short; the time
//     left of a buff, a timed stat bonus or a ruleset's potion effect, unless the guest's game began or renewed it;
//   - the Summoners' pets are the host's (its world runs them and does the player's pet keys);
//   - everything else is the guest's.
// The campaign is not part of it: the answer's is put's, which the caller leaves out.
//
// A guest's own game uses the same rule from its side when a state of the host's arrives while it has changed the
// character since the change it last sent: base is the character as that change carried it, host the state, put the
// character as the game has it now.
Party::Snapshot mergeGuestCharacter(
    const Party::Snapshot &base,
    const Party::Snapshot &host,
    const Party::Snapshot &put);

// The merge above keeps the host's bags whole when the host changed them, and adds up skill points: a horseshoe the
// guest's player used meanwhile came back beside the points it gave. For the items that give something for good
// (InventoryItemUseRuntime::usedForGood) the count is settled here, after the merge and only when
// hostChangedWhatIsCarried: what the guest's game no longer has of them (used, dropped, put into a chest) is taken out
// of the merged party, and one that only moved between the bags and the hand is there once.
// Each party comes with what its player's hand holds.
void settleItemsUsedForGood(
    const Party::Snapshot &base,
    const std::optional<InventoryItem> &baseHand,
    const Party::Snapshot &host,
    const std::optional<InventoryItem> &hostHand,
    const Party::Snapshot &put,
    const std::optional<InventoryItem> &putHand,
    const ItemTable &itemTable,
    Party::Snapshot &merged,
    std::optional<InventoryItem> &mergedHand);

// Likewise after the merge and only then: the items that wait for room (Party::waitingGivenItems) are the host's with
// the bags, as what the guest's game put from there into its bags is not there. One it took into the hand waits no
// more where that hand is kept.
void settleWaitingItems(
    const Party::Snapshot &host,
    const std::optional<InventoryItem> &hostHand,
    const std::optional<InventoryItem> &mergedHand,
    Party::Snapshot &merged);

// After the merge went into its party: a member both games changed (an altar's Endurance in the host's, a barrel's in
// the guest's) has the maximum hit and spell points of what it now is, which are neither game's.
void refreshMergedResources(
    const Party::Snapshot &base,
    const Party::Snapshot &host,
    const Party::Snapshot &put,
    Party &mergedParty);

// Whether the host changed what the party carries or wears since the base: then all of it is the host's in the
// merge, and what a guest's game holds in its hand goes with it.
bool hostChangedWhatIsCarried(const Party::Snapshot &base, const Party::Snapshot &host);

// The first thing in which a joining game's content differs from the host's (GameApplication::coopContentIdentity),
// worded for the player who is refused; nothing when the two are alike.
std::optional<std::string> coopContentDifference(
    const std::vector<std::string> &host,
    const std::vector<std::string> &guest);

// The rules a game plays by as a session advertises them and a joining game names them: the ruleset's id and, for a
// ruleset package (MAW), its difficulty, its challenge mode and whether it is a solo run ("maw nightmare solo").
// Both rulesets append the scenario and Doomfall options when active.
std::string coopRulesText(const RulesetSelection &ruleset);

// LAN and lobby listings allow 24 bytes. Expand their tag before showing it or checking admission.
std::string coopRulesTag(const RulesetSelection &ruleset);
std::string coopRulesFromTag(const std::string &tag);

// Why a game of `guest` rules does not join a host of `host` rules (both coopRulesText); nothing when it does.
// The world is the host's, so a guest plays by the host's difficulty, progression and challenge mode for the session,
// whatever its own game's are, Nightmare included (as in MAW's own multiplayer; the user, 2026-11-21: "it's co-op,
// let them do whatever"). What must be the same:
//   - the ruleset, adventure scenario and active Doomfall options;
//   - under a ruleset package, the kind: a solo run or a party (the solo run is a rule of the whole world there).
std::optional<std::string> coopRulesRefusal(const std::string &host, const std::string &guest);

// The quest items a guest's game has to tell its host of: what its copy of the world's quest pouch holds beyond what
// the host is known to have. Where an item lies in the pouch is no part of it (each game lays its own copy out, so a
// place that differs is not another item), and each of the host's items answers for one of the guest's: two of an
// item against the host's one is one new.
std::vector<InventoryItem> questPouchAdditions(
    const std::vector<InventoryItem> &hostPouch,
    const std::vector<InventoryItem> &ownPouch);

// A party's own state as two games exchange it: without the campaign, which travels by itself, and without what the
// members' portraits show at the moment, which is each game's own.
Party::Snapshot characterForWire(Party::Snapshot party);

// What of a character changes all the time while the world runs: hit points, spell points or a class bar, the recovery
// and how long each buff has left. The host sends these alone, many times a second, and the whole character only when something
// else changed.
struct CharacterVitals
{
    struct Member
    {
        int32_t health = 0;
        int32_t spellPoints = 0;
        float recoverySecondsRemaining = 0.0f;
        // A class bar in place of spell points (Character::classResource): it fills and drains all the time too.
        float classResource = 0.0f;
        // Whirlwind's time left (ClassAbilityState::whirlwindSeconds): the host's clock runs it, and a guest's game
        // strikes its spins by it.
        float whirlwindSeconds = 0.0f;
        // An Assassin's arrow earns half a point.
        uint8_t comboHalves = 0;
        // What a Cover brought and what helps the next one (coverCounters).
        uint8_t coverCounters = 0;

        bool operator==(const Member &) const = default;
    };

    std::vector<Member> members;
    std::array<float, PartyBuffCount> partyBuffSeconds = {};
    std::vector<float> characterBuffSeconds;
    // Each member's spell cooldowns in turn, as the whole character lists them (SpellCooldowns.h).
    std::vector<float> spellCooldownSeconds;
    float itemEffectElapsedGameSeconds = 0.0f;

    // A Summoner's pet (Party::summonedPets, in turn): its HP and ward, and the Summoning spells' timers on it, which
    // the host's clock runs (the pet HUD's badges and rings on a guest's game), and the actor it fights (a solo
    // Summoner's bond meter holds while its pets fight).
    struct Pet
    {
        int32_t currentHp = 0;
        int32_t wardHp = 0;
        float remainingSeconds = 0.0f;
        float wardSeconds = 0.0f;
        float empowerSeconds = 0.0f;
        float bulwarkSeconds = 0.0f;
        uint32_t targetActorId = 0;

        bool operator==(const Pet &) const = default;
    };

    std::vector<Pet> pets;
    // Each member's Spirit Link seconds. None of these two from an older host's game.
    std::vector<float> spiritLinkSeconds;

    bool operator==(const CharacterVitals &) const = default;
};

// MAW's Retaliation stacks (0-3), the whole seconds they last (0-10) and the Grandmaster's bonus to the next Cover
// roll in one byte: the host rolls Cover and stores the stacks, the guest's game spends and lapses them and earns the
// bonus with its blows. False when the byte is none of these.
uint8_t coverCounters(const Character &member);
bool setCoverCounters(Character &member, uint8_t counters);

// Takes each of `items` out of a character that goes home, once each: from the things that wait for a place, the bags,
// the pouches or, when it is in none of them, from what is worn. An item that is nowhere is no matter.
void leaveOutItems(Party::Snapshot &character, const std::vector<InventoryItem> &items);

CharacterVitals takeCharacterVitals(const Party::Snapshot &party);
// The clocks withoutCharacterVitals sets aside that are no vitals (the timed stat bonuses, a ruleset's potion effects
// and poison, the parts of a point of regeneration) reach a guest's game only with its whole character. The host
// keeps every state it sent as that game then has the character, so one sent as vitals alone keeps these as the
// state before it had them (asSent): the merge then tells what the guest's game changed from what merely grew old.
void keepWholeStateClocks(Party::Snapshot &party, const Party::Snapshot &asSent);
// The party with its vitals set to nothing: two parties that differ in vitals alone are then the same.
Party::Snapshot withoutCharacterVitals(Party::Snapshot party);
// False when the vitals are of a party of another shape.
bool applyCharacterVitals(Party::Snapshot &party, const CharacterVitals &vitals);
}
