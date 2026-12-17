# The Barbarian's solo page: review captures (2026-12-11)

The review material for the Barbarian's two solo-only Fury abilities, Terrify (spell 161, Novice) and Whirlwind (162,
Master). The spec is in [ADVANCED_CLASSES_IMPLEMENTATION.md](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md),
section "The Barbarian's solo page", and the rules are summarised in
[CLASSES.md](../../../devdocs/hotn/CLASSES.md), section "Where talents are active". The Progress entry "Barbarian solo
page" in that plan lists what was built.

## Contents

- `viewer.html`: the review page. It has a resolution switch, every capture, the previews and both sounds. It is
  published as a private Artifact; the link is in the plan's Progress entry.
- `captures/`: in-game captures at 1920x1080 and 1440x1080, slowed to a time scale of 0.15. A name ends in game
  hundredths of a second after its cue.
  - `01_fury_page`: the spellbook's Fury page in a MAW solo run.
  - `02_terrify_*`: the roar among four soldiers.
  - `03_terrify_ring_outside_*`: the ring alone, seen by a MAW party.
  - `04_whirlwind_*`: the spins in first person.
  - `05_whirlwind_swirl_outside_*`: one spin's swirl, seen from outside.
  - `first_person/`: the view-model work's frames of one spin for each kit (copied from
    `level_generation/props/items_claude/whirlwind_20261211/captures/`).
- `previews/`: copies of the earlier previews.
  - `art_*`: the page art (`level_generation/ui/fury_runes_pages_20261211`).
  - `fx_*`: the effects (`level_generation/ui/advanced_classes_effects_20261211`).
  - `spin_*`: the spin clip sheets (`level_generation/props/items_claude/whirlwind_20261211`).
- `web/`: JPEG copies of `captures/` and `previews/` (`scripts/web.sh`). The published page shows these; the PNGs
  are the record.
- `audio/`: the installed sounds. `fury_terrify_cast.wav` is 47210, `fury_whirlwind_spin.wav` is 47211. Both are
  ElevenLabs takes from `level_generation/sounds/advanced_classes_20261211`.

## Rebuilding

Run these from a private copy of the game binary (`BSP_BIN`):

```bash
bash scripts/capture/captures.sh fixtures
bash scripts/capture/captures.sh 1920x1080 page terrify whirlwind looks
bash scripts/capture/captures.sh 1440x1080 page terrify whirlwind looks
bash scripts/gather.sh
bash scripts/web.sh
python3 -I scripts/make_viewer.py
```

- The fixtures are on oute3 before New Sorpigal's gate, with an immortal Chieftain at Grandmaster Fury holding two
  Footman's Axes.
  - `solo_barbarian.oysav` is a MAW solo run.
  - `party_barbarian.oysav` is a MAW party. It has no first-person arms, which is why the looks are filmed from it.
- The tours cast through the debug console (`projectile cast 161` and `162`, after `classbar set 1 100`).
- The outside looks are spawned with `effect spawn`: the ring at scale 2, where a cast scales it to its radius over the
  authored 512.
