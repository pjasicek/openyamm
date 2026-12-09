# Lane documents: conform to the plan (2026-12-04)

`../PLAN.md` is written. Its section 5 holds the rules common to all lanes, section 7 the layout, ownership and
hand-offs, section 8 the waves, and section 10 the answers to what the eight writers asked the plan to settle.
Where your lane document says otherwise, the plan is right.

Read `PLAN.md` sections 5, 7, 8 and 10, then edit your own lane document and its companion so that they agree with
it: paths and install steps (the package is `assets_dev/worlds/kore`, written only by `build.py` and
`tools/install_model.py --world kore`; binaries from `output/kore/bin/`; locks in `output/kore/locks/`; the ledger
is `SPENDING.md`), the hand-back (`built.json`), who owns what, the wave each task is in, and every item of
section 10 that names your lane. Remove any common rule you restated that now lives in section 5, and any
"the plan must settle" note that it has settled. Do not grow the document.

Write only your own lane document and companion. No git commands, no builds. Reply in at most 80 words: what you
changed, and anything in the plan that is wrong or still missing for your lane.

## Restart note (2026-12-04, later)

The first writers of this pass were cut off by a rate limit. `T.md`, `C.md`, `P.md`, `O.md` and `L.md` were edited
after the plan was written, probably only in part; no companion file was edited; `E.md`, `W.md` and `D.md` were
not touched. Read each document and its companion in full against the plan, finish what is missing, and repair any
half-made edit (a sentence cut off, a table row changed in one file and not the other).

## The plan's items that name each lane

- **E**: section 5 rule 6 (lane E publishes `openyamm`, `oymap` and `openyamm_model_texture_cook` in
  `output/kore/bin/`); section 10 items 3 (a switch that keeps Kore out of the default mounted worlds and out of
  releases, if none exists), 4 (E-5 in wave 1), 6 (outdoor sketch actors get `dormant`, `patrol` and a height over
  the ground in wave 0; the voice queue drops a reaction when it is busy), 18 (shield rules for a second world, in
  wave 0); section 9 (M-1, CO-111 and CO-222 are the co-op lane's; lane E takes them only if nobody holds that lane
  when wave 2 starts); section 8 (W-12 and S-5, S-13 in wave 0; W-7, W-6 and E-3 in wave 2).
- **W**: section 7 (lane W's layout is confirmed; lane W is the one writer of `baseline/combat/` and
  `baseline/systems/`); section 10 items 1, 2 (`built.json` is the hand-back; monster groups are numbered by the
  map lane inside the block lane W assigns), 3, 4 (projectile, strike and burst effects are lane W's; a shared
  writer until E-5), 5 (boss scripts are lane W's, map events the map lanes'; `Kore.react` takes a trigger key),
  7 (`partyNear` indoors too), 8 (the one-second timer), 10 (lane W installs lane T's terrain-library and
  texture-frame rows from its delivery list), 15 (held hours of open-sky indoor maps; `kr_p0.blv` is 9305,
  `kr_p1.odm` 9306), 17 (lane W's corrections to the baseline), 19 (sound id blocks with lane L; `build.py` reads
  `lanes/L/script.yml`), 20 (lane W runs lane L's voice scenario and audio checks); S-7 is data and lane W's.
- **T**: section 10 items 9 (paper-doll files, wave 5), 10 (texture names and tile modules published in wave 0;
  masters copied into `assets_source`), 11 (the broken sky panel is lane P's), 12 (lane O picks a deck's eight
  ground layers from lane T's materials); section 5 rule 13.
- **P**: section 10 items 1, 4 (models an effect needs), 11 (the broken sky panel), 13 (trees to the 3,000
  budget), 14 (a private test field with game runs); section 7 (`maps/<key>/landmarks_p.py`); section 8 (props and
  two relic models for D07 and D11 at the end of wave 4); section 5 rule 15.
- **C**: section 8 wave 0 (lane C writes `kr_standins`); section 10 items 4 (sockets and release times only), 16
  (a re-runnable copy script naming its source version), 17 (`kr_cull_wyrm.glb` for rows 12471 and 12472; 174
  rows); section 6 (a second worker counts as a heavy lane and claims rows); section 5 rule 14; section 4.
- **O**: section 5 rule 11 and section 10 item 1 (map and bake installed together by `python3 build.py --maps
  <key>` under the map's lock); items 2 (`built.json`, lane O's schema, for every map), 6, 12, 21 (Lastleaf's six
  crust plates spaced); section 8 (the west third as lane O read it; lane O in wave 4); section 7 (lane O owns
  `baseline/world/outdoor.yml` and the decks' entries in `breakables.yml` and `environment.yml`).
- **D**: section 5 rules 6 and 11; section 10 items 1, 2 (`built.json` in lane O's schema; `ids.lock.yml` may stay
  beside it), 5, 7, 10, 15, 17 (ambush R-2 is a floor-level dome; "R-3" removed or written); section 7 (lane D owns
  `baseline/world/dungeons.yml` and the indoor entries; `maps/indoor/` is its generator); section 6.
- **L**: section 4 (`SPENDING.md` and its lock; Hesper's three clips booked under lane L); section 7 (the script at
  `lanes/L/script.yml`, read by `build.py`); section 10 items 5, 6, 17 (the `no_flight` line and the Sun Rail
  door's key), 19, 20; section 5 rule 16.
