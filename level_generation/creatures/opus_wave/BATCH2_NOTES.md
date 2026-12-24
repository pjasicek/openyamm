# Second batch, started 2026-12-23 22:50: what changed since BRIEF.md

Characters: `mm7_m154`, `mm7_m422`, `mm8_m416`, `mm7_m218`, `mm8_m656`. Binding for their workers; where it contradicts `BRIEF.md`, this file wins.
Your own task and every review: `lead_messages/<model>.md`.

- **Another lead session** rebuilds `mm7_m294`, `mm8_m444`, `mm7_m226`, `mm8_m472`, `mm6_thf` at the same time and shares the slots of `heavy3.sh` and `on_server.sh`.
  Leave its folders alone. Installs of both sessions are taken in turn: only after your lead's word, never earlier.
- **Drawing works again:** the PC was rebooted on 23 December, 22:42. Blender renders with its default backend; `--gpu-backend opengl` is no longer needed. Still check that pictures are new.
- **Gaits:** besides `claude_shared/postprocess/gait_gate.py` (feet, strides) also `claude_shared/gait_gate.py <glb>` (sway, head bobbing) on every walk and run: exit 0 before STOP A.
  Exit 2 means not measured, not passed. `claude_shared/gait_calm.py` repairs a finished GLB; background in `HEAD_BOB.md`. The user noticed both faults by eye.
- **Feet** in walk and stand not wider than on the native sprite, no thigh through belly or skirt in the attack (user, on the goblin soldier).
- **Light far levels from the start:** aim at about 4,500-5,500 / 1,900-2,300 / 1,000-1,300 triangles for LOD1-3, LOD0 at most 12,000, by the rules and tests of `REDUCTION_BRIEF.md`.
  Hanging cloth, linings and held weapons may need more; say why. Shadow meshes merged (positions and weights only). There is no separate reduction round afterwards.
- **Sparkles** instead of a glow on casting hands and for elemental missiles, not for arrows and bolts: playbook, "Sparkles for spells and elemental attacks". Check the monsters' attacks and spells
  in `monster_data.txt`.
- **`actors.yml` has changed since 18 December** (sparkles, strides). The live file wins over the numbers in the prompts. Write your rows as a proposal in your project; bind only at the install.
- **Meshy is a fallback.** The first wave needed 0 credits: Codex paint-over of your own renders is the normal way.
- **Donor and library clip names stay out of tracked files** (scripts, README, notes): refer to them by a short key that is resolved from a file in `work/`, which git ignores.
- **Disk is 92 % full:** film into one reused folder per project; delete your own numbered frames once a sheet is made. Literal full paths, no wildcards.
- **Speed:** split slow commands into independent parts and run them side by side within the caps; write checks that finish in about a minute. Run every check all the same.
  At most three candidates for one detail, then choose the best and name what is left.
- **Clip lengths in the exported GLB (found by lead B on `mm8_m444`, 24 December):** the template's `export.py` and `export_plain.py` write every clip at 30 fps (`np.arange(len(R)) / 30`). A walk or run with its own duration then plays at the wrong speed
  in the game, although the gates on `clips.npz` pass. Keep the seconds of every clip as `<clip>|s` and write the times from them, as in `mm8_m444_opus/scripts/export.py` line 38; compare the seconds of the final GLB with the intended ones for every clip, as in
  its `verify_glb.py`. Run both gait gates on the final GLB too, not only on `clips.npz`.
- **Head turn (`mm7_m154`, 24 December):** test the look limits of the live rows at STOP A already, at all corners (yaw and pitch at their full values) in Standing, Walking, Attack and Fidget: chin against the hands and the collar, horns and hats against
  quiver, weapon and shoulders. The archer had to go from 60 / 35 down to 40 / 0 to +5 after the paint. `min_pitch_degrees` limits looking down on its own. Collar, helmet and quiver are cheap to move before the freeze.
- **Black triangles in Cycles renders of far levels (`mm8_m416`, 24 December):** the turned copies of `cover.py` are not the cause there: LOD3 rendered from the file before `cover.py` shows the same black places (tip of the sash, front of a cuff, lapel).
  With the plain unlit material they are gone, and the game shows none from any side. Judge far levels by game pictures; the cause in Cycles is still open.
