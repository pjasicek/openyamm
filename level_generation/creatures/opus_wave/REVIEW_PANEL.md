# Review panel: three reviewers before a character is really done, then the triangle reduction

The user, 26 December 2026: "I really want quality". After a monster counts as done, three reviewers check it (two Claude Opus, one Astra), "mainly check for the attack animation, weapon swing trajectory/rotation (if any) etc., cloth irregular movements (if any)"; to two other leads the same day also: "overall quality (headshot, attack trajectory (weapon), overall) ... also like e.g. limbs thickness"; findings are fixed; "once really done", the triangles are reduced, "mainly of the lod1-lod3".

Order per character: STOP B accepted by the lead → **panel** → fixes → **recheck, until all three are satisfied** → **reduction** → lead's last look → finished. A character goes through as soon as it is ready; it does not wait for the other four.

## 1. Freeze and invite

- Copy the candidate (body, held things, rows patch) to `<P>/review/panel<n>/candidate/` with `sha256.txt`; `n` is the round. The worker rests while the panel looks.
- The lead writes `<P>/review/panel<n>/TASK.md`: paths of candidate, brief, native sprites, "before" pictures and new game pictures of the candidate at the distances of point E; what the user said about this character, word for word; clips and their roles; hit moment; weapon nodes; reach to the victim. **Not in it: what the lead or worker thinks of the result, known flaws, gate results.** The reviewers must find things themselves.
- Three reviewers at the same time, each alone, none sees another's report:
  - `opus1`, `opus2`: Agent tool, `subagent_type: general-purpose`, `model: opus`, `effort: high`, fresh agents who had no part in the work.
  - `astra`: `opus_wave/review_astra.sh <model> <n>` as one background command (Codex `gpt-6.3-astra`, xhigh; prints nothing until it ends; report in the file). It resumes the same session in later rounds. The user asked for this Astra, so "no Astra" lines elsewhere do not apply to it.
- Prompt for all three: "Read `level_generation/creatures/opus_wave/REVIEW_PANEL.md`, section 2, and `<P>/review/panel<n>/TASK.md`. You are reviewer `<name>`. Review and write your report, then stop."

## 2. For the reviewer

You judge, you change nothing. Write only into `<P>/review/panel<n>/<your name>/` (films, scripts) and `<P>/review/panel<n>/<your name>.md` (report). No git, installs, builds or other agents. Do not read the other reviewers' files, the worker's reports or the lead's messages. Films and Blender only through the lead's heavy-job wrapper (named in TASK.md).

**Make your own films from the candidate GLB, with the weapon in the hand, and open them at full size.** `opus_wave/leadf_film.py` renders any GLB (first lines tell how; `<held.glb> <node>` puts the weapon in, `FOCUS` and `FRAMES` make close-ups). Look at every frame of the blow, step 1, not at a strip of eight. Numbers support your eyes, they do not replace them: earlier attacks passed every gate and the user rejected them on sight.

All three answer everything. A and B come first and get most of the time; after them `opus1` goes deepest into D, `opus2` into C, `astra` into E.

**A. Attack, every attack and cast clip.** Views: from the victim's eyes straight ahead, both three-quarters, both sides, above.
1. Does it read as a blow at the player within half a second? What kind of blow is it, and does it fit this weapon and this body?
2. Wind-up: weapon really back behind shoulder or head, elbow bent, chest turned? Or an arm that goes up in front and drops ("knocking on a door")?
3. **Path of the weapon:** plot the tip over all frames, seen from the front, the side and above. A clean arc through the victim's place, or a hook, a corner, a loop, a detour, a stop in the middle? Is it at the victim's height at the hit moment?
4. **Rotation of the weapon:** at every frame of the blow, does the cutting edge (axe bit, sword edge, club head, spear point) lead in the direction of motion? Give the angle between edge and motion at the hit and two frames before and after. Flat hits, a blade that rolls in the hand, sudden turns of more than about 30 degrees in one frame, a wrist bent beyond what a wrist can do: all are findings.
5. Grip: the hand holds the shaft in every frame, no sliding, no gap, no fingers through it; a second hand stays on a two-handed weapon.
6. Weight: feet, hips, chest, arm, tip one after the other; planted feet do not slide; the weapon runs on after the hit; the body recovers into the stand without a jump.
7. Weapon or arm through head, body, cloth, shield or ground, in any frame.
8. Without a weapon (claws, bite, throw, spell) the same for the hands: path, open or closed at the right moment, release towards the victim.

