#include "game/gameplay/SummonerPetLooks.h"

#include "game/party/SpellIds.h"

#include <algorithm>

namespace OpenYAMM::Game::SummonerPetLooks
{
uint32_t lookSpellId(SummonedPetKind kind)
{
    switch (kind)
    {
        case SummonedPetKind::Beast:
            return spellIdValue(SpellId::SummonBeast);
        case SummonedPetKind::Fiend:
            return spellIdValue(SpellId::SummonFiend);
        case SummonedPetKind::Swarm:
            return spellIdValue(SpellId::SummonConjureSwarm);
        case SummonedPetKind::Champion:
            return spellIdValue(SpellId::SummonGreaterSummoning);
        default:
            return 0;
    }
}

std::vector<Change> Tracker::update(std::span<const Body> bodies)
{
    std::vector<Change> changes;

    for (const Body &body : bodies)
    {
        const auto last = std::find_if(m_last.begin(), m_last.end(),
            [&body](const Body &candidate) { return candidate.actorIndex == body.actorIndex; });
        const bool wasAlive = last != m_last.end() && last->alive && last->kind == body.kind;
        const bool wasWarded = last != m_last.end() && last->warded;
        const bool warded = body.alive && body.warded;
        Change change = {.actorIndex = body.actorIndex, .kind = body.kind};
        change.died = wasAlive && !body.alive;
        change.wardChanged = warded != wasWarded;
        change.warded = warded;

        if (change.died || change.wardChanged)
        {
            m_counts.death += change.died ? 1 : 0;
            m_counts.wardHolds += change.wardChanged && change.warded ? 1 : 0;
            changes.push_back(change);
        }
    }

    for (const Body &last : m_last)
    {
        const bool present = std::any_of(bodies.begin(), bodies.end(),
            [&last](const Body &body) { return body.actorIndex == last.actorIndex; });

        if (!present && last.warded)
        {
            changes.push_back({.actorIndex = last.actorIndex, .kind = last.kind, .wardChanged = true});
        }
    }

    // Kept as shown: a dead body holds no ward.
    m_last.assign(bodies.begin(), bodies.end());
    for (Body &body : m_last)
    {
        body.warded = body.alive && body.warded;
    }
    return changes;
}

void Tracker::advance(float deltaSeconds)
{
    m_appearSoundSeconds = std::max(0.0f, m_appearSoundSeconds - std::max(0.0f, deltaSeconds));
}

bool Tracker::takeAppearSound()
{
    if (m_appearSoundSeconds > 0.0f)
    {
        return false;
    }

    m_appearSoundSeconds = AppearSoundGapSeconds;
    return true;
}

void Tracker::clear()
{
    m_last.clear();
    m_appearSoundSeconds = 0.0f;
}

Counts &Tracker::counts()
{
    return m_counts;
}

const Counts &Tracker::counts() const
{
    return m_counts;
}
}
