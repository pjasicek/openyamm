#!/usr/bin/env python3
"""Lane R36 (release 3.6): attribute every changed and untracked path of the working tree to a commit, a hunk split,
the excluded list or the ask list. Reads only; never touches an index.

Inputs: work/modified.txt (git diff --name-only HEAD), work/untracked.txt (git ls-files -o --exclude-standard, the big
local folders left out by pathspec), work/tags.tsv (hunk tags of the shared code files: id, commit key, note).
Output: work/attribution.tsv: <kind M|?>\t<path>\t<action>\t<reason>; action = commit:<key> | hunks | exclude | ask.
A path whose hunks all carry one key is a whole-file commit of that key; a path with hunks of several keys is `hunks`.
"""
import collections
import json
import re
import sys
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
R = REPO / 'level_generation/projects/hesper_hive/lanes/R36'
W = R / 'work'

X = 'exclude'
ASK = 'ask'

# (regex, action, reason). First match wins.
RULES = [
    # ---- local, generated, scratch
    (r'^(\.creature_3d_write\.lock|\.openyamm-editor\.ini|MMERGE_QUEST_COMPLETION_INVENTORY\.pdf|c27_xith\.log|cd_1\.txt|'
     r'dc_diag\.json|files\.txt|followup\.pid|gmon\.out|mm9_notes\.txt|mm9_openyamm_exporter_runtime\.patch|'
     r'openyamm2_0_reddit\.txt|openyamm_logo_big\.png|openyamm_logotext_big\.png|reddit_post(_2)?\.txt|sess-\d\.txt|'
     r'session-blvs\.txt|session-monsters-prompt\.txt|sessions_work_wip\.txt|settings\.ini\.bak|settings\.ini\.rel|'
     r'table_g\.yml|trailer\.txt)$', X, 'root scratch file (log, notes, posts, pid, image, settings copy, lock)'),
    (r'^CLAUDE\.md$', X, 'root CLAUDE.md: never tracked in any commit of the history (local Claude instructions)'),
    (r'^settings\.ini$', X, "the user's local settings"),
    (r'^re_mm8/re_mm8\.zip$', X, 'local archive of the reverse-engineering folder'),
    (r'(^|/)\.build_world\.lock$|(^|/)queue1\.pid$', X, 'lock / pid file'),
    (r'^assets_dev/worlds/hesper/\.package_files$', X, "build.py's package list (H-111: never committed)"),
    (r'^level_generation/creatures/lod_repair_claude/scripts/test_emissive_transfer\.py$', X,
     'test_emissive_transfer.py: no lane names it (the orchestrator: leave out)'),
    (r'^devdocs/xeen/run\.sh$', X, 'a lane\'s run helper with hard-coded output/ paths (scratch)'),
    (r'^level_generation/projects/hesper_hive/lanes/R36/', X, "this lane's own records (written after the trees)"),
    (r'^level_generation/projects/hesper_hive/lanes/HR/commits/(paths/|split\.json$)', X,
     "lane HR's generated path lists and split.json (HR committed only its MANIFEST, ATTRIBUTION, CHECKS and tools)"),
    (r'^tools/net_spike/', ASK, 'the co-op transport spike of 2026-11-19, never committed through 3.3-3.5; tracked docs '
     'link to tools/net_spike/README.md'),

    # ---- MM9 Training Hall
    (r'^(assets_dev/worlds/mm9/maps/traininghall\.(lighting|scene\.yml)|devdocs/agents/MM9_GENERATED_MAP_FILES\.md|'
     r'level_generation/projects/mm9r_common/dungeon/movers\.py|level_generation/projects/mm9r_traininghall/overrides\.yml|'
     r'tests/scenarios/mm9/traininghall_pushers_push\.yml)$', 'commit:mm9-hall', 'MM9 Training Hall pushers'),
    # ---- MAW MM9 artifact weapons
    (r'^(assets_dev/engine/rulesets/maw/worlds/mm9/(balance|item_bases)\.yml|devdocs/maw/MM9_BALANCE_DESIGN\.md|'
     r'tests/scenarios/mm9/maw_artifact_weapons\.yml|tools/maw/mm9_balance\.py)$', 'commit:maw-mm9',
     "MAW: MM9's artifact, relic and set weapons"),
    # ---- MM6
    (r'^(assets_dev/worlds/mm6/events/maps/(6d07|6d13|cd1)_mmmerge\.lua|tests/scenarios/mm6/castle_alamos_password_plate\.yml|'
     r'tests/ScriptedMapRegressionTests\.cpp)$', 'commit:mm6', 'MM6 MMMerge supplements: map var numbers'),
    # ---- engine fixes from Xeen's fifth archive: scenarios on MM6 and Xeen maps
    (r'^tests/scenarios/(mm6/(fixture_corner_6d06_torch|outdoor_actor_tree_oute3)|'
     r'xeen/(fixture_corner_dd12_sconce|fixture_corner_xd12_torch|outdoor_actor_d2_mushrooms|outdoor_hidden_face_not_used|'
     r'dd06_spirit_lash_reach|dd25_save_free_in_town))\.yml$', 'commit:engine',
     'scenario of an engine fix (D-208, D-209, F82, DD-06, DD-25)'),
    (r'^devdocs/maw/DEVIATIONS\.md$', 'commit:engine', 'MAW deviations 206, 207'),
    (r'^(devdocs/maw/XEEN_SUPPORT\.md|tests/scenarios/xeen/maw_shaman_leafpoint\.yml)$', 'commit:xeen-world',
     'MAW in Xeen: Leafpoint (xeen_common.lua)'),
    # ---- co-op
    (r'^(game/coop/|tests/Coop|tests/scenarios/coop/|tools/coop_local/|devdocs/plans/MULTIPLAYER_|AGENTS\.md$|'
     r'tests/scenarios/README\.md$|devdocs/INDOOR_DESTRUCTIBLES\.md$|tests/IndoorMovingFloorRuntimeTests\.cpp$)',
     'commit:coop', 'co-op'),
    # ---- voice lines (engine)
    (r'^(game/gameplay/VoiceLineQueue\.(h|cpp)|tests/VoiceLineQueueTests\.cpp|tools/l10n\.py)$', 'commit:voice',
     'evt.PlayVoiceLine'),
    # ---- Map Studio
    (r'^openyamm-studio/', 'commit:studio', 'Map Studio (Xeen session)'),
    # ---- engine model textures and texture classes
    (r'^assets_dev/engine/models/texture_classes\.yml$', 'commit:xeen-tools', "texture classes: Xeen's door textures (texture fit)"),
    (r'^assets_dev/engine/models/textures/', 'commit:engine-tex', 'engine model textures re-cooked'),
    (r'^assets_cooked/android/engine/models/textures/', 'commit:engine-tex', 'engine model textures re-cooked (Android)'),
    # ---- Xeen
    (r'^assets_cooked/android/worlds/xeen/', 'commit:xeen-world', "Android cooks of Xeen's two new models"),
    (r'^assets_dev/worlds/xeen/', 'commit:xeen-world', 'the Xeen world package'),
    (r'^assets_dev/engine/rulesets/maw/maps/xeen_', 'commit:xeen-world', "MAW's pack reserve of a rebuilt Xeen map"),
    (r'^tests/(scenarios|playthrough)/xeen/', 'commit:xeen-world', 'Xeen scenarios and playthrough'),
    (r'^tools/xeen/', 'commit:xeen-tools', 'Xeen tools and checks'),
    (r'^level_generation/(projects/xeen|creatures/xeen_tiers_claude|decorations/xeen_mermaid_claude)/', 'commit:xeen-tools',
     'Xeen project sources'),
    (r'^devdocs/xeen/', 'commit:xeen-docs', 'Xeen records: briefs, lanes, reviews, decisions'),
    # ---- Hesper
    (r'^assets_dev/worlds/hesper/', 'commit:hesper-world', 'Hesper world package'),
    (r'^level_generation/(projects/hesper_hive|sounds/hh_[a-z0-9_]+)/', 'commit:hesper-project', 'Hesper project'),
    (r'^level_generation/\.gitignore$', 'commit:hesper-project', 'level_generation/.gitignore: HEAD + update_gitignore.py'),
    # ---- guides
    (r'^tools/(oy_guide|mm678_site|maw_site|mm9_site|xeen_site|hesper_site)/', 'commit:guides', 'guide websites'),
    # ---- languages
    (r'^assets_dev/languages/templates/', 'commit:languages', 're-extracted from the final tree'),
    (r'^assets_source$', 'commit:pointer', 'submodule pointer'),
]


