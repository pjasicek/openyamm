#!/usr/bin/env python3
"""Copy another world's body into a Kore project, naming the version copied (lane C, lanes/C.md section 6.3;
PLAN.md section 10, item 16). Kore's package needs only the engine and MM6 to MM8 mounted, so a reused body is
copied into Kore's own file, never referenced. The MM6 to MM8 bodies are being rebuilt
(level_generation/creatures/rework_20261202/LEDGER.md), so every copy records what it took: the source's sha256,
size and date, its rework ledger rows, and its clips, bones and skins as the file has them now (the baseline's audit
may name older ones).

Each copy project's `scripts/build.sh` runs this first and then its own steps (a reskin with xeen_tiers.py, rigid
parts) to make `export/kr_<body>.glb`. It can be run again: it overwrites `source/<glb>` and the records.

    python3 level_generation/creatures/kr_shared/copy_body.py --project level_generation/creatures/kr_<body>_claude \
        --world mm7 --glb mm7_m394.glb [--expect-clips Standing,Walking,Attack] [--expect-nodes Jaw,Head]

Writes:
- `<project>/source/<glb>`: the copy, byte for byte;
- `<project>/source/source_version.json`: path, sha256, size, date, ledger rows, clips (seconds), nodes, skins;
- the block between `<!-- source:begin -->` and `<!-- source:end -->` in `<project>/README.md` (added at the end
  when missing);
- the `# source:` comment line at the top of `<project>/binding.yml`, when that file exists.
It fails (exit 1) when an expected clip or node is missing from the source, so a rework that renamed bones stops the
build instead of exporting a binding with dead names.
"""
import argparse
import datetime
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
from glb_info import clip_durations, read_glb  # noqa: E402

LEDGER = REPO / 'level_generation/creatures/rework_20261202/LEDGER.md'
BEGIN, END = '<!-- source:begin -->', '<!-- source:end -->'


def ledger_rows(stem):
    """The rework ledger's rows of one model: (status, installed) per row, newest last."""
    if not LEDGER.is_file():
        return []
    out = []
    for line in LEDGER.read_text().splitlines():
        if line.startswith(f'| `{stem}` |'):
            cells = [cell.strip() for cell in line.strip('|').split('|')]
            out.append({'stream': cells[1], 'status': cells[2], 'installed': cells[-1][:60]})
    return out


def skins(gltf):
    variants = (gltf.get('extensions') or {}).get('KHR_materials_variants') or {}
    return [variant.get('name') for variant in variants.get('variants', [])]


def replace_block(text, block):
    if BEGIN in text and END in text:
        head, rest = text.split(BEGIN, 1)
        _, tail = rest.split(END, 1)
        return head + BEGIN + '\n' + block + '\n' + END + tail
    return text.rstrip('\n') + '\n\n## Source version\n\n' + BEGIN + '\n' + block + '\n' + END + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('--world', required=True, help='source world: mm6, mm7, mm8, mm9, xeen or hesper')
    parser.add_argument('--glb', required=True, help='file name in assets_source/worlds/<world>/models/')
    parser.add_argument('--expect-clips', default='', help='comma list of clip names the project uses')
    parser.add_argument('--expect-nodes', default='', help='comma list of node (bone or socket) names it uses')
    args = parser.parse_args()
    project = args.project.resolve()
    source = REPO / 'assets_source/worlds' / args.world / 'models' / args.glb
    if not source.is_file():
        raise SystemExit(f'{source}: no such source body')
    data = source.read_bytes()
    stat = source.stat()
    gltf, _ = read_glb(source)
    clips = {name: round(seconds, 4) for name, seconds in clip_durations(source).items()}
    nodes = [node.get('name', '') for node in gltf.get('nodes', [])]
    record = {
        'source': source.relative_to(REPO).as_posix(),
        'sha256': hashlib.sha256(data).hexdigest(),
        'bytes': len(data),
        'modified': datetime.datetime.fromtimestamp(stat.st_mtime).isoformat(timespec='seconds'),
        'copied': datetime.datetime.now().isoformat(timespec='seconds'),
        'rework_ledger': ledger_rows(Path(args.glb).stem),
        'clips': clips,
        'skins': skins(gltf),
        'nodes': nodes,
    }
    missing = [name for name in filter(None, args.expect_clips.split(',')) if name not in clips]
    missing += [name for name in filter(None, args.expect_nodes.split(',')) if name not in nodes]
    (project / 'source').mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, project / 'source' / args.glb)
    (project / 'source' / 'source_version.json').write_text(json.dumps(record, indent=2) + '\n')

    status = '; '.join(f"{row['stream']} {row['status']}" for row in record['rework_ledger']) or 'not on the list'
    summary = (f"`{record['source']}`, sha256 `{record['sha256'][:16]}`, {record['bytes']:,} bytes, modified "
               f"{record['modified']}, copied {record['copied']}. Rework ledger: {status}.")
    block = (f'Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): {summary}\n\n'
             f"Clips: {', '.join(f'{name} {seconds:g} s' for name, seconds in clips.items())}.\n"
             f"Skins: {', '.join(record['skins']) or 'none'}. Nodes: {len(nodes)} (`source/source_version.json`).")
    readme = project / 'README.md'
    readme.write_text(replace_block(readme.read_text() if readme.is_file() else f'# {project.name}\n', block))
    binding = project / 'binding.yml'
    if binding.is_file():
        line = f"# source: {record['source']} sha256 {record['sha256'][:16]} modified {record['modified']}\n"
        lines = [text for text in binding.read_text().splitlines(keepends=True) if not text.startswith('# source:')]
        binding.write_text(line + ''.join(lines))
    print(summary)
    if missing:
        print(f"MISSING in the source: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
