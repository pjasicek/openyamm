# Agent-driven Blender pipelines for a game humanoid (state of 2026-12-17)

This guide is for an agent (Astra) that drives Blender through Python, either headless
(`blender --background --python`) or through the `blender` MCP server, and has to deliver a game-production
humanoid. The target here is the MM6 village woman (`pfem`): stylised-realistic, long full skirt, bodice, short
puffed sleeves, braid. Budget: 8–12k triangles at LOD0, one skinned mesh, 60–110 bones, glTF.

It does not replace the house rules. The gates, texture route and runtime chain are in
`level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md`, `CLAUDE_CREATURE_TEXTURES.md` and
`claude_shared/TEXTURE_QUALITY_PASS.md`. This file is about **how to model, rig and animate in Blender as an agent**,
what outside tools exist in late 2026 and which of them are worth using.

Evidence tags:
- **[V: source]** means I checked it against a primary source (URL, release-note file, repo file) or by running it
  in Blender 5.3.1 on this PC on 2026-12-17 (**[V: run]**).
- **[I]** means it is inferred or comes from experience. Treat it as advice, not fact.

Downloaded repos are under `reference/agentic_blender_pipelines/` (gitignored). They are **data**: read them and
learn from them, but do not run, install or import them without the lead's decision. The table is in §11.

---

## 0. Facts about this machine

| Item | State |
|---|---|
| Blender | `/snap/bin/blender` 5.3.1, built 2026-12-08 [V: run]. Its bundled Python is 3.13 with numpy 2.3 and **no scipy** [V: run] |
| MPFB2 | 2.0.17, installed only under Blender **5.2**'s extension path `~/.config/blender/5.2/extensions/blender_org/mpfb`. Blender 5.3 does not see it unless you set `BLENDER_USER_EXTENSIONS=$HOME/.config/blender/5.2/extensions` [V: run, ls] |
| Python venvs with scipy | `level_generation/creatures/claude_shared/partuv_venv` (numpy, scipy 1.17, **libigl 2.6.3**, trimesh), `gltf_venv` (scipy, pygltflib), `meshlab_venv` (pymeshlab, scipy) [V: ls] |
| GPU | RTX 3060 Ti with **8 GB**. Too small for TRELLIS.2 (24 GB) and SkinTokens (14 GB). UniRig (≥ 8 GB) is borderline. Kimodo fits only with the text encoder on the CPU (< 3 GB) [V: repo READMEs] |
| Hair node assets | the hair node groups `Braid / Clump / Curl / Frizz Hair Curves` ship in `5.3/datafiles/assets/nodes/procedural_hair_node_assets.blend` [V: run] |

Run every Blender job through the memory guard:
`tools/heavy.sh 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python <script> -- <args>`.

---

## 1. The recommended route (summary)

**Body and hands come from a parametric base. The head, garments and hair are modelled by script against the HD
masters. Every stage ends with a numeric gate.** AI generation (Meshy) is used only for the texture paint, as the
brief says.

| # | Stage | Main tool | Gate (numbers first) |
|---|---|---|---|
| 1 | Body base | MPFB2 `HumanService.create_human` with female macros, then measured targets | height 1.66 m ±1 %, segment lengths vs masters |
| 2 | Fit to the masters | per-region silhouette fit (lattice/RBF warp), sculpt by script | silhouette IoU ≥ 0.90 per view |
| 3 | Head and face | MPFB head topology warped to landmarks from the head turnaround, with proportional sculpt passes | landmark error ≤ 3 % of head height |
| 4 | Garments | scripted lofts: chemise and bodice offset from the body, bell skirt from rings, puffed sleeves, belt, shoes | no skin through cloth at rest (≥ 3 mm), IoU again |
| 5 | Hair and braid | scalp-offset shell plus a procedural three-strand plait sweep, band as a swept strip | triangle budget, silhouette |
| 6 | Budget | delete what is hidden (legs under the skirt, torso under the bodice), then a **post-weight** reduction | LOD0 ≤ 12k triangles, head at full density |
| 7 | Rig | the skeleton of the chosen clip source (house rule), fingers from the knuckle line, skirt and braid chains | joint X-ray, symmetric, frame error 0 |
| 8 | Weights | MPFB's own body weights, garments by inpainted transfer (Robust Weight Transfer algorithm), skirt by chain rules | G4 stretch, robe gate |
| 9 | Clips | house library (MM9 `pfemale.glb`, humanoid set `Relax`, Mixamo), world-rotation retarget, baked skirt/braid secondary motion | G5/G6, sole ±2 cm, jerk |
| 10 | UV and texture | `uv_atlas.unwrap` → Meshy retexture → house texture chain | `texture_quality.py` targets |
| 11 | Export | glTF exporter with explicit options, then a pygltflib audit | ≤ 4 influences, weights sum to 1, clips start at 0 |

Why this route and not a pure AI mesh or a pure box model:
- The house's own history for this exact character [V: READMEs in `mm6_pfem_*`]:
  - v1: the MPFB body shipped as-is with hand-built garments. Rejected for a generic face, limp hands and a flat
    texture.
  - v3: the Meshy Smart-Topology body. "The body is good, face is terrible", "hands are terrible".
  - mm9_codex: Meshy hands came out with six fingertips.
  - The installed rebuild works. It grafted posed MPFB five-finger arms and hands onto the body.
  - The pattern: **MPFB is reliable for hands, arms, feet and deformation topology. It is unreliable for likeness
    (face, silhouette) unless you reshape it.** AI meshes catch the silhouette but break hands and faces.
- A box model built from scratch by script can reach a stylised body, but an agent cannot see a face it is shaping.
  It needs a landmark-driven method, and a parametric head gives one with correct loops [I].

---

## 2. Agent tooling: MCP servers and the look loop

### 2.1 Servers current in late 2026

| Server | What it is | Tools that matter here | Notes |
|---|---|---|---|
| **MCP for Blender** (`uvx mcp-for-blender`, formerly `blender-mcp`, by Siddharth Ahuja), the one configured for Codex | socket add-on in GUI Blender, port 9876 | `execute_blender_code`, `get_scene_info`, `look` (modes `viewport`, `camera`, `angles`, `frames`; shading `rendered`, `material`, `solid`, `wireframe`, `xray`; `views` front/back/left/right/top/three_quarter; `max_size` default 768), plus `generate_3d` (Rodin, Hunyuan3D, Tripo, Meshy), `search_assets` / `import_asset` | v2.6.7, GPL-3.0 since 2.4.0 (≤ 2.3.4 MIT). The socket has **no authentication**: keep it on localhost. Optional `BLENDER_MCP_SAFE_MODE=1`. Telemetry is opt-in. [V: repo README and `src/blender_mcp/server.py`, commit 4cae3ff] |
| **Blender Lab MCP** (official, Blender Foundation) | add-on plus `blender-mcp` server, needs Blender ≥ 5.1 | `execute_blender_code` and **`execute_blender_code_for_cli`** (runs in a *background* Blender), `get_screenshot_of_area_as_image`, `get_screenshot_of_window_as_image`, `render_viewport_to_path`, `render_thumbnail_to_path`, `search_api_docs`, `get_python_api_docs`, `search_manual_docs`, `get_objects_summary` | v1.0.x, GPL-3.0. It bundles the Python API and manual as RST, which is the main value for an agent: API lookup without the web. `weak_sandbox.py` only discourages things like `sys.exit`; its own docstring says it is "not really a sandbox". [V: `projects.blender.org/lab/blender_mcp` readme and readme_tools.rst, commit dbbf836] |

