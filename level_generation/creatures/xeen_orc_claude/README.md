# Xeen Orc (Orcs A-C, Drum-Master, Orc warband A-D, Shaalth), 2026-12-01

N2 of [MODEL_REMAKE_PLAN.md](../../../devdocs/xeen/MODEL_REMAKE_PLAN.md), agent `xn-orc`. Clouds of Xeen image 6 (the Orc:
squat, pig-snouted, steel skullcap, teal leotard, slouched boots, spear and round shield); Darkside images 40 (Orc Guard:
dark skin, brown leather, sword) and 43 (Orc Shaman: horned skull helm, blue robe and gloves, crystal staff) set the
tiers. One body replaces both goblin bodies these families had (`xeen_m246` and, for the shaman, `xeen_gob2` skin
`xgob_e`); the goblins and gremlins are untouched.

Built with the [humanoid playbook](../CLAUDE_HUMANOID_NPC_PLAYBOOK.md) default route on the natm spear-and-shield chain
(`../mm6_natm_claude/`) run through the sorceress's scripts (`../xeen_sorc_claude/`): Codex HD masters -> Meshy Smart
Topology -> source-frame rig with gates -> library clips + authored spear carry and thrust -> our UVs
(`claude_shared/uv_atlas.py`) + one 4K Meshy paint giving a body set and a 1K head set -> region tiers -> LODs (ladder)
-> install -> bind. Technical completion, seen in game; no user artistic review yet.

## Deliverables

| Item | Value |
|---|---|
| Body | `assets_source/worlds/xeen/models/xeen_orc.glb` (= `export/xeen_orc.glb`, sha256 `553fab8d...`), runtime copy cooked by `install_model.py` |
| Attachments | `xeen_orc_spear.glb` (node `Spear`), `xeen_orc_sword.glb` (`Sword`), `xeen_orc_staff.glb` (`Staff`, cyan crystal emission), `xeen_orc_shield.glb` (`Shield`, on the left forearm twist), `xeen_orc_helm.glb` (`Helm`, the horned skull helm on `B_Head`); all in `assets_source/worlds/xeen/models/` |
| Binding | `integration/actors.yml` (`scripts/make_bindings.py`), merged with `../xeen_tiers_claude/bind.py` under the bindings lock; `source/monsters.yml` rows updated; 342 descriptors, 0 refused |
| Triangles | body LOD0/1/2/3 **12,089 / 6,042 / 3,017 / 1,504**; spear 1,168, sword 1,376, staff 1,040, shield 1,136, helm 3,167 (each with its own LODs) |
| Skeleton | 52 `B_*` bones from the humanoid set + forearm/upper-arm twist bones + prop bones `Spear`, `Sword`, `Staff` (the same right-hand grip), `Shield`, `Helm` + sockets `Socket_LeftPalm`, `Socket_RightPalm`, `Socket_StaffCrystal` |
| Height / scale | 1.55 m to the helmet top; scale 110 (170 units, as the old binding) for Orc A/B, 112 Guard/Elite/Shaman, 116 Drum-Master, 118 Captain, 108 Snog, 126 Shaalth (195 units) |
| Textures | body 1K + head 1K sets (colour, normal, ORM: R baked AO, G roughness, B 0), merged at runtime into 2080x1024 atlases; RGBA region masks on both sets; props: planar projections of the HD prop references |
| Meshy credits | **25**: Smart Topology 5 (`smart_topology_v1`), skull-helm Smart Topology 5 (`helm_smart_topology_v1`), auto-rig 5 (`rig_v1`), body+head retexture 10 (`retexture_v1`, 4K on our UVs) |

## Skins (one shared set; regions R leotard, G trousers, B skin, A gloves)

Which picture each row draws comes from `../xeen_tiers_claude/xeen_monster_images.json` (a Xeen monster's index is
not always its picture): Orc (X6) draws image 6; Orc Guard (D40) and Orc Elite (D74) draw image 40; Orc Shaman (D43)
and Shaalth (D75) draw image 43. Orc Archer, Drum-Master, Orc Captain and Snog have no Xeen picture.
Tier A is the paint (fitted ramps, mean error 3.3 / 4.3 of 255 on leotard / skin); the others keep the paint's shading
on a design colour (`scripts/tier_ramps_orc.py`, the sorceress's 'mid' rule). Trousers (the thighs and knees above the
boots) and gloves (forearms and hands) take the row's skin ramp unless the row wears them. The jaw stubble is in no
region. Four channels is the engine's limit, so the helmet has none: steel in every tier (the first pass's bronze, brass
and rust caps were dropped for the D40 trousers and the D43 leggings).

