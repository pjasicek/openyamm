#!/usr/bin/env python3
"""Lane L1 batch 4 (ORCHESTRATOR.md §4.9 step 5), staged, not installed: §9 forbids L1 to write under assets_dev, so
the picked WAVs are copied to rise_of_baa/audio/install/<name>.wav with the sounds.txt rows to add
(install/sounds_rows.txt, ids 48000-48139, free on 2026-12-11) and the per-monster sound ids
(audio/sound_bindings.yml) for whoever builds H3: they copy the WAVs to assets_dev/engine/audio/, append the rows to
assets_dev/engine/data_tables/sounds.txt and set the monster rows' four sound ids.

    l1_sound_stage.py
"""
import shutil
from pathlib import Path

A = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/audio")
KINDS = [("attack", "attack"), ("die", "death"), ("get_hit", "wince"), ("fidget", "fidget")]
# (set prefix, first sound id, monster ids, MonList names)
SETS = [
    ("rob_devil", 48000, [664, 665, 680], "Pit Fiend A/B (Pitfiend A, B)"),
    ("rob_devil_c", 48010, [666], "Pit Lord (Pitfiend C)"),
    ("rob_archdevil", 48020, [672], "Archdevil (Arch A, boss)"),
    ("rob_executioner", 48030, [667, 668, 669, 671], "Archdevil Executioner (Archdevil A/B/C)"),
    ("rob_magog", 48040, [673, 674, 675, 681], "Magog King (MKgog A/B/C)"),
    ("rob_horned_demon", 48050, [670, 676, 677], "Horned Demon (Horned A, B)"),
    ("rob_horned_demon_c", 48060, [678], "Horned Demon (Horned C)"),
    ("rob_archpriest", 48070, [657, 661, 662], "Archpriest of Baa (Highpriest A, B)"),
    ("rob_archpriest_c", 48080, [663], "Archpriest of Baa (Highpriest C)"),
    ("rob_witch", 48090, [775], "Coven Witch (Witch A)"),
    ("rob_witch_b", 48100, [776], "Witch of Baa (Witch B)"),
    ("rob_succubus", 48110, [777], "Succubus (Witch C)"),
    ("rob_wolf_raider", 48120, [798], "Wolf Raider (CGoblin C)"),
    ("rob_imp", 48130, [679], "Imp (Imp A)"),
]

inst = A / "install"
inst.mkdir(exist_ok=True)
rows = ["# Rows to append to assets_dev/engine/data_tables/sounds.txt (name, id, type, 3D, comment), lane L1 2026-12-11"]
yml = ["# Rise of Baa monster sounds for H3 (lane L1, 2026-12-11; ORCHESTRATOR.md §4.9, audio/SOUNDS.md).",
       "# The WAVs are staged in audio/install/ (not installed: L1 may not write under assets_dev). H3 copies them to",
       "# assets_dev/engine/audio/, appends install/sounds_rows.txt to engine/data_tables/sounds.txt and sets each",
       "# monster row's four MonList sound ids (attack, die, get-hit, fidget) to these. Families not listed keep their",
       "# MonList sounds.", "sets:"]
for prefix, base, mons, label in SETS:
    yml.append(f"  - set: {prefix}")
    yml.append(f"    monsters: {mons}   # {label}")
    ids = []
    for i, (col, kind) in enumerate(KINDS):
        name = f"{prefix}_{kind}"
        src = A / "out" / name / f"{name}.wav"
        if not src.exists():
            raise SystemExit(f"missing {src}")
        shutil.copy2(src, inst / f"{name}.wav")
        sid = base + i
        rows.append(f"{name}\t{sid}\tswap\t0\t{label if i == 0 else ''}".rstrip("\t"))
        ids.append(f"{col}: {{id: {sid}, name: {name}}}")
    yml.append("    sounds: {" + ", ".join(ids) + "}")
(inst / "sounds_rows.txt").write_text("\n".join(rows) + "\n")
(A / "sound_bindings.yml").write_text("\n".join(yml) + "\n")
print(len(SETS) * 4, "WAVs staged in", inst)
