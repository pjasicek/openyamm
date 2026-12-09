"""Builds the study's review page, viewer/: the Arcane spellbook page, every spell's in-game effect captures and sound
variants, the Time Stop mock-up (screen tint, dial countdown, sounds) and the art masters.

Inputs: mockup/ (build_page.py), captures/review/ (the review tour), the sound study's out/ and picks.yml, the effect
library's descriptions and masters/. viewer/index.html is scripts/viewer.template.html with the data inlined, so the
page also opens from disk.

python3 -I build_viewer.py
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

import yaml
from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
VIEWER = STUDY / "viewer"
SOUNDS = ROOT / "level_generation/sounds/arcane_school_20261207"
LIBRARY = ROOT / "assets_dev/engine/effects/authored/projectile_library.yml"
ENGINE_AUDIO = ROOT / "assets_dev/engine/audio"

# Spell number: (effect ids, capture prefixes, sound jobs; "engine:<stem>" is an existing engine sound).
SPELLS = {
    1: (["projectile/arcane_magic_arrow", "impact/arcane_magic_arrow_hit"], ["01_flights", "02_hits"],
        ["engine:35magicarrow01", "engine:35magicarrow03"]),
    2: (["impact/arcane_force_wave"], ["04_force_side", "04_force_caster"], ["arcane_force_wave"]),
    3: (["aura/arcane_silence"], ["10_silence"], ["arcane_silence"]),
    4: (["aura/arcane_mark", "aura/arcane_mark_hold"], ["11_mark", "11_mark_hold"], ["arcane_mark"]),
    5: (["projectile/arcane_reaver_shard", "impact/arcane_reaver_burst"], ["03_reaver"],
        ["arcane_reaver_cast", "arcane_reaver_impact"]),
    6: (["projectile/arcane_missile", "impact/arcane_missile_hit"], ["01_flights", "02_hits"],
        ["arcane_missiles_charge", "arcane_missile_launch", "arcane_missile_impact"]),
    7: (["projectile/arcane_rune_armed", "impact/arcane_rune_detonate", "aura/arcane_rooted"],
        ["05_rune_armed", "06_rune_detonate", "12_rooted"], ["arcane_rune_place", "arcane_rune_detonate"]),
    8: (["aura/arcane_power_draw", "projectile/arcane_power_thread", "aura/arcane_power_gain"], ["13_power_draw"],
        ["arcane_power_draw"]),
    9: (["impact/arcane_cage", "impact/arcane_cage_break"], ["07_cage", "08_cage_break"],
        ["arcane_cage_cast", "arcane_cage_break"]),
    10: (["impact/arcane_mana_storm"], ["09_storm_side", "09_storm_caster"], ["arcane_mana_storm"]),
    11: (["impact/arcane_time_stop_cast", "impact/arcane_time_stop_hold", "impact/arcane_time_stop_end",
          "aura/arcane_time_frozen"], ["15_time_stop_cast", "16_time_stop_hold", "17_time_stop_end", "18_time_stop_far",
          "18_time_stop_far_hold"],
         ["time_stop_cast", "time_stop_loop", "time_stop_tick", "time_stop_tick_final", "time_stop_end"]),
}

ART = [("med_arcane.png", "School medallion (the page's disc)"), ("tab_arcane_u.png", "Tab emblem, selected"),
       ("fx_rune_circle.png", "Rune circle mask (Warding Rune, Cage, Reaver, Time Stop)"),
       ("fx_clock_ring.png", "Clock ring mask (Time Stop floor)"), ("fx_mark_sigil.png", "Arcane Mark sigil"),
       ("fx_silence_sigil.png", "Silence seal"), ("hud_time_stop_dial.png", "Time Stop countdown dial"),
       ("hud_time_stop_hand.png", "Dial hand (turns about the centre)")]


def effect_descriptions():
    """Effect id -> (display name, description) from the generated library's comment lines."""
    out = {}
    comment = []
    for line in LIBRARY.read_text().splitlines():
        if line.startswith("# ") and not line.startswith("# Generated"):
            comment.append(line[2:].strip())
        elif line.startswith("- id: "):
            effect_id = line[6:].strip().removeprefix("openyamm:fx/")
            out[effect_id] = {"id": effect_id, "description": " ".join(comment)}
            comment = []
        elif line.startswith("  display_name: ") and out:
            last = list(out)[-1]
            out[last]["name"] = line.split(": ", 1)[1].strip()
        elif not line.startswith("#"):
            comment = [] if line.startswith("- ") else comment
    return out


