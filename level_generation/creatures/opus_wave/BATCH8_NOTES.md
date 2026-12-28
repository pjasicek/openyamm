# Eighth round (lead E), started 2026-12-26: Claude workers review and fix lead E's five

Characters: `mm7_m302`, `mm8_m632`, `mm7_m214`, `mm6_natf`, `mm7_7m452`. Projects `<model>_astra/` (`<P>`), continued in place after Codex has ended its running round. Lead: lead E.
The user, 26 December, passed on by lead F: "once codex finishes, claude to review all the work (including animations, mainly attack ones are problematic), texturing, modeling - and fix up everything it finds".

**[CLAUDE_TOUCHUP.md](CLAUDE_TOUCHUP.md) and [BATCH7_NOTES.md](BATCH7_NOTES.md) apply in full** (paint route, limits, comparison, stops, fix log), with these differences:

- Heavy jobs only through `opus_wave/lane_e.sh server|local <cap GB> <command...>`: at most three of lead E's at once, `local` for the game. Not `leadf_heavy.sh`. Waiting is normal, two leads share server and slots.
- Lead F's five projects are read-only for you, and so are lead E's other four.
- Lead E's acceptances are withdrawn. The outline against the sprite was corrected with care over several rounds: measure it again after every mesh change.
- STOP A for every character: written answers to the attack questions with films, all other clips looked through, any changed mesh in grey. STOP B: painted candidate. End your turn at each stop.
- Coverage of the women's clothing (`mm7_m214` vest, `mm6_natf` breast piece and hip piece) stays as it is in every frame of every clip.
- The lead collects the logs in lead E's section of `ASTRA_FIXES.md`.
- **After STOP B: [FINAL_REVIEW.md](FINAL_REVIEW.md)** (user, 26 December): three fresh reviewers per model, fixes, the same three again. **LOD1 to LOD3 and shadows are built only after that**, from the finished LOD0. So STOP B shows LOD0 only; spend nothing on far levels before.
- **Limb thickness** is checked from STOP A on: neck, upper arm, forearm, wrist, thigh, knee, calf, ankle against the sprite from front and side at equal height, in a table, within 10 %.
- **Texture bar, measured (user, 26 December, on the goblin: "VERY subpar texture quality compared to the others"):** the accepted `mm6_dwa1` and `mm6_natm` have a 2048 body atlas with 1,098 and 1,455 px/m (median) and 35 and 31 painted pictures. The goblin had 1024, 653 px/m and no painted picture at all; `mm7_m302` 1024 and 526, `mm8_m632` 1024 and 447. So for every one of the five: **body atlas 2048, head 1024, body density median at least 1,000 px/m, every surface from painted pictures (28 or more, one view each)**; computed patterns only for things that are really regular (weave, rings), never for skin, hide, leather, wood, metal or hair. Proof at STOP B: a table with these numbers beside `mm6_dwa1`, and the same crop at one metre beside `mm6_dwa1` for each material.
- **Limb table: measure against the native bitmap** (`review/lead_native/`), not against the enlarged or restored sprite; the two differ by up to 45 % on `mm7_m302`. Within 10 % of native, front and side; an exception needs the number and the anatomical reason.
- **Beard, hair and cloth obey gravity in Hit, Death and Dead** (`mm7_m302`, STOP A): nothing long stands out level while the body falls, and on the corpse it lies on the body.
- **The three final reviewers of lead E are Astra (Codex `gpt-6.3-astra`, xhigh), all three (user, 27 December: "make the 'fresh' reviewers be astra 6.3 xhigh").** Fixes stay with the Claude workers. Start: `leade_review.sh <model> <scope 1|2|3> <pass>`, three background commands at once; pass 2 and 3 resume the same sessions. This replaces "new Claude subagents" in FINAL_REVIEW.md for lead E only.
- **Reviewers of lead E start from [REVIEWER_BRIEF.md](REVIEWER_BRIEF.md)** (lead F's common brief) with `SET=leade` instead of `SET=leadf`, plus FINAL_REVIEW.md.
- Lead F's lesson from five first stops: skull shape, a neck like a column, ears, hands, and cloth that stands off the body remain weak after the attack is repaired. Check these in grey beside the sprite at equal size before any paint.
- **Feathers, fur and hair in the game mesh** (`mm6_natf`, `mm7_m214`, STOP A): no folded spikes, no row of equal teeth, no regular saw-tooth outline. Broad overlapping pieces of unequal length with the root hidden; the fine detail comes from the paint.
- **Coverage is never traded for a cleaner mesh:** a band or lining that is cut out is closed again, in the mesh and in every frame.
- **The limb table also holds lengths** (`mm7_m302`, STOP A2: arms 5 % of body height too long, inherited from the Codex rig): height of elbow, wrist, fingertips, knee and ankle against the native bitmap, tolerance 1.5 % of body height. Check it before the UVs.
