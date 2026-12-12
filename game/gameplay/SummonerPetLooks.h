#pragma once

#include "game/party/SummonedPetTypes.h"

#include <cstddef>
#include <cstdint>
#include <map>
#include <span>
#include <vector>

namespace OpenYAMM::Game
{
// How a Summoner's pets look and sound as they come and go (devdocs/plans/SUMMONER_IMPLEMENTATION.md phase 6;
// presentation only, never saved). Both worlds call it with the same facts: their pet bodies each frame, and the
// moments a body appears or vanishes.
namespace SummonerPetLooks
{
// engine/data_tables/sounds.txt, level_generation/sounds/summoner_20261211/ (47100-47199 reserved for the Summoner).
constexpr uint32_t AppearSoundId = 47112;
constexpr uint32_t DismissSoundId = 47113;
constexpr uint32_t DeathSoundId = 47114;
constexpr uint32_t RecallSoundId = 47115;
constexpr uint32_t BondFullSoundId = 47116;
constexpr uint32_t FeedingFrenzySoundId = 47117;
// The Ward Ally spell, whose creature_hold (engine/effects/spell_auras.yml) shows a pet's ward while it holds.
constexpr uint32_t WardSpellId = 145;
// Bodies appearing at once (a Swarm's three minions) make one sound.
constexpr float AppearSoundGapSeconds = 0.3f;

// The summon spell whose creature_summon and creature_dismiss looks a pet of this kind plays: Summon Beast, Summon
// Fiend, Conjure Swarm, Greater Summoning; 0 for no pet.
uint32_t lookSpellId(SummonedPetKind kind);

// A pet body as a world sees it this frame.
struct Body
{
    size_t actorIndex = 0;
    SummonedPetKind kind = SummonedPetKind::None;
    bool alive = false;
    bool warded = false;
};

// What changed since the last frame.
struct Change
{
    size_t actorIndex = 0;
    SummonedPetKind kind = SummonedPetKind::None;
    bool died = false;
    // The ward's look starts (true) or stops (false) on this frame; unset when it did not change.
    bool wardChanged = false;
    bool warded = false;
};

// How many looks a world played (scenarios: assert pet_looks).
struct Counts
{
    // Summoning circles and fades (a pet's death not among them).
    uint32_t appear = 0;
    uint32_t fade = 0;
    uint32_t death = 0;
    // Ward looks begun on a body.
    uint32_t wardHolds = 0;
    // The Summoning spells' bursts at a point (and the class abilities': Thunderclap's cone) and their looks on an
    // actor, by spell.
    std::map<uint32_t, uint32_t> areas;
    std::map<uint32_t, uint32_t> buffs;
};

// Remembers last frame's bodies, one tracker per world.
class Tracker
{
public:
    // This frame's bodies (pet bodies only, every frame): the deaths and the wards that came or went. A body gone from
    // the list (removed, or the map changed) stops its ward look.
    std::vector<Change> update(std::span<const Body> bodies);
    // Counts the appearance sound's gap down; true when an appearing body may make its sound now (and starts the gap).
    void advance(float deltaSeconds);
    bool takeAppearSound();
    void clear();
    // The looks played so far (update counts the deaths and the wards; the world the rest).
    Counts &counts();
    const Counts &counts() const;

private:
    std::vector<Body> m_last;
    float m_appearSoundSeconds = 0.0f;
    Counts m_counts;
};
}
}
