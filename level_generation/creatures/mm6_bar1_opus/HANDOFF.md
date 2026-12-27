# mm6_bar1_opus, hand-off

**INSTALLED 25 Dec 2026** by the lead, with the permission of the user. Nothing is open. Body 11,888 / 3,846 / 1,529 / 830 triangles, sha256 `c54f9613b77fd44c005e3e0d416764de21fb8073849be417003b59dd499f681b`; sword 650 / 324 / 134 / 86, sha256 `95d87a681e0a79d3ab273208a2f5f0d9b65d401580c3766233ee358e9248b50f`. The same files are in `ready/` and `export/`. Way back: README, "INSTALLED". Not committed by this project.

A rebuild must keep two things: the lighter levels (`scripts/reduce/`) and the clip name `Running`, a second name of `Jog` (`../claude_shared/add_clip_alias.py`). Steps: README, "Lighter levels", "After any rebuild".

Clip or weight change from here: `clips.py <clip>`, `hang.py <clip>`, `hang.py merge`, `gates.py <clip>`, `export.py`, `region_variants.py`, then `carry.py` (see README), `check_final.sh`, `motion.py`, the clip name `Running` (above), copy to `ready/` and `export/`, new sha256.

The viewer's list `opus_wave/viewer/data_leadd.js` still holds the old times (Attack 1.5 s, hit .567): the lead runs `build_leadd.py`.

Pictures: `review/user1/` (strips before and after at every frame, `.webp` = both at normal speed). Old clips and scripts: `work/scripts_stopB/`, first new round: `work/scripts_user1/`. Measuring: `scripts/motion.py <glb> [clips]` (energy, arm spin, cloth, arm in body), `clipkit.trace`; film: `scripts/film.py <clip> <dir>`; donor numbers: `scripts/survey.py`.

- Install again: order, commands and sha256 in `README.md`, section "INSTALLED 25 Dec 2026".
- Pictures: `review/final/` (last round), `review/stopB/` (everything else).
- Read `README.md` for the build. UVs are frozen in `work/frozen/`: do not change `low.npz` or the positions in `rig.npz`.
- Colours: change `scripts/paint.json` or `compose.py`, then `paint.sh compose`, `paint.sh export`, `sword_export.py`, `lods.sh`, the lighter levels and `Running` again (README), `check_final.sh`.
- To see it in the game again: `private_game.sh` (9 GB copy, delete it afterwards), `candidate.sh`, `game_b.sh <run> <names>`, `sheets_b.sh <run>`.
- Rules: never render the undressed body; donor clip names stay in `work/donor_clips.json`.
- After acceptance: `work/` can go except `work/frozen/`, `work/clips.npz`, `work/donor_clips.json`, `work/lod0.glb`, `work/lod/`, `work/reduce/` and `work/before_install/`.

## Known faults

- Stretch: left armpit 3.3 (Death/Dead, was 3.05), neck 2.71 (Attack, frame 22, 7 edges under the choker); limit 2.5.
- Death/Dead: upper corners of the front scale piece about 50 mm inside the hip fold (accepted); left shoulder plate up to 18 mm in the arm for 5 frames of Death.
- Sword: about 35 degrees of roll on the way home after the blow (47 from the hit to the stand); the lead asked for 25.
- Hair: up to 12 mm in the body in Attack, up to 40 mm at the look corners; nothing seen to come through.
- The toes are darker than on the sprite, which shows them light; the lead asked for dull leather. The plate is about half hidden by the fur and only a few pixels high in the game.
- To commit later: git ignores `scripts/*.json` and `scripts/reduce/*.json`, they need `git add -f` (not `work/donor_clips.json`).
