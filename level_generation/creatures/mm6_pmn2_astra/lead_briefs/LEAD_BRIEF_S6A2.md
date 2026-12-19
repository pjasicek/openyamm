# Round 6a, change of sources: MM9 donors (the user asked for them)

Everything in `LEAD_BRIEF_S6A.md` still holds (contract, gates, deliverables). I looked at your first pass (`work/s6a/*6.png`): your
retarget, foot and contact pipeline works, keep it. The strike and the cast are still too small next to MM9's hand-animated clips.

Look at `review/mm9_donors/strikes.png`, `casts.png`, `deaths.png`, `walks_hits.png` (front and side, 8 even frames each;
`strength.txt` = same measurement as before; made by `review/inputs/mm9_donor_strips.py`). Sources, read only:
`/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm9/models/mm9_<name>.glb` (30 fps, skeleton `Bip01 *` on most; check the Lich King's
own names).

| Clip | First choice | Second | What must survive |
|---|---|---|---|
| Attack | `lichking` AttackMelee (1.0 s, carries a staff) | `guard` AttackMelee (two-handed halberd) | staff whipped back over the head with both hands, long stride stance, whole trunk thrown forward and down |
| Cast | `lichking` ResurrectSpell (2.0 s): deep lunge, staff thrust out and up at the enemy | `evilsorcerer` AttackRanged: both arms flung up, then everything thrown forward out of bent knees | a gather, then a lunge with the staff head leading to the enemy; trim the long hold; mix the sorcerer's gather into the Lich King's thrust if that is stronger |
| Death | `dookmilitia` Death (1.3 s, shoulder twist 62°, keeps the weapon in hand) | `clansoldier` Death, `evilsorcerer` Death2 | fold at the blow, thrown back and round, lands on one side, arms last |
| Hit | `dookmilitia` Hit2 | `lich` Hit, `evilsorcerer` Hit | trunk snapped back and sideways, free arm flung out |
| Walking | `guard` Walking (41°) | your best library walk | heel strike, hip and chest counter-turn, free arm swing |
| Jog, Running | `guard` Running (57°, 0.5 s) | your best library run | lean, push-off, drive |

- Compare first and second choice and your current pass on the mage itself, then keep the one that reads strongest at 4–6 m. If
  yours wins, say why. Do not average sources into something mild, and do not shrink amplitude for a contact: at least 85 % of the
  donor's trunk travel and shoulder twist must remain (scaled by leg length).
- Both hands may hold the staff in Attack; in Standing the left hand is free, so let it reach the shaft during the wind-up and release
  it in the recovery. The staff stays in the right hand in every clip but the end of Death.
- The impact belongs where the staff head first points at the enemy at chest to waist height (Attack: on the way down, not at the floor).
- Your Death sits down with the legs spread like a split around frames 38–47; avoid that.
- The mantle balloons in your Cast around frames 24–41 (side view): the shoulder cloth must stay on the shoulders.
