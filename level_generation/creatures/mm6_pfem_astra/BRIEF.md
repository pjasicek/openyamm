# Astra brief: the MM6 New Sorpigal peasant woman (pfem), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and
textured 3D model of MM6's New Sorpigal village woman (`PeasantF1 A/B/C`, monsters 595–597) for OpenYAMM, a
Might and Magic 6–8 engine that draws skinned glTF actors. The lead (Claude) reviews your work between stages.
The user's request, verbatim in spirit: *model it, create it, rig it, animate it (any of our animation packs, or
by hand, or tweaked — whatever fits best), pack the UVs (we have a workflow), texture it (Meshy) in the correct way.*
Make it as good as you can: this is a showcase of what an agent can model in Blender.

Your folder: `level_generation/creatures/mm6_pfem_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md` (repository rules: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start,
   no commits, no edits outside `<P>`).
2. `<P>/research/AGENT_BLENDER_HUMANOID_PIPELINES.md` — the current agent-usable Blender humanoid methods, with the
   downloaded reference repos in `reference/agentic_blender_pipelines/` (data only: read them, do not run or
   install them).
3. The house playbooks, whose rules and gates apply to you:
   `level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1–G7, arm and hand gate, feet, timing),
   `level_generation/creatures/CLAUDE_CREATURE_TEXTURES.md` (one shared texture set + region mask + per-tier
   ramps from the native palettes, separate 1K head set),
   `level_generation/creatures/claude_shared/TEXTURE_QUALITY_PASS.md` §0 (UVs with `uv_atlas.unwrap`, Meshy 4K
   once, gentle grade, `gutter_fill.py` last, `texture_quality.py` targets),
   `level_generation/GAME_ASSET_MODELLING_GUIDELINES.md` if present.
4. History of this character (what the user disliked): `level_generation/creatures/mm6_pfem_claude/README.md`
   (v3: "the body is good, face is terrible", "hands are terrible, especially in standing"),
   `mm6_pfem_v4_claude/README.md` (heavy hair, heavy far LODs), `mm6_pfem_rebuild_claude/README.md` (the installed
   model: MM9 skeleton and clips, MPFB arms; follow-up 2: "what is wrong with her torso?" — a bodice shelf at the
   hips and arms hanging away), `mm6_pfem_mm9_codex/README.md` (rejected remake: six-fingered Meshy hands).
   Read them for lessons and reusable scripts; do not reuse their meshes. Your body is modelled by you.

## Inputs

- **HD masters (design authority):** `<P>/references_hd/00_three_quarter.png` (A-pose), `01_front.png`,
  `02_back.png`, `03_left.png` (camera on HER left), `04_right.png`, head turnaround `06_head_front.png`,
  `07_head_three_quarter.png`, `08_head_profile.png`, `09_head_back.png`, and `05_hero_native_pose.png` (her
  in-game look, hands clasped at the belt). Transparent backgrounds; use the alpha as silhouettes.
- **Original sprites (identity authority):** `level_generation/creatures/mm6_pfem/native/` (`pfemsta0-4` standing
  front … back, `pfemwa*` walk, `pfemat*` attack, `pfemfi*` fidget, `pfemde*` death),
  `native_variants/*_786|787|788.png` (the three dress tiers; palettes `assets_dev/worlds/mm6/textures/pal786.act`
  etc. — confirm ids per the playbook, quick start step 1).
- **Animation sources** (`level_generation/creatures/ANIM_LIBRARY.md`; index tool
  `level_generation/creatures/claude_shared/anim_library/build_anim_index.py find --role ... --style female`):
  the purchased humanoid set (`anim_library/humanoid_set/`, `Relax` set has civilian idle/walk/talk), Mixamo
  (`anim_library/mixamo/`), stored Meshy clips (`anim_library/meshy/`), and MM9's own female townsfolk library
  `level_generation/creatures/mm9_peasantf8_claude/source/mm9_lib/pfemale.glb` (73-joint `FHP *` skeleton with
  skirt chains and a ponytail chain; clips stand1, Walk, run, Fidget4, Conv1–3, Wince1, Die1, Dead, cower; the
  installed pfem uses it). Never commit library clips; the export carries only retargeted clips with our role
  names.

## Deliverables and engine contract

- `export/mm6_pfem_astra.glb`: one skinned body mesh (plus a separate head material set), metres, +Z up in
  Blender, facing −Y, feet on z = 0, armature at rest = bind pose, clips starting at t = 0 at 30 fps.
- Clips (role names): `Standing` (loop), `Walking` (loop, in place), `Running` (loop, in place), `Fidget`,
  `Attack` (peasants do not fight: a restrained open-handed scolding/shooing gesture, hands kept clear of the
  skirt; mark the impact time), `Hit` (≤ 0.75 s), `Death`, `Dead` (one-frame or short hold of the corpse). One-shots
  ease from and back to Standing frame 0. Report stride lengths (walk, run) measured from planted feet.
- Material variants `pfem_a` (green), `pfem_b` (brown), `pfem_c` (teal) via `KHR_materials_variants` on every
  primitive, made from ONE shared texture set + a region mask + per-tier ramps measured from each tier's native
  pixels (bodice and hem bands change; skin, hair, chemise, skirt cream, belt and shoes stay).
- Budgets: LOD0 ≤ 12,000 triangles (a ceiling: reduce while face, hands and silhouette survive; head at full
  density), ≤ 110 bones incl. fingers (5 per hand, 3 joints each) and skirt chains, ≤ 4 influences per vertex.
  Textures: body 2K colour + 1K normal/ORM + 1K region mask; head set 1K. LOD1–3 and shadow LODs as in the
  playbook's runtime chain (`build_runtime.sh` of `mm6_pfem_rebuild_claude` is a working example to adapt).
- `work/pfem_astra.blend` (editable master: mesh, rig, clips, materials), `scripts/` (everything rebuilds from
  scripts: `rebuild.sh` replays the chain), `review/` (pictures and gate reports), `NOTES.md` (what you made, numbers,
  gates, problems left). **Do not install** into `assets_dev/` or `assets_source/` and do not edit `actors.yml`:
  the lead decides about installing with the user.

## Stages (stop at the end of each stage and report; the lead reviews before you continue)

### Stage 1 — Model (no rig, no textures yet)
Model her in Blender to match the HD masters: anatomy, proportions (about 1.66 m), face, hands, chemise with short
puffed sleeves, green bodice with square neckline (no shelf at the hips: the bodice hugs the waist and tucks under
the belt), belt with buckle, full bell skirt to the ankles with the two hem bands as geometry-readable folds,
strapped shoes, the hair volume with the white band, the braid at the nape. You choose the method (see the research
doc: scripted box/subdivision modelling, MPFB2 as an anatomical starting point for body/hands/feet then reshaped,
sculpt by script, retopology, or a mix). Requirements:
- Clean, animation-ready topology: quads before triangulation where it deforms (edge loops at shoulders, elbows,
  wrists, knuckles, knees, waist, neck, eyelids and mouth), FIVE separate fingers with a thumb, closed lips, eyes
  with lids (eyeballs allowed only with lid caps), no interior faces, no non-manifold edges on the skin, one closed
  skin shell (garments may be separate shells but no hidden geometry under them except a thin margin).
- Modelling pose: A-pose arms about 35–45° from vertical (as `00`), fingers slightly curled and spread, legs
  slightly apart under the skirt (legs may be cut below the knee where the skirt hides them, as the installed one).
- **Gate S1 (numbers):** silhouette IoU of an orthographic render against each master's alpha (front, back, left,
  right; scale/offset aligned by bounding box) ≥ 0.90 body, report per view; head turnaround overlay (front,
  profile) with landmark error ≤ 3 % of head height for eyes, nose tip, mouth corners, chin, ears; triangle count;
  non-manifold/zero-area/inside-face counts; symmetry error.
- **Look:** clay renders (neutral grey, soft key + fill) front, back, both sides, three-quarter, face close-up
  front/three-quarter/profile, both hands close-up, and an overlay of each master at 50 % over the matching render.
  Inspect them yourself at full size and fix what is wrong before reporting.

### Stage 2 — Rig and animate
- Pick the clips FIRST (G1): preview candidates on their own rigs and on a quick proxy of your body; prefer an
  upright, calm, feminine townsfolk idle and walk; the MM9 female library is the proven default, the humanoid set's
  `Relax`, Mixamo female clips or hand-authored/tweaked keys where they fit better. Justify each choice in NOTES.md.
- Skeleton: a game skeleton that the chosen clips retarget onto by WORLD rotation copy (playbook "Rules that proved
  themselves"); fingers placed from the mesh's knuckle line; skirt bone chains (front/back/sides, ≥ 3 joints) and a
  braid chain; deform-only bones in the export.
- Weights: label parts first (skin, chemise, bodice, belt, skirt, hair, braid, shoes), then rules per garment
  (belt and buckle rigid on the pelvis/spine, skirt by its chains blended to the thighs with one left/right mix per
  strip, sleeves follow the upper arm, hair rigid on the head, braid on its chain). Forearm twist.
- Skirt motion: no leg through the skirt in any frame (adapt `mm6_pfem_rebuild_claude/scripts/robe_gate.py`); a
  light secondary motion on the skirt and braid chains is welcome (baked, simple spring or authored offsets).
- **Gates:** the playbook's arm and hand gate on every clip (G4 stretch, G5 fingers, G6 contacts: hands never inside
  the body or skirt, `sole_probe`-style floor ±2 cm, jerk), robe gate, clip durations, stride measured.
- **Look:** clay renders of each clip (contact strip of 6 frames from the front and side at the party's eye height)
  and a short turntable of Standing; inspect them yourself.

### Stage 3 — UVs and textures (Meshy)
- Geometry and weights are final before this stage. UVs with `uv_atlas.unwrap` (TEXTURE_QUALITY_PASS §0; head set
  separate and denser). Gate with `texture_quality.py` (atlas ≥ 65 %, stretch p90 ≤ 1.5, fragments ≤ 3 % except
  hair cards) and freeze the layout.
- Meshy: claim the workspace first —
  `python3 tools/creature_workspace.py claim --project <P> --identity mm6:pfem_astra --owner astra --state
  creature_3d_progress.json --budget 60` — and use `./tools/run_creature_meshy.sh --project <P> --state
  creature_3d_progress.json --token <T> submit|poll|download ...` with request JSONs in `<P>/requests/`
  (templates in `mm6_pfem_rebuild_claude/requests/`, `mm6_natm_claude/requests/`). Body retexture and head
  retexture: `ai_model: meshy-7`, `enable_original_uv: true`, `enable_pbr: true`, `texture_resolution: "4k"`,
  `multiview_image_urls` from the HD masters (body: 01, 03, 02, 04; head: the head turnaround). Credits: 60 at most
  in total; no other paid Meshy jobs (no Smart Topology, no auto-rig) without asking the lead. Release the claim at
  the end.
- Post: 4K → 2K once, skin repainted as one albedo × Meshy's fine shading where Meshy paints blotches, region mask
  and ramps for the three tiers, AO bake, gentle grade, `gutter_fill.py` last; `texture_quality.py` on body and
  head sets before export. ORM red = specular mask per the textures doc, metallic 0 (buckle may be metallic).
- **Look:** lit renders of all three tiers (front, three-quarter, back), face and hands close-ups, compared with the
  HD masters side by side.

### Stage 4 — Runtime GLB and review
Export, LODs, variants, floor audit (`claude_shared/floor/floor_audit.py` on the GLB with a scratch binding if
needed), a review viewer (copy `mm6_pfem_rebuild_claude/review/viewer/` + its manifest scripts; check with
`level_generation/creatures/claude_shared/check_viewer.mjs`), `NOTES.md`. Optional if time: an in-game check with a
scratch copy only — ask the lead first.

## How to work

- Blender 5.3.1 is `/snap/bin/blender`. Script everything into `<P>/scripts/` and run headless:
  `tools/heavy.sh 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python
  <script> -- <args>`. The `blender` MCP server (GUI Blender, port 9876; `level_generation/BLENDER_MCP_STARTUP.md`)
  may be used to look and iterate; never start a second GUI instance on that port, never close a Blender you did
  not start, save to your own `.blend`. MPFB2 is installed for Blender 5.2's extension path
  (`BLENDER_USER_EXTENSIONS=$HOME/.config/blender/5.2/extensions`, see `mm6_pfem_rebuild_claude/scripts/mpfb_arm.py`).
- Python venvs for the UV/texture tools are in `level_generation/creatures/claude_shared/*venv/` (see
  TEXTURE_QUALITY_PASS.md "Environments").
- Look at every review picture yourself at full size before you call a step done. Numbers first, pictures to confirm.
- Fix causes and replay the chain; never hand-patch an export.
- At the end of each stage write a short `review/STAGE<n>_REPORT.md` (what you did, the gate numbers, the review
  pictures, open problems) and stop.
