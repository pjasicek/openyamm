#!/usr/bin/env python3
"""Attribute every changed and untracked path (git status, top level and assets_source) for the Hesper split.

Writes work/attribution.tsv: <status>\t<path>\t<owner>\t<action>\t<reason>. Code files come from the hunk tags
(work/tags_*.tsv): whole Hesper, whole other, or a patch. Reads only; never touches an index.
"""
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
C = REPO / 'level_generation/projects/hesper_hive/lanes/HR/commits'
W = C / 'work'

# (regex on the path, owner, action, reason). First match wins. action: commit:<key> | exclude | patch:<key> | ask
RULES = [
    # ---- Hesper data and assets
    (r'^assets_dev/worlds/hesper/$', 'hesper:HR', 'commit:world', 'the world package, written by build.py (H-104); models/ and .package_files apart'),
    (r'^assets_dev/engine/rulesets/maw/worlds/hesper/$', 'hesper:HR', 'commit:engine_data', "MAW's Hesper files written by build.py"),
    (r'^assets_dev/engine/terrain_materials/(glass_obsidian|slag_crust|hh_[a-z_]+)/$', 'hesper:HR', 'commit:engine_data', "Hesper's six cooked terrain layers"),
    (r'^assets_dev/engine/icons_x2/map-entrance(-hover)?\.png$', 'hesper:MK', 'commit:engine_data', 'entrance glyphs (MK)'),
    (r'^assets_dev/engine/(icon_packages\.txt|terrain_materials/library\.yml|data_tables/texture_frame_data\.txt|rulesets/maw/ruleset\.yml)$', 'hesper:HR', 'commit:engine_data', "Hesper's opt-in engine rows (H-104)"),
    (r'^assets_dev/engine/ui/gameplay/town_portal\.yml$', 'hesper:ES+TP', 'commit:engine_data', 'Web of Worlds button (ES, TP)'),
    (r'^assets_dev/engine/effects/authored/library\.yml$', 'hesper:TY', 'commit:engine_data', 'openyamm:fx/ward_link (TY)'),
    (r'^assets_dev/engine/effects/(authored/projectile_library|projectiles)\.yml$', 'hesper:CV', 'commit:engine_data', "cannon plasma presets and Hesper's objects bindings (CV)"),
    (r'^assets_dev/languages/templates/hesper\.pot$', 'hesper:HR', 'commit:languages', 're-extracted from the scratch tree'),
    (r'^assets_dev/languages/templates/engine\.pot$', 'hesper+other', 'commit:languages', 're-extracted from the scratch tree (only committed code)'),
    (r'^assets_dev/languages/templates/(mm6|xeen)\.pot$', 'other', 'exclude', "re-extraction of other sessions' MM6 mmmerge Lua / Xeen texts"),
    (r'^assets_cooked/android/worlds/hesper/$', 'hesper:HR', 'commit:android', 'Android cooks of the world'),
    (r'^assets_cooked/android/engine/terrain_materials/(glass_obsidian|slag_crust|hh_[a-z_]+)/$', 'hesper:HR', 'commit:android', 'Android cooks of the six Hesper layers'),
    (r'^assets_cooked/android/worlds/xeen/', 'other:xeen', 'exclude', "Android cooks of Xeen's uncommitted xeen_m484.glb and xeen_deco_statue_mermaid.glb (cooked by HR's step 6; they go with Xeen's models)"),
    (r'^assets_cooked/android/engine/models/textures/', 'unattributed', 'exclude', 'engine model texture re-cooks no lane log names (H-111: never unattributed engine .oytex)'),
    (r'^assets_dev/engine/models/textures/', 'unattributed', 'exclude', 'engine model texture re-cooks (11-27 19:36), no lane log names them; same hashes as Xeen textures (H-111)'),
    (r'^assets_source$', 'hesper+other', 'commit:pointer', 'submodule pointer after the Hesper submodule commit'),
    (r'^tests/scenarios/implants_hidden_without_hesper\.yml$', 'hesper:HR', 'commit:project', 'runner named in its header (HR)'),
    (r'^tests/(MapEntranceTests)\.cpp$', 'hesper:MK', 'commit:mk-entrances', 'new unit tests'),
    (r'^tests/(MonsterLootEventRuntimeTests)\.cpp$', 'hesper:IL', 'commit:il-loot', 'new runtime tests'),
    (r'^game/gameplay/GameplayWardLink\.h$', 'hesper:TY', 'commit:ty-ward', 'new'),
    (r'^game/tables/MapEntranceTable\.(h|cpp)$', 'hesper:MK', 'commit:mk-entrances', 'new'),
    (r'^game/ui/GameplayMapEntrances\.(h|cpp)$', 'hesper:MK', 'commit:mk-entrances', 'new'),
    (r'^tools/(liquid_files)\.py$', 'hesper:HR', 'commit:tools', 'new (HR)'),
    (r'^tools/map_entrances\.py$', 'hesper:MK', 'commit:tools', 'new (MK)'),
    (r'^tools/hesper_site/$', 'hesper:HG+HF', 'commit:tools', "the Hesper guide's builder (HG, HF, BL); __pycache__ ignored"),
    (r'^tools/mm9_site/web/(app\.js|style\.css)$', 'hesper:HG+HF', 'commit:tools', 'shared guide front end: hideSections, pages, quest groups; .imp block (HG, HF)'),
    (r'^tools/(cook_android\.sh|cook_surface_textures\.py|terrain_materials\.py|packaging/packs\.yml|lighting/(bake_assets|bake_indoor|bake_outdoor|test_bake_assets)\.py)$', 'hesper:HR', 'commit:tools', 'world liquids readers, cooks and packs (HR)'),
    (r'^tools/fx/generate_projectile_effects\.py$', 'hesper:CV', 'commit:tools', 'plasma_orb / plasma_blast presets (CV)'),
    (r'^(\.github/workflows/packages\.yml|packaging/RELEASE\.md)$', 'hesper:HR', 'commit:tools', 'sparse checkout + sizes (HR)'),
    (r'^devdocs/hesper/$', 'hesper', 'commit:devdocs', 'Hesper guides'),
    (r'^devdocs/(ENERGY_SHIELDS_AND_RELATIONS|WORLD_DECORATION_CONTRIBUTIONS|PROJECTILE_VFX_ALL_PROPOSAL)\.md$', 'hesper:ES+TY/HR/CV', 'commit:devdocs', 'feature docs'),
    (r'^devdocs/INDOOR_DESTRUCTIBLES\.md$', 'hesper:TY+other:coop', 'patch:devdocs', 'TY hunks only; the "Co-op" section is the co-op session'),
    (r'^devdocs/maw/DEVIATIONS\.md$', 'hesper:MG+other:xeen', 'patch:devdocs', 'row 208 (MG); rows 206, 207 are Xeen (DD-25, DD-06)'),
    (r'^level_generation/projects/hesper_hive/$', 'hesper', 'commit:project', 'the project (level_generation/.gitignore rules + update_gitignore.py limit)'),
    (r'^level_generation/(creatures|props)/hh_[a-z0-9_]+/$', 'hesper', 'commit:project', 'hh_* asset project'),
    (r'^level_generation/props/items_hesper_hh_claude/$', 'hesper:GI', 'commit:project', 'ground items project'),
    (r'^level_generation/sounds/hh_[a-z0-9_]+/$', 'hesper', 'commit:project', 'Hesper sound project'),
    (r'^level_generation/ui/(hesper_lava_walk_20261125|map_entrance_marker_20261127)/$', 'hesper', 'commit:project', 'Hesper UI art project'),
    (r'^level_generation/ui/hesper_paperdoll/', 'hesper:KP', 'commit:project', 'paper-doll project (KP)'),
    (r'^level_generation/creatures/REDUCTION_LEDGER\.md$', 'hesper:MR', 'commit:project', "three Hesper rows (MR)"),
    # ---- other sessions
    (r'^(assets_dev/worlds/xeen|devdocs/xeen|tools/xeen/|tools/xeen_site/|level_generation/projects/xeen/|level_generation/creatures/xeen_tiers_claude/|level_generation/decorations/xeen_mermaid_claude/|tests/scenarios/xeen/|tests/playthrough/xeen/)', 'other:xeen', 'exclude', 'Xeen session'),
    (r'^assets_dev/engine/rulesets/maw/maps/xeen_', 'other:xeen', 'exclude', 'Xeen MAW pack reserve'),
    (r'^assets_dev/engine/models/texture_classes\.yml$', 'other:xeen', 'exclude', 'texture classes (11-27 03:12, Xeen texture fit)'),
    (r'^devdocs/maw/XEEN_SUPPORT\.md$', 'other:xeen', 'exclude', 'Xeen (Leafpoint)'),
    (r'^assets_dev/worlds/mm6/events/maps/.*_mmmerge\.lua$', 'other:mm6-mmmerge', 'exclude', "another session's MM6 MMMerge Lua (18:18; the known failing unit test)"),
    (r'^(assets_dev/engine/rulesets/maw/worlds/mm9/|tools/maw/mm9_balance\.py|devdocs/maw/MM9_BALANCE_DESIGN\.md|tests/scenarios/mm9/maw_artifact_weapons\.yml)', 'other:maw-mm9', 'exclude', 'MAW MM9 artifact weapons session'),
    (r'^(assets_dev/worlds/mm9/maps/traininghall\.|level_generation/projects/mm9r_|devdocs/agents/MM9_GENERATED_MAP_FILES\.md|tests/scenarios/mm9/traininghall_)', 'other:mm9-traininghall', 'exclude', 'MM9 Training Hall pushers session'),
    (r'^(game/coop/|tests/Coop|tests/scenarios/coop/|tools/coop_local/|devdocs/plans/MULTIPLAYER_|AGENTS\.md$|tests/scenarios/README\.md$|tools/net_spike/)', 'other:coop', 'exclude', 'co-op session'),
    (r'^(tools/oy_guide/|tools/(maw|mm9|mm678)_site/(README\.md|deploy\.sh|site_config\.yml|capture_monsters\.py|capture_shots\.py))', 'other:guide', 'exclude', "the OpenYAMM Guide session (books merged 11-27; HG's hesper BOOKS entry in tools/oy_guide/build.py goes with it)"),
    (r'^openyamm-studio/(core/ContactFaces\.(h|cpp)|tests/ContactFacesTests\.cpp)$', 'other:xeen', 'exclude', 'D-213 (xeen-fb7-studio2)'),
    (r'^tests/scenarios/mm6/', 'other:mm6', 'exclude', 'MM6 scenarios of other sessions'),
    (r'^settings\.ini$', 'other:user', 'exclude', 'local settings'),
    (r'^(build-[^/]+/|third_party/(DLSS5VKLayer|dlss|rizin|rz-ghidra)/|tmp/|review/|showcase/|certificates/|codex/|assets_hd/|\.claude/|re_mm8/re_mm8\.zip)', 'other', 'exclude', 'build trees, local tools, scratch'),
    (r'^[^/]+$', 'other', 'exclude', 'root scratch file (logs, notes, posts, pids, images, settings copies)'),
    (r'^design/$', 'ask', 'ask', 'design/kreegan_world (6.4 GB, 10-19..10-29): the old Hesper design and music sources (H-101 reads hes_music_crown from it); never tracked'),
    (r'^level_generation/projects/hesper/$', 'ask', 'ask', 'the 11-23 "Hesper in OpenYAMM Studio" Starport Reach expedition project, superseded by hesper_hive; never tracked'),
    (r'^level_generation/creatures/lod_repair_claude/scripts/test_emissive_transfer\.py$', 'ask', 'ask', '11-24 test of the shared LOD repair tool; no lane log names it'),
    (r'^tests/scenarios/xeen/', 'other:xeen', 'exclude', 'Xeen'),
]

