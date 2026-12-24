# c2: the portrait's rim carries the mode

Scripts: `finals.py` (both finalists, `check.png`), `stress.py` (other faces, danger glow, rage arc, 720p: `stress.png`),
`roughs.py` (first five ideas: `roughs.png`), `kit.py` (shared drawing). Pieces are 4x, origin at the screen's top left.

## Final 1, the crest (preferred)
The rim rises at its crown and closes round the emblem in one line, as version A does with the name frame.
- Lone hero: crimson shield with the silver wolf, x 55-94, y 0-45; iron rim between two gilt edges; silver mane locks
  sweep down both shoulders until they go under the sockets.
- Solo run: teal medal with the gauntlet, sword point over the rim, x 55-94, y 0-39; gold rim; laurel on both shoulders.
- Better than A: where the player already looks, 39 px instead of 30, on the axis of the face, and the mode shows three ways
  (outline, rim metal, emblem). Never meets the class name, the buffs or the counter gems.
- Weak: it hides the top 30 px of the portrait: hair on the 9 faces tried, the headdress jewel on the lich. It touches the
  screen's top edge (0-1 px to spare), so a phone with a rounded corner or notch needs the HUD's safe-area inset.
  At 720p the wolf is about 21 px wide and reads as "silver beast on red", no more. The iron rim is quieter than the gold one.

## Final 2, the figure on the ring
No badge: the ring turns into the wolf's mane and ends in its head, or into laurel and ends in the gauntlet and sword.
- Wolf x 95-146, y 122-176; gauntlet x 96-139, y 107-168; the mane or laurel runs up to the weapon socket and along the
  foot to the level coin. Same rims as Final 1.
- Better than A: the biggest and most distinct silhouettes, hair and headdress stay free, no box round the emblem.
- Weak: it is the lower right corner the user first missed (then a 40 px badge). It covers the lower third of the rage arc
  (Arms path), so low rage could not be read; the arc would have to move or start above the figure. The wolf ends 4 px
  from the recovery plate. The gauntlet covers part of the jaw or beard, and is weaker than the wolf.

## How the game would draw it
One texture per mode (piece at 4x, 704x768) instead of `ring(context, medallion, 2.2f)` in `renderUnitFrame`, after the
face and before the coin, weapon and quick item sockets, which cover its ends as in the captures. The glow stays as it
is, underneath; red danger stays readable on both rims because neither rim is red. Ordinary party play keeps the brass ring.
With the rage arc: draw the texture after the arc, and for Final 1 end the arc's sweep at the weapon socket
(about 125 instead of 165 degrees), or its last part runs under the crest and its full state cannot be seen.
A tooltip and tap target of 39x45 px fits on the crest. The sockets keep their brass rims.

## Dropped
- Emblem at the foot of the ring: covers the chin or beard, squeezed between level coin and action bar.
- Rim only, enamel inlay (crimson with spikes, teal with studs): elegant, but at 1x only a tint, and crimson reads as danger.
- Bare wolf's head on the crown: looks like a hat; silver on dark hair without a field seems pasted on.
- Iron fangs beside the shield: at 1x they look like dirt on the rim; the mane reads better and matches the laurel.
