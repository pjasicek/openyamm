# Rise of Baa: handoff after the release stop (2026-12-12)

> **The post-release asset pass finished on 13 December.** See [results and exceptions](RESUMED.md)
> and the [installed inventory](installed.tsv) for current hashes.
> The hashes and open items below are the original release checkpoint.

The user scoped Rise of Baa down for a release: only the four Summoner pets were finished. Every lane stopped,
released its leases and wrote a note here. Nothing else is installed after the stop. Resume after the user says the
release is out; the previous state of the whole job is in `../HANDOFF.md`, `../FINAL_REPORT.md` and `../LEDGER.md`.

## Summoner pets (installed, cooked for Android)

| Pet | assets_source sha256 | What went in |
|---|---|---|
| rob_imp | e5413dc6 | corpse face down, wings over the body (F2) |
| rob_bear | 65fa84c1 | corpse on the floor (F2), right hind heel hole closed (F3) |
| rob_devil (Pit Fiend) | c73cb075 | wrists (F3), flat corpse + whip damping on the floor (F2), closed whip fist (F1), red hairlines and horn-root rim gone (F5) |
| rob_archdevil | 89a57c5f | forearm bridge and closed chain rings (F3), lower mane painted as hair (F5) |

Each: winding 0, actor validation 1382 descriptors / 0 refused, check_viewer and check_composite pass, Android
textures present. The 152 runtime files (four assets_dev GLBs, their desktop and Android `.oytex`) were all in the
Codex 3.16 release session's Summoner group (`/tmp/oy316.i2TRiNnx/group15`) at 14:30; the assets_source GLBs and
`.cook.yml` sidecars were still untracked in the submodule.

Open on the pets (after the release):
- Bear: hard ring at both front wrists (two tries made it worse), dark blotch on the right foreleg in the walk, paint
  spot on the left hind heel; far LODs not rerun through lod_repair_claude after the heel cap (F3.md).
- Archdevil: corpse still rests in a push-up (torso 45 cm up); the patch is `F2_archdevil_corpse_patch_ad.py`, steps in
  F2.md. Two or three skin vertices touch a ring in some frames (accepted).
- Pit Fiend: Death/Dead hands 2-3 cm into the body (not new); head atlas 59.1 % (under the 65 % target, not new).

## Lane notes

| File | Lane | Main open items |
|---|---|---|
| B1.md | T2R repaints (titan, corrupted angel, monk, ghoul, harpy, storm, djinn) | angel gate comparison against T; titan gates; monk head layout |
| B2.md | T2R repaints (rat, bat, griffin, roc, hydra, serpentfly) | rat/bat/griffin need my colour review; roc/hydra far LODs; serpentfly assembly |
| B3.md | T2R repaints (drake, zombie, earth elemental, dragon, skeleton) | drake accepted (install only); zombie review; others need LOD/gates |
| M1.md | Codex masters | none half done; hashes via `scripts/m1_handoff_hashes.sh` |
| F1.md | hands and props | gorgon and brute goblin ready (re-gate the goblin); swordsman thumb; wolf raider grip; soldier thrust |
| F2.md | death poses | servant, crossbowman, crimson lord built; crusader/brute goblin need fixes; wraith ungated |
| F3.md | wrists and grafts | horned demon (rebuild f3b first), winged priest seam |
| F4.md | leftover parts | manticore and recruit accepted (install only); water spirit, eye, blooddrinker, spider restart from pre_f4 |
| F5.md, F5b.md | paint | crimson lord and plate_woman_n B/C ready; dwarf F5 rebuild needs its final gates |
| ELF.md | Corrupted Elf head | hf6 rejected; hf7 direction written |
| ANIM.md | user-reported fixes | all installed; open notes on troglodyte, wolf raider, witch |

Credits at the stop: B1 90/350, B2 130/140, B3 130/160 (check B1.md for its final count).
