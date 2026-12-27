# motion_trace: does a clip move as it should?

Made on 25 December 2026 after the user found four faults that every gate had passed. All read the finished GLB
(`<model>_opus/ready/`); set the model and the clip in the script.

- `cloth_motion.py`: speed of the visible cloth per 1/30 s against its body part, and the share of points that turn back.
  Cloth that moves on while the body stands still, or turns back in most points frame after frame, jiggles.
- `arm_spin.py`: spin of the upper arm about its own axis against its swing. More spin than swing in a fast frame is a twist.
- `energy.py`: top hand speed (body heights per second), hips and chest, against other attacks. Good blows reach 5.5 to 6.6.
- `user_20261225/`: film strips of the faults.

Run all three before a character goes to the lead.

- `scan.py <glb>`: every clip of any model in one go (arm spin over 0.1 s, cloth joints that turn back, top hand speed). Start here.
- `robe_wobble.py <glb> <clip> ...`: robe on the real mesh (joints `Skirt*`, `Front*`, `Lock*`): points that turn back, points that jump.
