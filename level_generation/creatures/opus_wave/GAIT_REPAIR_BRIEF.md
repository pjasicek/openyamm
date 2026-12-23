# Walk and run repair of 15 earlier hand-made characters (user, 23 Dec 2026: "yes")

Goal: every walk and run of these installed models passes `claude_shared/gait_gate.py`, still looks like the same person walking, and nothing else in the file changes.
Order: guard mm6_gua (pilot), then mm6_mep (Follower of Baa), mm6_nobl (Swordsman), mm7_m332, mm7_m352, mm7_m362, mm7_m342, mm6_sor1, mm6_dru1, mm6_cle, then the slight ones mm6_pmn2, mm6_figc, mm7_m372, mm7_m406, mm7_m426.
`mm6_pmn2` is listed because the gate says so; report it to the lead under that name.

Read first: `HEAD_BOB.md` (limits, method), `claude_shared/gait_gate.py` (doc string), memory of what worked: `mm8_lizardman_peasant_opus/scripts/{calm,patch_gaits}.py`, `mm8_m412_opus/scripts/calm.py`, `mm7_m274_opus/scripts/sway.py`. ASTRA_TIPS.md only where it is about clips.

## Tool
One shared script, `claude_shared/gait_calm.py <in.glb> <out.glb> [--clip NAME ...] [options]`, working on the installed source GLB (`assets_source/worlds/<w>/models/<m>.glb`), no Blender rebuild:
- edits only the animation channels of the clips the gate marks (hips, spine, neck, head, legs); meshes, skins, materials, textures, other clips byte-identical in content. Sockets, held weapons and cloth bones follow or are re-solved.
- pelvis travel scaled and low-passed over the closed loop, side lean taken out along the spine, neck and head take back the rest, legs solved again so planted feet stay where they were (no sliding, no floor contact change over 5 mm). Loop start = loop end. Clip length, stride and arm swing unchanged.
- aims well inside the limits (about 60-75 % of them), not at zero.
Judge the gate too: if a value over the limit comes from the measurement and not from the motion (a clip that turns the head on purpose, a wrong joint), say so instead of flattening the motion.

## Steps
1. Pilot mm6_gua: tool, candidate in `mm6_gua_astra/work/gait/`, gate before/after, foot slide and floor numbers before/after, a front and a side strip old/new (8 phases of the cycle), and a check of cape, weapon and hair against the body on every frame (not worse than before). STOP: report to the lead.
2. After the lead's yes: all others the same way, one report with one table and one strip sheet per character. No installing: the USER sees before and after first.
Also write for each character a small entry the viewer can show (paths of old and new GLB, clip names) into `opus_wave/work/gait_candidates.json`.

## Rules
No commits, no `git add`. No writes to `assets_source`, `assets_dev`, `actors.yml`. No source clip names in tracked files. Heavy jobs (Blender, game) through `opus_wave/heavy3.sh` or `on_server.sh`. Game films reuse one folder. Checks that take about a minute, run side by side. At most two attempts per clip after the first; then keep the best that passes and say what is left. Nobody else edits these characters now; if a file changes under you, stop and say so.
