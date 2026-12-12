#include "game/fx/SpellGeometry.h"

#include "game/fx/WorldFxRenderResources.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace OpenYAMM::Game
{
namespace
{
constexpr float Pi = std::numbers::pi_v<float>;
constexpr float Tau = 2.0f * Pi;
constexpr float RingDuration = 0.75f;
constexpr float MoonDuration = 0.76f;
constexpr float DeathDuration = 0.78f;
constexpr float ImpactDuration = 0.35f;

using bx::Vec3;
using Batch = std::vector<WorldFxParticleVertex>;
constexpr Vec3 Up = {0, 0, 1};
constexpr uint32_t Ivory = 0xc3f4ff;
constexpr uint32_t Flame = 0x145aff;
constexpr uint32_t Silver = 0xffe6bd;
constexpr uint32_t Blue = 0xff9749;
constexpr uint32_t Violet = 0xff62bd;

float unit(float value)
{
    return std::clamp(value, 0.0f, 1.0f);
}

uint32_t tint(uint32_t bgr, float brightness)
{
    return bgr | (uint32_t(unit(brightness) * 255.0f) << 24);
}

Vec3 normal(Vec3 v, Vec3 fallback)
{
    const float length = bx::length(v);
    return length < 0.001f ? fallback : bx::mul(v, 1.0f / length);
}

// The white centre of the renderer's radial material supplies untextured triangles. Edge falloff comes from
// interpolating vertex colour. All the shafts, flames, and missile trails share the same additive draw.
WorldFxParticleVertex vertex(Vec3 point, uint32_t color)
{
    return {point.x, point.y, point.z, 0.5f, 0.5f, color};
}

void band(Batch &batch, Vec3 left, Vec3 right, Vec3 nextLeft, Vec3 nextRight, uint32_t start, uint32_t end)
{
    batch.insert(batch.end(), {vertex(left, start), vertex(right, start), vertex(nextLeft, end),
        vertex(nextLeft, end), vertex(right, start), vertex(nextRight, end)});
}

// A ribbon in world space with a taper at each end. Joined sections share their edge.
template<class Curve>
void ribbon(Batch &batch, Vec3 eye, int segments, float width, uint32_t color, const Curve &point)
{
    Vec3 previous = point(0.0f);
    Vec3 offset = bx::InitZero;
    for (int i = 1; i <= segments; ++i)
    {
        const float u = float(i) / float(segments);
        const Vec3 next = point(u);
        const Vec3 side = normal(bx::cross(bx::sub(next, previous), bx::sub(eye, previous)), Up);
        const Vec3 half = bx::mul(side, width * std::sin(Pi * u));
        band(batch, bx::sub(previous, offset), bx::add(previous, offset),
            bx::sub(next, half), bx::add(next, half), color, color);
        previous = next;
        offset = half;
    }
}

// A faceted tip stays readable straight down its flight axis. Spirit Arrow has an open centre at the tail.
void head(Batch &light, Vec3 tip, Vec3 direction, Vec3 side, Vec3 up, float scale, bool hollow,
    uint32_t edge, uint32_t core)
{
    const Vec3 base = bx::mad(direction, -36.0f * scale, tip);
    const auto corner = [&](int i)
    {
        const float angle = float(i) * Pi * 0.5f;
        return bx::mad(bx::add(bx::mul(side, std::cos(angle)), bx::mul(up, std::sin(angle))), 9.0f * scale, base);
    };
    for (int i = 0; i < 4; ++i)
    {
        const Vec3 first = corner(i);
        const Vec3 next = corner(i + 1);
        const Vec3 inner = hollow ? bx::lerp(first, base, 0.31f) : base;
        const Vec3 other = hollow ? bx::lerp(next, base, 0.31f) : base;
        band(light, first, next, inner, other, edge, core);
        light.insert(light.end(), {vertex(first, edge), vertex(hollow ? inner : next, edge), vertex(tip, core)});
    }
}

void drawBolt(Batch &light, Vec3 eye, Vec3 position, Vec3 velocity, bool fire, float age, bool impact)
{
    const Vec3 forward = normal(velocity, Up);
    const Vec3 side = normal(bx::cross(forward, Up), {1, 0, 0});
    const Vec3 up = bx::cross(side, forward);
    if (impact)
    {
        const float u = unit(age / ImpactDuration);
        if (fire)
        {
            // Three embers splay forwards, then fall and cool.
            for (int i = 0; i < 3; ++i)
            {
                const float angle = Tau * float(i) / 3.0f;
                const Vec3 spread = bx::add(bx::mul(side, std::cos(angle)), bx::mul(up, std::sin(angle)));
                ribbon(light, eye, 5, 3.0f, tint(u < 0.3f ? Ivory : Flame, 1.0f - u), [&](float v)
                {
                    const float phase = u * 0.8f + 0.2f * v;
                    const Vec3 p = bx::mad(spread, phase * 90.0f, bx::mad(forward, phase * 45.0f, position));
                    return bx::mad(Up, -55.0f * phase * phase, p);
                });
            }
        }
        else
        {
            for (const float sign : {-1.0f, 1.0f})
            {
                ribbon(light, eye, 16, 3.6f, tint(Silver, 1.0f - u), [&](float v)
                {
                    const float angle = (v + u) * Pi;
                    const float r = sign * 50.0f * (1.0f - u * u);
                    return bx::mad(side, r * std::cos(angle), bx::mad(up, r * std::sin(angle), position));
                });
            }
        }
        return;
    }

    const float distance = bx::distance(position, eye);
    const float alpha = unit((distance - 34.0f) / 70.0f);
    const float length = std::min(age, fire ? 0.14f : 0.21f) * bx::length(velocity);
    const float shown = std::min(length, std::max(0.0f, distance - 90.0f));
    const auto path = [&](float u)
    {
        const Vec3 point = bx::mad(forward, -shown * (1.0f - u), position);
        // The player often looks straight down the shot. Hot air lifts away from the head as the bolt passes,
        // so the streak is still visible from behind without shifting the actual impact point.
        const float lift = fire ? std::min(48.0f, shown * 0.19f) * (1.0f - u) : 0.0f;
        const float phase = age * 29.0f + forward.x * 17.0f + forward.y * 13.0f;
        return bx::mad(side, 0.22f * lift * std::sin(7.0f * u + phase), bx::mad(up, lift, point));
    };
    ribbon(light, eye, 12, 14.0f, tint(fire ? Flame : Blue, 0.35f * alpha), path);
    if (fire)
    {
        ribbon(light, eye, 12, 7.5f, tint(Flame, alpha), path);
        ribbon(light, eye, 10, 3.1f, tint(Ivory, alpha), [&](float u) { return path(0.3f + u * 0.7f); });
    }
    else
    {
        for (const float sign : {-1.0f, 1.0f})
        {
            ribbon(light, eye, 16, 2.7f, tint(Silver, alpha), [&](float u)
            {
                const float r = sign * std::min(17.0f, 0.12f * shown);
                return bx::mad(up, r * std::sin(Tau * u), bx::mad(side, r * std::cos(Pi * u), path(u)));
            });
        }
    }
    head(light, position, forward, side, up, fire ? 1.0f : 1.16f, !fire,
        tint(fire ? Flame : Blue, alpha), tint(fire ? Ivory : Silver, alpha));
}
}

void SpellGeometry::advance(float seconds)
{
    m_flights.clear();
    const auto expire = [seconds](auto &effects, float duration)
    {
        for (auto &effect : effects)
        {
            effect.age += seconds;
        }
        std::erase_if(effects, [duration](const auto &effect) { return effect.age >= duration; });
    };
    expire(m_rings, RingDuration);
    expire(m_shafts, MoonDuration);
    for (Filament &thread : m_filaments)
    {
        thread.age += seconds;
    }
    std::erase_if(m_filaments, [](const Filament &thread)
    {
        return thread.age >= (thread.outcome == FingerOfDeathOutcome::Fatal ? DeathDuration : 0.29f);
    });
    expire(m_impacts, ImpactDuration);
}

bool SpellGeometry::empty() const
{
    return m_flights.empty() && m_impacts.empty() && m_rings.empty() && m_shafts.empty() && m_filaments.empty();
}

void SpellGeometry::flight(
    const GameplayProjectilePresentationState &shot, FxRecipes::ProjectileRecipe recipe, float centerZ)
{
    m_flights.push_back({{shot.x, shot.y, centerZ}, {shot.velocityX, shot.velocityY, shot.velocityZ},
        recipe == FxRecipes::ProjectileRecipe::FireBlast, shot.timeSinceCreatedTicks / 128.0f});
}

void SpellGeometry::impact(const GameplayProjectileImpactPresentationState &hit, FxRecipes::ProjectileRecipe recipe)
{
    const bool fire = recipe == FxRecipes::ProjectileRecipe::FireBlast;
    if (fire || hit.targetActorIndex != size_t(-1))
    {
        m_impacts.push_back({{hit.x, hit.y, hit.z}, {hit.flightDirectionX, hit.flightDirectionY, hit.flightDirectionZ},
            fire, 0.0f});
    }
}

void SpellGeometry::moonRay(bx::Vec3 feet, float height)
{
    m_shafts.push_back({feet, std::clamp(height, 65.0f, 340.0f)});
}

void SpellGeometry::fingerOfDeath(bx::Vec3 origin, bx::Vec3 chest, FingerOfDeathOutcome outcome)
{
    if (outcome != FingerOfDeathOutcome::Invalid)
    {
        m_filaments.push_back({origin, chest, outcome});
    }
}

void SpellGeometry::ringOfFire(bx::Vec3 feet, float radius, const GroundSample &visibleFloor)
{
    // Sample once at cast time. Stop each spoke at a wall, a cliff, or the end of the walkable surface.
    Ring &ring = m_rings.emplace_back();
    const float ground = visibleFloor(feet.x, feet.y).value_or(feet.z);
    for (size_t i = 0; i < ring.spokes.size(); ++i)
    {
        const float angle = Tau * float(i) / float(ring.spokes.size());
        const bx::Vec3 direction = {std::cos(angle), std::sin(angle), 0.0f};
        auto &spoke = ring.spokes[i].samples;
        spoke[0] = {feet.x, feet.y, ground + 4.0f};
        for (size_t step = 1; step < spoke.size(); ++step)
        {
            const bx::Vec3 &previous = spoke[step - 1];
            bx::Vec3 point = previous;
            float distance = radius * 0.5f;
            for (int attempt = 0; attempt < 4; ++attempt)
            {
                const bx::Vec3 candidate = bx::add(point, bx::mul(direction, distance));
                const std::optional<float> floor = visibleFloor(candidate.x, candidate.y);
                if (floor && std::abs(*floor + 4.0f - point.z) <= distance + 24.0f)
                {
                    point = {candidate.x, candidate.y, *floor + 4.0f};
                    if (attempt == 0)
                    {
                        break;
                    }
                }
                distance *= 0.5f;
            }
            spoke[step] = point;
            if (step == 1 && bx::distance(previous, point) < radius * 0.49f)
            {
                spoke[2] = point;
                break;
            }
        }
    }
}

void SpellGeometry::append(Batch &alpha, Batch &light, const Vec3 &eye) const
{
    for (const Bolt &shot : m_flights)
    {
        drawBolt(light, eye, shot.position, shot.velocity, shot.fire, shot.age, false);
    }
    for (const Bolt &hit : m_impacts)
    {
        drawBolt(light, eye, hit.position, hit.velocity, hit.fire, hit.age, true);
    }

    for (const Ring &ring : m_rings)
    {
        const float reach = unit(ring.age / 0.22f);
        const float rise = unit(ring.age / 0.16f);
        const float fade = unit((RingDuration - ring.age) / 0.42f);
        const auto rim = [reach](const Ring::Spoke &spoke)
        {
            const size_t index = reach < 0.5f ? 0 : 1;
            return bx::lerp(spoke.samples[index], spoke.samples[index + 1], reach * 2.0f - float(index));
        };
        for (size_t i = 0; i < ring.spokes.size(); ++i)
        {
            const Ring::Spoke &spoke = ring.spokes[i];
            const Vec3 left = rim(spoke);
            const Vec3 right = rim(ring.spokes[(i + 1) % ring.spokes.size()]);
            // Do not bridge a discontinuity at a doorway. On open ground even a large ring has one full chord
            // between samples. Allow for the slope as well.
            const float distance = bx::distance(left, spoke.samples[0]);
            const float chord = distance * Tau / float(ring.spokes.size());
            if (bx::distance(left, right) > 1.5f * chord + 12.0f || distance < 22.0f)
            {
                continue;
            }
            const Vec3 low = bx::mad(Up, 8.0f, left);
            const Vec3 high = bx::mad(Up, 8.0f, right);
            band(light, left, right, low, high, tint(Ivory, fade), tint(Flame, fade));
            const Vec3 edge = bx::sub(high, low);
            for (int tongue = 0; tongue < 2; ++tongue)
            {
                const float seed = float(i * 2 + tongue);
                const float phase = seed * 1.77f + ring.age * 27.0f;
                const float heat = 0.72f + 0.22f * std::sin(phase) + 0.21f * std::sin(seed * 2.57f - ring.age * 18.0f);
                const float height = heat * rise * fade * 145.0f;
                const float root = tongue ? 0.72f : 0.28f;
                Vec3 center = bx::mad(edge, root, low);
                Vec3 half = bx::mul(edge, 0.28f);
                uint32_t color = tint(0x27bcff, fade);
                for (int step = 1; step <= 7; ++step)
                {
                    const float u = float(step) / 7.0f;
                    const float drift = 0.24f * u * std::sin(phase - 7.5f * u);
                    const Vec3 base = bx::mad(edge, root + drift, low);
                    const Vec3 next = bx::mad(Up, height * u, bx::lerp(base, spoke.samples[0], fade * 0.04f * u));
                    const Vec3 width = bx::mul(edge, 0.28f * (1.0f - u));
                    const uint32_t nextColor = tint(step < 3 ? Flame : 0x082bff, fade * (1.0f - u * u));
                    band(light, bx::sub(center, half), bx::add(center, half),
                        bx::sub(next, width), bx::add(next, width), color, nextColor);
                    center = next;
                    half = width;
                    color = nextColor;
                }
            }
        }
    }

    for (const Shaft &shaft : m_shafts)
    {
        const float fade = unit(shaft.age / 0.07f) * unit((MoonDuration - shaft.age) / 0.45f);
        const Vec3 direction = {-0.21f, 0.13f, 1.0f};
        const Vec3 bottom = bx::mad(Up, 5.0f, shaft.feet);
        const Vec3 top = bx::mad(direction, shaft.height + 800.0f, bottom);
        const Vec3 side = normal(bx::cross(Up, bx::sub(eye, bottom)), {0.0f, 1.0f, 0.0f});
        for (const float extent : {0.38f, 0.095f, 0.021f})
        {
            const Vec3 width = bx::mul(side, extent * shaft.height);
            const uint32_t color = extent > 0.1f ? Blue : Silver;
            for (const float sign : {-1.0f, 1.0f})
            {
                const Vec3 edge = bx::mul(width, sign);
                const Vec3 halfway = bx::lerp(bottom, top, 0.54f);
                const uint32_t peak = tint(color, fade * (extent > 0.1f ? 0.45f : 0.95f));
                band(light, bottom, halfway, bx::add(bottom, edge), bx::add(halfway, edge), peak, tint(color, 0.0f));
                light.insert(light.end(), {vertex(halfway, peak), vertex(top, tint(color, 0.0f)),
                    vertex(bx::add(halfway, edge), tint(color, 0.0f))});
            }
        }
        ribbon(light, eye, 16, 5.0f, tint(Silver, fade), [&](float u)
        {
            const float angle = u * Pi;
            const float r = shaft.height * (0.38f + 0.18f * shaft.age);
            return bx::mad(side, r * std::cos(angle), bx::mad(bx::cross(side, Up), r * std::sin(angle), bottom));
        });
    }

    for (const Filament &thread : m_filaments)
    {
        const bool fatal = thread.outcome == FingerOfDeathOutcome::Fatal;
        const bool immune = thread.outcome == FingerOfDeathOutcome::Immune;
        const float age = thread.age;
        const float strength = unit(1.0f - age / (fatal ? 0.66f : 0.29f));
        const Vec3 direction = normal(bx::sub(thread.chest, thread.origin), Up);
        const Vec3 right = normal(bx::cross(direction, Up), {1, 0, 0});
        Vec3 hand = thread.origin;
        if (bx::distance(hand, eye) < 70.0f)
        {
            // Keep the near end below and beside the crosshair when the caster is the viewer.
            hand = bx::add(hand, bx::add(bx::mul(right, 38.0f), bx::mul(direction, 75.0f)));
            hand.z -= 27.0f;
        }
        const float recoil = fatal ? 0.0f : unit((age - 0.07f) / 0.22f);
        const auto curve = [&](float u)
        {
            const Vec3 p = bx::lerp(hand, thread.chest, u * (1.0f - recoil));
            return bx::mad(right, std::sin(Pi * u) * (4.0f * std::sin(17.0f * u + 50.0f * age) + recoil * 70.0f), p);
        };
        if (strength > 0.0f)
        {
            ribbon(alpha, eye, 22, 8.0f, tint(0x20062a, strength), curve);
            ribbon(light, eye, 22, 3.2f, tint(Violet, strength), curve);
        }
        if (immune)
        {
            for (const float sign : {-1.0f, 1.0f})
            {
                ribbon(light, eye, 4, 4.0f, tint(Silver, strength), [&](float u)
                {
                    return bx::mad(right, sign * u * 82.0f, bx::mad(direction, -u * 110.0f, thread.chest));
                });
            }
        }
        if (fatal)
        {
            const float rise = unit((age - 0.065f) / 0.51f);
            const float fade = unit((DeathDuration - age) / 0.25f);
            const Vec3 soul = bx::mad(Up, rise * 170.0f, thread.chest);
            for (const float sign : {-1.0f, 1.0f})
            {
                ribbon(light, eye, 20, 4.2f, tint(sign < 0.0f ? Silver : Violet, fade), [&](float u)
                {
                    const float v = std::lerp(unit((rise - 0.6f) / 0.4f), 1.0f, u);
                    return bx::mad(right, std::sin(Tau * u) * sign * 18.0f, bx::lerp(thread.chest, soul, v));
                });
            }
            head(light, soul, Up, right, bx::cross(Up, right), 0.82f, false, tint(Violet, fade), tint(Silver, fade));
        }
    }
}
}
