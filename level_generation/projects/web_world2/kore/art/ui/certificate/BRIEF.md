# Codex brief: the Kore completion certificate (a new painting in the originals' layout)

Scope: image generation only. Write ONLY into `level_generation/projects/web_world2/kore/art/ui/certificate/raw/`. Do
not edit, move or delete any other file; do not run builds. Use your built-in image generation tool.

What it is: the background of the victory certificate a player receives in OpenYAMM when the year on Kore is turned
(the Husbandman, the ship's last gardener-machine, is dead; the Lantern takes the helm and turns the lamp down, and the
garden decks have their first night). A NEW painting made to sit beside the original Might and Magic VI and VII
certificates (`refs/6winbg.png`, `refs/7winbg.png`), the World of Xeen certificate (`refs/xeen_cert.png`) and the
Hesper certificate (`refs/hhwinbg.png`) as one more of the same family. The game prints the headline, the party, a
short text, the time and the score over it, and places a small OpenYAMM mark.

## Inputs (attached, in this order)
1. `guide.png`: the layout. Its coloured lines are instructions, not art.
2. `refs/6winbg.png`, 3. `refs/7winbg.png`, 4. `refs/xeen_cert.png`, 5. `refs/hhwinbg.png`: the style to match exactly
   (paper, sepia ink, faded illustration, the gold knotwork border with its corner and side medallions, the engraved
   title lettering, the bottom subtitle plaque).
6. `refs/s04_night_garden.png`: the subject: the garden deck's first night (a colour painting; draw it in the
   certificate's faded sepia).

## Format
1536 x 1024 landscape, unresized. The certificate fills exactly the middle 1365 x 1024 (the beige area of the guide);
the bars left and right (85 and 86 px) stay flat mid grey (128, 128, 128).

## Composition (follow the guide)
- BORDER: the gold interlaced knotwork border of the MM6/MM7 certificates along all four edges (between the outer brown
  line and the inner thin line of the guide), with the same kind of knot medallions in the corners and the middles of
  the sides; continuous, clean interlace.
- TITLE (upper green box): engraved gold-sepia lettering exactly "Might and Magic" in the style of 6winbg's title
  (the small "and" between the two words as there). No numeral, no other words.
- SUBTITLE PLAQUE (lower green box): a long engraved plaque like 6winbg's, reading exactly "KORE" in small capitals
  like "THE MANDATE OF HEAVEN".
- ILLUSTRATION: very faded sepia ink and wash across the whole parchment inside the border, like the dragon and riders
  of 6winbg: the garden deck at night from reference 6: a great old tree on a low hill at the left with a small lamp
  post and a garden path below it, orchards and a quiet meadow with a stream, the long curved ribs of the ship's hull
  arching over the sky like the ribs of a vault, between them clear panels with a few stars and a small pale moon, a
  low wall far off at the right. Inside the red text zone the illustration must stay very pale and low contrast (the
  faintest parts of 6winbg), so that dark text printed over it reads perfectly; it may be stronger near the border.
- MARK (blue circle): plain parchment, nothing drawn there.
- No other text, letters, numbers, signatures, logos or watermarks anywhere (only the two lines above). No people.

## Deliverables
`raw/kore_cert_a.png` and `raw/kore_cert_b.png` (1536 x 1024, unresized), two candidates differing in the
illustration, not in the layout. Write `raw/kore_cert_generation.json` (prompt, inputs, outputs, notes). At most one
corrective regeneration per candidate.

## Checks per image
Grey bars flat; the border continuous and inside the guide's band; the title reads exactly "Might and Magic" and the
plaque exactly "KORE"; the text zone pale; the mark spot plain; the colours the sepia, ivory and gold of the
references (no blue, no green, no purple).
