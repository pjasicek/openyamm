"""Two horseshoes (item 656) on the ground at each stables (D-258; OY-1338, players' pin 026, 2026-12-23).

Plain ground items through the sketch's `items`: no event, no give-once bit, so they come back with the map's refill.
Each lies on open level ground in the yard or by the pen, 150-600 from the door, off the road and the arrival point and
0.6 cells or more from any decoration. The Warzone's coach stand has none. A changed item count resets the map's saved
state, so a map takes its pair only when it is rebuilt for another reason: D3's Sandcaster, X6's Sphinx Wells and
DD-03's Kalindra wait for that (their NOTES.md).
"""
HORSESHOE = 656

# map key -> stables -> the two cells
SPOTS = {
    'x1': {'vertigo': [[65.25, 46.12], [65.3, 45.8]]},
    'x2': {'rivercity': [[64.78, 37.35], [65.25, 37.4]]},
    'x4': {'burlock': [[65.72, 55.9], [65.75, 56.3]],
           'travel_pit': [[48.72, 83.86], [48.4, 83.5]]},
    'd1': {'castleview': [[72.2, 51.88], [72.62, 51.86]]},
    'd3': {'sandcaster': [[39.96, 40.48], [39.98, 40.85]]},
    'x6': {'sphinx_wells': [[62.02, 60.45], [62.36, 60.4]]},
}


def apply(sketch, key):
    notes = []
    for stables, cells in (SPOTS.get(key) or {}).items():
        for number, at in enumerate(cells, 1):
            sketch.setdefault('items', []).append(
                {'id': 'item:horseshoe_%s_%d' % (stables, number), 'item': HORSESHOE, 'at': list(at)})
        notes.append('horseshoes: %d at %s' % (len(cells), stables))
    return notes
