# Brief: donor notes for one group of LoMM rigs

You look at the original skeletons and clips of Legends of Might and Magic, one character at a time, and write down **what each
is good for as an animation or rig donor** when OpenYAMM builds or rebuilds a 3D creature for MM6, MM7, MM8, MM9 or a mod. The notes
become an index that later agents read instead of auditing the clips again. The old meshes and textures do not matter.

Only the picture decides. A role name such as `attack_melee` comes from the file name; you say what really happens.

## Material (repository root `/home/pjasicek/github/OpenYAMM`, call it R)

- `T=R/level_generation/creatures/claude_shared/anim_library`
- Facts of a rig: `python3 $T/rig_facts.py show lomm/<RIG>` (read the docstring of `rig_facts.py` for the fields; `find` in
  `rig_library.py` ranks clips over all rigs). Heights: speeds in H/s are body heights per second.
- Ready contact sheets, eight frames per clip at 35 degrees: `R/anim_library/rigs/sheets/lomm_<RIG>.png`.
- Make your own, larger ones in your scratch folder. The web server runs on port 8912:
  `N=12 AZ=90 timeout 100 node $T/shoot_rigs.mjs <your scratch dir>/<name> lomm/<RIG>:<clip>,<clip>`
  (AZ 0 front, 90 one side, 180 back; at most 5 or 6 clips a sheet, or the picture is scaled down too far to judge).
  Use one new output folder per angle, since the file name is the rig's name.
- What we already have to replace or build: `R/level_generation/creatures/astra_prompts/README.md` (open humanoids with
  tiers), `R/level_generation/creatures/audit_mm678_20261111/options_mm9_lomm.md` (an older donor map made **without** looking at LoMM
  clips: correct it where you see it is wrong), `R/assets_dev/worlds/mm{6,7,8}/models/actors.yml` (monsters by descriptor).

## For every rig

1. Read its facts, then look at **every** own clip on the sheet. For rigs of the BASE family the 50 clips marked `from BASE` are reviewed
   once, under BASE; for the classes only check that they still look right on that body.
2. For every attack, cast, hit, death, walk and run also look from the side (AZ=90), with 12 frames or more.
3. Judge as an animator: weight and hip movement, anticipation, follow-through, feet (sliding, floating, crossing), stiff or lively,
   pops, limbs through the body, loop closing, whether it starts and ends in its stand. State which hand acts and where the
   blow travels ("right hand, from above his right shoulder down to his left knee, ends low in front"). `Bip01 R Hand` is the right.
4. If MM9 has the same rig, `mm9_same` tells which clips are copies (under 3 degrees); say so and judge what LoMM adds.
5. Name uses you would defend: body shapes, weapons, temperaments, and concrete MM6-MM9 creatures by model file or monster name that
   still need such motion. Name what it is **not** good for. "Nothing here" is a valid result: say it plainly.

Write `$T/donors/lomm/<RIG>.yml` right after each rig, so nothing is lost. Exactly this shape (YAML must parse; quote strings
with colons; plain English, no praise words, no invented numbers):

```yaml
rig: lomm/BANDIT
verdict: A            # A first-choice donor, B useful for named clips, C only as a last resort, D do not use
summary: One or two sentences, what it is and what it is best for.
body: "adult man, 1.73 m, 24 joints, no fingers, weapon socket RHand1"
base_for: ["one-handed swordsman without shield"]        # whole rig + clip set as the base of a new creature; [] if none
candidates: ["mm8_m412 pirate: whole set"]               # existing models or monsters, with what they would take
not_for: ["shield carriers: the left arm swings free"]
same_as_mm9: "none"                                      # or: "all 14 clips are copies of mm9/X"
clips:                                                   # every clip of its own, best first
  - clip: Wattack1
    role: attack_melee
    grade: A                                             # A use as it is, B use with the fix named, C weak, D broken
    motion: "right hand, overhead, cuts down across to his left knee; 0.5 s wind-up; both feet stay planted"
    use: "sword or sabre chop"
    fix: ""                                              # "lower by floor_m 0.76", "last 0.2 s blend to stand", ...
seen: "sheets at 35 and 90 degrees, 12 frames"           # what you really looked at
```

Limits: write only your group's files and your scratch folder. No game runs, no Blender, no git, no spending. Do not touch the
web server or other people's processes. Report back in at most 15 lines: the A rigs and the clips worth knowing, wrong claims in
the older donor map, broken data, and anything in the library tools that misled you.
