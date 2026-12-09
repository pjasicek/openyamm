# kr_rail_turret_claude: the Hatch Warden (Kore lane C, line C-08)

The D01 boss (row 12109, 100 x 200, two of them under the Pressure hall's rail ends, 2,560 apart): a bone-white gun pod
with one cyan eye and twin short barrels, on a verdigris mast that hangs from the ceiling rail (1,280 over the floor:
`baseline/world/dungeons.yml` D01 room 3) down to the floor, so the body stands on the floor and can be struck.
A new mesh on Hesper's lightning turret rig (`hh_lightning_turret.glb`, 7 bones) with its clips (C.md 6.1).

## The route (all scripts re-runnable)

| Step | Command | Output |
| --- | --- | --- |
| HD masters | Codex (`references_hd/CODEX_BRIEF.md`, from `v_d01_v2_pressure_hall`) | `references_hd/00..04_*.png`, `selected_views_review.png` |
| Mesh (paid, 5) | Smart Topology from `00_three_quarter.png` | `meshy/kr_rail_turret_smart_topology_v1/` (7,736 triangles, 16 pieces) |
| Rig | `python3 scripts/rig.py <st glb> <out> [--layout ... --textures textures]` | the pod on the turret skeleton, the mast, the eye as its own material |
| Boss death | `python3 scripts/death.py <rig glb>` | Death 1.3 s, Dead |
| UV layout | `kr_shared/bl.sh kr_rail_turret_claude layout.py <untextured rig glb> layout_v1` (`kr_shared/glb_layout.py`) | `work/layout_v1/` (pod and eye; the mast stays flat bronze) |
| Freeze, paint (paid, never re-run), AO, compose | `kr_shared/freeze_layout.py`, `kr_shared/meshy_job.py ... retexture requests/retexture_v1.json 10`, `bake_ao.py`, `scripts/compose.py` | `textures/` |
| Runtime | `scripts/runtime.sh` (textured rig, death, prepare, LODs, region variants, the eye's emission, winding, binding) | `export/kr_rail_turret.glb`, `binding.yml` |

## The rig (scripts/rig.py, scripts/death.py)

Hesper's turret skeleton and its clips (Standing 6.0, Attack 0.5, Charge 1.308, Hit 0.375), our pod scaled x 2 (1.607
model units tall: binding scale 124.4 for the row's 200): barrels on B_Recoil, the mantle on B_Barrel, the base ring,
feet and top collar on B_Root, shell, dome and eye on B_Head (the traverse). B_Barrel and the muzzle sockets moved to
our barrels (their constant translation keys rekeyed). The mast (48 triangles, its own bronze material) on B_Root from
the collar to 10.29 model units (1,280 game units). The eye (piece 10) is its own flat cyan material `Turret_Eye`
(emission.py adds the glow and a 10 % pulse). Primitives: the pod, the eye, the mast.

**Boss death** (orchestrator: a death of its own, not Hesper's 8-degree tilt): Death 1.3 s, the pod torn from its mast
(a jolt and twist, the barrels kick up, it wrenches off the top collar, topples on its side with gravity's ease-in,
drops the base ring's height, one bounce, settles, barrels drooping 22 degrees); the collar, mast and base ring stay
hanging from the rail; Dead holds the last pose. Floor: the falling pod never under the floor (lowest 0.5 units),
the corpse at 0.5. Detached parts (threshold 8 mm on the 1.6-tall model, `work/rig/detached.md`): only the collar
pieces part from the shell in Death and Dead (the designed tear); barrels, mantle and eye stay seated in every clip.

## Binding (scripts/write_binding.py)

From Hesper's "HH Lightning Turret B": `traverse_node: B_Head` (the row's tactics turn it 90 degrees a second),
`upper_body_root: B_Root`, the barrels pitch toward the party in combat (`look` on B_Barrel, `hold_clip: Charge`), the
shots leave the muzzles at the Charge clip's 1.017 s with a cyan glow on both barrels. No death_rate (1.3 s already).

## Texture

`layout_v1` (paid, never re-run): atlas 79.4 %, spread 1.13, 44 islands, fragments 0.1 %, stretch p90 1.18 (the pod and
the eye; the mast is flat bronze). Paint `kr_rail_turret_retex_v1` (meshy-7 4K PBR, the four masters), AO, compose
(`scripts/compose.py`: palette family `turrets`, shell and fittings by the share of verdigris or dark texels per
piece), skin `kr_hatch_warden`. Base 2K graded once, ORM, normal and mask 1K, gutter fill last.

## Checks (C.md section 7), 2026-12-05 stint 6

- LODs 7,784 / 3,912 / 1,978 / 976 (the mast keeps its 48 triangles); winding 0; actor validation 0 refused.
- Floor (`kr_shared/floor_audit.py`): stand, walk, living and corpse at 0.0.
- Detached parts (`claude_shared/detached_parts_audit.py --threshold 0.008`, `output/kore/C/audits/kr_rail_turret_detached.md`):
  only the collar pieces (parts 1 and 4, on B_Root) part from the shell, in Death and Dead only: the designed tear.
  Every living clip 0.
- Viewer `review/viewer/` (`kr_shared/review_viewer.py --focus-skip Turret_Mast`: the mast left out of the framing),
  `tools/run_creature_review.py check`: one skin, six clips, no console error; shots read (`review/shots/sheet.png`,
  `sheet_death.png`): bone-white pod, verdigris rings, one cyan eye, twin barrels; the death tears the pod off its
  collar, it topples and lies on its side under the hanging mast.
- In game (`kr_shared/lineup.py run warden warden_near`, kr_d01 actors 9 and 10): `output/kore/review/C/lineup_warden.png`
  (view d01_v2 beside the painting) and `lineup_warden_near.png` (side view). The body with its relic drop becomes the
  loot satchel when its 1.3 s Death ends, mast included (the engine's corpse rule): the hanging mast is seen only during
  the death.
- Turn-based (K-24; `output/kore/C/tb/`, sheet `output/kore/review/C/tb_warden.png`): in turn-based mode the Warden's
  Standing and traverse play in the monsters' phases and its Death plays to the end when it is killed in the party's
  phase (not frozen). In five turns (in a window) and three (headless, `output/kore/C/tb/warden_tb.yml`) it never played
  Charge or fired, and the party took no damage, though both Wardens' recovery shows they took actions; in real time
  they fire within a second. Reported to the orchestrator for lanes E and W (a K-24 item, not a clip fault).
