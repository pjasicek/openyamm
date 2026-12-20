# Ysolde's portrait

The 56 face frames of the example mod's moon hunter Ysolde (`mods/bloodmoon_isle/assets/icons_x2/
bloodmoon_isle_hunter01.png` … `56.png`; `tables/character_data.yml` 7001, `tables/roster.yml` 7001). Unlike the other
art of the example, these are generated: Codex image generation over the frames of the game's MM7 woman `7pc07`, whose
doll Ysolde wears. The route is the repository's PC portrait route
([PCS_AND_PAPERDOLLS.md](../../../../../devdocs/modding/PCS_AND_PAPERDOLLS.md), "A new PC on an existing doll", and the
[PC portrait playbook](../../../../../level_generation/ui/hud_inventory/mm9_pc_portraits/PLAYBOOK.md)), cut down to what
runs on a clean checkout.

| Step | Command | Reads | Writes |
|---|---|---|---|
| Templates | `python3 portraits.py prepare` | the game's `7pc07-01` … `-56`, `7pc07bod` | `template_A.png`, `template_B.png` (7 × 4 slots of 156 × 182), `template_01_x4.png`, `doll_head.png` |
| Identity master | `bash run_codex.sh identity` | `brief_identity.md`, `template_01_x4.png`, `doll_head.png` | `identity.png` |
| Sheets | `bash run_codex.sh A B` | `brief_A.md` / `brief_B.md`, the template sheet, `identity.png` (B also `raw_A.png`) | `raw_A.png` (frames 01–28), `raw_B.png` (29–56) |
| Frames | `python3 portraits.py extract` | `raw_A.png`, `raw_B.png`, the template frames | `frames/bloodmoon_isle_hunter01.png` … `56.png`, `report.json` |
| Review | `python3 portraits.py sheet` | `frames/` | `review_grey.png`, `review_dark.png` |
| Install | `python3 portraits.py install` | `frames/` | the mod's `assets/icons_x2/` (lower case, mode 0644) |
| In-game check | `bash tour/run_tour.sh` | the built game, the example mod | `output/bloodmoon_isle_portrait_tour/*.png` |

`run_codex.sh` runs `codex exec` once per job (at most one Codex session at a time), retries on capacity and rate
limits, and skips a job whose output exists: delete `identity.png`, `raw_A.png` or `raw_B.png` to make it again. Each
job keeps its record: `generation_<job>.json` and `codex_last_message_<job>.md`. The Codex outputs (`identity.png`,
`raw_A.png`, `raw_B.png`) are kept, so `extract` rebuilds the frames without a new generation; everything
`.gitignore` lists is written again by the commands above.

`extract` splits each sheet by its transparent gutters into 28 cells in reading order, scales every cell by one factor
(the median of the template's head height over the cell's, times `HEAD_FIT`), aligns each on the template frame's
bottom (frames 35 and 36, the ducking frames, on the crown) and centres it on the template's head. `placeholder`
writes tinted copies of the template frames instead, for a run without Codex.

Check every state frame (02–12: the conditions, 37–39, 54) against frame 01 at full size on the review sheets, then in
the game: `tour/run_tour.sh` prepares a save with Ysolde recruited (`tour/prepare_recruit.yml`, headless) and shoots
the HUD's portrait bar (idle, hurt, poisoned) and her character screen.

Needs Python 3 with Pillow, NumPy and SciPy, and the `codex` CLI with image generation for the Codex steps.
