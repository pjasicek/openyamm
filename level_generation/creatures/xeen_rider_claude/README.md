# Ghost Rider (Xeen Spirit D, row 11263): N12 gate and the see-through knight (xn-rider, 2026-12-01)

D-243 (`devdocs/xeen/DECISIONS.md`, `reviews/D243_DECISION.md`): build a mounted knight (X29, the Jouster) for the
Ghost Rider only if a long horse body passes a DD-03 corridor check at the row's collision radius of 57; otherwise a
see-through copy of the Burlock knight `xeen_kni` on foot. **The gate failed, so the fallback was built. Meshy credits
spent: 0.**

## The original

Xeen's Ghost Rider (X79) draws picture X29, the Jouster (`xeen_tiers_claude/xeen_monster_images.json`): a knight in
silver plate with a red plume, on a brown horse with a sun-badge breastplate, an upright lance in the right hand and a
red shield with a gold stag; the attack frames lower the lance. Xeen's data marks it as not flying.
`review/before_after.jpg` shows frames 029.mon/0 and 029.att/3.

## Step 1: the gate

Where it stands (`xeen_dd03.scene.yml`, `xeen_x5.scene.yml`; row 11263: height 180, radius 57, speed 260):

| Map | Actors | Where | Room |
| --- | --- | --- | --- |
| DD-03 Castle Kalindra | 44–47, group 21, hidden (attribute 0x10000) | (704/1088/1472, 2240) and (1088, 2560), z 640 | Sleeping Chambers, 1536 × 1152, five beds (160 × 256, rise 64) |
| DD-03 | 50–53, group 3, visible | x 1664, 2560, 3456, 4352 at y −1216, z 0 | **South Wing: a corridor 384 wide, 3,840 long**, ceiling 512 |
| X5 Winterkill | 94–109, group 42, hidden (third ghost wave) | around (−13000, 11000), z ≈ 1000 | outdoors, no walls |

Routes out of those rooms (`devdocs/xeen/briefs/dd03/L4/rooms.yml`): South Wing → throne room (arch 384), armory
(door 256), dungeon stair head (320). Sleeping Chambers → phase gallery (arch 384, a corridor 512 wide), residences
(door 256, a corridor 384 wide).

A radius-57 cylinder lets the actor's centre come within 57 of a wall, so in the 384 corridor the centre ranges
±135 from the centre line. A mounted knight at MM scale beside our knights (a knight on foot draws 180–203) is
250–300 long nose to tail; at the row's height of 180 the horse would be pony-sized, about 190 long.

`gate_corridor.py` measures it on the installed BLV: every wall face cutting the body's height band, every place in
those rooms where the cylinder fits (32-unit grid), 24 yaws per place, the body as a 76-wide rectangle pivoting at its
middle, and how far it reaches behind the first wall on the ray from the actor's centre (`review/gate_corridor.json`,
`review/gate_corridor.txt`). "+lance" adds a lance held level 150 beyond the nose (the attack pose; X29 stands with it
upright).

| Area | Places | L 130 | L 190 (row height) | L 250 | L 300 | L 250 + lance |
| --- | --- | --- | --- | --- | --- | --- |
| South Wing (group 3) | 970 | max 7, 0 % > 10 | max 30, 14 % > 10 | max 60, 28 % > 10, 10 % > 40 | max 86, 36 % > 10, 22 % > 40 | max 204, 56 % > 10 |
| Throne room, armory, stair head (its chase) | 4,270 | max 12, 0.1 % | max 42, 7 % | max 70, 13 % | max 92, 17 % | max 218, 25 % |
| Sleeping Chambers (group 21) | 1,113 | max 12, 2 % | max 42, 14 % | max 70, 23 %, 12 % > 40 | max 92, 27 % | max 218, 34 % |
| Residences and phase gallery (its chase) | 1,148 | max 7, 0 % | max 30, 13 % | max 60, 26 %, 10 % > 40 | max 86, 34 %, 21 % > 40 | max 204, 51 % |

Percentages are the share of (place, yaw) samples whose body reaches more than 10 (or 40) units behind a wall.
(The Sleeping Chambers' numbers include the beds' sides.) Monsters turn to face the party and wander in any
direction, so a crosswise horse against a corridor wall is common, not rare.

**Verdict: fail.** Only a body about 130 long (barely longer than the cylinder's 114) stays inside DD-03's walls at
radius 57. A 250–300 horse pokes 60–90 units through the South Wing's walls in about a third of its poses, its head or
haunches showing on the far side; the lance in the attack pose reaches 200 and more. That is the Annihilator's fault
(arms through walls) at a larger scale. A larger radius does not rescue it: a radius of 135 would fit the body, but the
riders then could not pass the 256-wide doors to the armory and residences, and they would fill the South Wing's
width. Outdoors (X5) a horse would fit, but one body for both maps was the brief.

## The fallback: `xeen_kni_ghost`

`make_ghost_knight.py <out_dir>` turns `assets_source/worlds/xeen/models/xeen_kni.glb` (and the knight's sword
`worlds/mm6/models/mm6_kni_sword.glb`) into `xeen_kni_ghost.glb` and `xeen_kni_ghost_sword.glb`, using what
`mm9_ghost` showed about the engine's blended creature pass (`mm9_ghost_claude/README.md`, "How the see-through
works": blended primitives write no depth, keep their triangle order and are sorted back to front by rest-pose
centre; dedicated shadow LODs are refused on blended geometry):

