# Install list, mm7_m438 (Zombie, monsters 427 to 429)

INSTALLED 27 December 2026, committed 28 December; backup in `$D/work/before_install/`. All commands from the repository root; `D=level_generation/creatures/mm7_m438_astra`.

1. Back up into `$D/work/before_install/`: `mm7_m438.glb` from `assets_source/worlds/mm7/models/` and from `assets_dev/worlds/mm7/models/` and `assets_dev/worlds/mm7/models/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`
   - `mm7_m438.glb` `444fd3aad4fd76432bc96ef481c2d35d7937c3a87fce4218f1291baca27ddb0d`
   - `mm7_m438_forearm_astra.glb` `dd840a859bb84f8c6315b5ccb4e3e94cf085f546a814632c99267896af993bbd`
   - `actors_rows.patch` `e81bb4cd03bd2101886f236fc97754986014a67539d85ba9ec41905c0d4d2351`

   Triangles: Zombie 11,746, Zombie_LOD1 3,599, Zombie_LOD2 1,497, Zombie_LOD3 897, Zombie_Shadow 1,197, Zombie_LOD1_Shadow 997, Zombie_LOD2_Shadow 597, Zombie_LOD3_Shadow 347. Forearm: Sword 1,039, Sword_LOD1 519, Sword_LOD2 269, Sword_LOD3 135 (no shadow meshes).
3. The forearm first (a new file), then the body:
   `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm7_m438_forearm_astra.glb --world mm7`
   `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm7_m438.glb --world mm7`
   The old `mm7_m438_forearm.glb` stays: three Xeen zombie rows hold it. The Xeen zombies have their own body (`xeen_m438.glb`) and do not change.
4. Right after it the three rows (Zombie A, B, C). `assets_dev` files are hard links: `patch --dry-run -p1 < $D/ready/actors_rows.patch` first (clean on 27 December), then write the patched text as a new file and move it over `actors.yml`.
   If the dry run fails, the rows were changed meanwhile: take the values by hand: impact 0.600 s for `attack_melee` and `attack_ranged` (was 1.182), attachment `worlds/mm7/models/mm7_m438_forearm_astra.glb` on node `Sword`; everything else stays, also the strides 1.6091 (walk), 2.2022 (run), 3.5625 (sprint) and the look limits 45 / 25 degrees.
5. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, standing height (215.1 units, LOD3 215.1), one look in the game by day and in a dungeon: the forearm in the left fist, all three trouser colours, a blow and a death.
   The clips Walking and Running are in the file beside Walk2 and Jog, so old bindings still load.
