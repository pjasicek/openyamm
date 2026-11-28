#!/usr/bin/env python3
"""Build the Hesper release split in a scratch index (lane CP; DECISIONS H-111). Never touches the real index.

    python3 make_split.py [--pots <dir with hesper.pot and engine.pot>]

For each commit of COMMITS (in order) it starts from the previous scratch tree, adds the commit's whole files from the
working tree (`git update-index --add`) and its Hesper-only versions of shared code and docs (HEAD + the hunks tagged
for the commits so far, tools/hunks.py), writes the tree, then checks the commit's patch the way the user will use it:
read-tree of the previous tree, `git apply --cached --check`, `git apply --cached`, and the same tree again.
Outputs in ../ (lanes/HR/commits/): patches/NN-key.patch (text commits) or paths/NN-key.txt (every commit),
split.json (trees, sizes), and the scratch index output/hesper_hive/CP/index (final state).
assets_source: a scratch index of the submodule (output/hesper_hive/CP/index_assets_source) and its path list.
"""
import argparse
import fnmatch
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
C = REPO / 'level_generation/projects/hesper_hive/lanes/HR/commits'
W = C / 'work'
CP = REPO / 'output/hesper_hive/CP'
sys.path.insert(0, str(C / 'tools'))
import hunks  # noqa: E402

PROJECT_LIMIT = 256 * 1024  # level_generation/update_gitignore.py's default
PATCH_LIMIT = 40 * 1024 * 1024
STUDIO = 'openyamm-studio/'
HR_TESTS = {'tests/WorldMissileTests.cpp', 'tests/GameplayUiRuntimeTests.cpp'}


def not_studio(path):
    return not path.startswith(STUDIO) and path not in HR_TESTS


def studio(path):
    return path.startswith(STUDIO)


