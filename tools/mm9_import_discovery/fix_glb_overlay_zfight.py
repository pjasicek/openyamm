#!/usr/bin/env python3
"""Fix coplanar overlay triangles (z-fighting inside one model) in MM9 decoration GLBs.

Reads each accepted source GLB (assets_source/worlds/mm9/models/mm9_deco_*.glb or a project export), writes the
repaired copy to --out-dir and, with --install, hands it to tools/install_model.py --world mm9 (which replaces the
source and cooks the runtime copy) after check_winding.py passes. A model with nothing to fix is skipped. The rules
(delete exact duplicates, turn back-to-back sheets single-sided, move overlays 0.5 engine units out along their
normal) are in glb_overlay_zfight.py; the shared MM9 props finish step
(level_generation/props/mm9_isleofashes_claude/scripts/finish.py) applies the same fix to every new export, and
check_glb_overlay_zfight.py is the gate.

    fix_glb_overlay_zfight.py <source.glb>... --out-dir <dir> [--install] [--gap 0.5]
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glb_overlay_zfight as zf  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MANIFESTS = [ROOT / 'assets_dev/worlds/mm9/models' / n for n in ('indoor_decorations.yml', 'decorations.yml')]
CHECK_WINDING = ROOT / 'level_generation/decorations/mm8_3d/animated/scripts/check_winding.py'


def share(document, binary, scale):
    return max((m['share'] for m in zf.measure(document, binary, scale)), default=0.0)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('models', nargs='+', type=Path)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--install', action='store_true', help='install each fixed model with install_model.py')
    parser.add_argument('--gap', type=float, default=zf.FIX_GAP_UNITS, help='overlay offset, engine units')
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    heights = zf.binding_heights(MANIFESTS)
    failed = []
    for path in args.models:
        document, binary = zf.read_glb(path)
        scale = zf.units_per_metre_for(document, binary, heights.get(f'worlds/mm9/models/{path.name}', []))
        before = share(document, binary, scale)
        document, binary, changed, report = zf.fix(document, binary, scale, args.gap)
        if not changed:
            print(f"{'clean' if before < zf.GATE_SHARE else 'LEFT'} {path.name} share {before:.3f}")
            if before >= zf.GATE_SHARE:
                failed.append(path.name)
            continue
        after = share(document, binary, scale)
        out = args.out_dir / path.name
        zf.write_glb(out, document, binary)
        check = subprocess.run([sys.executable, str(CHECK_WINDING), str(out)], capture_output=True, text=True)
        inverted = [line for line in check.stdout.splitlines() if line.startswith('INVERTED')]
        totals = {k: sum(r[k] for r in report) for k in ('deleted', 'single_sided', 'moved', 'left')}
        status = 'FIXED' if after < zf.GATE_SHARE and not inverted and check.returncode in (0, 1) else 'LEFT'
        print(f'{status} {path.name} share {before:.3f} -> {after:.3f} units/m {scale:.1f} {totals}'
              + (f' {len(inverted)} inverted closed parts' if inverted else ''))
        if status != 'FIXED':
            failed.append(path.name)
            continue
        if args.install:
            subprocess.run([sys.executable, str(ROOT / 'tools/install_model.py'), str(out), '--world', 'mm9',
                            '--name', path.name], check=True, cwd=ROOT)
    if failed:
        print('not fixed:', ' '.join(failed))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