**B. Cloth, hair, tails, straps and everything that hangs, every clip.** Shaking, jumping back and forth, moving on while the body stands still, lagging in the wrong direction, standing up like a spike, stretching, passing through legs, body or ground, a jump where a loop starts again or a clip changes. Run `opus_wave/motion_trace/scan.py`, `cloth_motion.py` and `robe_wobble.py`, then look at the worst frames they name and at the ones they do not.

**C. Every other clip:** standing, fidget, walk, run, sprint, hit, death, corpse. Sliding feet, jumps between frames, stiff trunk, twisted arms, a death that sits down instead of falling, a corpse that hovers or sinks.

**D. Head and body shape.** Headshots at one metre: front, both three-quarters, both profiles, back, from above and below, every colour tier. Right age, sex or species and mood; skull, eyes, lids, brows, nose, mouth, ears, jaw, neck, hair, horns. Hands, fingers, feet, hooves.
**Thickness of the limbs:** neck, shoulder, upper arm, forearm, wrist, waist, hip, thigh, knee, calf, ankle, tail, measured in pixels from front and side at equal height against the sprite, left against right, and bent in the clips. More than 10 % off the sprite is a finding, unless the sprite itself is impossible.

**E. Paint and overall impression.** Beside accepted Claude models in the viewer (`compare_viewer.sh`), and beside the installed model in the game pictures of the task, by day and in a dungeon, at 2, 5, 10 and 20 m. Materials recognisable without colour; seams, smears, blur, stretched texture, holes, see-through edges, floating parts, clothing edges. Would a player take it for the same quality as the best accepted models? What gives it away?

**Report.** Per finding: number, severity, clip and frame numbers, view, **absolute path of a picture that shows it**, what is wrong, what it should look like, and how you would fix it.
- `MUST`: a player would notice it, or it breaks a wish of the user. `SHOULD`: visible when you look for it. `TASTE`: another choice is possible.
- Then: what is good and must not be lost in the repair; what you did not check. **No findings to please, none held back:** "nothing found" is a valid answer for a point if you say what you looked at. End with one line: `VERDICT: clean` or `VERDICT: <number> MUST, <number> SHOULD`.

## 3. Fix

- The lead opens every picture, looks at the frame in the candidate and writes `<P>/review/panel<n>/panel.md`: one merged list, for each finding who saw it and `confirmed` or `rejected` with a reason that can be checked. "The gate passes" is no reason. Seen by two or more: confirmed, unless a picture proves otherwise. Reviewers contradict each other or it is a matter of taste: a decider agent rules.
- The worker (the same subagent) fixes **every** confirmed `MUST` and `SHOULD`, not only the attack. A weak attack gets a new donor, not more keys on the bad clip (`CLAUDE_TOUCHUP.md`, "Animation: attacks first"). Clip changes: all motion gates again, on all clips that share the changed part.
- **Recheck:** freeze again as `panel<n+1>`, resume the **same three** reviewers with the merged list. Each says for every finding `fixed` or `still there` with a new picture, and looks for new damage around the repairs.
- **Really done:** all three write `VERDICT: clean`. After three rounds with the same open point the lead stops, writes down both opinions and shows it to the user at the end; the character still goes on to the reduction.
- Check after each round that the reviewers changed nothing: `sha256sum -c`.

## 4. Reduce the triangles (only after "really done")

The same worker, by `REDUCTION_BRIEF.md` (method, tests) and the targets and rules of `REDUCTION_BATCH4.md`:

| | LOD1 | LOD2 | LOD3 | Shadows | Held things |
|---|---|---|---|---|---|
| Target | 4,000, then 3,400 | 1,600, then 1,350 | 900, then 700 | 1,200 / 1,000 / 600 / 350 | LOD1 / 2 / 3 about 50 / 25 / 12 % |

- These are ceilings: go on until the switch can be seen at the real distance, then one step back. Real UV charts and own small textures per level, checked with `reduction_uv_audit.py`; limb thickness and outline kept.
- LOD0 stays as the panel approved it (at most 12,000); only surface nobody can see may go. A body far from human, or thin bones, may need more at one level: then with the picture of the fault that stopped it.
- Clips, skeleton, nodes and LOD0 textures stay identical; prove it by comparing the files.
- Test each changed level on every frame of every clip: holes, cloth and hair through the body, weapon tip and grip, the widest attack frames, the switch between levels, every colour tier. Judge at the size the game shows.
- The lead looks at each level in motion, attack first, against LOD0. Anything that was clean before and is not now goes back to the worker.
