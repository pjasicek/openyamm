# Leaf cards in place of the crown hull (LOD0, three trees also LOD1)

The overdraw passes of 2026-10-16 put an opaque hull (material `Shell`) inside the tree crowns, so the leaf cards behind
it are rejected early. Close to a tree the hull shows: black patches seen from below, smooth green lumps where few cards
cover it (player pins 001, 013, 014 of 2026-12-23), a smooth cone inside the pines. LOD0 of the 42 models that had a hull
now carries the model's own leaf cards on the hull's surface instead. LOD1, LOD2 and the impostor are unchanged: there
the tree is small and the hull saves the most.

Three thin crowns, `mm8_deco_tree17`, `tree21` and `tree62c`, get the cards at LOD1 as well (`ALSO_LOD1` in
`scripts/install.py`, 2026-12-23): their hull still read as smooth dark lumps where LOD1 begins, about 2.5 tree heights
away. The triangles of LOD1 fall (tree17 1293 to 995, tree21 1245 to 1023, tree62c 1292 to 1008), and
averaged over the gate's three views the steps from LOD0 and to LOD2 are no larger than before (coverage from LOD0
within 6 %, mean colour within 3/255). The models installed before that are in `work/before_20261223_lod1/`.

Family: 19 MM6 trees (`mm6_trees_overdraw`), 22 MM8 trees (`mm8_3d/trees_broadleaf`, `mm8_3d/trees_other`) and
`xeen_deco_greatcrown` (`xeen_greattree_claude`). The `mm9_deco_tree*` models never had a hull.

| Script | What it does |
|---|---|
| `scripts/leaf_crown.py <in.glb> <out.glb>` | the conversion; everything but the LOD0 hull keeps its bytes |
| `scripts/gate.py <old.glb> <new.glb> <work dir>` | coverage, colour, LOD0 to LOD1 step, black patches from below, winding, card layers; `sheet.jpg` |
| `scripts/install.py <built.glb> --engine` (or `--world xeen`) | conversion, winding check, `tools/install_model.py` |

The builders of the three projects call `scripts/install.py` as their install step, so a rebuilt tree gets the leaf cards
again. Never install one of these trees with `tools/install_model.py` straight from the builder's `work/` folder: the
hull would come back. `leaf_crown.py` refuses a model whose LOD0 has no hull, and `install.py` installs it as it is.

Rules learned:

- Each card is copied from the larger cards growing near its place. Cards drawn from the whole crown put a pine's long
  low spray across the tip of `tree30`.
- The random seed is the hull's own vertices, not the file name: `tree06` and `tree06a` (with fruit) swap in game when the
  fruit is picked, and their leaves must not move.
- Look at the engine, not only at Blender: pin poses, under the crown, and just inside and outside 650 pixels.
