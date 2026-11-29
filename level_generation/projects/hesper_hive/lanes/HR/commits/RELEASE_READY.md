# Hesper release: committed, not pushed (2026-11-28)

The user asked "commit, make everything ready for release". The orchestrator made the 21 commits of `MANIFEST.md` under
`output/release_commit.lock`. The user is the sole author; there is no trailer. Each commit's tree matched `split.json`.
Commits 19 and 20 differ only by the newer commit docs in this folder.

- **assets_source:** `9d3bd6fa8a`, Hesper sources. It is 1 ahead of origin/main.
- **main:** `a5a977b0d3` .. `fc4eef1cd0`, 20 commits on `77fa3d8287`. Main is 20 ahead of origin/main.
- **Left out, as decided:**
  - other sessions' work (see ATTRIBUTION.md);
  - `design/kreegan_world`, `level_generation/projects/hesper/` and `test_emissive_transfer.py`, with no call from the
    user.
- **Largest file:** `hh_vharakesh.lighting`, 103,224,018 bytes, under GitHub's 100 MiB limit (104,857,600 bytes).

## Push order: not done; the user or openyamm-81 pushes

1. Push the submodule first: `git -C assets_source push origin 9d3bd6fa8a:main`. CI checks out the pointer.
2. Push main one large commit at a time, to stay under GitHub's 2 GB per push.
   1. `git push origin 8539cb6fee~3:main`, which takes 01-13.
   2. `git push origin e74c197c84:main` (14, the world package, 568 MB).
   3. `git push origin f733fe5a84:main` (15, the models, 1.5 GB).
   4. `git push origin 8539cb6fee:main` (16, the Android cooks, 432 MB).
   5. `git push origin fc4eef1cd0:main` (17-20).
3. Wait until the push-to-main CI run (packs, builds and release scenarios) is green.
4. Release: tag `vX.Y` on the release commit, per `packaging/RELEASE.md`. Or test first with Actions → Packages → Run
   workflow with a version, which publishes to staging.

## After the release (DECISIONS H-109, H-110)

- The engine stair step-up fix.
- The CPU profile on a quiet machine.
- The indoor Blaster Cannon burst that hurts only the struck monster.
- D09's whelps blocked by camp fire bowls and the narrow mouth.
