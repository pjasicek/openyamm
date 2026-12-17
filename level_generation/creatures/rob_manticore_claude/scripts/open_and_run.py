"""Open a blend, then run another Blender script with the remaining arguments (for shared scripts that expect the
blend on Blender's command line). Args: <blend> <script.py> [script args...]"""
import bpy, sys, runpy
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
sys.argv = [argv[1], '--'] + argv[2:]
runpy.run_path(argv[1], run_name='__main__')
