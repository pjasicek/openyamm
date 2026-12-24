# Repair of the attacks, 2026-12-24: the lead's decisions after six reports

Goal: test versions the user can compare in the viewer. NO install, no `actors.yml` or `assets_*` change, no git writes. Work in your own project folder only; first copy `scripts/*.py`, `scripts/*.json` you will change and `work/clips.npz` + `work/frozen/clips.npz` (where they exist) to `work/before_attack_fix/`.
Read all three `report_*` of your character, then this file; this file wins. `../BRIEF.md`, `../BATCH2_NOTES.md` and your project's README stay binding (heavy jobs only through `../heavy3.sh`, one at a time; donor names not in tracked files; literal full paths when deleting, only your own new files; check scripts about a minute; independent parts side by side, within the caps).
Mesh, textures, far levels and shadows stay as installed: only animation data changes. The candidate is the INSTALLED GLB (`assets_source`, reduced levels) with new clips, not a rebuild from `export/`. Prove it: everything but the animations is byte for byte the same.

## Elven warrior mm7_m218
- **Chosen: the one-handed overarm lunge** (`report_elf_fighting.md`, draft `drafts/p3.py`, `drafts/one3b.png`): no change of grip, arms never cross, face and point visible from the front. The two-handed thrust (`drafts/trial_9.png`) needs the grip turned twice and bent wrists; it is only the fallback.
- Take from `report_elf_animator.md`: aim, load and drive along one line; clear coil of the trunk; the foot lands 2 to 4 frames before contact; hips still going forward at contact; hold of 3 frames; no march step (knee lower than now).
- Only the attack clip changes.
- Limits: shaft within 15 degrees of the victim in the aim and load, within 22 at contact, sideways at most 12 throughout; tip forward only from the drive to contact, peak at least 6.5 m/s, 85 % of it forward; reach at least 1.65 m, height .9 to 1.2 m, at most .15 m from the middle line; tip never below 3 cm; wrists 25 sideways, 40 at the blow; shoulder and armpit without a crease that catches the eye; no contact with leaves, stick, body.

## Mercenary mm8_m656
- **Chosen: the present donor with its true blade** (`report_mercenary_donors.md`, `drafts/mercenary/clips_proto.py.txt`). Hit, fidget and death use the same faulty reading: correct and look at them too; the fidget raises the blade upright before the face as on the sprite.
- On top: hips lead, the trunk does its turn with the blow and not after it, a real step (.25 to .30 m, feet not on one line), the free arm bent and pulled back instead of hanging out sideways, the low end short, the way back in front of him and not across the belly.
- **Walk, run, sprint, stand:** keep the legs' stride and the footprints; give the hips a small shift over the standing foot (2 to 3 cm) and turn against the chest (8 to 12 degrees in all), a slight forward lean, a sword arm that gives (10 to 20 cm fore and aft, blade still upright); the stand less like a toy soldier (weight on one leg, feet a little apart). The user dislikes head bobbing and swaying: both gait gates pass, and head movement not above the present values by more than a fifth. Death stays unless the blade needs it.
- Limits: at contact blade within 15 degrees sideways of the victim, tip at least 1.15 m ahead and .15 m from the middle line; edge within 20 degrees of its path from .43 to .63 s; tip speed at contact at least 9 m/s; left hand never more than .45 m out from .40 to 1.0 s; no level blade across the trunk from the front before contact or in the fidget; no joint above 40 degrees per frame.

## Both
- Measure with your own script and with `trace.py` (the elf's spear file is `mm7_m218_spear_opus.glb`). Existing gates pass (gait gates where gaits change, contacts, look limits at all corners, cloth). Clip seconds in the GLB equal the intended ones.
- Look yourself at EVERY frame of the changed clips from the front, side and three-quarter view at a size where hands can be judged, textured in the last round. At most three rounds, then name what is left.
- Output: `work/attack_fix/<model>.glb`, the proposed `impact` values, sheets `review/attack_fix/before_after_*.png` (front, side, three-quarter; installed above, new below, same times), and a short section in the project's README.
- Report in at most 25 lines: limits as a table (before, now, limit), what you saw, what is left, what was not checked.
