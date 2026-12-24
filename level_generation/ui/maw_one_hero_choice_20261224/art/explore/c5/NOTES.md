# c5: style of the mark

Both finalists share one change of style: the painted emblem is replaced by a **cast glyph on flat enamel** made for
small sizes (faceted wolf's head, eye, ear and jaw cut at least 1 px wide; upright sword in a fist). The emblem's own rim
and star go; the frame's border is the rim. Crimson and silver = Lone hero, teal and brass = Solo run.

## Final 1, corner medal (preferred)
- The name frame's outline swells into a round medal at its top right corner: centre (428, 38), outer diameter 50, enamel
  38, glyph 32-34 high. Covers x 403-453, y 13-63; the frame's own corner leaves grow from under it. Inner rim silver or brass.
- Better than A: A's blob is as big, but its emblem is 30 px with its own rim inside a dark gap, so the wolf is about
  17 px. Here the enamel fills the blob and the wolf is about 28 px wide. No fuzzy stone: the border is the real frame art.
- Weak: round like the sockets, so it may look clickable; both modes share a silhouette and differ by colour and glyph.
- Text: clears the class name (ends x 409, y 58-70); the leaf on the right side starts about 3 px after it.

## Final 2, end shield
- The frame's right side ends in an enamel piece: Lone hero a pointed shield x 415-467, y 57-130; Solo run a medal, centre
  (444, 90), diameter 58. Glyph 40 px. The name frame's brass is recast too: silver for Lone hero, brighter brass for Solo.
- Better than A: the most legible of all, two silhouettes, never near the text however long the class name is.
- Weak: 44-50 px wider frame, heavy beside the meters, close to "huge"; looks mounted on the side more than grown from it.
  The silver line is hardly noticed at 1x and disagrees with the brass round the meters: I would drop it if this one wins.

## Sizes checked (whole capture scaled)
- 1280x720: A's wolf is a grey smudge on dark red, A's gauntlet cannot be read. Both finalists read as wolf and sword.
- 800x450 (phone stand-in, not a device test): A is a dark dot. Final 1 shows colour and a wolf or sword outline, the
  fist is lost. Final 2 is still clear.

## How the game would draw it
- Final 1: one texture per mode (`final1_*_piece.png`, box x 378-462, y 4-92) drawn after `renderPanel` and before the
  name and class text. The piece carries panel colour where it hides the old corner ornament.
- Final 2: one texture per mode over the right side (box x 396-474, y 36-144), before the meters; the silver line needs
  recast copies of the `obsidian_frame_*` pieces (`final2_*_top/bottom_piece.png` show them).
- `finals.py` makes everything, `kit.py` is the drawing kit, `check.py <folder>` the size sheets, `rough*.py` the rest.

## Dropped
- Crest at the portrait's foot (75, 163): strong place, but covers the beard and touches the action bar.
- Crest on the middle of the top edge: long class names and the class counter's gems need that room.
- Trim and corner gems only: too quiet at 1x, and red gems read as class counters.
- Gold line in crimson or teal: the crimson line goes dark and the frame looks weaker, not honoured.
- Shield in the corner instead of the medal: its flat top looks stuck on where the round one flows from the border.
