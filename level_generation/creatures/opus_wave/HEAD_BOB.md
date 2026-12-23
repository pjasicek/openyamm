# Head movement in walks and runs (user, 2026-12-23)

The user: "for walking, running etc. check head bobbing if it is not out of norm, e.g. lizardman villager's is."

`bob.py` measures every installed walk and run (table of 23 Dec: `bob_20261223.txt`; it reads the files named in `viewer/data.js`, so point a copy at a candidate).
All travel is in % of the head joint's height.

| Limit | up/down | sideways | nod | tilt | rises per cycle | quick |
|---|---|---|---|---|---|---|
| Walk | 4.0 | 4.5 | 6 deg | 6 deg | 2 | 0.8 |
| Run, sprint | 5.5 | 5.0 | 7 deg | 7 deg | 2 | 0.8 |

Aim well inside, about 2.5-3.5 up and 2-3.5 sideways in a walk, not at the limit. Not at zero either: a head on rails looks as wrong.

## How
1. Find the cause first: the donor clip, a floor or foot correction that shoves the pelvis (sudden jumps), or a trunk that swings with a neck that does not counter it.
2. Pelvis: scale its up/down and sideways travel about the cycle mean, smooth over the whole loop, and solve the legs again so that planted feet stay where they are. A jerky bounce is low-passed (keep the first two or three harmonics of the cycle), never cut frame by frame.
3. Trunk and neck: reduce the side lean along the spine, then let neck and head take back most of the rest, so the face stays nearly level and looks ahead.
4. Keep the character: heavy ones may stay heavier than light ones, inside the limits. Stride length, clip length, arm swing and weapon path stay; loop start = loop end.
5. Afterwards: gait gate, feet on the floor, hair/horns/beard/plume/weapon against the body on every frame, and one-shots untouched.

## Report
`bob.py` line before and after, the head's up and side curve at 16 points, a front and a side strip old / installed / candidate, and the gates. Back up the installed files; do not install before the lead has answered.
Rules: `ASTRA_TIPS.md`, `on_server.sh` / `heavy3.sh`, no commits, never clean `work/`, no source clip names in tracked files.