# Each commit: key, tags (code/doc hunk tags it adds), filter (which tagged files it takes), paths (whole files or
# folders from the working tree), exclude (fnmatch patterns), source ('work' or a dict path -> local file), and the
# message. Tags accumulate per file in commit order.
COMMITS = [
    dict(key='mg-maw', tags={'mg-maw'}, filter=not_studio, paths=[],
         title="MAW: Kreegan items under MAW's grades; the Emerald keeps to the item's world and never downgrades"),
    dict(key='es-shields', tags={'es-shields', 'tp-web'}, filter=not_studio,
         paths=['assets_dev/engine/ui/gameplay/town_portal.yml'],
         title='Energy shields: the rest of a breaking hit reaches the body, no flinch while a shield holds, shield '
               'meters; the Web of Worlds button on Town Portal\'s corner'),
    dict(key='hr-liquids', tags={'hr-liquids'}, filter=not_studio,
         paths=['devdocs/WORLD_DECORATION_CONTRIBUTIONS.md'],
         title="World liquids: a world's own liquids file applies to that world alone"),
    dict(key='hr-tests', tags={'hr-liquids'}, filter=lambda p: p in HR_TESTS, paths=[],
         title='Tests: a mounted planet in assets_dev'),
    dict(key='il-loot', tags={'il-loot'}, filter=not_studio, paths=['tests/MonsterLootEventRuntimeTests.cpp'],
         title="evt.AddMonsterLoot: a script's item joins a dead actor's loot instead of the cursor"),
    dict(key='sp-spawn', tags={'sp-spawn'}, filter=not_studio, paths=[],
         title="Outdoor spawn rings keep bodies out of solids; an indoor face's type from Newell's normal"),
    dict(key='ty-ward', tags={'ty-ward'}, filter=not_studio,
         paths=['game/gameplay/GameplayWardLink.h', 'assets_dev/engine/effects/authored/library.yml',
                'devdocs/ENERGY_SHIELDS_AND_RELATIONS.md'],
         title='Ward links, inspectable destructibles, invulnerable bosses ripple; the path planner climbs '
               '45-degree flights'),
    dict(key='mk-entrances', tags={'mk-entrances'}, filter=not_studio,
         paths=['game/tables/MapEntranceTable.h', 'game/tables/MapEntranceTable.cpp',
                'game/ui/GameplayMapEntrances.h', 'game/ui/GameplayMapEntrances.cpp', 'tests/MapEntranceTests.cpp',
                'assets_dev/engine/icons_x2/map-entrance.png', 'assets_dev/engine/icons_x2/map-entrance-hover.png'],
         title='Map entrances: a world that lists its dungeon doors gets them on the minimap and the journal map'),
    dict(key='lw-lava', tags={'lw-lava'}, filter=not_studio, paths=[],
         title='Lava Walk: outdoor lava no longer drowns a party that walks it'),
    dict(key='cv-spares', tags={'cv-spares'}, filter=not_studio, paths=['devdocs/PROJECTILE_VFX_ALL_PROPOSAL.md'],
         title="SparesParty: an object's area burst harms no party (Hesper's Blaster Cannon)"),
    dict(key='studio', tags={'hr-liquids', 'sp-spawn', 'ty-ward', 'il-loot'}, filter=studio, paths=[],
         title="Map Studio for Hesper: world liquids, actors step aside from solids, destructibles' title and "
               'ward links, AddMonsterLoot'),
    dict(key='tools', tags=set(), filter=None,
         paths=['tools/liquid_files.py', 'tools/lighting/bake_assets.py', 'tools/lighting/bake_indoor.py',
                'tools/lighting/bake_outdoor.py', 'tools/lighting/test_bake_assets.py', 'tools/terrain_materials.py',
                'tools/cook_surface_textures.py', 'tools/cook_android.sh', 'tools/packaging/packs.yml',
                '.github/workflows/packages.yml', 'packaging/RELEASE.md', 'tools/map_entrances.py',
                'tools/fx/generate_projectile_effects.py', 'tools/hesper_site/', 'tools/mm9_site/web/app.js',
                'tools/mm9_site/web/style.css'],
         title='Tools and packaging for Hesper: world liquids in the cooks and bakes, Android cook lines, packs and '
               'CI, the entrance table, the cannon effects, the Hesper guide'),
    dict(key='engine-data', tags=set(), filter=None,
         paths=['assets_dev/engine/icon_packages.txt', 'assets_dev/engine/terrain_materials/library.yml',
                'assets_dev/engine/terrain_materials/glass_obsidian/', 'assets_dev/engine/terrain_materials/slag_crust/',
                'assets_dev/engine/terrain_materials/hh_ember_crust/',
                'assets_dev/engine/terrain_materials/hh_glass_cliff/',
                'assets_dev/engine/terrain_materials/hh_hull_plates/',
                'assets_dev/engine/terrain_materials/hh_sulphur_crust/',
                'assets_dev/engine/data_tables/texture_frame_data.txt', 'assets_dev/engine/rulesets/maw/ruleset.yml',
                'assets_dev/engine/rulesets/maw/worlds/hesper/', 'assets_dev/engine/effects/projectiles.yml',
                'assets_dev/engine/effects/authored/projectile_library.yml'],
         title="Engine data for Hesper: icon policy, terrain library rows and layers, texture frame rows, MAW's Hesper "
               'files, the cannon\'s effect presets and bindings'),
    dict(key='world', tags=set(), filter=None, paths=['assets_dev/worlds/hesper/'],
         exclude=['assets_dev/worlds/hesper/.package_files', 'assets_dev/worlds/hesper/models/*'],
         title='Hesper: the planet world package'),
    dict(key='world-models', tags=set(), filter=None, paths=['assets_dev/worlds/hesper/models/'],
         title="Hesper: the world's models"),
    dict(key='android', tags=set(), filter=None,
         paths=['assets_cooked/android/worlds/hesper/'] +
               [f'assets_cooked/android/engine/terrain_materials/{m}/' for m in
                ('glass_obsidian', 'slag_crust', 'hh_ember_crust', 'hh_glass_cliff', 'hh_hull_plates',
                 'hh_sulphur_crust')],
         title='Android cooks for Hesper'),
    dict(key='languages', tags=set(), filter=None, paths=[], pots=True,
         title='Languages: hesper.pot and engine.pot extracted from the committed tree'),
    dict(key='pointer', tags=set(), filter=None, paths=[], pointer=True,
         title='assets_source: the Hesper sources'),
    dict(key='project', tags=set(), filter=None,
         paths=['level_generation/projects/hesper_hive/', 'level_generation/props/items_hesper_hh_claude/',
                'level_generation/ui/hesper_paperdoll/', 'level_generation/ui/hesper_lava_walk_20261125/',
                'level_generation/ui/map_entrance_marker_20261127/', 'level_generation/creatures/REDUCTION_LEDGER.md',
                'tests/scenarios/implants_hidden_without_hesper.yml'],
         globs=['level_generation/creatures/hh_*/', 'level_generation/props/hh_*/', 'level_generation/sounds/hh_*/'],
         exclude=['level_generation/projects/hesper_hive/lanes/HR/commits/work/*',
                  'level_generation/projects/hesper_hive/lanes/HR/commits/patches/*',
                  'level_generation/projects/hesper_hive/lanes/HR/commits/paths/*',
                  'level_generation/projects/hesper_hive/lanes/HR/commits/pots/*',
                  'level_generation/projects/hesper_hive/lanes/HR/commits/split.json'],
         project_limit=True,
         title='Hesper project and its asset projects'),
    dict(key='devdocs', tags=set(), filter=None, paths=['devdocs/hesper/'],
         title='Hesper guides: devdocs/hesper'),
]

