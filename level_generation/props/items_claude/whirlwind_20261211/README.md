# Whirlwind spin for the solo run's first-person arms (2026-12-11)

The Barbarian's Whirlwind (spell 162) spins him six times (Grandmaster eight), one spin every 0.5 s. Gameplay notes
each spin to the view model (`noteViewModelTalent("whirlwind")`), which plays the set's `<set>whirlwind` clip once per
spin. Engine side: devdocs/solo_action/WEAPONS.md "Whirlwind spin". Before, every spin played the power sweeps
`attackleftpower` and `attackrightpower` at 2.4x, which read as two quick slashes, not a turn.

The arms are Oblivion's (reference/oblivion_poc/README.md): private, never committed. Only this README and `scripts/`
are tracked; `work/` and `preview/` are git-ignored.

## The motion

The engine's eye looks straight ahead whatever the body does (it follows only Camera01's position), so the spin is
shown as the eye would see it: each held weapon goes once round a horizontal circle about the chest per clip.

- **Front half (visible):** the hand at arm's length at chest height, the weapon flat, its edge leading (+X, the axe's
  blade), the blade trailing 60 degrees behind the radius so it is seen broadside (radial, it was seen end on: a needle
  pointing away), rolled 30-40 degrees so the eye sees the flat. It sweeps from the right edge through the crosshair to
  the left edge.
- **Back half (out of view):** the hand drops to the waist and close in, the blade points down; the arm cannot follow
  behind the back, so its wrist misses there, unseen. The weapon goes 2.4 times faster behind than in front (a smooth
  pace over the angle, so the loop has no seam): it is on screen about a third of each spin with one weapon, half with
  two.
- **Body:** the set's idle at its first frame (a still eye), the chest turned up to 22 degrees toward the leading
  weapon as it passes.
- The clip starts and ends with the leading weapon round to the right and a little behind: the first spin's blend
  from the idle (`Blend: 3`, 0.1 s) dips it out of view before it sweeps in, and the last spin's blend to the idle
  brings it up from below.

| Clip | Hands | Weapons |
|---|---|---|
| `dualwhirlwind` | each on its own circle, the left half a turn behind the right (arms spread) | Weapon and OffHandWeapon: two sweeps a spin |
| `onehandwhirlwind` | the same; the left fist empty (no shield is drawn) | Weapon |
| `handtohandwhirlwind` | the same, both fists (Oblivion's hand-to-hand fingers); the bow, crossbow and staff sets fall back to it | none |
| `twohandwhirlwind` | both on the hilt: the left fist where `twohandidle` holds it relative to the Weapon node | Weapon |
| `polewhirlwind` | the right palm on the Weapon node, the left fist 13 units up the shaft (the pole set's grip) | Weapon, turned half round about the shaft so the halberd's axe blade (-X) leads |

All 0.5 s, 31 frames (60 a second), keys `Blend: 3` (0.0333 s) and `Hit` (0.1869 s: the leading weapon crosses the
crosshair).

## Bake

`scripts/bake_whirlwind_clips.py <in.glb> <in.textkeys.json> <out.glb> <out.textkeys.json>` (numpy only, about 3 s)
appends the five clips to arms that already hold the dual, crossbow and pole sets, copying everything else byte for
byte, and refuses input that already holds them. Each arm is the crossbow bake's two-bone solve (via the pole bake's
`PoleRig`). `../crossbow_set_20261114/scripts/rebake_arms.sh` now runs it as the fourth bake for every race.

## Gates

Printed per clip, measured on the written clip four times a frame: wrist misses while the hand is in the front half,
eye clearance of the blades and forearms, the two blades' closest approach (dual), the share of the spin a blade is on
screen, the right blade's screen x every 1/40 s (the sweep from 1.0 to -1.2) and the seam (first frame against last).
Human arms:

| Clip | Wrist miss (front) | Eye clearance | Blades apart | On screen | Seam |
|---|---|---|---|---|---|
| dual, onehand | R 4.75 at 0.30 s (leaving the left edge, out of view) | 11.2 | 38.4 | 53 % | 0 |
| handtohand | R 1.65 at 0.30 s | 13.0 | — | 53 % | 0 |
| twohand | 0 | 15.3 | — | 35 % | 0 |
| pole | L 14.3 at 0.05 s (entering from the right, out of view) | 11.4 | — | 35 % | 0 |

## Previews

`scripts/preview_spin.py <arms.glb> <out.png> <clip> <right weapon.glb|none> <left weapon.glb|none> [seconds ...]`:
the crossbow set's software raster (`preview.py`) from the engine's eye with a template on each hand; without seconds,
12 frames over the spin and all of them laid over each other. Final sheets: `preview/final/` (dual: longsword and
mace; onehand: war axe; handtohand; twohand: claymore and battle axe; pole: halberd).

## Install

`scripts/install_human.sh` bakes onto the engine's current human arms (`reference/oblivion_poc/glb/arms_hd_human.glb`)
into `work/`, installs that with `tools/install_model.py --view-model --name arms.glb` and puts the text keys beside the
cooked copy as a new file. `rebake_arms.sh` does it all from the pristine arms instead.
