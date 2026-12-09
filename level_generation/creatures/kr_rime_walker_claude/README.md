# kr_rime_walker_claude: the Rime Walker (Kore lane C, line C-05)

A copy of MM8's Crystal Walker (`mm8_m596.glb`, "Crystal Walker A") with Kore's rime skins. Rows 12320 to 12322
(Rime Walker, Rime Sentry, Rime Colossus; 70 x 220; B x 1.15, C x 1.3). No credits: palette ramps on the source's
own mask.

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm8/models/mm8_m596.glb`, sha256 `028fa3231734308c`, 4,945,604 bytes, modified 2026-10-31T19:19:34, copied 2026-12-05T13:30:24. Rework ledger: not on the list.

Clips: Attack 1.5 s, Cast 1.5 s, Dead 1 s, Death 1 s, Fidget 0.625 s, Hit 0.7917 s, Running 0.75 s, Standing 2 s, Walking 1 s, Walk2 0.75 s, Run2 0.625 s, Sprint 0.5625 s.
Skins: none. Nodes: 22 (`source/source_version.json`).
<!-- source:end -->

## Build and checks (2026-12-05)

`scripts/build.sh` (re-runnable, no credits): copy, `new_mask.py` (the source has no skins or mask), `add_region.py`
channel 0 = the crystal body without the yellow eyes (`scripts/crystal_region.json`), `kr_shared/reskin.py` glacier
skins `kr_rime_walker_a/_b/_c` (palette `rime_walkers`, gains 1.15/0.85/0.55, normalised to the key), winding 0,
`kr_shared/copy_binding.py` from MM8 "Crystal Walker A" x 1.0 (B and C sizes from the rows). Installed 2026-12-05
into `output/kore/root`; actor validation 174 descriptors on 31 models, 0 refused. Floor audit: ok (ground, every
clip on the floor). Detached parts: 0 (advisory root lift of the head piece in Cast). Viewer: 3 skins, 12 clips, no
console error; shots `review/shots/sheet.png` read. Left: the in-game sheet on a map that places it (kr_p0, P4/P5).