| Skin | Row (id) | Picture | Skin / leotard / trousers / gloves | Props |
|---|---|---|---|---|
| `orc_a` | Orc A (11030) | X6 | ochre-brown / teal / skin / skin | spear + shield |
| `orc_b` | Orc Archer B (11031) | none | olive-brown / moss green / skin / skin | spear + shield |
| `orc_c` | Orc Guard C (11032) | D40 | brown / leather-brown vest / green / grey (chain sleeves, bracers) | sword |
| `orc_dm` | Drum-Master (11033) | none | dark brown / mustard / skin / skin | spear + shield |
| `orc_e` | Orc Elite, Warband A (11040) | D40 (index 74) | darker brown / dark leather / dark green / dark iron | sword + shield |
| `orc_sh` | Orc Shaman, Warband B (11041) | D43 | tan / royal blue robe / black leggings / blue | staff + skull helm; Cast |
| `orc_cap` | Orc Captain, Warband C (11042) | none | red-brown / deep red / skin / skin | sword + shield |
| `orc_snog` | Snog, Warband D (11044) | none | pale / undyed rags / skin / skin | none |
| `orc_sha` | Shaalth (11043) | D43 (index 75) | brown / deep indigo-violet robe / black / indigo | staff + skull helm, scale 126 |

Approximations (no fifth region): D40's teal shirt and red loincloth are not shown (the leotard is the leather vest);
D43's grey fur chest with yellow bands is not shown (the leotard is the blue robe). Shaalth's row casts nothing (melee
Phys), so he binds no Cast; his attack is the staff thrust. The Drum-Master draws no picture, so he keeps his own
mustard skin with spear and shield. D40's beard is not modelled (one body).

## Clips (30 fps keys; `work/clip_timing.json`)

| Role | Source | Notes |
|---|---|---|
| Standing (3.0 s) | Mixamo Standard Idle | spear upright in the right hand (`author_carry.py`, `carry.json`, as X6), shield on the left forearm |
| Walking (1.0 s) | Mixamo Walk | stride **1.33 m** (`stride.py`); carry |
| Running (0.73 s) | Mixamo Standard Run | `run_fit.py`; stride **1.42 m**; carry |
| Attack (1.5 s) | Mixamo Stabbing (2) + natm's authored underhand thrust (`author_attack.py`, distances x0.82 for the short legs, target 1.1 m high 2 m ahead) | **impact 0.616 s**; the sword and staff rows thrust the same way |
| Cast (1.0 s) | set Armed cast with the left hand | left palm thrust; **release 0.30 s** from `Socket_LeftPalm` (the palm reaches full extension at 0.27 s, holds to 0.67 s), glow on the palm and the staff crystal; bound for the shaman only |
| Hit (0.5 s) | set Unarmed get-hit F1 | carry |
| Death (3.6 s) / Dead | Mixamo Standing React Death Backward | `floor_fix.py --raise Death` on the export (dipped 2.6 cm) |
| Fidget (2.6 s) | Mixamo Annoyed Head Shake (planted) | carry; replaced Sword And Shield Power Up, whose overhead sweep drove the spear 25 cm into the body |

## Gates (final `work/rig_v5.blend` / export)

- G3: Meshy axial joints, clavicles, shoulders, hips, knees; wrists from the arm ring profile, elbows at Meshy's t on the
  ring centreline, ankles from the boot rings (`fit_orc_joints.py`). Fingers by connectivity (`fit_fingers.py`, two orc
  fixes: the thumb is the first small piece on the hand's OUTER side, since the splayed right pinky separated first;
  a centreline whose tip ends nearer the wrist than its base is flipped). Frame error 0.
- Weights (`weights_fix.py`): skin rules + leotard copies the skin (upper-arm share <= 0.5) + boots on their own leg.
  `reduce_rigged.py` (15.3k -> 12.1k): the skin hidden under the leotard is deleted first (679 faces), the arm/torso and
  thigh/pelvis blend bands and the shins are protected (plain collapse made elbow-to-torso flaps and a knee-to-boot sheet).
- G5 hand stretch: right (solved fist) **2.7x** in every clip, left (shield hand, half the source curl,
  `fingers_relax.py SIDE_ONLY=L`) **<= 3.5x**.
- Wrist swing **<= 55 deg** in every clip (`wrist_ease.py` on Cast L, Hit R, Attack L, Death).
- G6 (`g6_contacts.py`, closed skin): **0 cm** for forearms, hands and spear in every clip except the corpse's right
  forearm 0.3 cm. `elbow_clear.py` (measured on the final body) moved the left wrist up to 7.6 cm out of the belly in
  Walking and the right wrist 3.7 cm so the spear butt clears the knee. Open-shell proximity: forearm samples within
  3 mm of the leotard at most 8, spear samples within 1.4 cm of the leotard/boots at most 8.
