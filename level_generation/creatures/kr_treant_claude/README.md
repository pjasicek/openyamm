# kr_treant_claude: the Treant (Kore lane C, line C-25)

A copy of MM7's Treant (`mm7_m479.glb`, "Treant A", x 1.0) as Kore's own file, with Kore's skins from `kr_shared/palette.yml` (family `treants`). Rows 12240 to 12242 (Blossom Treant, Old Blossom Treant, Crown Blossom Treant; 90 x 420; B x 1.15, C x 1.3) and 12410 to 12412 (Russet Treant, Old, Crown; 100 x 480; base x 1.15, B x 1.1, C x 1.2). Rooted: Standing, Attack, Hit, Death and Dead (the file has a Dead clip too).

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm7/models/mm7_m479.glb`, sha256 `639346443633ad48`, 14,924,208 bytes, modified 2026-11-12T15:15:01, copied 2026-12-05T19:22:29. Rework ledger: not on the list.

Clips: Attack 1.1333 s, Dead 1 s, Death 0.9 s, Hit 0.4333 s, Standing 4 s.
Skins: none. Nodes: 32 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, no credits)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`, then the mask work, `reskin.py`, winding,
`kr_shared/copy_binding.py` (the source descriptor's binding: clips, events and the mouth socket kept) and the skin
preview `work/skins.png`. The source has no skins and no mask, and its paint is bare bark: no leaves or blossom (the
only pale texels are its teeth). `new_mask.py` adds a working skin `src` with an empty mask; `add_region.py` makes
channel 0 the outer crown twigs, chosen by place (`scripts/crown_region.json`: bark texels of triangles with y > 2.3
and |x| or |z| > 0.7, mesh space; the trunk and its spike stay inside), and channel 1 the rest of the bark
(`scripts/bark_region.json`). `reskin.py` maps blossom = 0, bark = 1; the teeth and green eyes keep the source paint.
Mask view: `work/source_mask.png`. Skins `kr_treant_a/_b/_c` (white, pink, deeper pink crown; bark light to dark) and
`kr_treant_russet_a/_b/_c` (russet, darker russet, gold crown). The blossom is the crown's own bark recoloured, so it
reads as coloured branches, not as blossom or leaves; a rigid blossom crown on the branch bones (lanes/C.md 6.3 step 4,
credits) would be the real thing.

Binding: "Treant A" x 1.0 (288.5) for KR Treant A/B/C; KR Treant II A/B/C carry the Russet family's base x 1.15
(331.775) in the row (`=<skin>*1.15`), because the build multiplies each binding by its row's `size` only, never by
`body.scale_x`. The tier sizes are monsters.yml's and are not repeated here. ("Treant A" and "Treant C" have the same
MM7 binding, 288.5.)

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`, under `output/kore/locks/package.lock`). Winding 0. Floor audit
(`kr_shared/floor_audit.py` on a scratch root holding this binding at each row's size,
`output/kore/C/copies/floor_scratch.py`, because `build.py` has not merged it yet): every binding ok
(`output/kore/C/audits/kr_treant_floor.json`). Detached parts (`claude_shared/detached_parts_audit.py --threshold
0.004`, `output/kore/C/audits/kr_treant_detached.md`): 121 components, 6 visibly detached in some pose (two float all
or most of the time: part 111 on Limb1_3, 57 mm at bind, and part 32 on Root, 37 mm; the other four lift their base in
one Death frame), 1 out of sight, inherited from the source and not fixed here. Left for C1: stand-ins, `build.py`,
the actor validation, the viewer (`tools/run_creature_review.py check`) and the in-game sheet (`kr_shared/lineup.py`).
