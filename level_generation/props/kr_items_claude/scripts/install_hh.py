"""Installs reviewed Hesper ground-item models and writes their bindings into the Hesper project's source.

Per design: the winding check (0 inverted closed parts), then tools/install_model.py --world-items --world hesper
(source assets_source/worlds/hesper/world_items/models/<icon>.glb, runtime copy in assets_dev) and its line in
ledger.json. Then the lane-GI block of level_generation/projects/hesper_hive/world/world_items/items.yml (the file
build.py installs as assets_dev/worlds/hesper/world_items/items.yml) is rewritten from the ledger, one binding per
icon, and tools/item_model_shapes.py fills the bounds from the runtime copies. Run under
`flock output/hesper_hive/world_install.lock`, then `build.py`.
Usage: python3 scripts/install_hh.py <design> [...]    (without -I: the installer imports sibling modules)
       python3 scripts/install_hh.py --bindings        (rewrite the bindings from the ledger only)"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))
WINDING = os.path.join(REPO, 'level_generation', 'decorations', 'mm8_3d', 'animated', 'scripts', 'check_winding.py')
BINDINGS = os.path.join(REPO, 'level_generation', 'projects', 'hesper_hive', 'world', 'world_items', 'items.yml')
MODELS = 'worlds/hesper/world_items/models'
MARK = '  # Lane GI (level_generation/props/items_hesper_hh_claude, scripts/install_hh.py): implants and Kreegan loot.\n'


def sha256(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def install(design, ledger):
    export = os.path.join(HERE, 'work', 'codex_tex', f'{design}_export.glb')
    check = subprocess.run([sys.executable, WINDING, export], capture_output=True, text=True)
    print(check.stdout.strip())
    if check.returncode != 0 or 'inverted closed parts: 0' not in check.stdout:
        raise SystemExit(f'{design}: winding check failed')
    name = f'{design}.glb'
    subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'install_model.py'), export, '--world-items',
                    '--world', 'hesper', '--name', name], check=True, cwd=REPO)
    ledger[design] = {'route': DESIGNS[design]['route'], 'export': os.path.relpath(export, REPO),
                      'sha256': sha256(export), 'model': f'{MODELS}/{name}', 'items': DESIGNS[design]['items'],
                      'length': DESIGNS[design]['length']}


def write_bindings(ledger):
    text = open(BINDINGS).read()
    head = text.split(MARK)[0].rstrip('\n') + '\n'
    lines = [f"  - {{icon: {design}, model: {entry['model']}, length: {entry['length']}}}   "
             f"# {DESIGNS[design]['title']}\n" for design, entry in sorted(ledger.items())]
    with open(BINDINGS, 'w') as handle:
        handle.write(head + MARK + ''.join(lines))
    subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'item_model_shapes.py'), '--bindings', BINDINGS],
                   check=True, cwd=REPO)
    print(len(lines), 'lane GI bindings in', os.path.relpath(BINDINGS, REPO))


def main():
    ledger_path = os.path.join(HERE, 'ledger.json')
    ledger = json.load(open(ledger_path)) if os.path.exists(ledger_path) else {}
    designs = [] if sys.argv[1:] == ['--bindings'] else sys.argv[1:]
    for design in designs:
        install(design, ledger)
        with open(ledger_path, 'w') as handle:
            json.dump(ledger, handle, indent=1, sort_keys=True)
            handle.write('\n')
    write_bindings(ledger)


if __name__ == '__main__':
    main()
