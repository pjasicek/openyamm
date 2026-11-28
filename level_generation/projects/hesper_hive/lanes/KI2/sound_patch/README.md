# Implant fit and remove sounds (staged, 2026-11-26)

Fitting an implant into a socket of the implants view plays the implant's `fit_sound`, and taking it out plays its
`remove_sound`. Both are columns of the world's implants table, like `evolve_sound`. Until now both actions were silent
(the overlay input controller and `Party::fitImplant` / `takeImplant` play nothing). A world without the columns, or
with 0 in them, stays silent, so every other world is unchanged.

The sounds are already installed in the shared root: `hh_implant_fit` (60308) and `hh_implant_remove` (60309), from
`level_generation/sounds/hh_implants/` (install.yml, picked on
`output/hesper_hive/review/implant_sounds/index.html`). Nothing plays them until this patch is built and its data is
installed.

## Files

- `code.patch` (apply with `patch -p1` from the repository root; the diff is against the working tree of 2026-11-26
  ~13:00, after KI2's H-91 changes):
  - `game/tables/ItemTable.h`: `ImplantDefinition::fitSoundId`, `removeSoundId` (0 by default). **Layout change**:
    touch the header before the build, as KI2's phase 2 did.
  - `game/tables/ItemTable.cpp` `loadImplantRows`: reads the optional `fit_sound` and `remove_sound` columns by header
    name. An implant's rows must agree on them, as on `evolve_sound`.
  - `game/party/Party.cpp`: `fitImplant` requests the fitted implant's fit sound after a successful fit (a refused fit
    plays nothing). `takeImplant` requests the taken implant's remove sound. `requestSound(SoundId(0))` is a no-op
    (`queueSound` drops `SoundId::None`), so 0 is silent. The request goes through the party's audio queue, the same
    path as the evolve sound (played in the UI group by `GameplayScreenRuntime::consumePendingPartyAudioRequests`).
  - `tests/ImplantTests.cpp`: new case "implants: fitting and taking out play the implant's own sounds, none without
    them" (the columns read, fit queues 60308, a refused fit queues nothing, take queues 60309, the table without the
    columns stays silent, rows that disagree are refused). The existing test table has no sound columns, so the
    other cases are unchanged.
- `build_world.py.patch` (data, `patch -p1` from the repository root): `world/tools/build_world.py` writes
  `fit_sound` 60308 and `remove_sound` 60309 on every implants row (`IMPLANT_FIT_SOUND`, `IMPLANT_REMOVE_SOUND`, next
  to `IMPLANT_EVOLVE_SOUND`).
- `new/`: the patched files in full, at their repository paths.

## Checks done

- `-fsyntax-only` with `build/compile_commands.json` over the three changed translation units (ItemTable.cpp,
  Party.cpp, ImplantTests.cpp), compiled from the `new/` copies with `new/` first on the include path: all clean.
- `patch -p1 --dry-run` of both patches on the tree: clean.
- Not built and not run (lane KX is building build-hesper).

## Applying

1. `patch -p1 < .../sound_patch/code.patch`, `touch game/tables/ItemTable.h`, build openyamm and
   openyamm_unit_tests.
2. `./build-hesper/tests/openyamm_unit_tests --test-case='*implant*'`.
3. Data: `patch -p1 < .../sound_patch/build_world.py.patch`, then `python3 build.py` in the project. The binary reads
   the implants table by header name and ignores unknown columns, so the new `implants.txt` also loads in a binary
   built before this patch (no install-order trap as with H-91). Then run one headless Kreegfall load.
4. In the game, fit and take an implant on the implants view and listen.
