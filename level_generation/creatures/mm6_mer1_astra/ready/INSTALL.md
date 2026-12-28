# Install list, mm6_mer1 (Merchant A, B, C)

INSTALLED 27 December 2026, committed 28 December; backup in `$D/work/before_install/`. All commands from the repository root; `D=level_generation/creatures/mm6_mer1_astra`.

1. Back up into `$D/work/before_install/`: `mm6_mer1.glb` and `mm6_mer1_club.glb` from `assets_source/worlds/mm6/models/` and from `assets_dev/worlds/mm6/models/`, and `assets_dev/worlds/mm6/models/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`
   - `mm6_mer1.glb` `393e98f9feb39c3c082561f166e5f0de0ab3fdef69f23f698a37d2361c88b1a4`
   - `mm6_mer1_club_astra.glb` `037e978a54aca33f43d3e925c688a14f45f898b913e1cf413c488849b57a27f4`
   - `actors_rows.patch` `7a3814184a179dd017e069799d80e21a3267ee57c7425979d9fb4083bd9d8a57`

   Triangles: body 11,944 / 4,004 / 1,678 / 997, body shadows 1,187 / 987 / 592 / 337; club 380 / 190 / 94 / 46, club shadows 190 / 190 / 94 / 46.
3. The club first (a new file), then the body:
   `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm6_mer1_club_astra.glb --world mm6`
   `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm6_mer1.glb --world mm6`
4. Right after it the three rows. `assets_dev` files are hard links: `patch --dry-run -p1 < $D/ready/actors_rows.patch` first (clean on 27 December), then write the patched text as a new file and move it over `actors.yml`.
   If the dry run fails, take the values by hand: strides 1.35 (walk) and 1.65 (run), `upper_body_root: B_Spine1`, look nodes `[B_Neck, B_Head]`, impact 0.567 s for melee, ranged and cast, attachment `worlds/mm6/models/mm6_mer1_club_astra.glb` on node `Club`.
   Body and rows belong together: the bone names are new, so the old rows do not work with the new body.
5. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game by day and in a tomb: all three robes, the club at the belt and in the hand, a blow and a death.