`mcp-for-blender` also ships short task guides (`src/blender_mcp/guides/retopology.md`, `rigging.md`,
`animation.md`). They are generic but correct starting points.

**How to use them [I]:**
- Use MCP to *look and probe*: quick `look(mode="angles", shading="solid")` checks, and one-line queries.
- Use headless scripts in `<P>/scripts/` to *build*. Everything must replay from scripts (brief, playbook), and an
  MCP session's state is not reproducible.
- Never run long bakes or cloth sims over MCP. They block the GUI and the socket times out.
- Only one GUI Blender may own port 9876.

### 2.2 The look loop an agent should run

Pictures confirm; numbers decide. For each stage:
1. Render **orthographic, flat, alpha** silhouettes from the same four directions as the masters, with Workbench
   flat lighting and a transparent film.
2. Compute IoU against the master alpha after bounding-box alignment, and per-row width profiles. The width profiles
   show *where* the shape is wrong (hips, skirt flare, shoulder).
3. Only then make clay renders and the 50 % overlays, and inspect them at full size.

```python
# silhouette_gate.py  (headless; args: master_png out_json view)  [V: run 2026-12-17: self-IoU 1.0]
import bpy, numpy as np, sys, json, math
from mathutils import Vector
master, out, view = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'SINGLE'
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1024
cam = bpy.data.objects.get('GateCam') or bpy.data.objects.new('GateCam', bpy.data.cameras.new('GateCam'))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.0; sc.camera = cam
d = {'front': (0, -1), 'back': (0, 1), 'left': (1, 0), 'right': (-1, 0)}[view]   # 'left' = camera on HER left
cam.location = (d[0] * 5, d[1] * 5, 0.85); cam.rotation_euler = (math.pi / 2, 0, math.atan2(d[0], -d[1]))
sc.render.filepath = out.replace('.json', '.png'); bpy.ops.render.render(write_still=True)
def alpha(path):
    im = bpy.data.images.load(path, check_existing=False); w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, 3] > 0.5; bpy.data.images.remove(im); return a
def crop_norm(a, n=512):            # crop to bbox, scale to height n, centre in an n x 2n canvas
    ys, xs = np.nonzero(a); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = n / a.shape[0]; w = min(int(round(a.shape[1] * s)), 2 * n)
    yi = np.minimum((np.arange(n) / s).astype(int), a.shape[0] - 1)
    xi = np.minimum((np.arange(w) / s).astype(int), a.shape[1] - 1)
    c = np.zeros((n, 2 * n), bool); o = (2 * n - w) // 2; c[:, o:o + w] = a[yi][:, xi]; return c
A, B = crop_norm(alpha(sc.render.filepath)), crop_norm(alpha(master))
iou = float((A & B).sum() / (A | B).sum())
rows = np.linspace(0, 511, 24).astype(int)
json.dump({'view': view, 'iou': iou, 'width_render': A[rows].sum(1).tolist(), 'width_master': B[rows].sum(1).tolist()},
          open(out, 'w'))
print('SILHOUETTE', view, round(iou, 4))
```

### 2.3 Blender 5.x API changes that break older scripts and LLM habits

- **Actions are layered/slotted.** `action.fcurves`, `action.groups` and `action.id_root` were **removed in 5.0**.
  Use `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, slot)` or
  `action_ensure_channelbag_for_slot`, then `channelbag.fcurves`. `fcurves.new(..., group_name=)` replaces
  `action_group=`. [V: blender-developer-docs `release_notes/5.0/python_api.md`; run]
- **Bone selection and visibility in Object and Pose mode live on the pose bone** (`pose.bones[i].select`,
  `.hide`). `Bone.select`, `select_head` and `select_tail` were removed. [V: 5.0 python_api.md]
- **FBX import:** the C++ importer `bpy.ops.wm.fbx_import` is the default. `import_scene.fbx` is legacy. Collada is
  gone. The BVH importer names slots "Slot". [V: 5.0 pipeline_io.md]
- **UV selection** is shared by all UV maps (`.uv_select_*` attributes, `BMLoop.uv_select_*`).
  `BMLoopUV.select` was removed. [V: 5.0 python_api.md]
- **5.1:** action and shape-key evaluation is about 2× faster, `shape_key_apply_to_basis` was added, and so was the
  Gaussian-smooth F-curve modifier. [V: 5.1 animation_rigging.md]
- **5.3:** `anim.rotation_mode_convert(mode=…, bake=…)` and world-space copy/paste of animation were added; Rigify
  exposes B-bone segment counts. [V: 5.3 animation_rigging.md; run]
- **glTF:**
  - 5.2 added `EXT/KHR_meshopt_compression` export.
  - 5.3 added Animation Pointer export for custom properties and `KHR_texture_basisu` (KTX2), and fixed bone parenting
    to a skinned mesh and vertex colour export.
  - The bundled exporter is 5.3.43.

  [V: 5.2/5.3 pipeline_io.md; `io_scene_gltf2/__init__.py`]
- Release-note sources are the Markdown files at
  `https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/<ver>/<area>.md`.
  The developer.blender.org pages answer automated fetches with 403.

---

## 3. Modelling options compared

