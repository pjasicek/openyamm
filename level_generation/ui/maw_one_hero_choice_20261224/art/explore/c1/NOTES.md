# c1: the contour of the name frame

Both finalists bend the game's own `obsidian_frame_*` border along a new outline (`contour.py`), so stone, veins and gold
line are native. The outline takes the emblem's silhouette and its gold line is the emblem's rim: the coloured field is a
window in the frame, not a badge with a second rim. Lone hero has a shield outline, Solo run a round one.

## Final 1, "Corner crest" (preferred)
- Top right corner, the place the user circled. Window 35 x 41 (shield) or 37 (medal), centre (424, 37); the outline
  reaches x 447-449 and y 10-12. Changed pixels: x 362-449, y 10-96.
- The corner scroll's two leaf sprigs, cut from the native piece, sit where the outline leaves the straight edges.
- Better than A: the outline differs per mode, native stone instead of painted, one rim instead of two, a larger and
  brighter figure in about the same footprint.
- Weaknesses: the top right corner loses its spiral and rivet; about 30 px more scenery is covered above the frame.

## Final 2, "Side cartouche"
- The right edge swells between its two corner ornaments, level with the meters. Window 42 x 49 (shield), centre
  (438, 91), or 42 (medal), centre (437, 90). Changed pixels: x 412-465, y 55-127.
- All four native corners stay, and their leaves lead into the bulge. It answers the portrait at the other end.
- Better than A: the largest emblem, no text near it, nothing above the frame.
- Weaknesses: the frame grows 42 px wider; beside the meters it can read as a button or a third gauge; not the place
  the user pointed at.

## In the game
- One texture per mode, drawn as one quad in `renderUnitFrame` right after `renderPanel`, before name, class and meters.
  It is opaque where it replaces the native border and fades into it at the ends.
- Quad in HUD units from the SoloUnitFrame origin: final 1 (184.5, -6.4, 53.3, 53.3); final 2 (205.9, 17.6, 42.7, 48).
- The pieces are 4x of 900 lines, enough for 4K (2.4x). If the box size changes, rerun the script.
- The hover or tap area is the window's circle; the tooltip names the mode.

## Shared limits
- The wolf's star is removed: at this size it was three stray pixels over the ear. The full emblem keeps it.
- Checked on this one jungle capture, with "Cleric" as the class. The class name is right-aligned at x 409, so longer
  names grow away from both designs. Not seen at 720p or on a phone.

## Dropped (`contour.py roughs DIR` draws them)
- Crest on the top edge at x 356: handsome arch, but off centre, and the centre belongs to the class counter's gems.
- Swept shoulder (the top edge climbs in an ogee to the corner): a tall empty wedge, and the frame looks bent.
- Pendant on the bottom right corner: small, low, and crowds the end of a full row of buffs.
