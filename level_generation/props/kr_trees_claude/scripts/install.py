#!/usr/bin/env python3
"""Install a built species (work/<id>/kr_tree_<id>.glb, as post_process.py left it) without rebuilding: winding
check (0 inverted closed parts), then tools/install_model.py --world kore (common.install_args). Usage: install.py <id>"""
import os, subprocess, sys
import common
spec = common.load()
out = os.path.join(spec['work'], spec['output'])
check = subprocess.run([sys.executable, os.path.join(common.REPO, 'level_generation', 'decorations', 'mm8_3d', 'animated',
                        'scripts', 'check_winding.py'), out], check=True, capture_output=True, text=True).stdout.strip()
print(check.splitlines()[-1])
assert check.endswith(': 0'), check
subprocess.run(common.install_args(out, spec['output']), check=True)
print('INSTALLED', spec['output'])
