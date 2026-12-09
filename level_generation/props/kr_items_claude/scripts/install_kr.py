"""Installs reviewed Kore ground-item models and rewrites lane P's item bindings (copied from Hesper's install_hh.py).

Per design: the winding check (0 inverted closed parts), then tools/install_model.py --world-items --world kore
--root output/kore/root (until lane E's mount switch, plan rule 9) with lane E's cooker (plan rule 6): source
assets_source/worlds/kore/world_items/models/<icon>.glb, runtime copy under the root, and its line in ledger.json.
Then scripts/standin_bindings.py rewrites ../items_binding.yml (own rows from the ledger, every other icon on its like
item's engine model) and tools/item_model_shapes.py fills the bounds from the runtime copies, then --check.
Lane W's build merges items_binding.yml into worlds/kore/world_items/items.yml.
Usage: python3 scripts/install_kr.py <design> [...]    (without -I: the installer imports sibling modules)
       python3 scripts/install_kr.py --bindings        (rewrite the bindings from the ledger only)"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))
WINDING = os.path.join(REPO, 'level_generation', 'decorations', 'mm8_3d', 'animated', 'scripts', 'check_winding.py')
BINDINGS = os.path.join(HERE, 'items_binding.yml')
ROOT = os.environ.get('KORE_ROOT', 'output/kore/root')
COOKER = os.path.join(REPO, 'output', 'kore', 'bin', 'openyamm_model_texture_cook')
MODELS = 'worlds/kore/world_items/models'


def sha256(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def export_of(design):
    if DESIGNS[design]['route'] == 'relief':
        return os.path.join(HERE, 'work', 'relief', f'{design}_export.glb')
    return os.path.join(HERE, 'work', 'codex_tex', f'{design}_export.glb')


def install(design, ledger):
    export = export_of(design)
    check = subprocess.run([sys.executable, WINDING, export], capture_output=True, text=True)
    print(check.stdout.strip())
    if check.returncode != 0 or 'inverted closed parts: 0' not in check.stdout:
        raise SystemExit(f'{design}: winding check failed')
    name = f'{design}.glb'
    args = [sys.executable, os.path.join(REPO, 'tools', 'install_model.py'), export, '--world-items', '--world',
            'kore', '--name', name, '--cooker', COOKER]
    if ROOT != 'assets_dev':
        args += ['--root', ROOT]
    subprocess.run(args, check=True, cwd=REPO)
    ledger[design] = {'route': DESIGNS[design]['route'], 'export': os.path.relpath(export, REPO),
                      'sha256': sha256(export), 'model': f'{MODELS}/{name}', 'items': DESIGNS[design]['items'],
                      'length': DESIGNS[design]['length']}


def write_bindings():
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'scripts', 'standin_bindings.py')], check=True)
    assets = os.path.join(REPO, ROOT) if ROOT != 'assets_dev' else os.path.join(REPO, 'assets_dev')
    subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'item_model_shapes.py'), '--bindings', BINDINGS,
                    '--assets', assets], check=True, cwd=REPO)
    check = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'item_model_shapes.py'), '--bindings',
                            BINDINGS, '--assets', assets, '--check'], cwd=REPO, capture_output=True, text=True)
    print('item_model_shapes --check:', (check.stdout + check.stderr).strip() or 'clean', 'rc', check.returncode)


def main():
    ledger_path = os.path.join(HERE, 'ledger.json')
    ledger = json.load(open(ledger_path)) if os.path.exists(ledger_path) else {}
    designs = [] if sys.argv[1:] == ['--bindings'] else sys.argv[1:]
    for design in designs:
        install(design, ledger)
        with open(ledger_path, 'w') as handle:
            json.dump(ledger, handle, indent=1, sort_keys=True)
            handle.write('\n')
    write_bindings()


if __name__ == '__main__':
    main()
