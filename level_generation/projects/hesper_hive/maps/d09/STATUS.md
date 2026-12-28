# D09 Hellwyrm Roost: status and plan changes (lane V-D1)

## Plan changes

- **The Roost's overlook (accepted by the orchestrator, 2026-11-26).** Why: painting d09_a looks down on the lake,
  perches and bridges from above the ledges; from any camera at the party's height on the shore or the bridges, perch
  C's top and the crown ledge's face fill the frame and the lake shows only at the edges. Where: a rock ledge on the
  shore's south end against the Roost's east wall, rect(-4864, -2304, -4608, -1408), top -64 (448 over the shore),
  with a landing rect(-5152, -2304, -4864, -2112) and a flight x -5152..-4960 from y -1216 up to it; bone parapets 160
  high on its open edges; a fire bowl on it; the tour's `painting_roost` camera stands there. Off the critical path;
  the ledges, perches and bridges keep their heights; the Matriarch's perches (V-W) are untouched (her shore perch is
  at the north end). Jump test (H-55 style, in playtest.yml): a running jump west over the shore and one north from
  the overlook both end on the overlook.
- **The camp's tents (2026-12-28, issue #258's audit).** The two tents were never bound indoors, so nobody saw that
  they stood across doors and over the chest. They are bound at 280 high (`hh_kit2_claude/binding.yml`) and stand in
  the two east corners; the spawns and a fire bowl moved west. Open: both palisades stand nearly black (the south one
  did before; the north one lost the bowl beside it). `tools/check_decorations.py` finds such unbound props.
- Lake at -896 (the plan's -1280 hid it under the ledges' edge); bridge arches shallow (216 over the lake) so a party
  that falls can wade under every bridge to the Slag Tunnel.
- Room outlines and heights moved by at most 64 onto the 128 tiling grid (links unchanged); Crown Passage and the
  Zealots' step are ramps; the plan's other small fixes are in output/hesper_hive/VD1/d09/NOTES.md.
