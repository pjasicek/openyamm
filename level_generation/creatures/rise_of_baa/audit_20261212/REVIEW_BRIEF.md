# Close-up audit review brief (2026-12-12)

You judge the close-up sheets of a few Rise of Baa families for faults a player would notice. The user found several
by eye in the composite viewer (a ring graft on the Fallen Angel's forearm, a cuff "graft" on the Prophet, a wrong
spear grip on the Troglodyte, a stray finger on the Coven Witch, a bent sword swing on the Wolf Raider, a bad head on
the Corrupted Elf) and asked for an audit of every model, so judge strictly.

## Inputs

- `INDEX.md` in this folder: your families' sections list every sheet per tier, the attack clip, its contact time and
  what each sheet shows. Read `INDEX_NOTES.md` first (capture caveats: culling was off, props added to audit copies,
  feet shots of footless families).
- The sheets: `<family>/<tier>_<kind>.jpg`; raw panels in `<family>/<tier>/raw/` when you need full size.
- Identity references: Maestro's frames in `../native/<xm id>/standing_views.png` (ids in each project's
  `references_hd/CODEX_BRIEF.md` or `TIERS.md`, or the family's row in `../HANDOFF.md`). Use them for what a part is
  meant to be (a bracer, a strap, a bare arm), not for fine colour.

## What counts

Look at every panel of every sheet of every tier. Report:

- **Mesh**: tears, holes, rings or cuffs where two meshes were joined (grafts), spikes, rods or flaps sticking out,
  stretched or collapsed faces, warped hands or fingers, extra or missing digits.
- **Texture**: seams, smears, flat untextured or stretched panels, paint on the wrong part (skin painted on armour,
  a bracer painted as skin), mismatched halves, face paint off the features (eyes below the sockets).
- **Hands and props**: a hand that does not close on its weapon at Standing, Walking or the Attack contact, a shaft
  passing through the palm or fingers, a prop held the wrong way (blade or spear point backwards), a prop floating.
- **Motion** (attack strip, motion sheet): a blade that bends or pivots at the wrist instead of swinging, limbs
  through the body, feet through the floor or floating, the Death or Dead pose breaking the mesh.
- **Head**: eyes, mouth, hair caps, ears, neck length or joins that look wrong.

Do not report: colour taste, the viewer's lighting, a prop missing in the viewer (see the notes), known accepted
departures in the family's README or TIERS.md (check before reporting).

## Output

For each family write `<family>/REVIEW.md` in this folder:

```
# <family> close-up review
| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
```

Severity: **blocker** (a player sees it at normal play distance), **visible** (noticeable when looking at the
monster), **minor** (close-up only). Likely cause: one of mesh, UV, paint, weights, clip, prop binding, head graft.
Fix: one line, concrete. If a family is clean, say so in one line.

Rules: read only, except your REVIEW.md files and work files in `<family>/review_work/`. Never run git, a game, a
capture or Blender. No heredocs into interpreters; absolute paths; scripts in files. End your reply with one line per
finding of severity blocker or visible: `<family> <tier>: <severity>: <what> (<cause>)`, and one line per clean
family.
