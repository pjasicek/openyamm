# mm7_m410: hand-off

**State (2026-12-25): accepted at every level, ready to install.** The hold of 2026-12-24 is lifted (user: "you can then install to assets_dev"); the lead installs by `INSTALL.md`, this project does not write into `assets_dev` or `assets_source`.
`export/` holds the lighter files, the body with the old clip name `Running` (plays `Jog`). Body 11,267 / 3,900 / 1,500 / 840 (was 11,267 / 5,000 / 2,200 / 1,300), shadows 1,200 / 1,000 / 600 / 350, dagger 306 / 95 / 75 / 39. The files of before are in `work/before_reduce/`. Pictures: `review/reduce/`. Tools: `scripts/reduce/`.
**Not run yet:** the new `sky.py` step inside `far.sh`. The export was built with `scripts/reduce/build.sh`; compare the counts after the first run of `far.sh`, and add the clip name again (README.md, chain).

What the reduction taught:
- Boots, shoulder caps with their piping, pouch, face and mask of LOD1 keep the triangles of 24 December: collapsed further they opened slits under the boot rim, a frame of piping with sky behind it at the right cap in the blow, and a dark triangle on the pouch.
- Moving vertices back onto LOD0 (`LOD_FIT`) helps arms, trousers and vest, but pushes the brim of the cap out in dark corners: the cap is not fitted.
- LOD2 with 1,350: the belt pouch falls to a triangle, vest tabs fray. LOD3 with the cap collapsed ends in a point; with the old cap inside 800 a vest tab tears, so it is 840.

**Before that (2026-12-24, evening): STOP B is accepted by the lead; he waits for the user's word (install list: `INSTALL.md`, rows: `proposed_rows.yml`, both written by `scripts/install_list.py`).** Shape, clips and paint are done, the finished files are `export/mm7_m410.glb` and `export/mm7_m410_dagger_opus.glb`, pictures in `review/stopb/`. Nothing is installed.
Mesh, rig, dagger, detailed figure and the UVs of the three sets are FROZEN in `work/frozen/` (never run `uv.py` again: its packing differs from run to run).

**Done after "go on"**
- `toe_fix.py` is applied (once; never again): five vertices of the LEFT boot's outer toe, a dent of the triangle reduction that was missed at STOP A; largest gap 13.4 -> 3.3 mm. Boots painted.
- Inner sides (allowed by the lead): `lining.py` counts, with finer rays than `see_through.py`, where the game would look through the figure; `add_lining.py` puts reversed copies of those faces there, on the same places, UVs and weights. List: `work/lod/lining.txt`.
- Far levels: `scripts/far.sh LOD1 LOD2 LOD3` (collapse, atlas, inner sides). `KEEP_LINING=1 bash scripts/far.sh` when only colours changed.

## Repeat the last steps

`paint.sh compose` (in an `any.sh` slot) -> `KEEP_LINING=1 far.sh` -> `candidate.sh` -> `final_gates.sh` -> `stop_b.sh` (studio pictures) -> `stop_b_game.sh b` and `stop_b_films.sh` (game). A run takes about 15 minutes.

## Numbers of STOP A2

- Blow: point 1.29 m high (1.30 after), 1.21 m ahead, 11 degrees off straight ahead, 13 degrees between blade and forearm, 6.4 m/s (11.7 one frame before), 97 percent along the blade. Wrist at most 31 degrees after the blow.
- Attack cut short: both daggers stay in place (0.0 mm) and only shrink or grow there.
- Death: a sole stays on the floor until the back lands, hips under .2 m after that, sack at least 3 mm, sheath 76, dagger 88, pouch 230 above the floor.
- Knees against feet: left 16, right 10 degrees, 0.0 a frame while the foot stands. Both gait gates pass, `check_glb` no FAIL, see-through 744 of 4.33 million rays.

## Learnt on the way

- Widths of the figure come from the raw bitmaps, not from the masters: part of the height across the vest .186 at the chest and .17 at the waist.
- The sack may not come closer to the trousers than it is now nor further out: then the right hand touches it at the end of Attack.
- The game mesh lacks the skin under hat and mask. For the face paint the detailed head is rendered whole (`repaint_views.py`), else a picture model invents a face; `project.py` lines the picture up by that render's outline.
- The image service refused the dagger ("illicit", two tries inside one job). It is painted by `dagger_paint.py` instead (AO bake and noise in space); no further request was sent.

- Codex traces stitches along the outline of a view when the brief names seams: the trousers were painted twice. The brief now says that an outline is not a hem.
- The bench server may see a file just rewritten here cut at its old length: wait 20 s before a job reads it.

- A far level may not keep a separate dark inner layer (caps, boot tops): the coarser outer layer lets it through as black wedges. LOD2 and LOD3 drop it and get reversed copies instead.
- The cloth under the studs carries a painted stud spot: LOD0 hides it, LOD1 to LOD3 drop the domes and show it.
- `tview.py` moves the inner sides .3 mm inwards for the picture only: the studio renderer cannot draw two faces in one place, the game can.
- In `ingame.py` a body is addressed by its map index (71 on Emerald Island, 96 with `--clip`), never by "last": with a hostile body that hit a villager. `game.log` says "Actor N immobile on".
- An attacking monster does not flinch at ordinary hits (`GameplayActorService::canActorEnterHitReaction`); only a stun, a forced stagger or death cuts Attack short.

## Open

1. Looking level at the closest distance (240 units), the player sees the arm come at him, but hand and blade are below the lower edge of the picture at the blow; 18 degrees down shows them whole (`film_attack_level.png`, `film_attack.png`). Accepted by the lead, the thrust stays.
2. Runs: at full knee bend the thigh presses into the back of the boot top (28 to 30 mm, inside the fold). Upper arm into the hidden inner side of the shoulder cap up to 36 mm in Attack. Death: sheath and boot 12 mm, pouch and cloth 7.7 mm.
3. One frame of the draw turns the wrist 37 degrees (limit 35).
4. From the triangle reduction: a 5 mm fold at the right index knuckle, a notch in the thumb web, thin gaps at the edge of the two tread plates under each sole. LOD3: one front tab is crooked, the boot rim has no orange.

## Install

Follow `INSTALL.md`. After any new export run `scripts/install_list.py` again (checksums).

New values for the binding (`scripts/bind.py`): `stride_length: 1.66`, `run_stride_length: 3.10`, `sprint_stride_length: 3.35`, impact `.767` (melee and ranged), attachment `mm7_m410_dagger_opus.glb` twice, on the nodes `Dagger` and `Dagger_Sheathed`.

## The second machine

The whole model chain ran on this PC (`any.sh` is local on purpose: the two machines give small vertex differences). `donor.npz` and `dagger.npz` from the time of the full disk were built again and are the same to the bit.