SUBMODULE_RULES = [
    (r'^worlds/hesper/$', 'hesper', 'commit:source', 'model sources, x4 face masters, ground items'),
    (r'^engine/terrain_materials/hh_[a-z_]+/$', 'hesper:HR', 'commit:source', 'derived Hesper layer sources (hh_terrain.py DERIVED)'),
    (r'^engine/icons_x2/obsidian_(action_implants|implant_socket_locked|implant_socket_open|implants_body)\.png$', 'hesper:KU/KI2', 'commit:source', 'implant UI icon sources (the cooked icons are in 3.5)'),
    (r'^engine/terrain_materials/(ice/|sources\.yml$)', 'other:xeen', 'exclude', "Xeen's ice layer (D-6.3, 11-20)"),
    (r'^engine/models/mm[678]_deco_', 'other', 'exclude', 'MM6-MM8 decoration model sources (11-20..11-23), not Hesper'),
    (r'^worlds/mm7/surface_materials/', 'other', 'exclude', 'MM7 surface material sources (11-20)'),
]


def status(repo, *extra):
    out = subprocess.run(['git', '-C', str(repo), 'status', '--porcelain=v1', '-z', *extra], check=True,
                         capture_output=True).stdout.decode('utf-8', 'surrogateescape')
    items = [x for x in out.split('\0') if x]
    return [(x[:2], x[3:]) for x in items]


