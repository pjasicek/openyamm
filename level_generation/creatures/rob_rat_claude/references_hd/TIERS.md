# rob_rat tiers for the T2R repaint (lane M2, 2026-12-12)

Read from each tier's `standing_views.png` stacked over the base masters (`rise_of_baa/work_m2/family/rat*.png`). Rule (ORCHESTRATOR.md §4.1, CLAUDE_CREATURE_TEXTURES.md): tiers that differ only in colour become ramps on tier A's paint; a tier that differs in pattern or markings gets its own masters and its own paint on the same mesh.

- **A, Blackfang (`xm1187`)**: masters. Near-black shaggy fur, grey bare legs, pink-mauve tail, small
  yellow-green eyes, long ivory incisors.
- **B, Blood Rat (`xm1188`)**: colour only against A (a lighter charcoal fur, silvery-grey legs, red eyes): ramps on
  A's paint. Its larger ears are shape, which a repaint cannot change: not carried over.
- **C, Plague Rat (`xm1189`)**: masters. It differs in pattern, not only colour: blue-violet fur crossed by crackling
  electric-blue and white lightning veins, small white spikes along the nape and head, a bright blue band round the
  tail root. A ramp on A's paint cannot draw the veins or the spikes, so C is a separate paint on the same mesh
  (CLAUDE_CREATURE_TEXTURES.md: a separate base colour only for a pattern difference).

The T version removed MM6's spiked collar from the mesh (`scripts/remove_collar.py`); every master paints the collar
band and its studs as the neck's fur.

Head set: none (beast; no face that needs a 1K head set).
