# What to ask Maestro for

Status (2026-12-08): Maestro has offered any of his art in HD (user, 2026-12-08). This is the list of what helps the
plan most, in priority order, and a message ready to send. Part of [the HotN project](README.md).

## Why HD helps

| Use | With in-game sprites only | With his HD originals |
|---|---|---|
| Monster HD masters (MODELS_3D.md) | Codex upscales 140-400 px frames; detail is guessed | Masters follow his renders closely; fewer Meshy redraws |
| Retexture references (R and V families) | Paint read from small, palette-reduced frames | Livery, sigils and materials read exactly |
| Portraits (CLASSES.md) | 48 faces x 56 frames restored to x2 by our pipeline | Used as delivered, downscaled once |
| Paperdolls | Restored from LOD parts; offsets fixed by hand | Clean layers at full size |
| Provenance (README, "Rights") | We compare Rise of Baa's sets with his old release | He tells us which sets are his |

## The list

1. **Which sets are his.** Of Rise of Baa's monster sprite sets `xm1001`-`xm1432` and the class pack's kobold
   (`kob632`), which ones he made. Any others, and who made them, if he knows.
2. **Wave 1 monsters in HD** (RISE_OF_BAA.md, MODELS_3D.md), each family and each of its tiers:

   | Families | Sprite sets |
   |---|---|
   | Servant / Devotee / Worshipper of Baa | `xm1094`, `xm1019` |
   | Ritualist / Apostle / Harbinger of Baa | `xm1016`, `xm1017` |
   | Prophet of Baa, Archpriest of Baa | `xm1021`, `xm1003` |
   | Monk / Penitent / Flagellant of Baa | `xm1106`-`xm1108` |
   | Recruit / Footman / Militia of Baa | `xm1058`-`xm1060` |
   | Soldier / Guard / Lieutenant of Baa | `xm1205`-`xm1207` |
   | Crossbowman / Veteran / Marksman of Baa | `xm1004`-`xm1006` |
   | Swordsman / Templar / Crusader of Baa | `xm1061`-`xm1063` |
   | Infected Dead / Putrid Walker / Plague Zombie, ghouls | `xm1229`-`xm1231`, `xm1256`-`xm1258` |
   | Brute Goblin, Raider Goblin | `xm1073`, `xm1074` |
   | Horned Demon, Pit Fiend, Imp, Hell Hound, Archdevil | `xm1022`, `xm1023`, `xm1076`, `xm1078`, `xm1430` |
   | Infected peasants (the plague look on townsfolk) | `xm1115`-`xm1247` (any few, for the look) |

   Per family, best first:
   - a still in a neutral standing pose (arms slightly away from the body) from the front, back, left, right and
     three-quarter front, 1024 px tall or more, transparent or flat background;
   - else his original renders of the in-game frames at the size he rendered them (before the game's palette and
     scaling);
   - close-ups of faces, sigils, weapons and emblems where they matter (the Baa livery, the cult's symbols).
3. **The 48 character faces in HD.** The portrait renders at original size (at least the neutral face; the full
   expression set if he has it), and the paperdoll parts (body, hands, weapon arm) as separate full-size layers.
4. **Wave 2 monsters**, the same as item 2, whenever convenient. The list is in MODELS_3D.md.
5. **Optional, words only.** The base figures, outfits or packs he built each character from (names only). It helps us
   write briefs and pick base models. We do not need or want the 3D source files: they may contain third-party
   content that his permission cannot cover.

Not needed: title and menu screens, effect sprites, the sword-swing sprites, the droids.

## Message draft

> Hi Maestro, thank you again for letting us use your art in OpenYAMM, our open-source Might and Magic 6-8 engine.
> We are rebuilding the Rise of Baa monsters as 3D models and adding the character pack's faces, and your HD originals
> would make them far more faithful. In order of priority:
>
> 1. Which of Rise of Baa's monster sprite sets (xm1001-xm1432) and the kobold (kob632) are yours?
> 2. HD stills of the Baa cult, Baa soldiers, plague undead, goblins and demons (list attached): ideally front, back,
>    left, right and three-quarter views in a neutral standing pose, 1024 px tall or more, on a transparent or plain
>    background; otherwise your original renders at full size.
> 3. The 48 character portraits at original size, and the paperdoll parts as separate layers.
> 4. Later, the same for the other monster families.
>
> Renders are all we need; please do not send 3D source files. Credit: tell us how you would like to be credited
> and we will add it to the credits and the models' notes.

Attach the table of item 2. Before sending, check the credit line the user wants to offer (the game's credits file and
`assets_source` notes).

## When the art arrives

- Store it under `assets_source/hotn/maestro/<date>/` as delivered, with a `README.md` naming the sender, the date,
  the agreement and what each folder holds. Do not edit originals.
- Mark each family's provenance in MODELS_3D.md (a column or a note) and drop the provenance check for confirmed sets.
- Masters for a family are made from his stills; the in-game frames remain the reference for proportions and motion.