def load_tags():
    tags = {}
    for line in open(W / 'tags.tsv'):
        parts = line.rstrip('\n').split('\t')
        tags[parts[0]] = parts[1]
    return tags


def main():
    tags = load_tags()
    file_keys = collections.defaultdict(set)
    for hid, key in tags.items():
        file_keys[hid.split('#')[0]].add(key)
    rows = []
    for kind, name in (('M', 'modified.txt'), ('?', 'untracked.txt')):
        for path in (W / name).read_text().split('\n'):
            if not path:
                continue
            if path in file_keys:
                keys = file_keys[path]
                if len(keys) == 1:
                    rows.append((kind, path, f'commit:{next(iter(keys))}', 'hunk tags: one topic'))
                else:
                    rows.append((kind, path, 'hunks', 'hunks of ' + '+'.join(sorted(keys))))
                continue
            for rx, action, reason in RULES:
                if re.search(rx, path):
                    rows.append((kind, path, action, reason))
                    break
            else:
                rows.append((kind, path, 'UNASSIGNED', ''))
    with open(W / 'attribution.tsv', 'w') as f:
        for row in rows:
            f.write('\t'.join(row) + '\n')
    count = collections.Counter(r[2] for r in rows)
    for k, v in sorted(count.items()):
        print(f'{v:5d} {k}')
    un = [r[1] for r in rows if r[2] == 'UNASSIGNED']
    for p in un[:80]:
        print('UNASSIGNED', p)


if __name__ == '__main__':
    main()