DOC_TAGS = {'devdocs/maw/DEVIATIONS.md': 'mg-maw', 'devdocs/INDOOR_DESTRUCTIBLES.md': 'ty-ward'}

SUBMODULE_PATHS = ['worlds/hesper/', 'engine/terrain_materials/hh_ember_crust/',
                   'engine/terrain_materials/hh_glass_cliff/', 'engine/terrain_materials/hh_hull_plates/',
                   'engine/terrain_materials/hh_sulphur_crust/', 'engine/icons_x2/obsidian_action_implants.png',
                   'engine/icons_x2/obsidian_implant_socket_locked.png',
                   'engine/icons_x2/obsidian_implant_socket_open.png', 'engine/icons_x2/obsidian_implants_body.png']


GITIGNORE_MARKER = '# --- Generated by update_gitignore.py:'
GITIGNORE_REINCLUDE = '''
# The Hesper project (DECISIONS H-111): its map sources, world Lua and cinematics are in folders the rules above skip.
!/projects/hesper_hive/maps/
!/projects/hesper_hive/world/events/
!/projects/hesper_hive/world/maps/
'''
REINCLUDE_DIRS = ['level_generation/projects/hesper_hive/maps', 'level_generation/projects/hesper_hive/world/events',
                  'level_generation/projects/hesper_hive/world/maps']
TEXT_EXT = {'.md', '.py', '.sh', '.mjs', '.css', '.html', '.js', '.yml', '.yaml', '.json', '.txt', '.csv', '.tsv',
            '.lua'}
SKIPPED_DIRS = {'review', 'review_root', 'runtime_root', 'work', 'raw', 'raw_returns', 'render', 'renders', 'frames',
                'playtest', 'capture', 'captures', 'screenshots', 'tmp', 'cache', 'meshy', 'return', 'returns',
                'chat_returns', 'chat_bundles', 'incoming', 'outputs', 'runs', 'receipts', 'batches',
                'prepared_payloads', 'sheets', 'redo_2x', 'iterations', 'assets', 'assets_dev', 'worlds',
                '__pycache__', '.oymap', 'node_modules', '.pytest_cache', 'site-packages'}


def hunks_escape(path):
    escaped = ''.join('\\' + ch if ch in '*?[\\' else ch for ch in path)
    return escaped[:-1] + '\\ ' if escaped.endswith(' ') else escaped


def reincluded_project_files():
    """Files under REINCLUDE_DIRS that level_generation/.gitignore would let through with GITIGNORE_REINCLUDE."""
    out = []
    for d in REINCLUDE_DIRS:
        raw = git('ls-files', '-z', '-o', '-i', '--exclude-standard', '--', d).decode('utf-8', 'surrogateescape')
        for f in (x for x in raw.split('\0') if x):
            rel = f[len(d) + 1:].split('/')
            if any(part in SKIPPED_DIRS or part.startswith('checkpoint') or part.startswith('before')
                   or (part.startswith('round') and part[5:6].isdigit()) for part in rel[:-1]):
                continue
            name = rel[-1]
            if Path(name).suffix not in TEXT_EXT:
                continue
            if fnmatch.fnmatch(name, '*task*.json') or fnmatch.fnmatch(name, '*_result*.json') or name == 'gates.md':
                continue
            out.append(f)
    return out


