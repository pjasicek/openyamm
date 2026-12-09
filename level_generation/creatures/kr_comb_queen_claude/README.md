# kr_comb_queen_claude

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm8/models/mm8_m556.glb`, sha256 `90549cff6a408b3d`, 12,465,200 bytes, modified 2026-11-12T15:57:17, copied 2026-12-05T20:30:03. Rework ledger: not on the list.

Clips: Attack 1.25 s, Dead 1 s, Death 0.875 s, Fidget 0.875 s, Fly 0.625 s, FlyFast 0.625 s, Hit 0.625 s.
Skins: wasp_a, wasp_b, wasp_c. Nodes: 50 (`source/source_version.json`).
<!-- source:end -->

## Build (stint 8, 2026-12-05)

`scripts/build.sh` (re-runnable): `kr_shared/copy_body.py`; the Pollinator's two regions (same source GLB:
`scripts/bands_region.json` channel 1, `scripts/dark_region.json` channel 2; wings channel 0); `reskin.py --family
comb_queen --from wasp_a` (palette `comb_queen`: bands gold 0.95, dark bee_black 0.75, wings honey 1.0; at gold 1.2 the
wasp's own bands washed out to cream); `boss_death.py` (Death_Boss 1.4 s: she rears 30 degrees on the thorax and
shudders, rolls 18, then the family's fall; raised up to 0.108 so nothing goes under the floor); winding 0;
`copy_binding.py` from "Wasp Warrior C" x 2.4 with: no attachments from the source (MM8's sword and shield are left
off: a queen with no weapon, and no other world's model), her two parts on Abdomen1 and Head once both exist, the
socket `honey: {node: Abdomen1, offset: <the royal sting's tip>}` (`scripts/parts.py socket`) and
`events.attack_ranged: {impact: 0.875, release: honey}` (KRHoney leaves the sting), `--boss-death`.

Parts (`scripts/parts.py compose|export`, skins named as the body's: `carrier: comb_queen`):

| Part | Mesh | Layout | Paint | Placement |
| --- | --- | --- | --- | --- |
| royal abdomen `export/kr_comb_queen_abdomen.glb` | `kr_comb_queen_abdomen_st_v1`, 2,086 triangles | `abdomen_v1` (paid, never re-run): atlas 68.0 %, spread 1.14, 13 islands, fragments 0 %, stretch 1.11, PASS | `kr_comb_queen_abdomen_retex_v1` (10); gold region 70 % (palette `comb_queen_abdomen`: gold 1.1), the dark bands keep the paint | the waist on Abdomen1, its length along Abdomen1 -> Abdomen4, 0.6 (0.55 long, 0.44 across: the wasp's own abdomen hangs inside it) |
| crown `export/kr_comb_queen_crown.glb` | `kr_comb_queen_crown_st_v1`, 2,218 triangles | crown_v1 (PartUV) 53.3 %, v2 (PartUV 1.12) 46.8 %, v3 (xatlas 1.5) 54.8 % atlas: all FAILED (the ring band unwraps as long strips); v4, v5 next | | the band's middle on the head's top (0, 0.77, 0.17), 0.2 |
