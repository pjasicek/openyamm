# Part brief: Archdevil Executioner (`rob_executioner`), V of the Baa devil

Lane L2 to lane L1, 2026-12-11. Kind V (ORCHESTRATOR.md §4.1, §4.3): new parts on the `rob_devil` mesh and rig
(the §5 row names the Archdevil as its base; the body and rig are the same, the armour is its own). L1 makes the
masters per [HD master references](../../CLAUDE_HD_MASTER_REFERENCES.md) with its own `CODEX_BRIEF.md`; three
reviewers pass them; then L2 builds.

- MonList rows 667-669, 671 "Archdevil A/B/C", Maestro set `xm1024` for every row, one palette, one tint: one
  master set (tier A); B and C become ramps.
- Native: `rise_of_baa/native/xm1024/` (`standing_views.png`, `attack_front.png`). The set has no walk frames:
  Maestro's Executioner floats, one knee raised.

## Inputs (§4.1, V)

1. `native/xm1024/standing_views.png`: design, outfit and palette authority.
2. `rob_devil_claude/references_hd/00_three_quarter.png`, labelled **"body shape and pose: keep"** (01-04 view for
   view in RUN 2).
3. `native/xm1024/attack_front.png`: the scythe at every angle, for the prop masters.

## The body and pose must fit the devil mesh

- Same proportions, stance, arm angle, open five-finger hands, camera and canvas as the devil masters; the outline at
  the hands, feet and head within a few pixels of the devil master when overlaid at the same scale.
- **Standing on both feet, not floating and no raised knee.** The hover is a binding and clip choice for L2.
- **No scythe in the body masters.** Both hands empty and open; the scythe is a separate prop.

## New parts, from `xm1024`

| Part | What Maestro shows |
|---|---|
| Skin | Darker than the devil's crimson: a deep maroon-brown red. |
| Horns (replace the devil's) | Ivory-white horns darkening to brown at the tips, from the temples sweeping out and back with one open twist, tips turning up. Open curves, **not** the Archdevil's closed spiral. About the length of the head each. |
| Hair, face | Black hair swept back, black goatee, pointed ears. The eyes are **burning**: an orange-yellow fire glow covering the eye sockets (it becomes emission). |
| Vest | A sleeveless black vest of fine scale or studded leather, gold-yellow trim at the neck, armholes and hem. A gold skull at the top of the chest, a gold pentagram in a circle on the chest. Back: plain black with gold trim in a V. |
| Shoulders | Small black shoulder caps with gold trim, each with one curved bone-ivory spike pointing out and up. Rigid. |
| Wrists | Black leather wristbands with a gold edge. Arms otherwise bare. |
| Skirt | Pteruges to mid-thigh: hanging strips alternating black and dark red, each with a gold rivet near its foot, over a short black scale underskirt. Moving cloth: the strips get bones or weights, so keep gaps between strips and the thigh. |
| Legs | Bare to the knee. Olive-gold metal greaves from the knee to the ankle with a gold skull on the shin, dark leather straps under them. Bare maroon feet. |

Lighter than the Archdevil's armour: no pauldrons, no tabard, no chains.

## Prop masters: the scythe (`prop_scythe/`, as `rob_devil_claude/references_hd/prop_whip/`)

A rigid attachment on a right-hand socket (`actors.yml` attachments, as the goblin's sword), no bones.
- Views: a flat side view with the blade's face to the camera, an edge view, a three-quarter; transparent, the whole
  scythe in frame, nothing holding it.
- Haft: long, straight, dark red-brown wood, about 0.95 of the figure's height; a red cloth wrap at the hand position
  (upper third) and just under the head; three steel rings near the butt and a steel end cap.
- Head: a long curved steel crescent blade sweeping forward and down from the top, a few notches near its root, and a
  short hooked spike on the back side. Polished grey steel with darker edges.

## How L2 will use them

A Meshy Smart Topology of the armoured figure and one of the scythe, rig transfer from `rob_devil`, strip weights
for the skirt, one retexture with 01-04 on new UVs (§4.6), the scythe retextured from its own masters. The devil's
r5 stance and MM9 clips carry over; the attack becomes a scythe swing (a library clip, checked in `anim_library`
first).
