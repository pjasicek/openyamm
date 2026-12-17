# The Jarl's Thunder Bolt: review captures (2026-12-11)

Thunder Bolt replaces Fire Rune on the Jarl's Runes page ([plan](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md),
"The Jarl's Runes page: Thunder Bolt replaces Fire Rune"; Progress entry "Jarl Thunder Bolt"). The page is now 158
Thunder Rune (Novice), 159 Thunder Bolt (Expert) and 160 Thunderclap (Master). This folder also holds the review of
the supplied sounds for Frenzy and Whirlwind, which were installed in the same pass.

- `viewer.html`: the review page. It has a resolution switch, every capture, the previews and the sounds. It is
  published as a private Artifact together with `web/` and `audio/`.
- `captures/`: in-game captures at 1920x1080 and 1440x1080, slowed to a time scale of 0.15. A name ends in game
  hundredths of a second after its cue.
  - `01_runes_page`: the spellbook's Runes page (a Warlord at Grandmaster Runes in a MAW solo run).
  - `02_bolt`: Thunder Bolt thrown in first person at a held soldier 900 ahead.
  - `03_side`: the same projectile fired across the view (`projectile spell 159`, HUD off) at a soldier 900 away.
- `previews/`: the Runes page art (`level_generation/ui/fury_runes_pages_20261211/`), the hammer projectile's renders
  (`level_generation/props/projectiles_claude/review/hammer/`) and the supplied sounds' spectra
  (`level_generation/sounds/advanced_classes_20261211/review/supplied_spectra.png`).
- `audio/`: the installed sounds: 47204 launch, 47207 impact, 47203 Frenzy, 47211 the Whirlwind loop, and
  `whirlwind_loop_x6.wav`, six passes of the loop back to back so the seam can be heard as the game plays it.
- `web/`: JPEG copies of `captures/` and `previews/` (`scripts/web.sh`). The published page shows these; the PNGs
  are the record.

Rebuild, from this folder, with a private copy of the game binary in `TB_BIN`:

```
bash scripts/capture/captures.sh fixtures
bash scripts/capture/captures.sh 1920x1080 page bolt side
bash scripts/capture/captures.sh 1440x1080 page bolt side
bash scripts/gather.sh
bash scripts/web.sh
python3 -I scripts/make_viewer.py
```
