#!/usr/bin/env python3
"""Chests that refuse (F92, DD-04 p2 "it says the chair is empty, but i cannot loot the chest", the player's pins
2026-11-30): every chest event with a `condition` in the Xeen dungeon projects (devdocs/xeen/briefs/<map>/L4/wiring.yml)
against what it says when it stays shut.

  chest.silent         error  a conditional chest that says nothing when refused: no `else_effects`, no `locked_text`,
                              and its condition is not a quest hook with a `fail_text` (a hook called as the condition
                              shows its own line).
  chest.shut_for_good  error  a chest whose refusal is only a quest hook's `fail_text` while the hook's `requires`
                              holds a `not` term: once that bit is set the chest never opens again, and the hook's one
                              line goes on describing the state before it. DD-04's treasury opened only without a
                              peace: after a peace and Gettlewaithe's death the throne sent the player to it and it
                              answered "The throne is occupied." The map's `else_effects` must tell the states apart
                              itself (Lua that branches before it calls the hook), or the site stands in KEPT with the
                              reason its one line stays true.

Usage: tools/xeen/check_chest_refusals.py [--maps dd04,dd13 | all] [--list]   exit 1 on an error; --list prints every
conditional chest with its refusal.
"""
import argparse
import glob
import os
import re
import sys

import yaml

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BRIEFS = f'{R}/devdocs/xeen/briefs'
QUESTS = f'{R}/assets_dev/worlds/xeen/source/quests'
HOOK_CALL = re.compile(r'^XeenQuests\.hook\("([^"]+)"\)$')
# (map key, event id): why its one refusal line stays true
KEPT = {
    ('dd13', 'evt:strongbox'): "barred after the peace (Graalg gave his two disks then): \"Graalg is your friend. Graalg "
                               "would notice.\" holds while he is friendly, and a friendly Graalg takes no damage "
                               "(xeen_key_npcs.lua, D2 actor 22). A fort burned after the peace turns him: no bit says "
                               "he is dead, so the line cannot change (A3's, if it ever matters)",
}


def load(path):
    return yaml.safe_load(open(path)) if os.path.exists(path) else None


def hooks():
    """'<quest file stem>.<hook>' -> the hook, from the quest sources."""
    out = {}
    for path in glob.glob(f'{QUESTS}/*.yml'):
        stem = os.path.basename(path)[:-len('.yml')]
        for name, hook in ((load(path) or {}).get('hooks') or {}).items():
            out[f'{stem}.{name}'] = hook or {}
    return out


def has_not(condition):
    if isinstance(condition, dict):
        return 'not' in condition or any(has_not(v) for v in condition.values())
    if isinstance(condition, list):
        return any(has_not(v) for v in condition)
    return False


def bare_hook(effects):
    """The hook's name when the effects are one bare XeenQuests.hook("...") call, else None."""
    if not isinstance(effects, list) or len(effects) != 1 or not isinstance(effects[0], dict):
        return None
    m = HOOK_CALL.match(str(effects[0].get('lua') or '').strip())
    return m.group(1) if m else None


def check(key, all_hooks, listing):
    findings = []
    wiring = load(f'{BRIEFS}/{key}/L4/wiring.yml') or {}
    for event in wiring.get('events') or []:
        if event.get('preset') != 'chest' or event.get('condition') is None:
            continue
        refusal = event.get('else_effects')
        condition = event['condition']
        asked = bare_hook([condition]) if isinstance(condition, dict) else None
        if listing:
            print(f"{key}: {event['id']}: condition {condition}; refusal "
                  f"{refusal if refusal else event.get('locked_text') or ('the hook ' + asked if asked else None)}")
        if not refusal and not event.get('locked_text') and not (asked and all_hooks.get(asked, {}).get('fail_text')):
            findings.append(('chest.silent', 'error', f"{event['id']} stays shut without a word"))
        name = bare_hook(refusal)
        hook = all_hooks.get(name) if name else None
        if hook is not None and has_not(hook.get('requires')):
            kept = KEPT.get((key, event['id']))
            findings.append(('chest.shut_for_good', 'kept' if kept else 'error',
                             f"{event['id']} refuses with {name}'s one line \"{hook.get('fail_text')}\", and "
                             f"`requires` {hook.get('requires')} can end for good: "
                             + (f"kept: {kept}" if kept else "the map's else_effects must tell the states apart")))
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--maps', default='all')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    keys = sorted(os.path.basename(os.path.dirname(os.path.dirname(p))) for p in glob.glob(f'{BRIEFS}/*/L4/wiring.yml'))
    if a.maps != 'all':
        keys = a.maps.split(',')
    all_hooks = hooks()
    errors = chests = 0
    for key in keys:
        for rule, severity, what in check(key, all_hooks, a.list):
            errors += severity == 'error'
            print(f'{key}: {severity} {rule}: {what}')
    for key in keys:
        chests += sum(1 for e in (load(f'{BRIEFS}/{key}/L4/wiring.yml') or {}).get('events') or []
                      if e.get('preset') == 'chest' and e.get('condition') is not None)
    print(f'{errors} errors over {chests} conditional chests in {len(keys)} projects')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
