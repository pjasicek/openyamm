# mm6_min1, MM6 minotaur with axe: messages of the lead

## Task (2026-12-28, lead J)

Brief: `astra_prompts/mm6/D05_mm6_min1.md`. Project: `mm6_min1_opus/`. `../LEADJ_NOTES.md` is binding.
I looked at the native bitmaps enlarged (`review/lead_native/`), the masters and films of the installed model (`review/lead_old/`). Where this task contradicts the brief or the masters, this task wins.

**First stop: STOP 0, before you model the body.** `mm8_m488` goes to STOP A first of the minotaurs. Until I tell you its results, do: reading, measuring the sprite (limb table with target numbers), the **axe** as a finished grey model, the rig plan, and the **attack audition** of at least three donors on a proxy of this body (the installed body is fine as proxy). Then report and end your turn.

**What the user said, binding, word for word:**
- "accepted, attack should be 2x faster, death should be 2x faster": installed since then Attack .979 s, Death 1.2 s. Yours are not slower than that.
- "sync cast animation with attack animation (copy attack animation into cast animation)": `Cast` is the same motion as `Attack`, frame for frame.

**Must get visibly better than the installed model:** (a) the head: today a long narrow snout like a dog or horse, sprite: broad heavy bull's head; (b) gold, gems and lattice: modelled and gleaming, not printed; (c) fur in relief against bare skin; (d) the arms and hands on the axe: installed wrists and elbows bend badly in the wind-up; (e) the loincloth of long hair points instead of a cut paper skirt.

1. **THE BRIEF IS WRONG ABOUT THE LEGS, and so are the masters.** He has **human legs without hocks and without hooves**: wide, muscular, bare, pale tan skin, **brown leather shoes** and gold-and-dark **lattice greaves** with gold rims from below the knee to the ankle. The masters give him brown fur legs and cloven hooves: wrong.
2. **Colour of the body** (`stand.png`): head, shoulders, chest, back and upper arms dark brown short fur in relief, coarser on shoulders and chest; it fades into **bare tan skin** on belly, forearms, hands and legs. The transition is soft, with thinning hair. Muscles are big and clear.
3. **Head** (`head.png`): broad skull, heavy brow, **glowing orange-red slanted eyes**, large **black wet muzzle**, large gold ring in the nose, open mouth with teeth. Ears brown outside, tan inside. Dark shaggy mane from the crown down the back to a point between the shoulder blades, in thick strands.
4. **Horns** black-grey: out to the side, then forward, thin tips turned up; an S when seen from the front, long and forward in profile. The masters' horns are pale and stand upright: wrong.
5. **Gold:** wide collar around the neck, bands around the upper arms, bracers and greaves of woven lattice over dark ground, belt with a large buckle; blue and tan segments and round blue gems. Real gold with metal map, edges with thickness. The lattice is modelled or at least has true relief.
6. **Loincloth** in the tier colour (blue, gold-yellow, red): long jagged points of hair in front, a longer dark part behind. Thick, layered, own joints.
7. **Axe:** huge double crescent, silver, **reddish engraved panels**, blue gem, spear point on top, brown wrapped haft with gold and blue ferrules and a pommel. New file `mm6_min1_axe` in the same frame and node (`Axe`, `Socket_Axe_Head`), only if better than today's.
8. **Both hands on the haft:** right hand near the head, left near the butt, carried diagonally across the body. In every clip except where the sprite lets go. Fingers and thumb touch the haft, no gap, no wrist beyond 45°.
9. **Attack** (`attack.png`; the sprite has only the front view): both hands lift the axe over his **right shoulder**, the left foot steps, then a wide cut in front of him from right to left at chest height, blade edge first, and through. The right hand may slide along the haft. Hit near .50 s, whole clip at most about 1.0 s.
   The horns are in the way of any wind-up behind the head: plan the path past them. Donors: `lomm/ORC` WAttack1 and others, `lomm/WARRIOR` Wattack_Melee1, two-handed axe clips of the RPG set (`2HandAxeAttack1` is the installed one's origin: repair it only if it wins).
   As `Cast` the axe head sends the spell (tier B Lightning Bolt, tier C Finger of Death) from the socket `axe_head`: it must be in front of him, not behind his back, at the impact.
10. **Hit:** head turns to his left, mouth open, axe stays in both hands. **Death:** falls on his back holding the axe, knees up, ends flat; 1.2 s, readable at once, not a jerk; the axe does not go through belly or horns. **Walk:** heavy and wide, axe across the body.
11. **Contract:** ids 580 to 582; scale 100.92261513; clips `Standing Walking Attack Hit Death Dead Fidget Run2 Sprint Cast` (and `Running` if the row or a test needs it); Attack and Cast .979 s with impact .537 / .536; strides 1.678 / 3.0383 / 3.7452; look 35/20; variants `min1_a/b/c`; mesh `Minotaur`; sparkles on the cast. Regression case `mm6_minotaur_actor_model_tiers_follow_sprite_scales`.
