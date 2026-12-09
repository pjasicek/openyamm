"""Wave 4's names and sizes (lane P, P.md section 5), started early at the orchestrator's request (stint 4): rows and
true-size boxes as wave1.py / wave2.py (`tools/wave1_boxes.py --wave 4`, the block between the `wave 4 names`
markers). The rest of wave 4's names come on its first day.
"""

DECORATIONS = [
    # --- Lane W's after-ending script picks Moonflowers at night on both decks (the orchestrator, 2026-12-05)
    ('kr_moonflower', 'trees', (224, 224, 160), 'cyl', ('Moonflower', 0, None), 'none',
     'a clump of pale night-blooming flowers, open, a faint glow in the blooms (emissive, no light); walk-through '
     '(proposed size); the herb kr_herb_moonflower is what a pick gives'),
    ('kr_moonflower_picked', 'trees', (224, 224, 96), 'cyl', ('Moonflower (picked)', 0, None), 'none',
     'the same clump picked: closed buds and leaves only (SetSprite literal after a pick)'),
]

FINISHED = set()
