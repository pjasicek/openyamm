#!/usr/bin/env python3
"""The tree builders' last step: leaf cards for the crown hull of LOD0 (and LOD1 for the trees in ALSO_LOD1;
leaf_crown.py), the winding check, then tools/install_model.py. A tree without a hull at LOD0 (a dead tree, or one
already converted) is installed as it is.
The built file is not changed; the installed one is written to work/<name>/<name>.glb.
Usage: install.py <built.glb> --engine | --world xeen"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, *['..'] * 4))
sys.path.insert(0, HERE)
import leaf_crown

# Trees whose hull still shows as lumps at LOD1, about 2.5 tree heights away.
ALSO_LOD1 = {'mm8_deco_tree17.glb', 'mm8_deco_tree21.glb', 'mm8_deco_tree62c.glb'}


def install(built, scope):
    name = os.path.basename(built); work = os.path.join(HERE, '..', 'work', name[:-4]); os.makedirs(work, exist_ok=True)
    out = os.path.join(work, name)
    if leaf_crown.has_hull(built):
        print('LEAF CROWN', name, leaf_crown.convert(built, out, (0, 1) if name in ALSO_LOD1 else (0,)))
    else:
        shutil.copyfile(built, out)
    winding = subprocess.run([sys.executable, os.path.join(HERE, '..', '..', 'mm8_3d', 'animated', 'scripts', 'check_winding.py'),
                              out], check=True, capture_output=True, text=True).stdout
    if 'inverted closed parts: 0' not in winding:
        raise SystemExit('ABORT winding: ' + winding)
    subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'install_model.py'), os.path.abspath(out), *scope,
                    '--name', name], check=True, cwd=REPO)


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[2] not in ('--engine', '--world'):
        raise SystemExit(__doc__)
    install(sys.argv[1], sys.argv[2:])