- Feet (`sole_probe.py`): Standing/Attack/Fidget soles at 0; Walking -1.4..+0.7 cm. Floor audit (world units): stand 0,
  walk -1.8..+0.8, living >= -2.1, dead -0.43..-0.5, **ok for all 9 rows**.
- Jerk (`jerk_probe.py`): no step far above the source clips' own.
- Texture quality (`texture_quality.py`, pre-merge export): body atlas **68.2 %**, spread **1.22**, fragments 0.5 %,
  stretch p90 1.19; head atlas **67.4 %**, spread 1.22, fragments 0.0 %, stretch p90 1.14.
- LODs: LOD1 `build_actor_lods.py`; LOD2/3 ladder (`lodrepair/`) **r25_12 accepted** (LOD2 outline 1.4 % / colour 6.3,
  LOD3 2.0 % / 5.7); `verify_far_only.py` OK. Winding: 0 inverted closed parts in all six GLBs.
- `check_actor_heights.py`: clean (Orc Archer ok, Orc Shaman ok (socket)); `build_world.py --check`: 0 differ.

## In game

XD-21 tours (`build-xeen`, 2026-12-01): after the tier pass `review/ingame/orcs_tierpass.png`, `warband_tierpass.png`; first pass `review/ingame/orcs.png` (Orc A-C, Drum-Master), `warband.png` (Elite, Shaman,
Captain, Snog, Shaalth), `ingame2_sheet.jpg` (Orc A and Captain attacking, dying, corpses; Shaalth attacking),
`shaman_sheet.jpg` (the shaman's staff thrust and palm cast, crystal glow), `guard_snog.png`. Bestiary recaptured (11030-11033, 11040-11044); `review/before_after.jpg`: each row's original (looked up in the JSON), the 2026-11-21 capture and the new one.

## Replay

```sh
TOK=<lease>; P=level_generation/creatures/xeen_orc_claude
# one-off: examine_parts.py (HEIGHT=1.55, st_v1), export_clean.py -> requests/rig_v1.json, meshy_joints.py,
#          source_rest.py (Unarmed.glb), grip_from_source.py (Armed.glb ArmedIdle:0), orc_prop_tex.py, orc_props.py
TOK=$TOK STAGE=rig $P/scripts/rebuild.sh
TOK=$TOK STAGE=grip $P/scripts/rebuild.sh     # first pass only (writes work/grip_pose.json)
TOK=$TOK STAGE=anim $P/scripts/rebuild.sh     # needs work/measure_ref.blend (a previous rig_v5 copy) for elbow_clear
TOK=$TOK $P/scripts/gates.sh
# textures (once, layout locked): uv_orc.py -> requests/retexture_v1.json; dump_uv_orc.py, bake_ao_orc.py,
#          compose_orc.py; cp work/uv_v1.blend work/rig_v6.blend (first time only; clips are synced into it)
TOK=$TOK $P/scripts/finish_runtime.sh         # build_runtime.sh, far LOD repair, floor fix, install (6 GLBs)
python3 $P/scripts/make_bindings.py           # then bind.py under flock output/xeen_locks/bindings.lock
```

Review helpers: `scripts/pose_shots.py` (clay renders of any frame with the real props, `orc_prop_place.py` places
them as the export does), `scripts/props_view.py`, `scripts/fit_view.py`, `scripts/hand_track.py`.

## Open points

- The Orc Archer (B, missile Arrow) has no bow: its ranged attack plays the spear thrust and the arrow leaves from the
  body. A bow attachment with a draw clip would be its own job (no placed Orc Archer; spawned only as tier B).
- The shaman's attack_ranged is the staff thrust (as the old binding); its spell plays Cast. The Cast clip's right arm
  keeps the source's weapon pose, so the staff points forward during the cast.
- The right fist's thumb does not close over the shaft (`grip_solve.py` found no thumb contact on this hand); the
  pinky splays 64 deg at rest (the Meshy hand), so its frame is mesh-measured.
- The ears pass through the skull helm's hood on the shaman and Shaalth (read as ears through slits).
- D40's teal shirt and red loincloth and D43's fur chest need a fifth region (or a second body material); not done.
- `xeen_m246.glb` (the old orc body) and `xeen_gob2` skin `xgob_e` are no longer bound by any orc row; nothing else
  binds `xeen_m246`. Left installed (removal is the orchestrator's call).

LOD0 reduced post-install on 2026-12-01 by `xeen_orc_reduce_claude`; a rebuild from this project must re-run that reduction.
