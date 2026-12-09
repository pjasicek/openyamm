# kr_bloomstag_claude: the Bloomstag (Kore lane C, line C-13)

Rows 12200-12203 (A Bloomstag Hind x 0.9, B Bloomstag, C Royal Bloomstag x 1.12, D Bloomstag Fawn x 0.7; 55 x 170)
and 12209 The White Hart (x 1.5, 80 x 260): a cream deer with a throat ruff and a moss saddle (b02), blossom antlers
as a rigid attachment (none on the hind and the fawn). Its own quadruped rig by `CLAUDE_QUADRUPED_PLAYBOOK.md` (the
orchestrator's answer, 2026-12-05 16:25: not MM9's goat skeleton).

## The route (all scripts re-runnable)

| Step | Command | Output |
| --- | --- | --- |
| HD masters | Codex (`references_hd/CODEX_BRIEF.md`; the antlers `references_hd/antlers/`) | `references_hd/00..04_*.png` |
| Mesh (paid, 5 + 5) | Smart Topology of the body (no antlers) and of the antlers | `meshy/kr_bloomstag_smart_topology_v1/`, `meshy/kr_bloomstag_antlers_st_v1/` |
| Rig and clips | `kr_shared/bl.sh kr_bloomstag_claude rig_anim.py rig_v1` | `work/rig_v1/` (rigged.blend, kr_bloomstag_rig.glb, info.json) |
| UV layout | `bl.sh kr_bloomstag_claude layout.py <rig glb> layout_v1`, `kr_shared/freeze_layout.py` | `work/layout_v1/` |
| Paint (paid 10, never re-run), AO, compose | `kr_shared/meshy_job.py ... kr_bloomstag_retex_v1 ...`, `bl.sh ... bake_ao.py layout_v1`, `scripts/compose.py layout_v1 kr_bloomstag_retex_v1` | `textures/` |
| Runtime | `scripts/runtime.sh rig_v1 layout_v1` (`kr_shared/apply_layout.py`, prepare, LODs, tiers, winding, binding) | `export/kr_bloomstag.glb`, `binding.yml` |

The chain from AO to the export is `output/kore/C/bloomstag_chain.sh`.

## The rig and clips (scripts/rig_anim.py)

The Smart Topology body is one deer core (3,603 triangles) and 429 ruff and moss cards (4,360). Skeleton (20 bones):
Spine1-3, Neck1-2, Head, Tail1-2, per side UpperArm, ForeArm, FrontPaw (the cannon) and Thigh, Shin, HindPaw; joints
read from z-clustered slices of the core. Heat weights on the core; every card takes, whole, the weights of the core
vertex nearest to it. `Socket_Antlers` on Head between the pedicles, upright. The mesh stands with its right hind
stepped back: both hind feet stand square (the right hock raised by its longer cannon). Clips (24 fps, legs by
two-bone IK on footholds, the cannon aimed, floor rules every frame): Standing 2.0, Walking 0.6 (trot, 1.0 a cycle),
Running 0.5 (transverse gallop, 1.8), Attack 0.667 (rears its head and drives the antlers down, impact 0.42), RunAttack
0.6 (the charge strike: it starts at the contact, tosses the head, runs on), Hit 0.5, Death 1.3 (the front knees
buckle, it rolls onto its side, the corpse lowered onto the floor), Fidget 2.0, Dead. Living lowest -0.5 cm (the
hooves; tolerance 0.9 cm).

## Texture

`layout_v1` (paid, never re-run): atlas 71.1 %, spread 1.17, 54 islands, fragments 2.6 %, stretch p90 1.21; 3,687 core
triangles laid out, 4,252 card triangles sampled from the surface beneath (sample_small 24). Paint
`kr_bloomstag_retex_v1` (meshy-7 4K PBR on the four masters): cream coat, the moss saddle with pink blossom, eyes,
nose. `compose.py` (palette family `bloomstags`): moss by saturation (the coat is a duller tan), ruff by the neck
bones and the chest front, the rest fur: fur 71 %, ruff 15 %, moss 14 %. Skins `kr_bloomstag_a/b/c`,
`kr_bloomstag_fawn`, `kr_white_hart`. `apply_layout.py` turned 1,042 faces of inward closed parts (cards) outward.

## Binding (scripts/write_binding.py)

Scale 198.6 (0.856 tall, the row's 170), strides 1.0 / 1.8 (about 1.0 and 0.9 times the clips at 330 and 660), attack
impact 0.42, `script_clips: {charge_strike: RunAttack}`, Death 1.3 s. The antlers are bound on B, C and the Hart once
`export/kr_bloomstag_antlers.glb` exists (skins `kr_antlers_pink`, `kr_antlers_royal`, `kr_antlers_hart`).

## Checks (C.md section 7), 2026-12-05 stint 6

- LODs 50 / 25 / 12 %; winding 0; installed, five bindings merged by `build.py`; actor validation 174 descriptors on
  37 models, 0 refused (`output/kore/C/validate_actors_s6_4.log`).
- Floor (`kr_shared/floor_audit.py`): five bindings ok (stand within 1.1 units, corpse 0).
