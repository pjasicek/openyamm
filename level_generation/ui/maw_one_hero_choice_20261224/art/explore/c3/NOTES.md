# c3: the inside and the edges of the name plate

Coordinates: the 1600x900 captures. `python3 final.py` makes the finals and the 4x pieces, `rough.py <folder>` the seven
rough ideas; `kit.py` bends the game's own border texture (`assets_source/engine/icons_x2/obsidian_frame_*`).

## Final 1 (preferred): the heraldic cell
- The plate is 41 px longer (right edge 424 -> 465, height unchanged) and ends in a cell: the frame's gold line parts it
  from the meters, the frame's own corner scrolls close it. Enamel field x 417-457, y 49-132, crimson or teal.
  Figure without its medal rim, centred at (437, 90): wolf 39 px high, gauntlet 45.
- Better than A: over four times the coloured area, so the mode reads by colour before the figure does; nothing
  bulges or sits on the frame, it is simply how this hero's plate is made. Name, class, meters, tab, buffs do not move.
- Weaknesses: the plate is 13 % longer; crimson beside the HP meter is the strongest colour on the HUD (already toned
  down once); not the curved outline the user circled; the field's upper and lower thirds are plain enamel.
- In the game: widen only the rect given to `renderPanel` by 22 units, then draw one texture per mode (enamel and
  figure) in the cell and the divider. The scrolls must lie over the enamel, so draw the texture between the panel and
  its two right corners, or cut it to their shape. Keep `layout.box` for the rest, since the buff row's width comes from
  it. The movement indicators right of the box (`GameplayScreenRuntime.cpp`, line 4795) must move by the same 22 units.

## Final 2: the roundel
- The plate keeps its size. The middle of its right side swells round a roundel: centre (437.5, 90), outer radius 30,
  enamel 22, reaching x 468. The game's marble and gold line follow the curve and the scrolls cover the joints.
- Better than A: the same "contour" idea, but in the middle of a free side instead of on a corner scroll, so the figure
  is larger (36-40 px against a 30 px emblem) and clear of the class name; the rim is the frame itself.
- Weaknesses: still a round thing at the edge, close in kind to the sockets, so it can look like a button; the cusps
  where the gold line meets the ring are fussy when enlarged. The user circled the corner, this is 45 px lower.
- In the game: one texture per mode over the plate's right edge (box 406-478, 36-144). The movement indicators start at
  x 437 at the same height and would lie on it: they must move right by about 24 units.

## Checked
A long name, "Master Necromancer", five gems, the long "G: loot all" tab and two full rows of seven buffs (drawn by hand
on the captures): neither final touches them. Reduced to 720p both figures still read. Not tested in the game.

## Dropped
- Enamel name row with the figure beside the class: the row is full with a long name and class, which already collide.
- Title plaque "Lone Hero" in the top edge: reads as a label, meets the counter gems, grows in translation.
- Pennant on a rod off the right edge: pretty, but hangs beside the plate, not part of it.
- Wax seal on the lower right corner: stuck on, like the version the user refused.
- Watermark behind the name: the row is 25 px high, so the figure is cut off and too faint.
- Shield-shaped swelling for Lone hero: the point collides with the lower scroll; the circle is cleaner.
- Anything hung under the plate: the progress tab can fill that edge ("98 % · 125/127 · G: loot all").
