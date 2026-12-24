#!/usr/bin/env python3
"""Empty prompts (F82, DD-05 p3 "why do i get this prompt here?", the player's pins 2026-11-27): a click that opens a
message window to say nothing.

  prompt.empty  error  a clicked map event (an installed xeen_<map>.lua event with a hover title) calls a once quest
                       hook whose spent line (`else_text`) says nothing ("Nothing here.", "... is empty.") in a message
                       window (the hook has no `else_status: true`). The second click on the thing opens a window with
                       a Close button for "Nothing here.". Fix: the map's event stops calling the spent hook (DD-05's
                       spared clerics' beds), or the hook says `else_status: true` (source/quests/<quest>.yml; its
                       line goes to the status line, as the map's own "Nothing here." finds do).

An event that reads the hook's own once bit (`IsQBitSet(QBit(<once>))`) calls it only while unspent and is not
looked at. Sites known and left are listed in KEPT (with a reason) and PENDING (a map or quest file waiting for its
owner); both are printed, neither fails.

Usage: tools/xeen/check_empty_prompts.py [--assets ROOT]   exit 1 on a finding not kept or pending.
"""
import argparse
import glob
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EMPTY = re.compile(r'^(nothing here\.?|.*\bis empty\.?)$', re.IGNORECASE)
# (map stem, event comment id, hook): why it is kept
KEPT = {}
# (map stem, hook): owner. The six found 2026-11-27 (DD-20's cages, DD-26's bed, X2's bank chest) took
# `else_status: true` (xeen-fb6-engine for A3).
PENDING = {}


def spent_window_hooks(assets):
    src = open(f'{assets}/worlds/xeen/events/common/xeen_quests.lua').read()
    out = {}
    for name, body in re.findall(r'XeenQuests\.hooks\["([^"]+)"\] = \{(.*?)\n\}', src, re.S):
        m = re.search(r'elseText = function\(\) return NPCText\(\d+, "(.*?)"\) end', body)
        once = re.search(r'once = (\d+)', body)
        if m and once and 'elseStatus = true' not in body and EMPTY.match(m.group(1)):
            out[name] = (m.group(1), once.group(1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--assets', default=f'{R}/assets_dev')
    a = ap.parse_args()
    hooks = spent_window_hooks(a.assets)
    bad = 0
    for path in sorted(glob.glob(f'{a.assets}/worlds/xeen/events/maps/xeen_*.lua')):
        stem = os.path.basename(path)[:-4]
        text = open(path).read()
        for eid, title, body in re.findall(r'-- (evt:\S+)\nRegisterEvent\(\d+, ("[^"]*"|nil),(.*?)\nend, ', text, re.S):
            if title == 'nil':
                continue
            for hook in re.findall(r'XeenQuests\.hook\("([^"]+)"\)', body):
                # the event reads the spent bit itself (either spelling the studio writes)
                if hook not in hooks or f'QBit({hooks[hook][1]})' in body or f'QuestBit({hooks[hook][1]})' in body:
                    continue
                where = f'{stem}: prompt.empty: {eid} ({title}) calls {hook}, spent line "{hooks[hook][0]}" in a window'
                if (stem, eid, hook) in KEPT:
                    print(f'{where}: kept ({KEPT[(stem, eid, hook)]})')
                elif (stem, hook) in PENDING:
                    print(f'{where}: pending ({PENDING[(stem, hook)]})')
                else:
                    print(where)
                    bad += 1
    print(f'{len(hooks)} once hooks show an empty spent line in a window; {bad} findings not kept or pending')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
