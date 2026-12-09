"""Several designs through one Blender stage in one run (one heavy slot for the batch instead of one per design):
codex_texture.py's prep + repack, or its bake, imported and called per design.

blender --background --factory-startup --python stage_batch.py -- prep|bake <design> [...]"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codex_texture as ct  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
stage, designs = args[0], args[1:]
for design in designs:
    try:
        if stage == 'prep':
            ct.prep(design)
            ct.repack(design)
            print('STAGE prep ok', design, flush=True)
        else:
            ct.bake(design)
            print('STAGE bake ok', design, flush=True)
            # The review views in the same run (one queue turn for both).
            import batch_render
            batch_render.render(os.path.join(ct.WORK, f'{design}_export.glb'), 'textured',
                                os.path.join(ct.HERE, 'review', 'final_raw'), design)
    except Exception:
        traceback.print_exc()
        print('STAGE', stage, 'failed', design, flush=True)