| Approach | Agent-followable? | Good at | Bad at | Verdict for pfem |
|---|---|---|---|---|
| **MPFB2 (MakeHuman) base**, scripted through `HumanService` / `TargetService` | yes, headless (house `mpfb_arm.py`) | anatomy, five-finger hands, feet, deformation loops, built-in rigs **with weights** (`game_engine` 53 bones incl. 30 finger bones; `default`, `mixamo`, `rigify.human`), a `helper-skirt` group on the base mesh | likeness, generic face, "MakeHuman look"; the base body is 13,378 quads (26.8k triangles) [V: count of `base.obj`] | **use for body, hands and feet, then reshape** |
| CharMorph (MB-Lab successor) | add-on, GUI-oriented | stylised presets | code GPL, character data AGPL; default branch last committed 2024-10; Blender 5 support unverified | skip [V: repo licence] |
| NAVER **Anny** (2025) | PyTorch, not Blender | MakeHuman-derived body model, 104-bone compact rig, Apache-2.0 code, CC0 assets | outside Blender; same MakeHuman topology | not needed: MPFB covers it [V: `github.com/naver/anny` README] |
| Skin modifier, metaball or box modelling by script | yes | blockouts, stylised props, quick proportion studies | faces and hands; the topology needs a remesh | use for **blockout and proportion studies only** [V: run, skin modifier → 5.9k triangles] |
| Sculpt by script (proportional moves, brush-like displacement fields in numpy) | yes | broad forms after a base exists | fine facial detail without vision feedback | use on top of MPFB with landmark targets [I] |
| AI image-to-3D (Meshy 7.5 / T3 quads, Tripo 3.1 / P2 quads, Hunyuan3D 3.1, Rodin Gen-2.5, TRELLIS.2) | API or GPU | silhouette and garments in one shot | extra or fused fingers, mushy faces, baked lighting, unreliable topology | **not for this brief** (no Smart Topology credits); acceptable as a *shape target* to shrinkwrap MPFB topology onto, only with the lead's approval |

### AI generators in late 2026 (only if the lead approves a paid job)

- **Meshy** [V: `docs.meshy.ai/en/api/changelog`]:
  - `meshy-7.5` is `latest` since 2026-12-04. `meshy-6` retires on 2027-01-28.
  - `meshy-t3-preview` returns quad meshes by default (`target_polycount` counts quads, 100–15,000).
  - Smart Topology `meshy-t2.5` takes 100–30k.
  - `pose_mode` is `"a-pose"` or `"t-pose"`.
  - Multi-image accepts top and bottom views.
  - Retexture options: `texture_resolution` 2k/4k/8k, `hd_texture`, `remove_lighting`, `ai_model: "meshy-n1"` (new
    2026-11).
  - Rigging options: `skeleton_template` (`meshyrig`, `mixamo`, `ue5_mannequin`, `unity_humanoid`,
    `blender_rigify_basic_human`, …) and `include_fingers` (2026-11-10). The default `meshyrig` has 24 bones and uses
    centimetres. A Rigging Check API exists.
  - API v1 rigging stops on 2027-03-15.
- **Tripo** [V: `developers.tripo3d.com/en/models/rig`]:
  - Rig v3.0-20260909 is recommended for humanoids. Naming presets: tripo, mixamo, ActorCore, Unity, Unreal, VRM.
  - Rig Check is free. Retargeting takes 100+ presets.
  - P2 generates native quads (500–25k faces).
- **Hunyuan3D 3.x** is hosted only. The last open weights are 2.1 (June 2025), under the Tencent community licence,
  which excludes the EU, UK and South Korea. [V: secondary sources; I]
- **TRELLIS.2-4B** is MIT, Linux, and needs ≥ 24 GB VRAM: not runnable here. [V: TRELLIS.2 README]
- What they are bad at [I, matching the house history]:
  - fused or extra fingers;
  - closed or mushy mouths and eyes;
  - lighting baked into the colour;
  - garments fused with skin (no clean separation for weights);
  - asymmetry;
  - meshes that import with flat custom split normals (faceted heads, `mm6_pfem_v4_claude`).

---

## 4. Body, head and garments by script

### 4.1 MPFB2 headless: female base with the game rig

```python
# mpfb_base.py — run with BLENDER_USER_EXTENSIONS=$HOME/.config/blender/5.2/extensions   [V: house mpfb_arm.py pattern]
import bpy, addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
macro = {"gender": 0.0, "age": 0.5, "muscle": 0.4, "weight": 0.45, "proportions": 0.6, "height": 0.45,
         "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.2, "caucasian": 0.6, "african": 0.2}}
h = HumanService.create_human(macro_detail_dict=macro, feet_on_ground=True, scale=0.1)   # metres
for name, w in [("measure-hips-circ-decr", 0.2), ("measure-bust-circ-decr", 0.1)]:    # files in data/targets/<area>/
    TargetService.load_target(h, TargetService.target_full_path(name), weight=w)
rig = HumanService.add_builtin_rig(h, "game_engine", import_weights=True)   # 53 bones, UE-style names, 30 finger bones
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath("//work/base.blend"))
```

- The base mesh carries **helper geometry** (`helper-tights`, `helper-skirt`, joint cubes) hidden by a MASK
  modifier. Delete it, except that the `helper-skirt` faces (684 quads) make a good *skirt cage* that already
  follows the body morphs [V: `base.obj` group count; use I].
- Available rigs: `standard/rig.{default,default_no_toes,game_engine,game_engine_with_breast,mixamo,mixamo_unity,cmu_mb,openpose}.json`
  and `rigify/rig.human{,_toes}.json` [V: ls].
- Keep the MPFB rig only as a **weight donor and starting joint estimate**. The shipped skeleton follows §6.
- MPFB assets (base mesh, targets) are CC0. The skin and clothes asset packs are not installed and are not needed.

### 4.2 Fitting the body to the masters

1. Set the height to 1.66 m by uniform scale. Measure segment lengths from the master views (shoulder width, waist,
   hip, wrist height in A-pose) and set MPFB `measure-*` targets by bisection on each measurement. This is cheap and
   keeps the topology [I].
2. Run a per-region **silhouette fit** on the remaining width-profile error (§2.2): a lattice with 3×3×12 points
   around the torso and skirt zone, solving the lattice point x/y offsets row by row so that the rendered widths
   match the master widths. Iterate 3–5 times. Front and side views constrain x and y separately [I].
3. Enforce symmetry after every edit: mirror the left half onto the right with the MPFB mirror table
   (`data/mesh_metadata/hm08.mirror`) or `bpy.ops.mesh.symmetrize`.

### 4.3 The head: landmark warp (the risk area)

- Neither the agent nor MPFB "sees" the face. Give the warp explicit landmarks:
  - In the master head turnaround (`06_head_front.png`, `08_head_profile.png`), mark about 20 landmarks *by script
    or by hand once*: eye corners, pupils, brow peaks, nose tip, alar base, mouth corners, upper and lower lip
    centre, chin, jaw angles, ear top and bottom, hairline. Write them to `work/landmarks.json`.
  - Pick the matching MPFB base-mesh vertex index for each landmark once. The base topology is fixed, so the
    indices are stable.
  - Front landmarks give x and z. Profile landmarks give y and z.
- Warp with a Gaussian RBF limited to the head vertex group, then relax with 2–3 Laplacian steps (pinned at the
  landmarks).
- Gate: re-render front and profile orthographic and detect the same landmarks by projecting the vertex indices.
  Error ≤ 3 % of head height.

