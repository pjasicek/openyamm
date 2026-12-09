# Release 3.6: push plan (lane R36)

## Committed (2026-11-29, by the orchestrator)

- **assets_source:** `c9c5799fbb` (3.6 sources) on HR's `9d3bd6fa8a`; 2 ahead of origin/main.
- **main:** `0537d5a4ab` (01) .. `19f8a6272c` (16, the pointer to `c9c5799fbb`), then `0fabb9b8f8` (tools/net_spike,
  the "ask" item, committed since the user asked for all the work). 37 ahead of origin/main: HR's 20 and 17 for 3.6.
  Every commit's tree matched split.json. The user is the sole author; no trailer.
- **Left out:** settings.ini and its copies, root scratch files, lock and pid files, `.package_files`,
  `devdocs/xeen/run.sh`, `design/`, the old `level_generation/projects/hesper/`, `test_emissive_transfer.py`, build
  trees, `third_party/`, HR's generated path lists and this folder.
- In step 5 below, push `0fabb9b8f8` (main's HEAD) instead of the pointer commit.

Nothing is pushed yet. GitHub refuses a push over 2 GB and a file of 100 MiB or more (the largest file of all these
commits is lane HR's `hh_vharakesh.lighting`, 98.4 MiB; the largest of the 3.6 split is 30.1 MiB). Sizes below are
the objects' compressed sizes on disk (`git cat-file --batch-check='%(objectsize:disk)'`), about what a push sends.

| What | Commits | On disk |
|---|---|---|
| assets_source `9d3bd6fa8a` (lane HR, Hesper sources) | 1 | **2,614 MiB: over the limit in one push** |
| assets_source 3.6 sources (commit 00 of this split) | 1 | 47 MiB (raw) |
| main HR 01-13 (`..8539cb6fee~3`) | 13 | 54 MiB |
| main HR 14, the world package (`e74c197c84`) | 1 | 378 MiB |
| main HR 15, the models (`f733fe5a84`) | 1 | 1,375 MiB |
| main HR 16-20 (`..fc4eef1cd0`) | 5 | 438 MiB |
| main 3.6 commits 01-16 of this split | 16 | 291 MiB (630 MiB raw; 01-09: 8 MiB) |

## Order

The submodule goes first: CI checks out the gitlink, and HR's commit 18 points at `9d3bd6fa8a`, this split's commit
16 at the 3.6 submodule commit. Then main, oldest first, each step a fast-forward of `origin/main`.

1. **Submodule, `9d3bd6fa8a` in parts.** One commit cannot be split, but a push sends only the objects the remote
   lacks. `tools/upload_in_parts.py` builds temporary commits (git commit-tree on trees from a temporary index file,
   parented on `9d3bd6fa8a`'s parent, never on a local branch) that carry the commit's files in parts, pushes each to a
   temporary remote branch, then pushes the real commit and deletes the temporary branches:

   ```sh
   L=level_generation/projects/hesper_hive/lanes/R36
   python3 $L/tools/upload_in_parts.py --repo assets_source --commit 9d3bd6fa8a --branch main --dry-run
   #   341 new blobs, 2614 MiB: part 1 (40 files, 1193 MiB) and part 2 (121 files, 1199 MiB) on
   #   upload-tmp-1 and upload-tmp-2, then 9d3bd6fa8a with the remaining 222 MiB
   python3 $L/tools/upload_in_parts.py --repo assets_source --commit 9d3bd6fa8a --branch main
   ```

   If GitHub also refuses a 1.2 GB part, use `--part-mib 800`.
2. **Submodule, the 3.6 sources:** `git -C assets_source push origin c9c5799fbb:main` (47 MiB).
3. **Main, HR 01-14:** `git push origin e74c197c84:main` (432 MiB).
4. **Main, HR 15 (models):** `git push origin f733fe5a84:main` (1,375 MiB, under the limit). If it is refused:
   `python3 $L/tools/upload_in_parts.py --repo . --commit f733fe5a84 --branch main --part-mib 1000`.
5. **Main, HR 16-20 and the 3.6 commits:** `git push origin 0fabb9b8f8:main` (about 730 MiB).
6. Check `git -C assets_source status` and `git status`: both even with origin.
7. Wait for the push-to-main CI run (packs, builds, the release scenarios) to be green. Every push to main starts one
   and a newer push replaces a running one, so only the last needs to pass.
8. Release, per `packaging/RELEASE.md`: optionally stage first (Actions -> Packages -> Run workflow, version 3.6),
   then `git tag -a v3.6 -F notes.txt` with the tag message of `RELEASE_NOTES_3.6.md` (1,446 of 1,500 characters) and
   `git push origin v3.6`; when the run is green, `python3 packaging/publish_release.py verify --expect 3.6`.

## Before the first push

- `git -C assets_source log --oneline origin/main..` lists `9d3bd6fa8a` and the 3.6 sources commit; `git log
  --oneline origin/main..` lists HR's 20 and this split's 16.
- The Android cooks are current (CHECKS.md); no Android cook is needed before the tag.
- The language packs (`.po`) were not updated for the new texts; the templates are. If 3.6 should ship translations
  as 3.5 did, `tools/l10n.py update` and the translation work come before the tag, as their own commit.