- **Colour** baked into one RGBA base colour per LOD texture set (2K, 512, 256), no tiers: inside the knight's region
  mask (red channel tabard, green channel plate, the rest) its light and shade map onto pale blue-white ramps; alpha
  rises with brightness from 0.40 (dark seams) to 0.80 (lit plate). Normal and metal-rough maps are kept.
- **Material**: `alphaMode BLEND`, single-sided, metallic 0, roughness 0.8, faint blue emission (0.035, 0.055, 0.09)
  so it reads in unlit corridors, `openyamm_specular 0.5`, edge darkening 0. One variant, `xkni_ghost`.
- **Primitives**: each LOD split by each triangle's dominant bone into torso with head, left arm, right arm (with the
  sword bones), left leg, right leg, so the engine orders limbs against the body by view; inside a primitive the
  triangles run from the part's centre outwards. The cook keeps blended triangle order (checked on the runtime copy).
- Shadow meshes and `openyamm_shadow_lods` removed (blended creatures cast no shadow); the buffer compacted
  (10.0 MB source, 2.3 MB runtime).
- Geometry, skeleton and clips are `xeen_kni`'s, unchanged, so its clip gates stand as they were.

Installed with `tools/install_model.py --world xeen` (both files). Bound by `bind_ghost_rider.py` inside
`flock output/xeen_locks/bindings.lock`: Xeen Spirit D on `xeen_kni_ghost.glb`, skin `xkni_ghost`, scale 94.737
(180 / 1.9, the row's height), the knight's animation block and clips (`Standing`, `Walking`, `Jog`, `Sprint`,
`Attack`, `Hit`, `Death`, `Dead`, `Fidget`), the ghost sword on the `Sword` node. In `monsters.yml` tier D gets
`model: worlds/xeen/models/xeen_kni_ghost.glb, skin: xkni_ghost, fly: N`: a knight walks, and Xeen's own data says
the Ghost Rider does not fly (the row was `Fly Y` from the spirit family's ghosts).

### Checks

| Check | Result |
| --- | --- |
| Actor-model validation | 342 descriptors on 93 models, 0 refused |
| `build_world.py --check` | 0 differ, 0 stale |
| Floor audit (`--match "Xeen Spirit D"`) | ground; stand 0.0, walk −0.1..+0.3, living −1.6, dead 0.0: ok |
| `check_actor_heights.py` | 11263 h 180, drawn top 180, ok; exit 0 for the world |
| DD-03 South Wing, live (`review/ingame/dd03_*.png`) | the four riders come down the corridor, attack, die on the floor; walls, torches and each other show through them |
| XD-21 beside Knight A and the Polter-Fool (`xd21_*.png`) | same body as the Burlock knight, pale and see-through; sword reads |
| X5 outdoors, daylight (`x5_*.png`) | two riders spawned at the hidden wave's spot walk on the snow (`fly: N`) among Winterkill's skeletons, pale and see-through in daylight (fainter than indoors, still readable), collapse onto the ground |
| Bestiary | recaptured (`output/xeen_site_monsters/11263.png`); sheet `review/before_after.jpg` |

### Open points

- The body is the Burlock knight (dark horned plate with skull pauldrons), not X29's plumed silver knight with a
  lance and shield: that is D-243's fallback. The mounted knight remains possible for X4's Renegade Jousters
  (outdoors, no corridor limit) if they are ever placed.
- Blended limbs keep one draw order per primitive (the mm9_ghost limit): in some swings an arm can draw in the wrong
  layer against the torso. Nothing vanishes; not seen in the captures.
- Alpha cannot animate, so the death is the knight's ordinary collapse, not a fade.
- `fly: N` changes row 11263's `Fly` from Y to N. Placed actors take their movement from the row at run time, so no
  map rebuild is needed for it; the collision height and radius are unchanged (180, 57).

## Files

- `gate_corridor.py`: the corridor gate (output `review/gate_corridor.json`).
- `make_ghost_knight.py`: the see-through copies of the knight and its sword.
- `bind_ghost_rider.py`: the binding and row edit, run inside the bindings lock.
- `before_after.py`: `review/before_after.jpg` (X29, the old capture `review/old_capture_11263.png`, the new capture).
- `review/ingame/`: the tours (`tour_dd03.yml`, `tour_xd21.yml`, `tour_x5.yml`, command lines in their headers) and
  their captures.
