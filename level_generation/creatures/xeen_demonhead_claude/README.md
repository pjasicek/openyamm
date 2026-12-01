# Xeen Demon head (Demon A: Demon, Demon B: Devil), Claude project, 2026-12-01

Item N4 of [MODEL_REMAKE_PLAN.md](../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) §2, agent `xn-demonhead` of the model
remake run ([brief](../xeen_model_audit_20261130/REMAKE_BRIEF.md)); identity `xeen:demonhead`, Meshy limit 45 credits.
It replaces the MM6 winged humanoid demon on two rows of the `demons` family (met about 94 times, XD-16 and XD-19):

| Row | Descriptor | Original | Skin |
|---|---|---|---|
| 11630 Demon | Xeen Demon A | Clouds of Xeen image 64 (`sprites/xeen/064.mon`, `.att`): a black, red-veined mass with black horns, a grin of big yellow teeth, yellow side claws and red root-like tendrils under it | `xdh_demon` |
| 11631 Devil | Xeen Demon B | image 70 (`070.mon`, `.att`): a black, red-veined horned face with brown horns, a red crest, slanted glowing yellow eyes, three red curved spikes a side and tan fangs | `xdh_devil` |

Not touched, as instructed: Screamer (Demon C, `xr-rebind-b`), Barkman (keeps the MM6 demon body, `xr-rebind-b`'s skin),
Lord Xeen (`xeen_demon`).

Built with the [quadruped playbook](../CLAUDE_QUADRUPED_PLAYBOOK.md) (floating heads, flyers), the rigid-hover route of
the [Guardian](../xeen_guardian_claude/README.md) (scripts reused) and the hand-built mouth parts of the
[Carnage Hand](../xeen_hand_claude/README.md), [HD masters](../CLAUDE_HD_MASTER_REFERENCES.md),
[creature textures](../CLAUDE_CREATURE_TEXTURES.md) and the [texture quality pass](../claude_shared/TEXTURE_QUALITY_PASS.md).

**State: installed and bound** (`assets_dev/worlds/xeen/models/actors.yml`, `source/monsters.yml`); seen in game in
XD-21 and in the bestiary. Not yet accepted by the user. **Meshy: 15 of 45 credits.**

## Design calls

- **One shape for two different sprites.** X70 is a horned head; X64 is mostly a toothed mouth with claws and
  tendrils. The plan asks for one model with two skins, so the masters take the head, horns, crest, eyes and spikes
  from X70 and the crowded big teeth, veined skin and under-jaw tendrils from X64. The skins carry the rest: X64's
  black horns, yellow teeth and yellow claws (the spikes take the claws' yellow), X70's brown horns, tan fangs and red
  spikes. X64's eye inside the opened mouth (its attack frames) is not modelled.
- **Teeth are hand-built.** Meshy's teeth were small, uneven and asymmetric, with a sliver and one broken diagonal fang
  across the gap, and the face shell carried fused fang stubs along both lips. All Meshy teeth are dropped, the shell's
  slivers cut, its fins peeled and holes filled, and two rows are lofted along the Meshy rows' lip curves: upper 10
  (two 9.5 cm canines), lower 8 (two 8.2 cm canines), boxy rounded crowns 2.7-3.4 cm wide. The lower row sits 1.5 cm
  behind the upper one (an overbite), so the jaw closes into an interlocking grin without the rows crossing.
- **Fly Y on tiers A and B** (was N, the borrowed MM6 demon's). The head floats, the brief audits it as a flier, and the
  Guardian and Carnage Hand rows fly too. Gameplay effect: they fly like the other floating heads.
- **No burn death** (the MM6 demon bindings had a green and a yellow burn): the head falls and lies on the floor, as the
  brief asks. Corpses then turn into loot bags after about 2 s like every other monster here (seen with the Screamer).
- **Clip names:** the Guardian's set (`Standing`, `Walking`, `Running`, `Attack`, `Cast`, `Hit`, `Death`, `Dead`,
  `Fidget`); the binding maps the same roles the old bindings used (standing, walking, attack_melee, attack_ranged =
  Attack, hit, dying, dead, fidget; `cast`, `run`). Both rows cast a spell (Fireball, Ice Blast) and have no missile, so
  there is a `Cast` clip and no AttackRanged.
- **Demon skin ramp is designed, not fitted** (`tier_ramps.py`): a luminance ramp cannot tell black skin from a red vein
  of the same luminance, and the fitted ramp read maroon in the bestiary.

## Deliverables

| File | What |
|---|---|
| `assets_source/worlds/xeen/models/xeen_demonhead.glb` | installed source (= `export/xeen_demonhead.glb`, sha256 `259aa8b5…`); cooked runtime copy in `assets_dev/worlds/xeen/models/` (`a218c702…`) |
| `integration/actors.yml` | the binding block as merged (by `scripts/bind_demonhead.py`, run as `flock output/xeen_locks/bindings.lock scripts/locked.sh` with the world build and the actor-model check) |
| `work/anim_v1.blend` | keyed master (rig `Demon_Rig`, mesh `Head`); `work/anim_base.blend` = the locked UV layout; `work/clean_v2.blend` (face attribute `part`), `work/rig_v1.blend` |
| `references_hd/` | five Codex masters (1536x1024, two runs), `CODEX_BRIEF.md`, `generation_runs.json`, `selected_views_review.png`; inputs `native/sheet_*.png` |
| `textures/` | `demonhead_basecolor_graded.png` (2K), `_normal_1k`, `_mr_1k` (R AO, G roughness, B 0), `_region_mask.png` (R skin, G horns, B teeth, A spikes), `_emission_mask.png` (eyes), `_ramps.json`, `_material_classes.png` (1 skin, 4 horn/spike, 5 tooth, 6 eye, 7 mouth), `_ao_2k.png` |
| `review/` | `before_after.jpg` (sprite, old bestiary capture, new one), `textured_xdh_{demon,devil}_sheet.png` (EEVEE, party eye height), `clips_side.png`, `clips_quarter.png`, `jaw_sheet.png` (jaw -12/0/+18 local), `clean2_sheet.png`, `shell_sheet.png`, `raw_sheet.png`, `pieces_sheet.png`, `texture_quality.json`, `ingame/` |

## Mesh (`scripts/prep.py`, `clean.py`)

Meshy Smart Topology v1 (meshy-t2, 15k, from `00_three_quarter`): 15,022 triangles, 68 pieces: an open face shell
(face, lips, chin, mouth cavity), a ribbed hood of 9 strips behind it, two horns, six spikes, crest bulbs, two eye
pieces, two cheek nubs, 17 tendrils, 29 teeth. Scaled to 1.00 m wide (spike tip to spike tip), 0.76 m tall,
forward -Y. Collapse decimation per part (shell 0.7, ridges 0.35, horns 0.45, spikes 0.42, tendrils 0.42), lip band
relaxed. **8,290 triangles**: shell 2,745, mouth interior 342, ridges 875, horns 536, spikes 909, crest 227, eyes 123,
nubs 147, tendrils 982, upper teeth 780, lower teeth 624.

## Rig (`scripts/rig.py`)

`Body` (hover root) > `Cranium` (look node, upper body root) > `Jaw` (hinge across the back of the mouth at
(0, 0, 0.30), + world X opens). Shell weights: jaw = smooth steps below the mouth's middle plane, in front of the hinge,
inside the mouth's width, three Laplacian passes; lower teeth 1, upper teeth 0; tendrils, cheek nubs and spikes rigidly
take their nearest shell vertex's jaw weight (tendrils 0.37-1.0, the two lower spikes 0.57/0.69); ridges, horns, crest
and eyes stay on the cranium. Sockets: `Socket_Eye_Left`, `Socket_Eye_Right`, `Socket_Mouth` (spell release).
Jaw range measured against the upper row and palate (vertex distance, `work/rig_info.json`): -16° (shut) leaves
0.28 cm; the rows interlock without crossing.

## Clips (`scripts/anim.py`, procedural, 30 fps)

| Clip | Length | What | Event |
|---|---|---|---|
| Standing | 2.0 s loop | hover bob 2.5 cm, sway; the jaw opens and shuts once and grins shut (native 070.mon 0-7) | |
| Walking | 1.0 s loop | glide: 8° lean, faster bob, jaw half shut | |
| Running | 0.8 s loop | 14° lean, stronger bob | |
| Attack | 1.0 s | draws back gaping, lunges 14 cm, bites shut | **impact 0.45 s** |
| Cast | 1.2 s | rears back gaping, thrusts forward with the jaw wide | **impact 0.60 s**, glow eyes + mouth, release `mouth` |
| Hit | 0.5 s | knocked back 10 cm with a twist, the jaw snaps open | |
| Death | 1.5 s | shudders gaping, drops slack-jawed, slumps forward and rolls onto its right cheek | |
| Dead | 1.0 s | Death's last pose | |
| Fidget | 2.0 s | chomping cackle while turning side to side | |

**Flyer rule:** one hover lift 0.0453 m (9.1 units at scale 200) in every living clip (the Running lean is the lowest);
the death eases it out and grounds every frame (never under the floor).

Gates (`scripts/clip_gates.py export/xeen_demonhead.glb 200`): max step / accel (cm, cm/f²), loop seams, lowest units:
Standing 4.38/4.42, seam 0, +4.0; Walking 4.45/4.45, 0, +5.6; Running 4.62/4.48, 0, 0.0; Attack 12.98/8.98, +1.6 (the
bite snap); Cast 9.28/6.26, +9.1; Hit 15.13/9.08, +9.1 (the knock-back); Death 10.20/8.73, 0.0; Fidget 2.09/0.59, +9.5.

Floor audit (`scripts/floor_check.py` = `floor_audit.audit` with this binding; rows Fly Y): **flier, A standing
4.0..21.6, walking 5.6..13.4; B (scale 214.3 by scale_reference) 4.3..23.1, 6.0..14.4; living lowest 0.0, corpse 0.0,
no problems.**

## Textures

UVs `scripts/uv.py` (`uv_atlas.unwrap` defaults): PartUV charts (187 -> 123 after merges), seam pass, sparrow packing.
Measured on the runtime GLB (`texture_quality.py`): **atlas 70.8 %, density p10/p50/p90 772/829/883 (spread 1.14),
135 islands, fragments 0.5 %, stretch p90 1.23**. Meshy `retexture_v1` (meshy-7, 4K, PBR, original UVs, masters
01/03/02/04).

`scripts/compose.py`: 4K -> 2K once; skin, ridges, crest, tendrils, horns and spikes keep the paint. Procedural, since
the hand-built parts do not match where the masters' features projected: teeth (dark ivory root to pale tip, paint
detail at 30 %), eyes (pale hot core, amber rim; restored after the grade), gullet (dark red to near black with depth).
Grade `--fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06 --saturation 1.15`, `gutter_fill.py` last on every map.
Material: specular 0, metallic 0.

Skins (`scripts/tier_ramps.py`): horns, teeth and spikes from each sprite's own region pixels (the Electrapede method:
native chroma by luminance percentile, texel luminance kept, mean at native x1.3; Devil fangs x2.4 toward the sprite's
light tan, Demon spikes x1.0); fit error mean 0.05-0.38 levels. Skin: the Devil keeps the paint (fit 6.2 mean, veins);
the Demon's ramp is designed (neutral black below, the paint's red only on veins and lit ridges).
Eyes: `claude_shared/emission.py` with the grey eye mask, `xdh_demon` red-orange (1.0, 0.22, 0.04), `xdh_devil` yellow
(1.0, 0.78, 0.18), strength 0.9, pulse 0.2 / 2 s; the far LODs carry the transferred mask.

