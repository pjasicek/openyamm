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
// share targeting by relation row, group and party allegiance. Keep pets and controlled actors in
// every list for individual checks. Guard orders depend on allegiance.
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
        Group &group = m_groups.try_emplace(key(actor), Group{actor}).first->second;
        group.indices.push_back(index);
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
        if (!group.targets)
        {
            std::vector<size_t> &targets = group.targets.emplace(m_individuals);
            for (const auto &[id, other] : m_groups)
            {
                if (service.resolveActorTargetPolicy(actor, other.member, pOverrides).canTarget)
                {
                    targets.insert(targets.end(), other.indices.begin(), other.indices.end());
                }
            }
            // Equal-distance ties go to the first actor in map order, regardless of faction.
            std::sort(targets.begin(), targets.end());
        }
        return std::span<const size_t>(*group.targets);
    }

private:
    struct Group
    {
        GameplayActorTargetPolicyState member;
        std::vector<size_t> indices = {};
        std::optional<std::vector<size_t>> targets = std::nullopt;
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
