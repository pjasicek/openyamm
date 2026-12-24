# Reduction of the distance versions, second batch (24 Dec 2026)

User, 24 Dec 08:05: "yes then do the distance version". Characters: `mm7_m154`, `mm7_m422`, `mm8_m416`, `mm7_m218`, `mm8_m656`.
Everything in [REDUCTION_BRIEF.md](REDUCTION_BRIEF.md) holds (method, test, rules, disk space), with these changes:

- **Only LOD1, LOD2, LOD3** of the body and of the held weapons and gear, with their shadow copies. **LOD0 stays bit for bit**: geometry, UVs, normals, weights, textures. Clips, sockets, bounds and `actors.yml` too.
- Installed now, body: about 5,300-5,500 / 2,260-2,300 / 1,260-1,300. The best of the first wave ended at 4,773 (LOD1), 1,761 (LOD2), 859 (LOD3). A direction, not a target; looks win.
- Order LOD3, LOD2, LOD1. **At most two candidates per level**, for example LOD3 1,000 then 850; LOD2 1,900 then 1,650; LOD1 4,800 then 4,300. If the first one shows a difference at the shown size, keep the installed level.
  A gain under about 8 % of a level is not worth a change: keep it.
- Pirate woman: her crossbow has 2,342 triangles. Check that it has LODs and that its far ones are light; the same for quiver and bolt. Its near version stays.
- Look especially at: mouth, eyes and brows (LOD2 and LOD3 at two times size), hands on the weapon, holes in every clip, straps and belts, hair against collar, elf: outline of the leaf bushes and readable vines, mercenary: studs and buckle, vampire: cape against coat.
- Neighbouring levels must not pop: `switch_film.py` for your own character at the end.
- **Time: about one hour per character.** No repeated gates on levels that did not change. Film into one reused run folder; the disk is 95 % full.
- One STOP per character: report and wait. No install without the lead's word, nothing committed. Do not touch `work/before_install/`: the user's way back to the old model. The backup of this step goes to `work/before_reduce/`.

Report: table old and new triangles per level (body, shadow, weapons), difference numbers, what stopped each level, gate results, proof that LOD0 is unchanged, one sheet per changed level (installed left, candidate right, at the shown size and enlarged), what was not checked.

## Lessons of the first result (mercenary, 24 Dec 08:30)

- An even collapse spoils small parts first: helmet peak and horns, moustache, hair at the chin, the buckle's opening, the tip of a blade. **Hold these at the installed triangles from the first candidate on** (face, outline of head and headgear, hair ends, buckle, weapon tips, hands) and take the savings from torso, skirt, sleeves, trousers, boots and hidden surface.
- The 10 % limit for the step from the level above is a warning, not a veto: if the enlarged sheet shows no difference and `switch_film.py` no pop, the candidate may pass. Say so in the report; the lead decides.
- One third and last candidate per level is allowed when the fault of the second sits in one or two small parts. A level that then still shows a difference keeps the installed one.
- **Count the shadow meshes too** (found 24 Dec 08:50): m154, m422 and m416 were installed with shadow meshes that are full copies of the body (about 11,900 / 5,400 / 2,300 / 1,300). Target for all four shadow levels about 1,600-2,500 / 1,250-2,000 / 850 / 500, as on m656, m218 and the first wave; only the outline counts. This is the largest saving of the whole round.

## State

- 08:47 `mm8_m656` installed: LOD1 5,300 -> 4,800, its shadow 1,600 -> 1,249, sword LOD1/2 189/99 -> 139/70, scabbard LOD2 56 -> 46; LOD2 and LOD3 kept after three candidates. Back: `mm8_m656_opus/work/before_reduce/`.
- 08:47 `mm8_m416`: LOD2 2,300 -> 1,900 approved; LOD1, LOD3, crossbow, bolt, quiver kept; shadows to be lightened.
- `mm7_m154`, `mm7_m422`, `mm7_m218`: running.
- `mm7_m218`: LOD1 5,439 -> 4,965, LOD3 1,257 -> 987, shadows 1,620/1,620/879/511 -> 1,139/1,139/684/414 approved; LOD2 1,872 not (ear breaks up from the side): installed head on the lighter body, else the installed LOD2. Its worker installs afterwards without another stop.
- 09:08 `mm7_m218` installed: 4,965 / 1,871 / 987, shadows 1,139 / 1,139 / 684 / 414, spear unchanged; LOD2 with the old head, ear as before. Back: `mm7_m218_opus/scripts/reduce/backup.py restore`.
- 09:08 `mm8_m416`: LOD2 1,900 installed (`work/before_reduce/`); shadows 1,999 / 1,300 / 850 / 497 approved, being installed (`work/before_shadow/`).
- 09:16 `mm8_m416` shadows installed; stands on the ground in the normal game (the film places bodies at one height). `cooked_check.py`: ok 3,406, stale 0. Install turn passed to the other lead; open: `mm7_m154`, `mm7_m422`.
- 09:33 `mm7_m422`: LOD1 5,498 -> 5,046, LOD3 1,293 -> 1,176, shadows 11,898/5,498/2,258/1,293 -> 2,468/1,769/840/489 approved; LOD2 2,072 refused (pinhole at the left shoulder from behind, see-through rays +57 %), stays 2,258. Its worker installs without another stop.
- 09:41 `mm7_m422` installed (LOD1, LOD3, shadows), game check still running.
- 09:45 `mm7_m154` approved: LOD1 5,479 -> 4,998, shadows -> 2,370/1,743/923/559, bow LOD1 260 -> 200, arrow LOD1 74 -> 51; LOD2 +4 and LOD3 +6 triangles to repair the string.
- **Lesson: drawn strings.** The far levels must keep the vertices where a bowstring bends. The installed m154 showed a grey sheet at LOD2 and a straight string at LOD3 at full draw; nobody had filmed the far levels from the side at full draw. Film every weapon with moving parts at every level in its widest pose.
- 09:51 All five installed. `cooked_check.py` ok 3,406, stale 0; viewer data rebuilt, no page errors. Numbers in `../REDUCTION_LEDGER.md`. Known and older than the reduction: a small gap in the vampire's cape beside his corpse, a dark slot above the cape corner late in his attack.
- Rebuilding a character without its reduction step brings the heavier levels back; every project's README says how. Not committed.
