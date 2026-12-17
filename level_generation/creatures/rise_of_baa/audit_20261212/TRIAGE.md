# Close-up audit triage (2026-12-12)

Seven reviewers judged every sheet (one `REVIEW.md` per family). This file assigns their blocker and visible findings
to fix lanes by cause. Minor findings stay in the REVIEW.md files; a lane fixes one on the way only when it is in a
part it already rebuilds. Each lane marks its rows in the family's REVIEW.md as `fixed (<lane>, <version>)`,
`accepted (<reason>)` or `left (<reason>)`.

Not in scope here: the archpriest (neck lane), the Fallen Angel and Prophet forearms (forearm lane), the Wolf Raider,
Troglodyte, Coven Witch, Witch of Baa and Succubus (animation lane), the Corrupted Elf head (elf lane), and the 18 T2R
families. Faults inherited from installed MM6-MM8 base clips (crusader and brute goblin dead poses also show on the
MM6 Knight and MM7 Goblin) are fixed for the RoB model only; the bases are noted in the lane report, not touched.

## Lane F1: hands and held props (clips, fist solves, prop sockets)

- swordsman A/B (blocker): right hand opens flat at the Attack contact, sword under the palm, swinging round it.
- outlaw A/B/C: both hands half-open on the daggers at contact (only thumbs fitted).
- soldier A: left hand off the spear through the whole AttackThrust; soldier B/C: glaive through the helmet at the
  wind-up (0.119 s).
- druid A/B/C: right hand open hook, left fingers half curled, shaft through the fingers at contact.
- devotee A: staff over the fingers at contact.
- brute_goblin A/B: loose hook fist (116-159 deg wrap, haft 3.6 cm off the palm); one tighter fist solve for all clips.
- plate_woman_n A/B/C: sword hand open at Walking mid.
- gorgon A/B/C: bowstring through the heel of the left hand at contact; move the Bow socket ~1 cm clear and add a
  string-to-hand clearance check to grip_audit_gate.py.
- wraith A/B/C: blade through the head and sleeve spike at the wind-up (0.643 s).

## Lane F2: death and dead poses

- servant A (blocker): staff half through the floor in Death end and Dead.
- crossbowman B (blocker): kite shield floats above the corpse; A/B/C crossbow held up in the air.
- devil A/B/C and magog A/B/C: torso held 0.3 m off the floor.
- imp A: on its back with both arms straight up (Maestro: face-down flat).
- horned_demon A/B/C: tail raised at Death end, flat in Dead (pops).
- crimson_lord A: legs float and leave the coat skirt in Death/Dead.
- crusader A: legs float 12-18 cm; brute_goblin A/B: corpse rests on its topknot, torso 11 cm, pelvis 21 cm up.
- dwarf A/B (C milder): weapon stays raised 0.5 m in Death end and Dead.
- devotee A: staff raised and skirt open (hollow shows); wraith A/B/C: robe open with the hollow up.
- bear: legs rigid in the air and stretched groin streaks.
Rule: every corpse lies on the floor (no part below it, torso within a few cm), props come to rest on the floor or
fall with the hand; Death end and Dead agree (no pop).

## Lane F3: grafted hands, wrists and forearms (mesh, weights)

- executioner A/B/C (blocker): forearms broken in two (open shell at the elbow, gap, floating bracer stub, flap).
- devil A/B/C: torn ring at both wrists where the hands were grafted; magog inherits it (and opens into holes on the
  right forearm): fix the devil, carry to the magog.
- horned_demon A/B/C: bracers torn, notches and holes in the lower half, loose top flap; pinched elbow.
- winged_priest A/B/C: swapped left hand's wrist does not meet the cuff (torn flaps).
- plate_woman_n A/B/C: sword hand breaks into shards at the wrist, cuff flap and gap.
- bear: hard ring at both front wrists; see-through holes at the right hind heel with a claw spike; dark blotch on the
  right upper foreleg in the attack and walk (weights).
- archdevil A: forearm chain rings open C-shapes standing off the arm.
Coordinate with the forearm lane (Fallen Angel, Prophet): reuse its method; its "sweep of all R/V models" is replaced
by this list.

## Lane F4: leftover base parts and missing parts (mesh)

- water_spirit A/B/C: rods behind the elbows, snake heads on the chest, collar and wrist bracelets painted as skin,
  skull holes where the hair was cut (A/B), tail ending in an open tube with the old rattle ring and the fluke beside
  it, C's fluke a flat board; both hands warped (left fingers twisted, right palm melted into the belly).
- eye A/B/C: flat star-edged caps where the stalks were removed (A); tentacle roots as flat-topped prisms.
- blooddrinker A: original shoulder fins as flat beige panels.
- recruit A/B/C: two loose hair strands across the face; A/C sleeve lacing on bare-skin arms.
- swordsman A: ears through the mail coif.
- soldier A/B/C: torn coif round the face opening.
- dwarf C (blocker): helmet top spike shows on the white-hair dome.
- plate_woman_n: hair strip in front of the throat (A/B), torn hairline (B), shards at the back of the neck and pale
  collar spikes (C), face reads as a flat mask with hard hair-sheet edges (A/B).
- spider B/C: widow waist stretched into a flat grey stalk with sawtooth edges.
- manticore A/B: whisker pieces as a rod across the face (paint them as whiskers or remove the pieces).
- wraith C: crown only a faint band (Maestro has spikes); winged_priest C: planned tall gold headdress missing.

## Lane F5: paint (region masks, ramps, UV gutters)

Blockers first: crimson_lord A hands (black/white blocks; Maestro plain pale grey), plate_woman_n C red mail patch on
the groin (reference gold mail).
Then: crimson_lord A face split at the upper lip and white gutter cracks on forehead/cheek; plate_woman_n B lower
hair beige (grey) and back seam, C thigh sawtooth; dwarf C brim as skin, horn sockets olive plates, red bleeding onto
skin; dwarf B finger lines; dwarf A bead band; executioner C calf red, jaw/nape band; troll C hair crest brown
(black), A nose tip cream; ancient_vampire A robe blotches; devil C red seam lines; magog horn-base flaps and horn
seams; horned_demon armour patch on the bare upper arm; archdevil mane slab, chain rings' skin blotches; druid A
necklace as skin, B leaf paint on lips and nails; devotee A collar triangle, face/temple cracks, forearm tone step;
winged_priest B black sleeve paint on the hands; swordsman A/B tabard slit smears, B visor trim and tabard smudges;
outlaw B hood blotches and lining sawtooth; soldier C hand blotches, A/B/C sleeve cuffs, A/B sash; crossbowman C back
blotch and mail-pad edge, A/B/C skirt blotches, B belt smear; recruit A/B/C sheath, B chest smear; brute_goblin A
bracer leather on the hands, B tusks skin-coloured; manticore C doubled eyes; water_spirit C sash, A/C fluke
whitening; crusader A hip plates; plate_woman A chin band (not installed: skip).
