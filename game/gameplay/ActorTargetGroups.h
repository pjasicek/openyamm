#pragma once

#include "game/gameplay/GameplayActorService.h"

#include <algorithm>
#include <optional>
#include <span>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
// One AI step, after relations and spell effects have been updated. Ordinary monsters without a grudge
// share targeting by relation row, group and party allegiance. If a group has no enemies among them,
// only pets and actors under control effects need individual checks. Guard orders depend on allegiance.
class ActorTargetGroups
{
public:
    void add(size_t index, const GameplayActorTargetPolicyState &actor)
    {
        if (!ordinary(actor))
        {
            m_individuals.push_back(index);
            return;
        }
        m_groups.try_emplace(key(actor), Group{actor});
    }

    // No restriction means the caller must use the original scan, including its order and tie breaks.
    std::optional<std::span<const size_t>> restrictedTargets(const GameplayActorTargetPolicyState &actor,
        const GameplayActorService &service, const std::unordered_map<uint32_t, int32_t> *pOverrides)
    {
        if (!ordinary(actor) || actor.lastActorAttackerId)
        {
            return std::nullopt;
        }
        const auto found = m_groups.find(key(actor));
        if (found == m_groups.end())
        {
            return std::nullopt;
        }

        Group &group = found->second;
        if (!group.hasEnemies)
        {
            group.hasEnemies = std::any_of(m_groups.begin(), m_groups.end(), [&](const auto &entry)
            {
                return service.resolveActorTargetPolicy(actor, entry.second.member, pOverrides).canTarget;
            });
        }
        if (*group.hasEnemies)
        {
            return std::nullopt;
        }
        return std::span<const size_t>(m_individuals);
    }

private:
    struct Group
    {
        GameplayActorTargetPolicyState member;
        std::optional<bool> hasEnemies = std::nullopt;
    };

    static bool ordinary(const GameplayActorTargetPolicyState &actor)
    {
        return actor.petKind == SummonedPetKind::None && actor.controlMode == GameplayActorControlMode::None;
    }

    static uint64_t key(const GameplayActorTargetPolicyState &actor)
    {
        const int16_t row = actor.relationMonsterId > 0 ? actor.relationMonsterId : actor.monsterId;
        return (uint64_t(actor.group) << 17) | (uint64_t(actor.hostileToParty) << 16) | uint16_t(row);
    }

    std::unordered_map<uint64_t, Group> m_groups;
    std::vector<size_t> m_individuals;
};
}