```python
# rbf_warp(V, src, dst, sigma): V (n,3) vertices; src/dst (k,3) landmark positions   [I, numpy only]
import numpy as np
def rbf_warp(V, src, dst, sigma=0.03, reg=1e-6):
    K = np.exp(-((src[:, None] - src[None]) ** 2).sum(-1) / (2 * sigma * sigma))
    Wt = np.linalg.solve(K + reg * np.eye(len(src)), dst - src)           # (k,3) weights
    Kv = np.exp(-((V[:, None] - src[None]) ** 2).sum(-1) / (2 * sigma * sigma))
    return V + Kv @ Wt
```

Closed lips, lids and the eyeball rules are in the brief and playbook.

### 4.4 Garments as scripted lofts

The rule: every garment is its own shell, **offset from the final body along the normals** (or lofted from rings),
with 3–5 mm clearance, quads with loops where it bends. Hidden body under the garments is deleted later (§5),
except for a thin margin.

- **Chemise and bodice.** Duplicate the torso faces by vertex group (MPFB has detailed groups), solidify with
  `offset=1` and a thickness of 0.004, then apply. Cut the square neckline with a plane bisect
  (`bmesh.ops.bisect_plane`). The bodice must hug the waist and tuck under the belt: the "shelf at the hips" was the
  last user complaint (`mm6_pfem_rebuild_claude` follow-up 2).
- **Puffed sleeves.** Loft a tube along the upper arm bone from the shoulder to above the elbow. Radius
  `r(t) = r_arm(t) + 0.018 * sin(pi * t) ** 0.7` with 12–16 radial gathers (`+0.003 * cos(k * theta)`), and a
  gathered cuff ring at t = 1.
- **Belt.** Loft a ring around the waist loop with a rectangular section of 3 × 30 mm. The buckle is a small box
  parented rigidly in the weights.
- **Skirt (bell, to the ankles, with two hem bands as readable folds):**

```python
# skirt_loft.py — rings from waist to hem; folds by azimuthal sine; hem bands as small radial steps   [V: run of bmesh/loft pattern; shape I]
import bpy, bmesh, math
def skirt(waist_z=0.98, hem_z=0.06, r_waist=0.15, r_hem=0.42, rings=14, seg=48, folds=12, fold_amp=0.012,
          band_z=((0.10, 0.004), (0.24, 0.003))):
    bm = bmesh.new(); prev = None
    for i in range(rings + 1):
        t = i / rings; z = waist_z + (hem_z - waist_z) * t
        r = r_waist + (r_hem - r_waist) * (t ** 0.75)                         # bell profile
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            rr = r + fold_amp * t * math.sin(folds * a)                         # folds grow toward the hem
            for bz, step in band_z:                                             # hem bands: a lip above each band
                if abs(z - bz) < 0.012: rr += step
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a) * 0.92, z)))  # slight front/back flattening
        if prev:
            for j in range(seg):
                bm.faces.new((prev[j], prev[(j + 1) % seg], ring[(j + 1) % seg], ring[j]))
        prev = ring
    me = bpy.data.meshes.new('Skirt'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('Skirt', me); bpy.context.collection.objects.link(ob); return ob
```

  14 rings × 48 segments is 1,344 quads (2.7k triangles). The final skirt should land at about 1.6–2.2k triangles
  after the hidden-inside cut. For natural folds you may settle the loft with a short **cloth sim**: pin the top
  ring, give the body a collision modifier, step frames 1–25, then apply. Cloth runs headless by stepping
  `scene.frame_set(f)` [V: run, 25 frames]. Remesh or retopo is not needed if you keep the ring topology.
- **Shoes.** Offset the MPFB foot faces (shoe vertex groups) by 3 mm, flatten the sole to z = 0, and add a strap
  ring loft.

### 4.5 Hair volume, band and braid

- **Hair volume:** offset the scalp faces (MPFB `head` region above the hairline) by 6–12 mm, with more at the
  crown, as a closed shell. Mark a centre-parting seam and add shallow strand grooves by an azimuthal displacement
  on the shell. Keep the strands geometric. Cards with alpha are a poor fit at this budget and in this engine's
  look [I].
- **Band:** a swept rectangular strip of 2 × 14 mm along a curve on the hair surface at the hairline.
- **Braid:** three strands phase-shifted by 2π/3 around a centre path from the nape to mid-back. Sweep an elliptic
  section of about 10 × 8 mm that tapers to a tie.
  - Blender also has a `Braid Hair Curves` geometry-node asset [V: run], but it builds hair *curves*. A direct
    sweep is simpler for one game braid:

```python
# braid.py — three-strand plait as curve sweeps, converted to mesh   [I; curve API V: standard]
import bpy, math
from mathutils import Vector
def braid(p0=Vector((0, 0.07, 1.47)), p1=Vector((0, 0.11, 1.12)), crosses=7, w=0.012, d=0.006, r=0.0075):
    objs = []
    for k in range(3):
        cu = bpy.data.curves.new(f'BraidS{k}', 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = r; cu.bevel_resolution = 2; cu.use_fill_caps = True
        sp = cu.splines.new('POLY'); n = crosses * 12; sp.points.add(n - 1)
        for i in range(n):
            t = i / (n - 1); ph = 2 * math.pi * (crosses * t / 2) + 2 * math.pi * k / 3
            c = p0.lerp(p1, t); taper = 1.0 - 0.45 * t
            sp.points[i].co = (c.x + w * taper * math.sin(ph), c.y + d * taper * math.sin(2 * ph), c.z, 1.0)
        ob = bpy.data.objects.new(f'BraidS{k}', cu); bpy.context.collection.objects.link(ob); objs.append(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = [bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in objs]
    return meshes   # join, weld at 1e-4, decimate to ~600–900 tris
```

---

## 5. Retopology and the triangle budget

- **If you follow §4, you do not need a remesher.** MPFB topology and ring lofts are already animation-ready. The
  budget is met by:
  1. **Deleting the hidden**: legs below the knee under the skirt (keep the ankles and shoes), the torso under the
     bodice and chemise (keep a 1–2 cm margin under each edge), the skull under the hair shell.
  2. A **post-weight reduction** per garment with the head and hands protected (playbook: reduce *after*
     weighting; `mm6_natm_claude/scripts/reduce_rigged.py`).
- Rough split for ≤ 12k [I, after `mm6_pfem_rebuild_claude` 9.4k]:

  | Part | Triangles |
  |---|---|
  | face and head skin | 2.2–3.0k |
  | hands | 2 × 600–800 |
  | bare forearms | 0.4k |
  | chemise and sleeves | 0.9k |
  | bodice | 0.8k |
  | belt and buckle | 0.2k |
  | skirt | 1.8–2.2k |
  | shoes | 0.5k |
  | hair | 1.0–1.3k |
  | braid | 0.6–0.9k |
  | band | 0.1k |

