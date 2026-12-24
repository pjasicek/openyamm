# c4: other places on the HUD

Scripts: `python3 finals.py` (finals and 4x pieces), `python3 roughs.py` (`roughs.png`, all eight ideas).
`emblems.py` cuts the wolf's head and the gauntlet out of the emblems and sets them on a plain crimson or teal field.

## Final 1 (preferred): the empty seat on the minimap's rim
- **What:** a party game has two brass medallions on the minimap's left rim (skull and armour doll). A solo HUD leaves
  both seats empty. The emblem takes the upper one, in the game's own medallion art, its field filling the well.
- **Where:** centre (1339.6, 71.4), 62 px across (`MinimapCluster::skullMedallion()`: 214 degrees, 33 units).
- **Beats A and the name frame:** twice A's emblem, yet nothing swells, moves or is covered. The ring and shadow match
  the studs beside it, so it looks as if it had always been there. Wolf and gauntlet are still clear at 720p size.
- **Weaknesses:** it is away from the portrait, so it honours the run more than the hero; the user pointed at the name
  frame, not here. Party players know the seat as the buff skull. It is the brightest thing in that corner.
- **In the game:** in `minimapClusterRect` give the seat to a new solo element; draw `obsidian_hud_medallion`, the
  emblem disc clipped to the well, then `obsidian_hud_medallion_rim`, as `renderBuffMedallion` does. Two new textures.
  Phones: the party layout already keeps this seat clear, so it should fit there; not tested. Room for a tooltip.

## Final 2: crest on the action bar's head
- **What:** the bar's stone and gold outline swells round a small medallion at the middle of its top edge.
- **Where:** centre (62, 177.6), medallion 31.5 px, collar 40 px; reaches from y 158 to 194, just above key 1.
- **Against A:** the same idea and size in a calmer, symmetrical place next to the face; class name and frame untouched.
  Not a clear win: about a tie with A.
- **Weaknesses:** small, and crowded between the level coin, chin and key 1. It covers about 8 px of the portrait's rim
  and its glow. Touch moves the bar to the bottom centre (2 x 5), so the mark moves too and may meet the status line.
  With the frame setting off there is no edge to swell; only the medallion would remain.
- **In the game:** one texture per mode over the panel's top edge, drawn after the unit frame, scaled with the bar.

## Dropped (does the place beat the name frame?)
- **Minimap ring, foot** (39 px between the two buttons): no. Hides map dots; the formation button uses that spot.
- **Minimap ring, top:** no, not drawn. There are 10 px between plate and ring, so it hides the clock or the map.
- **Gold and time plate, medal on its left end** (42 px): no. Looks like a second coin icon, stuck on.
- **Pennon under that plate** (38 x 66): close second to Final 1 in the same place, but cloth is foreign to this HUD.
- **Banner from the top of the screen, centre** (46 x 78): no. Most visible, but it hangs in the view all the time.
- **Banner beside the name frame:** no, not drawn. Fly and water walk icons stand there, from x 437.
- **Join of portrait, name frame and bar** (42 px at (124, 153)): no. The place the user already overlooked.
- **End of the plate under the name frame** (34 px): no. That plate is MAW's map progress, not experience; a Standard
  solo run has none, and buff tiles start under it.
- **Action bar, foot:** no, not drawn. Key 0 ends 15 px above the bar's end, and that is the bottom of the screen.
