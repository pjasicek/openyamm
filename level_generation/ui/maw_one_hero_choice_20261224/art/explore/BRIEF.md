# Badge on the solo HUD: exploration brief (2026-12-24)

OpenYAMM (a Might and Magic 6-8 engine) has two ways to play one fixed hero in first person. Their HUD is the same, so
the player needs a mark that says which one this is, and that feels like an honour rather than a label:

- **Solo run**: emblem `../../assets/emblem_solo.png` (round teal medal, gauntlet gripping a sword).
- **Lone hero** (MAW's challenge): emblem `../../assets/emblem_lone.png` (crimson shield, silver wolf's head, star).

The job: find the best **style and position** for that mark on the HUD. The emblem art is settled in motif; you may
crop, recolour, simplify or re-frame it.

## What the user has said so far

1. Emblem at the lower right edge of the portrait, 40 px: they had to ask where it was. Too easy to miss.
2. They circled the top right corner of the name frame, a curved blob hugging the corner, and wrote: "can it be
   somewhere here? like "attached" to the frame or something".
3. A 60 px emblem laid over that corner: "no, like change the design to have the "countour" like that, somehow or
   idk ... maybe smaller badge would be fine... idk."
4. Version A (the frame's own outline swells round a 30 px emblem, `../../captures/badge-lone.jpg`, `badge-solo.jpg`)
   and version B (a brass socket on the corner, `badge-ring.jpg`): "idk spawn 5 agents to brainstorm what is best and
   try different styles or different positions for it, then agree on the best and implement the best one."

So: part of the frame rather than stuck on it, not huge, not missable. The position is open again.

## The HUD you draw on

`../../native/play_fp.png` (Lone hero) and `../../native/play_solo.png` (Solo run), both 1600x900 game captures. Look at
them first. Coordinates in that space:

- Portrait oval about x 16-135, y 14-168, brass rim; when the hero can act or is in danger it glows round the rim.
- Sockets on the portrait: quick items at (22, 29) and (17, 70), weapon in hand at (136, 47), level at (29, 151).
- Name frame: outer edges x 145-423, y 42-137. Grey stone border 5 px, then a gold line 2 px, dark green-black panel
  (19, 28, 20). Brass scroll ornaments on its corners. Name at the top left, class name right-aligned ending at x 409,
  y 58-70 (long ones such as "Master Necromancer" take half the width). HP and SP meters below.
- Under it: the recovery/experience plate (150-265, 142-165), then rows of buff tiles from (148, 171) that can grow right
  and down. Classes with counters show gems near the portrait.
- Action bar down the left edge (15-110, 180-895), same stone frame. Minimap cluster top right with sockets round it.
- The HUD scales with the window (720p to 4K) and is also used on Android phones, by touch.

Code that draws it: `/home/pjasicek/github/OpenYAMM/game/ui/GameplaySoloHud.cpp` (`renderUnitFrame`). Textures, rings
(`GameplayUiSkin::renderArc`), the nine-piece panel (`renderPanel`), text and tinted fills are available, so one or two
extra textures or a different frame piece are cheap. Read only; do not change game code.

## Deliverables

Work only in your own folder, `art/explore/<your letter>/`. Draw with Python (PIL, numpy); `../corner.py` shows how the
stone and gold border can be drawn as a distance field with supersampling. No image generation services, no browser, no
game runs, no builds, no git commands that change anything, no `rm` with globs or relative paths.

- Explore at least four clearly different ideas roughly, look at them, then finish your **best two**.
- For each finalist N (1, 2): `finalN_lone.png` and `finalN_solo.png`, the full 1600x900 capture with the design drawn on it at
  1x, as the player would see it. Build from the native capture; do not touch the scenery.
- The transparent art pieces at 4x (`finalN_*_piece.png`), and the script that makes them.
- `NOTES.md`, at most 40 lines: what each finalist is, position and size in the coordinates above, why it is better than A,
  its weaknesses, how the game would draw it, and the ideas you dropped with one line each.

Look at your own renders both at 1x (crop 520x200, do not enlarge) and enlarged before you finish. Fix seams, fuzzy
edges, text that is covered and anything that looks pasted on. Judge honestly: if A beats your ideas, say so.