def git(*args, env=None, input=None, repo=REPO, check=True):
    e = dict(os.environ)
    if env:
        e.update(env)
    r = subprocess.run(['git', '-C', str(repo), *args], env=e, input=input, capture_output=True)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)}: {r.stderr.decode(errors='replace')}")
    return r.stdout


def ls_files(paths, repo=REPO):
    """Working-tree files under `paths` that git would add: modified tracked + untracked not ignored."""
    out = set()
    for p in paths:
        for flag in (['-m'], ['-o', '--exclude-standard']):
            raw = git('ls-files', '-z', *flag, '--', p, repo=repo).decode('utf-8', 'surrogateescape')
            out.update(x for x in raw.split('\0') if x)
    return sorted(out)


def expand_globs(globs):
    found = []
    for g in globs:
        base = REPO / g.rstrip('/').rsplit('/', 1)[0]
        pattern = g.rstrip('/').rsplit('/', 1)[1]
        for d in sorted(base.iterdir()):
            if d.is_dir() and fnmatch.fnmatch(d.name, pattern):
                found.append(str(d.relative_to(REPO)) + '/')
    return found


def load_tags():
    tags = {}
    for tsv in sorted(W.glob('tags_*.tsv')):
        for line in tsv.read_text().splitlines():
            if line.strip() and not line.startswith('#'):
                parts = line.split('\t')
                tags[parts[0]] = parts[1]
    return tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pots', help='folder with the re-extracted hesper.pot and engine.pot')
    ap.add_argument('--skip-submodule', action='store_true')
    args = ap.parse_args()

    tags = load_tags()
    allh = json.load(open(W / 'hunks/hunks.json'))
    allh.update(json.load(open(W / 'hunks_docs/hunks.json')))
    merged = W / 'hunks_all.json'
    json.dump(allh, open(merged, 'w'))
    merged_tags = W / 'tags_all.tsv'
    with open(merged_tags, 'w') as f:
        for k, v in tags.items():
            f.write(f'{k}\t{v}\n')
    file_tags = {}
    for path, hs in allh.items():
        file_tags[path] = {tags[h['id']] for h in hs}
    missing = [h['id'] for hs in allh.values() for h in hs if h['id'] not in tags]
    if missing:
        raise SystemExit(f'untagged hunks: {missing[:5]} ...')
    # Hesper tags that need an override to split a MIXED hunk: resolved by hunks.assemble
    for path, hs in allh.items():
        for h in hs:
            if tags[h['id']] == 'MIXED':
                pref = h['id'].replace('/', '__') + '.'
                if not any(n.startswith(pref) for n in os.listdir(W / 'overrides')):
                    raise SystemExit(f"MIXED hunk without override: {h['id']}")

    CP.mkdir(parents=True, exist_ok=True)
    for d in ('patches', 'paths'):
        (C / d).mkdir(exist_ok=True)
        for old in (C / d).iterdir():
            old.unlink()
    index = CP / 'index'
    env = {'GIT_INDEX_FILE': str(index)}
    if index.exists():
        index.unlink()
    git('read-tree', 'HEAD', env=env)
    prev = git('write-tree', env=env).decode().strip()
    head_tree = prev
    applied = {}  # file -> set of tags applied so far
    report = []
    for n, c in enumerate(COMMITS, 1):
        key = f'{n:02d}-{c["key"]}'
        entries = []  # (path, how)
        # 1. Hesper versions of shared files (code and the two docs)
        for path, ftags in sorted(file_tags.items()):
            filt = c['filter']
            if path in DOC_TAGS:
                want_doc = DOC_TAGS[path] in c['tags'] and c['key'] in ('mg-maw', 'ty-ward')
                if not want_doc:
                    continue
            elif filt is None or not filt(path):
                continue
            new_tags = {t for t in c['tags'] if t in ftags or (
                'MIXED' in ftags and any(n_.startswith(path.replace('/', '__')) and t in n_
                                         for n_ in os.listdir(W / 'overrides')))}
            if not new_tags:
                continue
            applied.setdefault(path, set()).update(new_tags)
            content = hunks.assemble(str(merged), str(merged_tags), ','.join(sorted(applied[path])), path,
                                     str(W / 'overrides'))
            work = (REPO / path).read_bytes().decode('utf-8', 'surrogateescape')
            sha = git('hash-object', '-w', '--stdin', '--path', path,
                      input=content.encode('utf-8', 'surrogateescape')).decode().strip()
            mode = '100755' if os.access(REPO / path, os.X_OK) else '100644'
            git('update-index', '--add', '--cacheinfo', f'{mode},{sha},{path}', env=env)
            entries.append((path, 'whole' if content == work else 'hesper-hunks'))
        # 2. Whole files from the working tree
        paths = list(c.get('paths', [])) + expand_globs(c.get('globs', []))
        files = ls_files(paths) if paths else []
        excl = c.get('exclude', [])
        files = [f for f in files if not any(fnmatch.fnmatch(f, e) for e in excl)]
        if c.get('project_limit'):
            files = sorted(set(files) | set(reincluded_project_files()))
            kept, over = [], []
            for f in files:
                p = REPO / f
                if os.path.islink(p) or os.lstat(p).st_size > PROJECT_LIMIT:
                    over.append(f)
                    continue
                kept.append(f)
            files = kept
            # level_generation/.gitignore: the re-include lines and the over-limit Hesper paths in its generated tail
            # (what update_gitignore.py would add for them); other projects' tail lines are left as they are.
            gi = 'level_generation/.gitignore'
            text = git('show', f'HEAD:{gi}').decode('utf-8', 'surrogateescape')
            marker = text.index(GITIGNORE_MARKER)
            head_part, tail_part = text[:marker], text[marker:]
            head_part = head_part.rstrip('\n') + '\n' + GITIGNORE_REINCLUDE + '\n'
            tail_lines = tail_part.split('\n')
            first, rest = tail_lines[0], [x for x in tail_lines[1:] if x]
            rest = sorted(set(rest) | {hunks_escape(f[len('level_generation'):]) for f in over})
            new_text = head_part + first + '\n' + ''.join(x + '\n' for x in rest)
            sha = git('hash-object', '-w', '--stdin', '--path', gi,
                      input=new_text.encode('utf-8', 'surrogateescape')).decode().strip()
            git('update-index', '--add', '--cacheinfo', f'100644,{sha},{gi}', env=env)
            entries.append((gi, f're-include lines for the Hesper project + {len(over)} over-limit paths in the tail'))
            with open(C / 'paths' / f'{n:02d}-{c["key"]}.over_limit.txt', 'w') as f_:
                for o in over:
                    f_.write(o + '\n')
        files = [f for f in files if f not in applied]  # a shared file comes only through its hunks
        if files:
            git('update-index', '--add', '-z', '--stdin', env=env,
                input=('\0'.join(files) + '\0').encode('utf-8', 'surrogateescape'))
            entries += [(f, 'whole') for f in files]
        # 3. The re-extracted templates
        if c.get('pots'):
            if not args.pots:
                entries.append(('assets_dev/languages/templates/{hesper,engine}.pot', 'PENDING re-extraction'))
            else:
                for name in ('hesper.pot', 'engine.pot'):
                    src = Path(args.pots) / name
                    sha = git('hash-object', '-w', str(src)).decode().strip()
                    path = f'assets_dev/languages/templates/{name}'
                    git('update-index', '--add', '--cacheinfo', f'100644,{sha},{path}', env=env)
                    entries.append((path, f'from {src}'))
        if c.get('pointer'):
            entries.append(('assets_source', 'gitlink to the submodule commit of the Hesper sources (made first)'))
        tree = git('write-tree', env=env).decode().strip()
        # sizes
        numstat = git('diff-tree', '-r', '--numstat', prev, tree).decode('utf-8', 'surrogateescape')
        plus = minus = binary = 0
        for line in numstat.splitlines():
            a, b, _ = line.split('\t', 2)
            if a == '-':
                binary += 1
            else:
                plus += int(a)
                minus += int(b)
        raw = git('diff-tree', '-r', prev, tree).decode('utf-8', 'surrogateescape').splitlines()
        new_shas = [line.split()[3] for line in raw if line.startswith(':')]
        size = 0
        if new_shas:
            out = git('cat-file', '--batch-check=%(objectsize)', input=('\n'.join(new_shas) + '\n').encode())
            size = sum(int(x) for x in out.split())
        with open(C / 'paths' / f'{key}.txt', 'w') as f:
            for p, how in sorted(entries):
                f.write(f'{p}\t{how}\n')
        # patch + check (text commits)
        check = 'path list (update-index --add)'
        if size and size <= PATCH_LIMIT and c['key'] not in ('world', 'world-models', 'android'):
            patch = git('diff-tree', '-p', '--binary', '--full-index', prev, tree)
            pf = C / 'patches' / f'{key}.patch'
            pf.write_bytes(patch)
            git('read-tree', prev, env=env)
            r = subprocess.run(['git', '-C', str(REPO), 'apply', '--cached', '--check', str(pf)],
                               env={**os.environ, **env}, capture_output=True)
            if r.returncode != 0:
                check = 'APPLY CHECK FAILED: ' + r.stderr.decode(errors='replace')[:500]
                git('read-tree', tree, env=env)
            else:
                git('apply', '--cached', str(pf), env=env)
                again = git('write-tree', env=env).decode().strip()
                check = 'git apply --cached --check ok, same tree' if again == tree else 'TREE DIFFERS after apply'
        report.append(dict(n=n, key=c['key'], title=c['title'], tree=tree, paths=len(entries), plus=plus,
                           minus=minus, binary=binary, bytes=size, check=check))
        print(f"{key:24s} paths {len(entries):5d}  +{plus} -{minus}  bin {binary:5d}  {size / 2**20:9.1f} MiB  {check}")
        prev = tree
    # biggest blobs in the final tree, among the changed paths
    big = []
    for line in git('diff-tree', '-r', head_tree, prev).decode('utf-8', 'surrogateescape').splitlines():
        meta, path = line.split('\t', 1)
        sha = meta.split()[3]
        sz = int(git('cat-file', '-s', sha).decode())
        if sz > 50 * 2**20:
            big.append((sz, path))
    big.sort(reverse=True)
    result = dict(head=git('rev-parse', 'HEAD').decode().strip(), head_tree=head_tree, final_tree=prev,
                  commits=report, over_50_mib=[(s, p) for s, p in big],
                  over_95_mib=[(s, p) for s, p in big if s > 95 * 2**20])
    # assets_source scratch index
    if not args.skip_submodule:
        sub = REPO / 'assets_source'
        senv = {'GIT_INDEX_FILE': str(CP / 'index_assets_source')}
        if (CP / 'index_assets_source').exists():
            (CP / 'index_assets_source').unlink()
        git('read-tree', 'HEAD', env=senv, repo=sub)
        sfiles = ls_files(SUBMODULE_PATHS, repo=sub)
        git('update-index', '--add', '-z', '--stdin', env=senv, repo=sub,
            input=('\0'.join(sfiles) + '\0').encode('utf-8', 'surrogateescape'))
        stree = git('write-tree', env=senv, repo=sub).decode().strip()
        shead = git('rev-parse', 'HEAD^{tree}', repo=sub).decode().strip()
        changed = set(git('diff-tree', '-r', '--name-only', shead, stree, repo=sub).decode('utf-8', 'surrogateescape')
                      .split('\n')) - {''}
        sizes = []
        for line in git('ls-tree', '-r', '-l', stree, repo=sub).decode('utf-8', 'surrogateescape').splitlines():
            meta, path = line.split('\t', 1)
            if path in changed:
                sizes.append((int(meta.split()[3]), path))
        with open(C / 'paths' / '00-assets_source.txt', 'w') as f:
            for p in sfiles:
                f.write(p + '\n')
        result['assets_source'] = dict(head=git('rev-parse', 'HEAD', repo=sub).decode().strip(), tree=stree,
                                       paths=len(sfiles), bytes=sum(s for s, _ in sizes),
                                       over_95_mib=[(s, p) for s, p in sizes if s > 95 * 2**20],
                                       largest=max(sizes) if sizes else None)
        print(f"00-assets_source        paths {len(sfiles):5d}  {sum(s for s, _ in sizes) / 2**20:9.1f} MiB  "
              f"largest {max(sizes) if sizes else None}")
    json.dump(result, open(C / 'split.json', 'w'), indent=1)
    print('final tree', prev, 'over 95 MiB:', result['over_95_mib'])


if __name__ == '__main__':
    main()