## Scale, LODs

Scale **200** from the silhouette area (`scripts/scale_by_area.py`: X70's idle area 9,595 px at 1.34 units/px against
the rest front area 0.434 m² gives 199; X64 gives 165 by area, 217 by width). Devil keeps `scale_reference: Xeen Demon
A` (x1.071 from the borrowed sprites): 214. About 153 units drawn tall, 200 wide.

LODs **8,290 / 4,145 / far ladder step r35_20** (`lodrepair/`, project copy of `lod_repair_claude/scripts`: the r25_12
and r30_16 steps missed the gates; r35_20 passed, LOD2 outline 4.9 %, colour 11.7; LOD3 7.0 %, 11.8), shadow LODs
tucked (max 15 mm). Winding: 0 inverted closed parts.

## Checks

- `build-xeen/game/openyamm --world xeen --headless-validate-actor-models`: 342 descriptors on 89 models, **0 refused**.
- `tools/xeen/check_actor_heights.py`: 11630 and 11631 **ok (socket)** (spell from `Socket_Mouth`); 0 launching above
  the body over 128 ranged rows.
- `tools/xeen/build_world.py --check`: **0 differ**.
- In game, XD-21 (`build-xeen`, `review/ingame/tour.yml`, captures and `sheet.jpg` there): both tiers
  fly in, gape and bite; the Devil's horns, spikes and fangs and the Demon's black horns and yellow teeth read at
  range; the dying heads slump onto the floor.
