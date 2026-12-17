## Notes on the capture

- **Frustum culling (viewer fault, not a model fault).** The review viewers merge held props into the skinned LOD0
  mesh as extra primitives. three.js culls each skinned primitive by the bounding sphere of the pose it was first
  drawn in, so in a close-up a prop vanishes once the hand has swung away from where it stood at load (the troll's
  club disappeared from its fist at the Attack contact frame). Every sheet here was captured with culling turned off
  on the model (`capture.mjs` patches the served `review.js`; nothing on disk changes). The review viewers themselves
  still have the fault, so a prop missing from a close-up in a review viewer is not evidence by itself.
- **Props missing from the review viewers.** The review viewers of winged_priest (crescents on Socket_Back),
  crusader (sword), troll (club), wraith (dagger) and gorgon (bow and arrow) do not show the props their bindings
  attach. These families were captured from audit copies under `<family>/viewer/` with the bound props added the
  same way the other viewers add theirs (`scripts/make_viewer.py`; `AUDIT_COPY.json` lists what was added).
- **dire_wolf** reuses mm8_wolf; it was captured from that project's review viewer without a lease (the project has
  no progress file of its own).
- **plate_woman** is superseded by plate_woman_n; it is captured as installed, with plate_woman_n's clip bindings.
- **fire_elemental** `*_body` tiers are the body without the flame shell, shown by the review viewer as separate
  entries; they are captured as extra tiers.
- Props that have no geometry in the viewer GLB get no grip shots: winged_priest's Staff joint and water_spirit's Bow
  joint carry nothing.
- Families without foot joints (archpriest, eye, water_spirit, gorgon, wraith, ancient_vampire) get feet shots of
  the lowest 18 % of the body with the floor.
- Where a label says "turned N deg: view blocked", the named view was hidden behind other parts and the camera was
  turned about the vertical axis until the subject was clear; "partly behind other parts" means no turn cleared it.
