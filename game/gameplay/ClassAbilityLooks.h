#pragma once

#include "game/gameplay/GameMechanics.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

namespace OpenYAMM::Game
{
class ItemTable;
struct Character;

// How the Barbarian's and the Jarl's abilities look and sound beyond their casts (devdocs/plans/
// ADVANCED_CLASSES_IMPLEMENTATION.md phase 6b; presentation only, never saved). The casts play their spell rows' sound
// and their party_buff or heal aura (engine/effects/spell_auras.yml); Thunderclap's cone is its area look
// (projectiles.yml runes_thunderclap). The rest plays where the blows land, in the attacker's game, as the melee hit
// feedback does: Thunder Rune's lightning as the blow's element accent, its leap to the next monster,
// Cleave's blow on each monster beside the target, and the dust of the Jarl's knockback.
namespace ClassAbilityLooks
{
// engine/data_tables/sounds.txt, level_generation/sounds/advanced_classes_20261211/ (47200-47299 reserved for the
// advanced classes; the casts are 47201-47206 in spells 155-160, Thunder Bolt's 47204 its launch).
// Thunder Bolt's hammer striking (its missile's impact, PartySpellSystem).
constexpr uint32_t ThunderBoltImpactSoundId = 47207;
constexpr uint32_t ThunderRuneHitSoundId = 47208;
constexpr uint32_t KnockbackSoundId = 47209;
// Whirlwind's sound: one loop from its first spin until its last ends (WorldFxSystem, driven by the spins' swirls,
// so a co-op guest hears its host's too); the cast has no sound of its own. Each swirl keeps it going one spin
// interval longer; then it fades out over WhirlwindLoopFadeSeconds.
constexpr uint32_t WhirlwindLoopSoundId = 47211;
constexpr float WhirlwindLoopFadeSeconds = 0.08f;
// Turn-based combat strikes every spin at once as one action, which does not wait for the arms (as a melee blow's):
// the arms play all the spins this many times faster than in real time, and the loop sounds for as long.
constexpr float WhirlwindTurnBasedSpinRate = 2.0f;
// Terrify's ring (projectiles.yml fury_terrify) is authored to reach this far at scale 1; the cast scales it to the
// roar's radius. The caster's game shakes its view briefly (CameraShake: 1 a strong quake).
constexpr float TerrifyRingAuthoredRadius = 512.0f;
constexpr float TerrifyShakeIntensity = 0.6f;
constexpr float TerrifyShakeSeconds = 0.45f;
// engine/effects/authored/projectile_library.yml: dust kicked up under a pushed monster, +X along the push.
constexpr std::string_view KnockbackEffectId = "openyamm:fx/impact/jarl_knockback";
// The knockback's dust is authored for a monster this tall and scaled to the pushed one within these limits.
constexpr float KnockbackReferenceHeight = 150.0f;
constexpr float KnockbackMinScale = 0.6f;
constexpr float KnockbackMaxScale = 2.2f;

float knockbackScale(float actorHeight);

// Frenzy's glow on the HUD while it rages (0xrrggbb, as the class bars' colours): round the party portrait's gauges
// and on the solo unit frame's bar, a deeper red than the rage bar's own full glow.
constexpr uint32_t FrenzyGlowColor = 0xff2a1a;

// What a burning Thunder Rune adds to a landed blow's look, as an element strength for the melee accents
// (MeleeContactEffects: meleeWeaponElementsFor): its share of the blow as air. Nothing when it does not burn.
ElementalDamageBonuses runeAccents(const Character &attacker, const CharacterAttackResult &attack);

// The weapons' glow in the first-person view while an effect runs on the character: Frenzy's red, Thunder Rune's
// storm blue, in that order. count 0 when none runs.
struct WeaponGlow
{
    std::array<std::array<float, 3>, 3> colors = {};
    size_t count = 0;
};
WeaponGlow weaponGlow(const Character &character);
}
}
