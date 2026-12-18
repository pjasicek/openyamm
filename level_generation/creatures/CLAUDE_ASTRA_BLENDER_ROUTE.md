# Astra Blender route: a hand-modelled humanoid driven by a lead (Claude)

The second humanoid route, beside the [humanoid NPC playbook](CLAUDE_HUMANOID_NPC_PLAYBOOK.md)'s default (Meshy
Smart Topology body plus a source-frame rig). Here an agent **models the body in Blender from scripts**: geometry,
rig, weights and clip fitting. Meshy only paints it, on frozen UVs. Claude is the lead: it writes the briefs, looks at
every full-size render, adds gates, and does the install and the in-game check.

Reference project: `mm6_pfem_astra/` (MM6 New Sorpigal peasant woman, PeasantF1 A/B/C, 2026-12-17/18). User verdict
"very good", and installed over `mm6_pfem.glb`. Its `README.md`, `BRIEF.md`, `NOTES.md`, `lead_briefs/` and `scripts/`
are the template. `review/` and `work/` are not in git. Research behind the route:
`mm6_pfem_astra/research/AGENT_BLENDER_HUMANOID_PIPELINES.md` (tools, MPFB2, weight transfer, Blender 5.x pitfalls).

## When to use it

- When the Meshy body would be wrong in ways that are hard to repair: faces, hands, layered garments such as a bell
  skirt, a bodice or puffed sleeves, hair, braids. You need clean topology and deformation more than raw detail.
- When you have time for several lead review rounds. The worker is slow but steady.

## Roles and commands

- **Worker:** Astra, `codex exec -m gpt-6.3-astra -c model_reasoning_effort=xhigh`. Keep one Codex session for the
  whole model and resume it each round, so it keeps its own scripts and decisions in context:

  ```sh
  level_generation/creatures/claude_shared/codex_slot.sh codex exec -m gpt-6.3-astra -c model_reasoning_effort=xhigh \
      -c approval_policy=never -s danger-full-access -o <project>/astra_last_message_s1.md "<prompt>" > <log> 2>&1
  level_generation/creatures/claude_shared/codex_slot.sh codex exec resume <session id> "Read <brief>.md and do it." \
      -m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never -c sandbox_mode=danger-full-access \
      -o <project>/astra_last_message_<round>.md > <log> 2>&1
  ```

  Run it in the background with `nohup`. The `-o` file stays empty until the run ends, so wait until it is non-empty.
- **Lead:** Claude writes each round's brief as a file and passes only its path in the prompt. Then it reviews the
  renders the round produced, at full size, next to the HD masters.

## Steps

1. **HD masters** (`references_hd/`, the usual [HD master references](CLAUDE_HD_MASTER_REFERENCES.md)). Codex image
   generation works from the native bitmaps. Ask for an A-pose for the modelling views, plus four 1254² head views
   (front, three-quarter, left, right) and a hero shot in the native pose. These are both the modelling target and the
   Meshy inputs. Gate them yourself: the same person in every view, left and right correct, five fingers.
2. **`BRIEF.md`**: the engine contract and four stages. Each stage ends with `review/STAGE<n>_REPORT.md`, and the worker
   stops there.
   1. **Model.** Built from scripts in an A-pose, facing −Y, in metres, with a triangle budget. Gate: per-view silhouette
      IoU ≥ 0.90, landmarks ≤ 3 %.
   2. **Rig and clips.** An own rig with clips fitted from `anim_library/` (the MM9 library, the bought pack, Mixamo)
      or authored. Run the arm and hand gate on every clip.
   3. **UVs and Meshy.** UVs with `claude_shared/uv_atlas.py`, frozen. Then Meshy-7 retexture at 4K with
      `enable_original_uv`, run through `tools/run_creature_meshy.sh`. Then the texture quality pass, tier ramps and a
      separate 1K head set.
   4. **Runtime GLB.** LODs from `lod_repair_claude`, KHR variants, floor audit, a review viewer. **No install.**
3. **Lead review after every stage.** Write `lead_briefs/LEAD_REVIEW_<stage>.md` as a numbered list: the fault, the view
   it shows in, the fix, and the gate that must now pass. Then resume the session with it.
4. **Install (lead).** Run the gait gate and fix the clip if it fails. Install with `tools/install_model.py`, rebind
   `actors.yml` (new skeleton names, scale, clips, strides, impact). Do an in-game check with the three tiers side by
   side, plus forced `debug.model_lod=2/3` (`mm6_pfem_astra/scripts/ingame.py`).

## Gates the lead had to add (passing numbers did not mean a good model)

Stage 1 passed its IoU and landmark gates, yet had a flat face, slot eyes, mitten hands and a helmet of hair. What
fixed it:
- **Head:** head-only IoU ≥ 0.93 on the four head views, at least 30 landmarks per view, and feature-line overlays
  (brows, lids, lips) drawn on the HD master.
- **Hands:** a finger-separation test, with each of the ten tips in its own component after cutting the base rings.
  Close-ups must show whole digits.
- **Hair:** one smooth closed shell with rounded lock ridges, a continuous band and a separate braid. Gate: 0 open
  edges, adjacent-face dihedral ≤ 35° inside the hair, about 1,600–2,200 triangles. Strand-by-strand attempts gave
  crumpled foil and then shards.
- **Cloth in death:** Death and Dead must lay the skirt down. Gate: no lining or cut-leg pixels in nine eye-level
  views at 3, 4 and 5 m.
- **Contacts:** every clip sampled at half frames (624 poses here), with zero hand, leg or garment penetrations.

## Lessons

- **Interrupt before a freeze.** When a round goes wrong ahead of a step that is hard to undo (the UV freeze, a Meshy
  submit), stop your own Codex process (SIGINT on its checked PID; the blend file survived) and resume with a new brief.
- **The user's eye wins.** Temple curls that passed every gate still had to go. Ask for a clay close-up of the head and
  hair before UVs, so removing parts stays cheap.
- **Meshy paint needs a review round.** Typical faults: a painted frown (furrows, heavy brows), an orange seam where the
  1K head set meets the 2K body set, hair darker than the master, hem bands with ragged edges, flat dark shoes. Fix them
  in the paint step rather than with a new draw.
- **Trust the house stride measurement, not the worker's.** Astra reported a 1.41 m run stride where `stride_audit`
  measured 1.23 m. Run `claude_shared/postprocess/gait_gate.py --candidate` before installing; it caught the fault.
- **Meshy HTTP 402** ("free plan") means the plan lapsed. Keep the uploads frozen, ask the user, and do a local
  projection paint only as a review stopgap.
- **Review viewers need HTTP.** They load three.js and GLBs, so open them from a server on the repository root, not
  `file://`.

## Cost (pfem)

Nine Astra rounds, about 18.4 M tokens and about 5.5 h of Astra wall time. The worst rounds were 2–3.4 M tokens each:
Meshy processing, the stage 4 LODs and viewer, and the run fix. Meshy used 20 credits for one body and one head draw.
Result: 11,476 triangles, 103 bones, LOD 5,738 / 2,868 / 1,434, 2K body and 1K head texture sets, eight clips, three
tiers.
