# OpenYAMM 3.6: release notes (draft, lane R36)

Everything since v3.5 (2026-11-26): the 20 Hesper release commits already on `main` (`a5a977b0d3..fc4eef1cd0`) and
the 16 commits of this split. Format as in `packaging/RELEASE.md` "Making a release" and the GitHub release of 3.5:
one change per `- ` line, groups headed `World:`, blank lines between groups.

## Tag message (`git tag -a v3.6 -F notes.txt`): 1,446 characters of the 1,500 allowed

```
Hesper:
- A new world: Hesper, the Kreegan hive planet. Finish the MM6, MM7 or MM8 story and Town Portal's Web of Worlds takes you there.
- Two outdoor regions and fourteen dungeons, Kreegan gear, implants, energy shields and Ward Hearts.
- The Lantern, an Ancient construct, follows you and speaks about sixty voiced lines.
- Dungeon doors show on the minimap and the map.

Xeen:
- Fixes from a player's fifth pin archive: Darkside doors, stairs, walls and props in every town and dungeon.
- Town houses have one door; Sandcaster's mirror tells you what it needs, its stalls sell what their names say.
- A mermaid statue and bronze Gorgons.

MAW:
- MM9's artifact, relic and set weapons deal MAW damage and keep their effects.
- The Emerald of Power never makes an item weaker.
- Saving is free on maps with nothing to clear; Master Spirit Lash reaches farther than Expert.
- Xeen: a Shaman or Sekhem can take Leafpoint's Light path.

All worlds:
- Co-op: monsters stay on one player, quest items no longer double, MM9 guests can talk and train, broken walls show for everyone, no stun-lock under MAW.
- Monsters no longer stick at torches or walk through trees; big monsters climb stairs.
- Rivers reflect properly.
- Right-clicking the paper doll shows the item under the pointer.
- The OpenYAMM Guide: one site for every world.

MM6:
- Castle Alamos asks for its password again.

MM9:
- Training Hall: the beams push you off the poles again.
```

The GitHub release body is the same text followed by the "How to play" section of 3.5's release (unchanged; check
the download sizes, which grow with Hesper: lane HR's local full packs were about 11 GB desktop and 6.5 GB Android,
against 3.5's 10.5 GB and 6.1 GB).

## The longer list (for the guide's news or a forum post; not the tag)

Hesper (new world):
- Hesper, the Kreegan hive planet: once the party has finished the MM6, MM7 or MM8 campaign, Town Portal opens the Web
  of Worlds, a star chart that takes it there and back.
- Two outdoor regions, Kreegfall and Vharakesh, and fourteen dungeons, ending in the Brood Throne and the Hive Queen.
- The Lantern, an Ancient seeker AI, joins as a follower, gives Directives that pay at once, and speaks: a line on the
  first landing, on each dungeon's first visit, on every Directive and named boss, on leaving and coming back.
- Kreegan weapons and armour, implants in six evolving sockets, energy shields with meters, Ward Hearts linked to the
  bosses they protect, the Blaster Cannon.
- Dungeon doors appear on the minimap and the journal map once you have seen them.

Xeen:
- A player's fifth pin archive (62 pins on the Darkside): every outdoor map and 59 dungeons rebuilt; door leaves sit in
  their frames, Yes/No buttons for every yes-or-no question, stairs and ceilings fixed.
- Town houses have a single door; Sandcaster's east gate opens the right way; Castle Kalindra's gate has its
  portcullis.
- Sandcaster's Magic Mirror says whether it is asleep or awake and what it needs; the stalls sell what their signs say.
- A mermaid statue and bronze Gorgons among the Minotaurs.

MAW:
- MM9's artifact, relic and set weapons (Black's Heart, Everstrike and the rest) deal MAW damage and keep their own
  effects.
- The Emerald of Power never turns an item into a weaker one, and only into an item of the world it is used in.
- Saving costs no food on a map with no monsters to clear (towns, halls).
- Master Spirit Lash reaches half as far again as Expert.
- In Xeen a Shaman or Sekhem counts as a druid for Leafpoint's Light path.

All worlds:
- Co-op: a monster hurt by two players keeps fighting one of them instead of running between them; quest items no
  longer double when someone joins again; in MM9 joined players can talk to every person, train skills and read every
  page; broken walls and opened passages show for everyone; a joined player's recovery shows in the solo HUD and MAW no
  longer stun-locks them.
- Monsters no longer get stuck between a wall and a torch or sconce, no longer walk through trees and statues, no
  longer spawn inside props outdoors, and large monsters climb steep stairs.
- Rivers and water at other heights reflect properly; under the Enhanced sky unreflected water shows the sky.
- Right-clicking an item on the paper doll shows that item; the Use key no longer opens hidden doors; area spells
  indoors also reach rooms you have not entered.
- The OpenYAMM Guide, https://jasicek.net/openyamm/guide/, is one site for MM6, MM7, MM8, MM9, Xeen, Hesper and MAW;
  the old guide addresses lead there.

MM6:
- Castle Alamos: the password plate asks for the password even after the trees are read.
- Silver Helm Outpost's key chest and the Temple of the Moon's altar keep their own state.

MM9:
- Training Hall: the moving beams push you off the poles into the water again.

Not in these notes: the language packs were not updated for the new texts (the templates are; `tools/l10n.py update`
and translations would be a separate step), so Hesper's and the new Xeen and co-op lines show in English.