- Bestiary: `tools/xeen_site/capture_monsters.py --ids 11630,11631` -> `output/xeen_site_monsters/1163{0,1}.png`;
  `review/before_after.jpg`.

## Meshy credits: 15 of 45

| Job | Kind | Credits | Task |
|---|---|---|---|
| `smart_topology_v1` | image-to-3d, meshy-t2 smart-topology 15k, no texture | 5 | `01a2322e-c162-7031-a563-9da5b88fe3a5` (primary) |
| `retexture_v1` | retexture, meshy-7, 4K, PBR, original UVs | 10 | `01a2323d-0e6f-7718-953b-7a3f93fd44ba` (primary) |

## Rebuild

```sh
TOK=<lease>; cd level_generation/creatures/xeen_demonhead_claude
TOK=$TOK scripts/step.sh prep.py; TOK=$TOK scripts/step.sh dump_mesh.py      # raw pieces -> work/raw_mesh.npz
TOK=$TOK scripts/step.sh clean.py; TOK=$TOK scripts/step.sh rig.py
# uv.py refuses to run once texturing/demonhead_upload.glb exists (the paint belongs to that layout)
TOK=$TOK scripts/step.sh anim.py
TOK=$TOK scripts/step.sh dump_uv3d.py; TOK=$TOK scripts/step.sh bake_ao.py    # only after a layout change
TOK=$TOK ../../../output/xeen_model_remake/heavyslot.sh 16 scripts/build_runtime.sh [--install]
python3 scripts/clip_gates.py export/xeen_demonhead.glb 200; python3 scripts/floor_check.py
python3 scripts/bake_tiers.py; TOK=$TOK scripts/step.sh render_textured.py xdh_devil 1.0,0.78,0.18
```

Checks: `part_views.py <blend> <prefix>`, `shell_views.py`, `shell_stats.py`, `jaw_views.py <deg>...`,
`clip_sheet.py <n> <view>` + `sheet_join.py`, `sections.py`, `scale_by_area.py`.

## Open points

- The back of the head is Meshy's ribbed hood (the masters show veined skin there); it reads as plates in the
  textured renders. Not judged by the user.
- Corpses become loot bags after about 2 s (engine behaviour, the same for other rows).
- No review viewer (`review/viewer/`) was made (the textured EEVEE sheets and in-game captures stand for it); the
  Guardian's `viewer_tiers.py` / `update_viewer_manifest.py` would adapt with the names changed.
- Not yet seen on its placed spots in XD-16 / XD-19 (only XD-21 and the bestiary hall).
- Not accepted by the user.
