# Lead review of stages 2b and 3 (2026-12-19)

Do the paint and hem corrections below as **stage 3b**, then **stage 4** of `BRIEF.md` in the same round (runtime GLB, LODs, variants, in-game candidate runs and brightness), and
stop with `review/STAGE4_REPORT.md` (3b results at its top). No install.

## Accepted, keep it

- **Attack** (`s2b/strips/Attack_front.png`): sword over the head with a bent elbow, the chop down across, left arm out, the lunge. Matches `m406aa-af`.
- **Beard and face**: diagonal cheek line, moustache over the lip, round chin. The corrected head paint is calm, clean and the same man as 06 (`s3/portrait.png`). At 70 px he reads as a
  bearded soldier (`s3/small.png`).
- **Mail** on coif and shirt reads as rings at close range. **Tabard** cloth, grain, chevrons, split and the tier mask. Skin clean with one skin colour on face and arms.
  Helmet steel. UVs and Meshy (20 credits; no more Meshy needed for this round).

## Faults

1. **A cellular, lizard-skin pattern on all plate steel** (`s3/detail.png` knee and greave, sabatons; `s3/hands.png` gauntlet backs and vambraces; `s3/tiers.png` legs). Plate is forged and
   polished: broad smooth reflections, a light rolled edge on every rim, darker areas near the gaps, a few fine scratches and soft wear. No cells, scales or hammered dimples.
   Keep the helmet's look as the reference: it is right.
   - **Gate:** on greave, cuisse, vambrace and sabaton charts the base colour's fine-scale energy (pixel minus 4-neighbour mean, 2K) is at most 1.5× the helmet dome's; the normal map's
     high-frequency energy on plates is at most the helmet's. Close-ups before and after at the same camera.
2. **The glove leather has the same cell pattern** (`s3/hands.png` palms). Smooth dark brown leather with soft creases at the finger joints and the palm. The white caps at the fingertips
   should be the tip plates' steel, not white paint. Gate as 1, against the belt leather.
3. **The knee cops are flat saturated yellow** (`s3/tiers.png`, `s3/detail.png`): they read as plastic. They are gilded brass. Use broad reflections, a darker brass in the hollows and
   rim, a light edge on the rim, and the side wings and studs in the same metal. Paint saturation 0.70-0.78, hue 36-42°. Keep metallic 0, with the gold in the base colour. The helmet rivets
   share the same brass: slightly less saturated than now.
4. **The tabard hem is cut into a regular sawtooth** (`s3/tiers.png` front and back, `s3/detail.png` knee). It reads as a costume. The hem is a hemmed linen edge: smooth along the
   flutes, rising and falling with them, at most a few small irregular frays. Move only the hem vertices; the topology and frozen UVs stay. Keep the lining and thickness.
   - **Gate:** along each panel's hem, no tooth of more than 6 mm between neighbouring hem vertices away from the flute curve. The panel gates of stage 2 still hold in all clips, and
     Death and Dead stay clean.
5. **Tier colours: the game decides.** The C (409) half reads pink-salmon in the studio and B (74) reads light royal blue. Check each tier against its palette's tabard entries and the old
   model's game shot (`review/ingame/before/01-close.png`: red 158/84/90, blue 64/81/144, green 69/86/75). Then set them in the game (stage 4 below). The red must read as a red, not as pink.

## Stage 4 notes for this model

- **Far levels:** follow `BRIEF.md` stage 4. Try three counts per level at 450, 180 and 72 px in seven poses (Standing, the Attack wind-up and blow, Walking, Hit, Dead), and cut the face
  separately. The mail turns to an even area-averaged tone at LOD2 and LOD3; no speckles. The sword fist stays closed at every level.
- **In-game candidate runs, without installing:** adapt `mm7_m352_astra/review/inputs/test_candidate.sh` and `lead_ingame_candidate.py` into `<P>/review/inputs/` (cook into
  `output/mm7_m406_candidate/`, ids 403,404,405, the sword attached through the binding, a private copy of the binding). Run close, LOD1-3, fight and look. Then measure with
  `python3 <P>/review/inputs/luma.py <run>`: it reads `<P>/review/ingame/<run>/01-close.png` at the camera of `before`.
- **Brightness targets in the game** (Rec.709 Y, saturation) at that camera:
  - tabard dye: red Y 95-110, sat 0.50-0.62; blue Y 78-92, sat 0.50-0.60; green Y 78-92, sat 0.30-0.40;
  - white half Y 145-165, saturation at most 0.12;
  - arm skin Y 95-110, sat 0.38-0.46, hue 18-23°; face Y 85-105;
  - helmet Y 110-130 with sd 10-20; greaves Y 100-120 (the old ones were 80, too dark); knee gold sat 0.62-0.72.

  Report each row: the old value, yours, and the target.
- **Binding the lead will set** (say if any value must differ): Attack impact 0.75 s; look 45° yaw, 25° up, 18° down; strides from your gait gate. The clip list, names and `Sword` node
  stay as installed. Report every clip's duration.
- Viewer with the sword on its joint, checked with `claude_shared/check_viewer.mjs`; `NOTES.md`; reimport parity; floor audit.
