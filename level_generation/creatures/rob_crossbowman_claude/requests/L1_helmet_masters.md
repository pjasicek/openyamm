# Request to L1 (via the orchestrator): paint masters for the crossbowman's helmet shells (2026-12-11, rob_L6b)

The shells are fitted Blender/procedural solids (rigid attachments on B_Head; C's shoulder plates on the upper arms),
UV-unwrapped with `claude_shared/uv_atlas.py` (PartUV, 1024 px). They need paint only: no Meshy job.

Renders, in the head cameras, grey shells on the current body (old horned helmet hidden), 1254 px, transparent:
`/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_crossbowman_claude/work/l6b/renders_v2/`

| folder   | tier | parts                       | look (Maestro)                                                     |
|----------|------|-----------------------------|--------------------------------------------------------------------|
| a_head   | A    | helm_a                      | xm1004: polished steel kettle hat over the white coif, rolled brim, riveted band, low comb |
| b_head   | B    | helm_b                      | xm1005: plain steel round skull cap over the mail coif, band, low ridge |
| c_head   | C    | helm_c                      | xm1006: steel pointed nasal helmet, gold bands and gold finial spike |
| c_bust   | C    | helm_c, pldr_l, pldr_r      | xm1006: big silver shoulder plates, rolled edge                   |

Per folder: `00_three_quarter.png 01_front.png 02_back.png 03_left.png 04_right.png`, the same views as `*_id.png`
(flat ID colours: helm_a red, helm_b green, helm_c blue, pldr_l yellow, pldr_r cyan) and `cameras.json`
(location, rotation, ortho scale per view).
Contact sheet: `.../work/l6b/renders_v2/sheet.png`. UV'd parts: `.../work/l6b/parts/<part>_uv.glb`.

Wanted back: per folder painted views (the same five cameras and framing, background transparent; only the shells
painted, the face and coif as rendered), into `rob_crossbowman_claude/references_hd/helmets/<folder>/`. I project
them onto the shells' UVs (`rob_corrupted_elf_claude/scripts/proj_views.py` pattern).

Note: the renders show a dark speck on the nose tip (a Blender import artefact of the head texture; the viewer and
the game show the nose clean). Please paint the face as in the Maestro, not the speck.