- Remeshers, if you need one:
  - **QuadriFlow** is built in: `bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=N,
    use_mesh_symmetry=True, use_preserve_sharp=..., use_preserve_boundary=..., seed=0)` [V: run].
    - It is **flaky**. On a voxel-remeshed skin-modifier blockout it returned `{'CANCELLED'}` with "the mesh needs
      to be manifold…" at voxel sizes 0.010 and 0.008, although bmesh reported 0 non-manifold edges and verts and
      one component. At 0.012 it finished [V: run 2026-12-17].
    - Always check the return value and the face count afterwards, and retry with another voxel size.
  - **Voxel remesh**: `obj.data.remesh_voxel_size = s; bpy.ops.object.voxel_remesh()` works headless [V: run].
    Since 5.2 it interpolates attributes [V: 5.2 sculpt notes].
  - **QRemeshify** (QuadWild with the Bi-MDF solver, GPL-3.0, operator `qremeshify.remesh`). It gives better quads
    than QuadriFlow and guides edge flow by seams and sharp edges. Its README says it targets Windows, with Linux
    "still testing", and the binaries come in release zips. Installing it is the lead's decision. [V: repo
    e5e5679]
  - Instant Meshes is an external binary from 2022. Meshy Remesh (`topology: quad`) is paid.
  - Transfer detail with a Shrinkwrap modifier (`wrap_method='PROJECT'` or `'NEAREST_SURFACEPOINT'`) and keep the
    low mesh's loops.

---

## 6. Skeleton and rig

### 6.1 Which skeleton

- **House rule:** clips are retargeted by **world-rotation copy onto bone frames cloned from the clip source**. So
  the skeleton should copy the *chosen source's* bone frames and hierarchy (playbook G3), plus our extra bones:
  - **MM9 female library** (`mm9_peasantf8_claude/source/mm9_lib/pfemale.glb`, 73 `FHP *` joints, already has
    skirt chains and a ponytail chain). The installed pfem used it: 73 + 30 finger bones + 5 helpers = 108 [V:
    `mm6_pfem_rebuild_claude/README.md`]. This is the easiest route if the MM9 clips win G1.
  - **Mixamo or humanoid-set clips**: take that skeleton's 52–65 bones (with fingers) and add skirt and braid
    chains.
- **Rigify** (`bpy.ops.object.armature_human_metarig_add()`, `bpy.ops.pose.rigify_generate()` [V: run, both
  operators exist in 5.3]) gives a control rig for *hand* animation. It is not worth it here:
  - Its DEF bones are parented through ORG and MCH bones, so a game export needs a flattened deform-only copy (paid
    "Game Rig Tools" or your own script).
  - Agents animate through retargets and keys, not through IK controls [I].
- **Count:** about 52 body and finger bones, 2 forearm twist, 2 upper-arm counter-twist, about 24–36 skirt bones
  (8–12 chains × 3), and 3–4 braid bones. That makes **≈ 85–100**.

### 6.2 Joints from the mesh, not from a template

- Measure, then place:
  - shoulders, elbows and knees from ring centres (`fit_joints.py`);
  - hands from the knuckle line;
  - fingers by connectivity (`fit_fingers.py`, `finger_joints.py` in `mm6_natm_claude/scripts/`).
- MPFB's rig gives a first estimate; its joints come from the same morphs.
- Run the house joint X-ray and the frame-error gate (playbook G3).

### 6.3 Skirt and braid chains

- **Skirt:** place N = 10–12 chains evenly in azimuth around the waist loop. Each chain has 3–4 joints that follow
  the skirt meridian from the hip line to the hem, and is parented to the pelvis.
- Keep the front and back chains on the midline. Side chains sit at ±90°.
- **Braid:** 3–4 bones from the nape tie down the braid's centre path, parented to the head (or neck).
- Secondary motion: bake per clip.
  - The house `mm6_pfem_claude/scripts/skirt_sim.py` runs a cloth proxy and aims the chain bones along simulated
    meridians, and a verlet braid with body collision.
  - `mm6_pfem_rebuild_claude` uses robe chains plus `robe_gate.py`.
  - Reuse the methods, not the meshes.

---

## 7. Weights

Order of preference for this body [I, house experience plus sources]:

1. **Body skin:** MPFB's imported weights (`import_weights=True`). Artists made them for that topology. Re-map them
   to your skeleton by bone correspondence and fix them at the extremes (G4).
2. **Garments, hair, shoes:** transfer from the weighted body with **Robust Skin Weights Transfer**
   (Abdrashitov et al., SIGGRAPH Asia 2023, Epic) [V: `rin-23/RobustSkinWeightsTransferCode` src/utils.py].
   - Copy weights only where the closest body point is within **5 % of the bounding-box diagonal** *and* the
     normals agree within **30°**. For garments, also accept flipped normals, as the Blender add-on does.
   - **Inpaint** the remaining vertices by a smooth Laplacian solve, then smooth 10 iterations at α = 0.2 near the
     unmatched region.
   - Blender's Data Transfer (`object.data_transfer(data_type='VGROUP_WEIGHTS', vert_mapping='POLYINTERP_NEAREST')`
     [V: run]) is a nearest copy with no inpainting. It pulls arm weights onto the skirt where the hands hang.
3. **Skirt:** rule weights, not transfer:

```python
# skirt_chain_weights(V, chain_az, chain_z, ...) -> {bone: weights}   [I; follows the playbook's skirt rules]
import numpy as np
def skirt_weights(V, centre, chains, joint_z, top_z, thigh_mix=0.35):
    # chains: list of (azimuth_rad, [bone names top->hem]); joint_z: z of each joint level (top->hem)
    az = np.arctan2(V[:, 1] - centre[1], V[:, 0] - centre[0]); out = {}
    da = 2 * np.pi / len(chains)
    for a0, bones in chains:
        d = np.angle(np.exp(1j * (az - a0)))                       # wrapped angle difference
        wa = np.clip(1 - np.abs(d) / da, 0, 1)                     # linear between neighbouring chains
        for k, b in enumerate(bones):                              # height: hat functions over joint levels
            z0 = joint_z[k]; z1 = joint_z[k + 1] if k + 1 < len(joint_z) else joint_z[k] - 0.2
            wz = np.clip(1 - np.abs(V[:, 2] - z0) / max(abs(z0 - z1), 1e-3), 0, 1)
            out[b] = wa * wz
    # then: top band -> pelvis; upper third mixes ONE thigh (by side of the strip) at thigh_mix; normalise; limit 4
    return out
```

4. **Belt, buckle, band:** rigid on one bone (pelvis, spine, head).
5. **Clean-up:**
   - `vertex_group_limit_total(limit=4)`, `vertex_group_normalize_all(lock_active=False)`,
     `vertex_group_clean(limit=0.01)` [V: run];
   - the forearm twist ramp (playbook);
   - no clavicle or upper-arm weight on the jaw or head.
