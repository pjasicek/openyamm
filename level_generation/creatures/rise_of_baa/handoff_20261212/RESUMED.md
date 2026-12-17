# Rise of Baa models after the 3.16 release

The [December 12 stop notes](README.md) describe the release cutoff. The [ledger](../LEDGER.md)
records the subsequent changes.

## Models

As of 13 December 2026 all 18 repaints are installed for desktop and Android. The
[installed inventory](installed.tsv) lists all 94 models and attachments, with SHA-256 hashes
for source, runtime and cook settings. The triangle totals follow the source mesh order and
include hidden variants and shadow meshes. They do not measure the cost of a single visible tier.

| Repaint group | Families |
|---|---|
| B1 | Titan, Corrupted Angel, Monk, Ghoul, Harpy, Storm Elemental, Djinn |
| B2 | Rat, Bat, Griffin, Roc, Hydra, Serpentfly |
| B3 | Drake, Zombie, Earth Elemental, Dragon, Skeleton |

## Other changes

- The [close-up audit](../audit_20261212/TRIAGE.md) covers 29 active families. Of the 103 blocker
  and visible findings, 99 are marked fixed, including all seven blockers. Four were accepted after
  checks on Druid grips, the Soldier's attack and Water Spirit lighting. Minor observations remain
  in the family REVIEW.md files. The superseded Plate Woman review is excluded.
- The Corrupted Elf has new face paints on the fitted heads. The Wolf Raider retains the revised
  swing and passes the grip check. The Troglodyte and Witch also passed their held-frame checks.
- The four Summoner pets retain their release fixes. The Bear has additional wrist and heel repairs,
  and the Archdevil’s chest now rests 2.38 cm above the floor instead of 45 cm.
- The Prophet’s LOD3 cuff had folded through itself during motion. The repaired colour and shadow
  meshes stayed convex over 1,378 sampled poses each.
- Magog retains its shared Devil paint with its own colour treatment. The Dire Wolf Yearling uses the
  existing wolf. The superseded Plate Woman retexture stays hidden.

## Review and validation

All 94 model paths in the draft bindings match the inventory. Winding passed on all 94 sources and
94 runtime copies. All 75 normal-mapped models have cook settings. The source and output checks
matched 2,080 distinct texture files per platform against the cook receipts. The repository-wide
verifier reported 3,493 models and 14,847 textures per profile with zero problems.
The final composite check loaded all 59 visible families without a console error. The active
actor check covered 1,382 descriptors on 420 models with zero refusals.

The [composite viewer](../viewer/index.html) loads the individual family viewers. Run
`python3 level_generation/creatures/claude_shared/serve_review.py 8912` at the repository root and
open `http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/`. The close-up sheets
and numeric comparisons live in each project and under [the audit directory](../audit_20261212/).

The [gameplay scenario](../../../../devdocs/hotn/RISE_OF_BAA.md) now activates
[263 bindings](../../../../assets_dev/engine/layers/rise_of_baa/actors.yml). The draft records the original
art handoff. After binding validation on 13 December, the inventory above was refreshed for nine repaired
models. The Fallen Angel's Death and the Ghoul, Zombie and Plague Zombie Rise clips now have strictly
increasing timestamps. The Corrupted Elf, Crossbowman, Dwarf, Outlaw and Troglodyte cast from their colour
LODs so tier-specific masks hide the same parts in the shadow. See
[variant_shadows.py](../scripts/variant_shadows.py). Validate the active roster with
`tools/heavy.sh 6 build/game/openyamm --headless-validate-actor-models --scenario rise_of_baa --all-worlds`.

The shared animation checks still flag inherited motion, contacts and reduced geometry. Family
notes compare them to the previous model. A passed cook or a working viewer does not imply a
clean animation report. In the grip results, count held samples up to a deliberate release. For
example, the Troglodyte drops its prop 7/30 s into either death clip.

## Remaining visual issues

- The Wraith robe still shows an opening from some angles. Plate Woman B has a sharp inner wrist
  edge and small slivers in palm close-ups. The Bear retains a crease under its shoulder. A few
  skin vertices touch a ring on the Archdevil in some poses.
- The Soldier's scripted B/C Attack2 has a brief coif overlap around 0.22 s. Normal Attack clears it.
  The Water Spirit can dip 8 mm into the ground. The Winged Priest has higher arm stretch on distant
  shadow meshes during Death and Dead.
- The Horned Demon has additional distant-mesh warnings. The Roc has a 6.5% outline difference at
  LOD2 and the Griffin retains a few small amber flecks. See the project READMEs for the comparisons.
- The Spider Widow still has 45 triangles that sample outside their texture charts at LOD1.

## Costs

The updated allocation in the lane handoffs was 650 Meshy credits for repaints. The total is
600 (340 for B1, 130 each for B2 and B3). The separate Elf allocation used 30 of 40. The
post-release session spent 250 of the repaint credits, included in the 600 above. No further
paid work is queued.