def code_verdicts():
    tags = {}
    for tsv in sorted(W.glob('tags_[ABC].tsv')):
        for line in tsv.read_text().splitlines():
            if not line.strip() or line.startswith('#'):
                continue
            parts = line.split('\t')
            tags[parts[0]] = parts[1]
    per_file = collections.defaultdict(set)
    for hid, tag in tags.items():
        per_file[hid.rsplit('#', 1)[0]].add(tag)
    return per_file


def last_how():
    how = {}
    for f in sorted((C / 'paths').glob('[0-9][0-9]-*.txt')):
        if f.name.endswith('.add.txt') or f.name.endswith('.over_limit.txt'):
            continue
        for line in f.read_text().splitlines():
            if '\t' in line:
                p, h = line.split('\t', 1)
                how[p] = h
    return how


def classify(path, rules):
    for rx, owner, action, reason in rules:
        if re.search(rx, path):
            return owner, action, reason
    return None


def main():
    code = code_verdicts()
    code_files = set((W / 'code_files.txt').read_text().split())
    rows = []
    unknown = []
    for st, path in status(REPO):
        if path in code_files:
            tagset = code.get(path)
            if not tagset:
                rows.append((st, path, 'untagged', 'pending', 'hunk tags missing'))
                continue
            hesper = {t for t in tagset if not t.startswith('other') and t != 'MIXED'}
            other = {t for t in tagset if t.startswith('other')}
            final_how = last_how().get(path)
            if final_how == 'whole' and not other:
                rows.append((st, path, '+'.join(sorted(hesper)) or 'hesper', 'commit:code',
                             'whole file Hesper (several lanes, one hunk split between two of them)'))
            elif 'MIXED' in tagset or (hesper and other):
                rows.append((st, path, '+'.join(sorted(tagset)), 'patch', 'Hesper hunks only'))
            elif hesper:
                rows.append((st, path, '+'.join(sorted(hesper)), 'commit:code', 'whole file Hesper'))
            else:
                rows.append((st, path, '+'.join(sorted(other)), 'exclude', 'no Hesper hunk'))
            continue
        got = classify(path, RULES)
        if got is None:
            unknown.append((st, path))
            rows.append((st, path, 'unattributed', 'ask', 'no rule'))
        else:
            rows.append((st, path, *got))
    for st, path in status(REPO / 'assets_source'):
        got = classify(path, SUBMODULE_RULES)
        if got is None:
            unknown.append((st, 'assets_source/' + path))
            rows.append((st, 'assets_source/' + path, 'unattributed', 'ask', 'no rule'))
        else:
            rows.append((st, 'assets_source/' + path, *got))
    with open(W / 'attribution.tsv', 'w') as f:
        f.write('# status\tpath\towner\taction\treason\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    counts = collections.Counter(r[3].split(':')[0] for r in rows)
    print(dict(counts))
    for st, p in unknown:
        print('UNKNOWN', st, p)


if __name__ == '__main__':
    main()