6. **Avoid:**
   - Blender **heat weighting** (`parent_set(type='ARMATURE_AUTO')`) across multi-shell garments. It works on one
     closed shell [V: run], but on multi-shell or overlapping input it may fail with "Bone Heat Weighting: failed
     to find solution" [I].
   - **ML riggers** (UniRig, SkinTokens, Puppeteer) as the final weights. Most need 8–14 GB+ of GPU memory, put
     joints by learned priors rather than measurement, and their skinning is not gate-proof [V: READMEs; I].
     SkinTokens' `--use_skeleton` mode (skin only, given our skeleton) is the only mode worth a trial, on a bigger
     GPU.
   - **Surface/Voxel Heat Diffuse Skinning** (MIT) needs its C++ binary built. It is a fallback when heat fails [V:
     repo].

**Running the robust transfer here:**
- Export the body and garment from Blender to `.npz` (vertices, faces, normals, weights).
- Solve in `claude_shared/partuv_venv` (it has scipy and libigl), then load the weights back. Blender's Python has
  no scipy.
- The inpainting step, minimal version (a graph bi-Laplacian instead of the paper's cotangent operator) [I]:

```python
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
def inpaint(n, edges, W, known):                      # W (n,B); known: bool mask of matched vertices
    i, j = edges[:, 0], edges[:, 1]
    A = sp.coo_matrix((np.ones(2 * len(i)), (np.r_[i, j], np.r_[j, i])), shape=(n, n)).tocsr()
    L = (sp.diags(np.asarray(A.sum(1)).ravel()) - A).tocsr(); Q = (L.T @ L).tocsr()
    u = ~known; lu = sla.splu(Q[u][:, u].tocsc())
    Wn = W.copy(); Wn[u] = lu.solve(-(Q[u][:, known] @ W[known]))
    Wn = np.clip(Wn, 0, None); return Wn / np.maximum(Wn.sum(1, keepdims=True), 1e-8)
```

---

## 8. Animation sources and retargeting

### 8.1 Sources (licences matter: only clips you may ship)

| Source | Licence and terms | Use |
|---|---|---|
| House `anim_library/` (purchased humanoid set, Mixamo, stored Meshy clips) and MM9 `pfemale.glb` | per `level_generation/creatures/ANIM_LIBRARY.md`; never commit library clips | **default** (brief) |
| Quaternius Universal Animation Library 1 and 2 (120+ / 130+ clips, one humanoid rig) | **CC0**, commercial use allowed. The free "Standard" tier holds about 70 % of UAL2 | good CC0 fallback for idles and walks [V: quaternius.com pack pages, OpenGameArt] |
| Mixamo | free with an Adobe ID; online and unchanged as of mid-2026; no end-of-life announced | already in the house library [V: Adobe FAQ; secondary for status] |
| CMU mocap | "free for research"; may be included in commercial products, not resold | raw mocap needs cleaning [V: CMU terms quoted by mirrors; I] |
| Bandai Namco Research Motiondataset 1/2 | **CC BY-NC 4.0** (some articles say NC-ND) | **not for shipping**; reference only [V: repo README] |
| Kimodo (NVIDIA, 2026) | code Apache-2.0; SOMA weights under the NVIDIA Open Model License, the SMPL-X model under the NVIDIA R&D licence | text plus constraints to motion on the SOMA 77-joint skeleton. About 17 GB VRAM, or < 3 GB with `TEXT_ENCODER_DEVICE=cpu`. Output is NPZ (AMASS npz for SMPL-X). Possible here for bespoke gestures, but it needs a pip install (the lead's decision) [V: repo README e1c219c] |
| HY-Motion 1.0 (Tencent, Dec 2025) | Tencent licence (check the territory clauses) | SMPL-H output [V: arXiv 2512.23464; licence I] |
| MDM / MoMask / MotionGPT | MIT code, but trained on HumanML3D/AMASS, which have non-commercial data terms | research only [I] |

### 8.2 Retargeting

- **Blender has no core retargeting system as of 5.3.** The 5.3 world-space copy/paste helps for single bones. [V:
  5.3 release notes; extensions search]
- Add-ons:
  - **Retarget** (KBS-DEV, GPL, a fork of Expy Kit and AnimAide, Blender 5+ only; the GitHub repo holds no Python
    source, only the extension zip on extensions.blender.org);
  - **Rokoko Studio Live** (LGPL-3.0; its `version_compatibility.json` allows up to 5.2.99; bone auto-detect lists
    in `core/auto_detect_lists/bones.py` are a useful name map) [V: repo];
  - **Humanoid Remap Studio** (5.1+).
- **For agents, write the retarget yourself** (house `mm6_bar1_claude/scripts/retarget.py`,
  `mm6_natm_claude/scripts/retarget.py`). World-rotation copy:

```python
# per frame: target world rotation = source world rotation * (source rest world)^-1 * target rest world   [I; house rule]
def retarget_frame(src, tgt, mapping, rest_src, rest_tgt, root_src, root_tgt, hip_scale):
    # rest_*: {bone: 3x3 world rest rotation}; process target bones parents-first
    for tb in tgt_order(tgt):                                   # list of target bone names, parents before children
        sb = mapping.get(tb)
        if not sb: continue
        Rs = (src.matrix_world @ src.pose.bones[sb].matrix).to_3x3()
        Rt = Rs @ rest_src[sb].inverted() @ rest_tgt[tb]
        pb = tgt.pose.bones[tb]; M = pb.matrix.copy()           # armature space
        W = tgt.matrix_world.to_3x3().inverted() @ Rt
        loc = M.to_translation()
        if tb == root_tgt:                                       # hips: scaled translation
            loc = tgt.matrix_world.inverted() @ ((src.matrix_world @ src.pose.bones[root_src].matrix).to_translation() * hip_scale)
        pb.matrix = W.to_4x4(); pb.matrix.translation = loc
        bpy.context.view_layer.update()                          # children read the updated parent
```

  Then key the rotations as quaternions and keep their signs continuous (`q = -q if q.dot(prev) < 0`). Fix feet
  with `sole_probe` and level them (playbook "Feet and locomotion"). Keep the source frame timing, and remember that
  glTF import maps seconds at the scene rate.

### 8.3 Actions, slots and export

```python
# one Action per clip, each with a slot for the rig; mark fake user so ACTIONS mode exports all   [V: run]
act = bpy.data.actions.new("Walking"); act.use_fake_user = True
rig.animation_data_create(); rig.animation_data.action = act          # a slot is created on first key
pb.keyframe_insert("rotation_quaternion", frame=1, group=pb.name)
from bpy_extras import anim_utils
cb = anim_utils.action_get_channelbag_for_slot(act, rig.animation_data.action_slot)   # fcurves live here
```

- The exporter's `export_animation_mode='ACTIONS'` exports every action used actively or on NLA tracks as its own
  glTF animation. Since 4.4, tracks merge **by action**, not by track name (`export_merge_animation='ACTION'`
  default) [V: exporter `__init__.py`].
- To export several clips reliably, push each action to its own NLA track (muted), or rely on fake users with
  `export_anim_single_armature=True`, and check the result (§10).

---

## 9. UVs and textures

- **Use the house route**: `claude_shared/uv_atlas.py` `unwrap(obj, head_groups=…, head_factor=…)`. It uses PartUV
  charts from a skin-weight part tree, a seam pass, one density with a denser head and sparrow packing, which gives
  about 70 % atlas use. Then the Meshy retexture at 4K, a single downsample, a gentle grade and `gutter_fill.py`
  last. Gate with `texture_quality.py`.
- Outside options, for comparison only:
  - Blender's native packer: `uv.pack_islands(shape_method='CONCAVE', rotate_method='ANY', margin_method='FRACTION',
    …)`. 5.0 added `udim_source='CUSTOM_REGION'`.
  - `uv.unwrap(method='MINIMUM_STRETCH' | 'ANGLE_BASED' | 'CONFORMAL', use_weights=…)` [V: run].
  - UVPackmaster (paid), xatlas.
  - None of them beats the house numbers [V: `uv_research_20261111/REPORT.md` per TEXTURE_QUALITY_PASS §0].
- **Seams by script:** mark `edge.seam` on bmesh at part boundaries (garment edges, the underside of the arms, the
  inner skirt line at the back, the hairline, the hidden side of the braid), then unwrap. PartUV does this from the
  weight tree anyway.
- **Projection from the masters:** a UV Project modifier from orthographic cameras matching `01–04`, baked to the
  atlas with Cycles `object.bake(type='EMIT')` and weighted by view-facing. It is useful for a quick look-dev
  texture or to check the region mask; the shipped paint is Meshy's (brief). [I]
- **Meshy retexture parameters for this brief:** `ai_model: meshy-7`, `enable_original_uv: true`,
  `enable_pbr: true`, `texture_resolution: "4k"`, `multiview_image_urls` [V: brief; parameters exist per the
  changelog].
- **Headless bakes** (AO, normal from a high source): `bpy.ops.object.bake(type='NORMAL' | 'AO', use_selected_to_active=…,
  cage_extrusion=…, margin=…, margin_type='EXTEND')` under Cycles [V: run, operator signature].

---

## 10. glTF export and audit

```python
bpy.ops.export_scene.gltf(                                   # option names verified on exporter 5.3.43   [V: run]
    filepath=out, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
    export_skins=True, export_influence_nb=4, export_all_influences=False, export_def_bones=True,
    export_leaf_bone=False, export_rest_position_armature=True, export_reset_pose_bones=True,
    export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=1,
    export_anim_slide_to_zero=True, export_optimize_animation_size=False, export_morph=False,
    export_attributes=False, export_image_format='AUTO', export_texcoords=True, export_normals=True,
    export_tangents=False)
```

**Pitfalls:**
- `export_def_bones=True` drops non-deform bones. Every deform bone must then have a deform parent chain, or the
  hierarchy is re-parented. Keep the export skeleton deform-only from the start [I].
- `export_apply=True` cannot apply modifiers on a mesh with shape keys. Apply them first.
- The armature object must have unit scale and no rotation. The mesh must be parented to it with an Armature
  modifier, transforms applied, and rest pose = bind pose.
- `KHR_materials_variants` exists in the exporter only through its UI preference. The house adds variants after
  export (`mm6_pfem_claude/scripts/add_variants.py`).
- Meshopt and Draco compression: off. The engine's loader has to support any extension used [I].
- Since 5.3 the exporter can write KTX2 (`KHR_texture_basisu`). It is not used here.

**Audit** after export in `gltf_venv`, with pygltflib:
- joint count;
- maximum influences (4);
- weight sums within 1e-3;
- no unweighted vertex;
- every animation starts at t = 0, with durations;
- quaternion keys continuous;
- skin `inverseBindMatrices` present;
- node scale 1.

Then the house `prepare_actor_glb.py` / `build_actor_lods.py` chain and `floor_audit.py`.

---

## 11. Downloaded reference repos (`reference/agentic_blender_pipelines/`, 275 MB total)

All are shallow clones made 2026-12-17. **Data only.**

| Path | URL | Commit (date) | Licence | Size | Use it for |
|---|---|---|---|---|---|
| `blender_mcp/` | https://projects.blender.org/lab/blender_mcp | dbbf836ad4b1 (2026-09-29) | GPL-3.0 | 34 M | the official Blender Lab MCP: tool list (`readme_tools.rst`), `_for_cli` background execution pattern, bundled API/manual RST in `mcp/blmcp/data/` for offline API lookup |
| `mcp-for-blender/` | https://github.com/ahujasid/mcp-for-blender | 4cae3ff6fd79 (2026-12-16) | GPL-3.0 (MIT ≤ 2.3.4) | 5.7 M | the MCP the agent uses: `look` semantics (`src/blender_mcp/server.py`), task guides (`src/blender_mcp/guides/*.md`) |
| `CharMorph/` | https://github.com/Upliner/CharMorph | ec5e13dcd5a7 (2024-10-10) | code GPL-3.0; MB-Lab data AGPL-3.0 | 1.3 M | alternative parametric base and morph handling; reference only |
| `QRemeshify/` | https://github.com/ksami/QRemeshify | e5e567958b34 (2024-10-08) | GPL-3.0 | 34 M | QuadWild/Bi-MDF quad remesh extension; operator and option names; install is the lead's decision |
| `RobustSkinWeightsTransferCode/` | https://github.com/rin-23/RobustSkinWeightsTransferCode | a60263c17f38 (2024-07-24) | MIT | 0.6 M | the weight-inpainting algorithm with thresholds (`src/utils.py`) |
| `robust-weight-transfer/` | https://github.com/sentfromspacevr/robust-weight-transfer | 682ca2f09466 (2026-12-15) | GPL-3.0 | 0.5 M | Blender add-on version: flipped-normal handling for garments, point-cloud Laplacian fallback (`weighttransfer.py`) |
| `Surface-Heat-Diffuse-Skinning/` | https://github.com/meshonline/Surface-Heat-Diffuse-Skinning | 578fed63590d (2024-08-31) | MIT | 0.6 M | voxel heat-diffuse skinning (C++ `src/`, needs a build), fallback when Blender heat fails |
| `UniRig/` | https://github.com/VAST-AI-Research/UniRig | 6793c6640ff0 (2026-06-04) | MIT (code; weights on HF) | 46 M | ML auto-rig (SIGGRAPH 2025), ≥ 8 GB GPU; superseded by SkinTokens |
| `SkinTokens/` | https://github.com/VAST-AI-Research/SkinTokens | 273b691d3598 (2026-05-12) | MIT | 28 M | TokenRig skeleton and skin generation; `--use_skeleton` skin-only mode; 14 GB GPU |
| `rokoko-studio-live-blender/` | https://github.com/Rokoko/rokoko-studio-live-blender | a0741767d1be (2026-11-12) | LGPL-3.0 | 5.0 M | retarget operator flow (`operators/retargeting.py`), bone-name auto-detect lists |
| `kimodo/` | https://github.com/nv-tlabs/kimodo | e1c219c99b4b (2026-10-15) | Apache-2.0 (code); weights NVIDIA Open Model / R&D | 122 M | text- and constraint-to-motion (SOMA 77 joints); docs on constraints and limitations |

Not downloaded, and why:
- **Licence:** `threedle/ll3m` (LL3M multi-agent Blender coding, academic non-commercial "demonstration licence";
  cloned, then removed); Expy-Kit (no licence file; its fork *Retarget* has no source in its repo).
- **Size:** TRELLIS.2 (676 MB repo, 24 GB GPU); Hunyuan3D-2.1 (152 MB, Tencent licence); GarmentCode (145 MB);
  Bandai Namco dataset (309 MB, NC); glTF-Blender-IO (it is bundled with Blender at
  `/snap/blender/current/5.3/scripts/addons_core/io_scene_gltf2/`).
- **Already installed:** MPFB2 at `~/.config/blender/5.2/extensions/blender_org/mpfb/`. Its `services/*.py`
  docstrings are the API documentation.

---

## 12. Gates an agent can measure (stage by stage)

| Stage | Metric | Pass |
|---|---|---|
| Body | height | 1.66 m ±1 % |
| Body | silhouette IoU front, back, left, right (§2.2) | ≥ 0.90 each; report width-profile rows above 3 % error |
| Body | symmetry: mirrored nearest-vertex distance p99 | ≤ 2 mm |
| Head | landmark error (front and profile) | ≤ 3 % of head height |
| Mesh | non-manifold edges on the skin shell, zero-area faces, loose vertices, faces inside other shells | 0 / 0 / 0 / 0 |
| Mesh | fingers: five connected digit chains per hand by connectivity (house `fit_fingers.py`) | 5 + thumb, no fused tips |
| Garments | minimum skin-to-cloth clearance at rest (ray along the normal) | ≥ 3 mm; 0 penetrations |
| Budget | LOD0 triangles | ≤ 12,000, head at full density |
| Rig | joint symmetry left vs right | ≤ 3 mm; inside the limb |
| Rig | bones | ≤ 110, deform-only in the export |
| Weights | influences; sums; unweighted vertices | ≤ 4; 1 ± 1e-3; 0 |
| Weights | G4 edge stretch at ROM extremes (arm p99) | ≲ 2 |
| Clips | G5 hand edges, G6 hand-in-body and skirt contacts, `robe_gate.py`, sole ±2 cm, jerk vs source | playbook values |
| Texture | `texture_quality.py`: atlas, stretch p90, fragments | ≥ 65 %, ≤ 1.5, ≤ 3 % |
| Export | pygltflib audit (§10) | all pass |

---

## 13. Known pitfalls

1. MPFB is not visible to Blender 5.3 unless `BLENDER_USER_EXTENSIONS` points at the 5.2 tree. `addon_utils.enable`
   fails silently if the module path is wrong, so check that `bl_ext.blender_org.mpfb` imports.
2. MPFB's base mesh includes helper and joint geometry behind a MASK modifier. Remove it before counting triangles
   or computing silhouettes.
3. Old LLM snippets use `action.fcurves`, `bone.select` and `import_scene.fbx`. All of these are broken or legacy
   in 5.x (§2.3).
4. QuadriFlow can cancel on valid-looking input. Check the return value (§5).
5. A cloth sim in background mode only advances when you step frames in order from the cache start. Changing the
   mesh invalidates the cache.
6. `parent_set(type='ARMATURE_AUTO')` silently leaves vertices unweighted when heat fails. Always count vertices
   with no groups afterwards [V: run counted 0 on a clean shell].
7. Skirts transferred from the body inherit arm weights where the hands hang. Use rule weights (§7).
8. Meshy GLBs carry flat custom split normals. Clear them with
   `bpy.ops.mesh.customdata_custom_splitnormals_clear()` (exists in 5.3; `Mesh.free_normals_split` is gone [V: run])
   before judging shading [house v4].
9. Quaternion sign flips between keys cause spins in engine interpolation. Keep keys sign-continuous.
10. The glTF importer maps seconds at the scene rate. Set the scene fps before you import clips.
11. Hands clasped at the belt over the skirt (the hero pose) are hard. Keep the bind pose in an A-pose with the
    fingers apart, and author the clasp as clip keys with a contact gate.
12. Do not texture before the mesh, rig and weights are final (playbook "What did not work").

---

## Sources (primary first)

- Blender release notes 5.0–5.3 (animation_rigging, pipeline_io, python_api, modeling, sculpt):
  https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/
- Blender Lab MCP: https://projects.blender.org/lab/blender_mcp (blender.org/lab/mcp-server is the documentation
  page)
- MCP for Blender: https://github.com/ahujasid/mcp-for-blender
- Meshy API changelog and rigging: https://docs.meshy.ai/en/api/changelog, https://docs.meshy.ai/en/api/rigging
- Tripo rigging: https://developers.tripo3d.com/en/models/rig
- Generator overview, October 2026 (secondary): https://help.scenario.com/en/articles/comparing-generative-3d-models/
- TRELLIS.2: https://github.com/microsoft/TRELLIS.2
- SkinTokens: https://github.com/VAST-AI-Research/SkinTokens; UniRig: https://github.com/VAST-AI-Research/UniRig
- Puppeteer (not downloaded): https://github.com/Seed3D/Puppeteer
- Robust Skin Weights Transfer: https://www.dgp.toronto.edu/~rinat/projects/RobustSkinWeightsTransfer/
- QRemeshify: https://github.com/ksami/QRemeshify
- Kimodo: https://github.com/nv-tlabs/kimodo; HY-Motion: https://arxiv.org/abs/2512.23464
- Anny: https://github.com/naver/anny
- Quaternius UAL: https://quaternius.com/packs/universalanimationlibrary.html,
  https://quaternius.com/packs/universalanimationlibrary2.html
- Bandai Namco dataset:
  https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset
- Retarget extension: https://extensions.blender.org/add-ons/retarget/
- Humanoid Remap Studio: https://extensions.blender.org/add-ons/humanoid-remap-studio/
