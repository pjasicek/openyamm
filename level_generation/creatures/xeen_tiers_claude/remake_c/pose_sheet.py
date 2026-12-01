#!/usr/bin/env python3
"""Contact sheet of a body with its attachments, in the bind pose and at clip times, from several sides.

    pose_sheet.py <model.glb> <out.png> --skin S --attach <glb>@<node>[#skin] ... [--poses bind,Standing:0,Attack:0.5]
                  [--views front,left,back,three] [--size 260]

A pose `Clip:f` with f below 1.5 and a dot is a fraction of the clip's length when written `Clip:%0.5`; plain numbers
are seconds."""
import argparse

import numpy as np
from PIL import Image, ImageDraw

import scene_lib as sl
from tier_textures import linear_to_srgb     # noqa: E402 (path set by scene_lib)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('out')
    ap.add_argument('--skin')
    ap.add_argument('--attach', action='append', default=[])
    ap.add_argument('--poses', default='bind')
    ap.add_argument('--views', default='front,left,back,three')
    ap.add_argument('--size', type=int, default=260)
    ap.add_argument('--yaw', type=float, default=0.0)
    ap.add_argument('--focus', help='node:radius - draw only triangles within radius of that node (a close-up)')
    args = ap.parse_args()
    model = sl.Model(args.model)
    poses = args.poses.split(',')
    views = args.views.split(',')
    s = args.size
    sheet = Image.new('RGB', (s * len(views), (s + 14) * len(poses)), (92, 92, 98))
    draw = ImageDraw.Draw(sheet)
    cache = {}
    for pi, pose in enumerate(poses):
        clip, time = None, 0.0
        if pose != 'bind':
            clip, t = pose.split(':')
            time = model.clip_length(clip) * float(t[1:]) / 100.0 if t.startswith('%') else float(t)
        worlds = model.worlds(clip, time)
        parts = [model.skinned_mesh(worlds, variant=args.skin, cache=cache)]
        parts = [(p[0], p[1], p[2], p[4]) for p in parts]
        for spec in args.attach:
            glb, rest = spec.split('@')
            node, _, skin = rest.partition('#')
            parts.append(sl.static_mesh(glb, worlds[model.by_name[node]], skin or args.skin))
        if args.focus:
            fnode, _, frad = args.focus.rpartition(':')
            centre = worlds[model.by_name[fnode]][:3, 3]
            kept = []
            for tris, nors, uvs, tex in parts:
                keep = [np.linalg.norm(t.mean(1) - centre, axis=1) < float(frad) for t in tris]
                kept.append(([x[k] for x, k in zip(tris, keep)], [x[k] for x, k in zip(nors, keep)],
                             [x[k] for x, k in zip(uvs, keep)], tex))
            parts_drawn = kept
        else:
            parts_drawn = parts
        for vi, view in enumerate(views):
            rgb, cov = sl.render_parts(parts_drawn, view, s, yaw_offset=args.yaw)
            img = Image.fromarray((np.clip(linear_to_srgb(rgb), 0, 1) * 255).astype(np.uint8))
            sheet.paste(img, (vi * s, pi * (s + 14) + 14), Image.fromarray((cov * 255).astype(np.uint8)))
        draw.text((4, pi * (s + 14) + 1), '%s (%.2fs)  %s' % (pose, time, ' '.join(views)), fill=(255, 255, 255))
    sheet.save(args.out)
    print('WROTE', args.out)


if __name__ == '__main__':
    main()
