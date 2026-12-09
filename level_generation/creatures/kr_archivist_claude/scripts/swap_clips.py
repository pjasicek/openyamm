"""C-10 Archivist (from kr_archivist_claude, stint 8): move a later build version's clips into a layout's blend (the geometry, layout and paid paint stay):
every action of work/<version>/rigged.blend replaces the action and the NLA track of the same name in
work/<layout>/rigged.blend (kr_shared/rigid.py keys one NLA track per clip; export.py exports the tracks). Run through
`kr_shared/bl.sh kr_archivist_claude swap_clips.py <layout> <version>` before export.py."""
import sys
from pathlib import Path

import bpy

PROJECT = Path(__file__).resolve().parents[1]
layout, version = sys.argv[sys.argv.index('--') + 1:][:2]
target = PROJECT / 'work' / layout / 'rigged.blend'
bpy.ops.wm.open_mainfile(filepath=str(target))
rig = bpy.data.objects['Archivist_Rig']
old_actions = {a.name: a for a in bpy.data.actions}
with bpy.data.libraries.load(str(PROJECT / 'work' / version / 'rigged.blend'), link=False) as (source, loaded):
    names = list(source.actions)
    loaded.actions = list(names)
for action, name in zip(loaded.actions, names):
    for track in list(rig.animation_data.nla_tracks):
        if track.name == name:
            rig.animation_data.nla_tracks.remove(track)
    old = old_actions.get(name)
    if old is not None and old is not action:
        bpy.data.actions.remove(old)
    action.name = name
    action.use_fake_user = True
    track = rig.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 0, action)
    slots = getattr(action, 'slots', None)
    if slots and hasattr(strip, 'action_slot'):
        strip.action_slot = slots[0]
    print('SWAPPED', name, tuple(round(v, 2) for v in action.frame_range), flush=True)
rig.animation_data.action = None
bpy.ops.wm.save_as_mainfile(filepath=str(target))
print('SAVED', target)
