#pragma once

#include "game/fx/ParticleRecipes.h"

#include <bx/math.h>

#include <array>
#include <functional>
#include <optional>
#include <vector>

namespace OpenYAMM::Game
{
struct GameplayProjectilePresentationState;
struct GameplayProjectileImpactPresentationState;
struct WorldFxParticleVertex;
enum class FingerOfDeathOutcome : uint8_t;

// World-space meshes. The two straight missiles follow the simulation's presentation state each frame.
// The other looks are snapshots, so an actor moving or starting its death animation never drags the effect.
class SpellGeometry
{
public:
    using GroundSample = std::function<std::optional<float>(float x, float y)>;
    void ringOfFire(bx::Vec3 feet, float radius, const GroundSample &visibleFloor);
    void moonRay(bx::Vec3 feet, float height);
    void fingerOfDeath(bx::Vec3 origin, bx::Vec3 chest, FingerOfDeathOutcome outcome);
    void advance(float seconds);
    void flight(const GameplayProjectilePresentationState &shot, FxRecipes::ProjectileRecipe recipe, float centerZ);
    void impact(const GameplayProjectileImpactPresentationState &hit, FxRecipes::ProjectileRecipe recipe);

    bool empty() const;
    void append(std::vector<WorldFxParticleVertex> &alpha, std::vector<WorldFxParticleVertex> &light,
        const bx::Vec3 &eye) const;

private:
    struct Ring
    {
        struct Spoke
        {
            std::array<bx::Vec3, 3> samples = {bx::InitZero, bx::InitZero, bx::InitZero};
        };
        std::array<Spoke, 64> spokes;
        float age = 0.0f;
    };
    struct Shaft
    {
        bx::Vec3 feet;
        float height;
        float age = 0.0f;
    };
    struct Filament
    {
        bx::Vec3 origin;
        bx::Vec3 chest;
        FingerOfDeathOutcome outcome;
        float age = 0.0f;
    };
    struct Bolt
    {
        bx::Vec3 position;
        bx::Vec3 velocity;
        bool fire;
        float age;
    };
    std::vector<Ring> m_rings;
    std::vector<Shaft> m_shafts;
    std::vector<Filament> m_filaments;
    std::vector<Bolt> m_flights;
    std::vector<Bolt> m_impacts;
};
}
