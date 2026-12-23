#pragma once

#include "game/gameplay/GameplayRuntimeInterfaces.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
// Original yellow alert range: a hostile actor this close (edge distance) blocks Invisibility, and once it has seen
// the party also Town Portal and leaving an indoor map.
constexpr float PartyYellowAlertDistance = 5120.0f;
// Red alert: a hostile actor within melee range.
constexpr float PartyRedAlertDistance = 307.2f;

// One entry per actor slot. Only the geometry is cached, so a change of side, death or
// invisibility takes effect immediately, even when the party and monster both stand still.
class HostileDistance
{
public:
    float edgeDistance(float dx, float dy, float dz, float radius)
    {
        if (dx != m_dx || dy != m_dy || dz != m_dz || radius != m_radius)
        {
            m_dx = dx;
            m_dy = dy;
            m_dz = dz;
            m_radius = radius;
            m_distance = std::max(0.0f, std::sqrt(dx * dx + dy * dy + dz * dz) - radius);
        }
        return m_distance;
    }

private:
    float m_dx = 0, m_dy = 0, m_dz = 0;
    float m_radius = -1;
    float m_distance = 0;
};

bool actorRaisesPartyYellowAlert(
    const GameplayActorRulesView &actor,
    float partyX,
    float partyY,
    float partyFootZ);
bool partyHasYellowAlert(const IGameplayWorldRuntime &worldRuntime);
bool partyHasRedAlert(const IGameplayWorldRuntime &worldRuntime);
// The edge distance of the nearest living, visible hostile actor, whether or not it has seen the party; the float
// maximum for none. The HUD's portrait gems read their colour from it.
float nearestHostileDistanceToParty(const IGameplayWorldRuntime &worldRuntime);
// The HUD's green state: no living, visible hostile within the world's engagement range or the yellow alert range,
// whichever is shorter (MM9: 3800). MM9's Fleet Foot runs faster in it (game/party/WorldSpells.h); Invisibility can be
// cast only in it.
bool partyHasGreenAlert(const IGameplayWorldRuntime &worldRuntime);
// A living, visible hostile that has noticed the party stands within that same range. Fleet Foot runs slower then.
bool partyHasAlertedHostileNear(const IGameplayWorldRuntime &worldRuntime);
// A party blow's reach, as GameplayActionController's melee test measures it (edge distance, 407.2).
constexpr float PartyMeleeReachDistance = 407.2f;
// A living hostile actor (seen or not, visible or not) within a party blow's reach: Hesper's Berserker's Seed
// (Party::setHostileInMeleeReach), asked a few times a second only while a member wears one.
bool partyHasHostileInMeleeReach(const IGameplayWorldRuntime &worldRuntime);
}