def to_mp3(source, target):
    if not target.exists() or target.stat().st_mtime < source.stat().st_mtime:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(source), "-codec:a", "libmp3lame", "-b:a",
                        "160k", str(target)], check=True)


def sound_entries(jobs, picks):
    entries = []
    for job in jobs:
        if job.startswith("engine:"):
            stem = job[7:]
            target = VIEWER / "audio" / f"{stem}.mp3"
            to_mp3(ENGINE_AUDIO / f"{stem}.wav", target)
            entries.append({"job": stem, "prompt": "MM6's own Magic Arrow sound (kept)", "auto": "v1",
                            "variants": [{"name": "v1", "file": f"audio/{stem}.mp3", "note": "engine sound"}]})
            continue
        pick = picks[job]
        prompt = (SOUNDS / "out" / job / "prompt.txt").read_text().split("\n\n")[0].strip()
        variants = []
        for variant in pick["variants"]:
            name = variant["file"].removesuffix(".wav")
            target = VIEWER / "audio" / f"{job}_{name}.mp3"
            to_mp3(SOUNDS / "out" / job / variant["file"], target)
            variants.append({"name": name, "file": f"audio/{job}_{name}.mp3", "note": variant.get("note", ""),
                             "seconds": variant.get("seconds")})
        entries.append({"job": job, "prompt": prompt, "auto": pick["auto"].removesuffix(".wav"),
                        "variants": variants})
    return entries


def main():
    for folder in ("book", "shots", "audio", "art"):
        (VIEWER / folder).mkdir(parents=True, exist_ok=True)
    page = json.loads((STUDY / "mockup/page.json").read_text())
    for name in [page["page"], page["tab_d"], page["tab_u"]] + [tab[key] for tab in page["tabs"] for key in "du"] \
            + [spell[key] for spell in page["spells"] for key in "ab"]:
        shutil.copy2(STUDY / "mockup" / name, VIEWER / "book" / name)

    shots = {}
    for path in sorted((STUDY / "captures/review").glob("*.png")):
        target = VIEWER / "shots" / f"{path.stem}.jpg"
        if not target.exists() or target.stat().st_mtime < path.stat().st_mtime:
            Image.open(path).convert("RGB").resize((1280, 720), Image.LANCZOS).save(target, quality=84)
        prefix, moment = path.stem.rsplit("_", 1)
        shots.setdefault(prefix, []).append({"file": f"shots/{target.name}", "t": int(moment) / 100})

    picks = yaml.safe_load((SOUNDS / "picks.yml").read_text())
    effects = effect_descriptions()
    spells = []
    for spell in page["spells"]:
        effect_ids, prefixes, jobs = SPELLS[spell["id"]]
        spell = dict(spell)
        spell["effects"] = [effects[effect_id] for effect_id in effect_ids]
        spell["shots"] = [dict(shot, group=prefix.split("_", 1)[1].replace("_", " ")) for prefix in prefixes
                          for shot in shots.get(prefix, [])]
        spell["sounds"] = sound_entries(jobs, picks)
        spells.append(spell)

    art = []
    for name, caption in ART:
        image = Image.open(STUDY / "masters" / name)
        if image.mode == "L":
            image = image.convert("RGB")
        image.thumbnail((512, 512), Image.LANCZOS)
        image.save(VIEWER / "art" / name)
        art.append({"file": f"art/{name}", "caption": caption})

    data = {"page": page, "spells": spells, "art": art}
    template = (STUDY / "scripts/viewer.template.html").read_text()
    html = template.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    (VIEWER / "index.html").write_text(html)
    count = sum(1 for path in VIEWER.rglob("*") if path.is_file())
    print(f"viewer/index.html, {count} files")


if __name__ == "__main__":
    main()
