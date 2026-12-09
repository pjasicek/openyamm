"""Writes tours/review.yml: every Arcane effect spawned on the road before New Sorpigal's gate and captured at its key
moments (an input tour, so effects animate; screenshot tours hold the world).

Run with: tools/run_game.sh --isolated arcane_review --world mm6 --map oute3.odm --position -9728 -11319 161
  --yaw-radians 1.5708 --pitch-degrees -14 --set debug.time_scale=0.15
  --set debug.menu_input_tour_path=<abs>/tours/review.yml --seconds 400
The camera faces +Y, so +X is screen right.

python3 -I write_review_tour.py
"""
from pathlib import Path

import yaml

STUDY = Path(__file__).resolve().parents[1]
CX, CY, Z = -9728, -11319, 165
# The run's --set debug.time_scale: a capture takes a while in a minimized window, so the game runs slowed down.
TIME_SCALE = 0.15
FX = "openyamm:fx/"


def at(ahead, side=0, up=0):
    return f"{CX + side} {CY + ahead} {Z + up}"


steps = [{"wait": 2.5}, {"console": "render hud off"}, {"console": "loc"}]


def spawn(effect, where, yaw=None):
    line = f"effect spawn {FX}{effect} {where}"
    if yaw is not None:
        line += f" 1 {yaw}"
    steps.append({"console": line})


def shots(*moments, prefix):
    """Captures at the given game seconds after the last spawn (waits are real seconds, so divided by the scale)."""
    elapsed = 0.0
    for moment in moments:
        if moment > elapsed:
            steps.append({"wait": round((moment - elapsed) / TIME_SCALE, 2)})
        steps.append({"capture": f"{prefix}_{int(round(moment * 100)):03d}"})
        elapsed = moment


def clear():
    steps.append({"console": "effect stop all"})
    steps.append({"wait": 0.8})


# Flights (static heads; ribbons need motion) and the small hits.
for index, effect in enumerate(["arcane_magic_arrow", "arcane_missile", "arcane_reaver_shard",
                                "arcane_power_thread"]):
    spawn(f"projectile/{effect}", at(320, -240 + index * 160, 95))
shots(0.6, prefix="01_flights")
clear()
spawn("impact/arcane_magic_arrow_hit", at(320, -120, 95))
spawn("impact/arcane_missile_hit", at(320, 120, 95))
shots(0.06, 0.18, prefix="02_hits")
clear()

# Spell Reaver.
spawn("impact/arcane_reaver_burst", at(600))
shots(0.08, 0.3, 0.7, prefix="03_reaver")
clear()

# Force Wave: across the view (+X), then as the caster sees it (away from the camera).
spawn("impact/arcane_force_wave", at(600, -380), yaw=0)
shots(0.08, 0.22, 0.4, prefix="04_force_side")
clear()
spawn("impact/arcane_force_wave", at(120), yaw=1.5708)
shots(0.1, 0.25, prefix="04_force_caster")
clear()

# Warding Rune: armed, then going off.
spawn("projectile/arcane_rune_armed", at(450))
shots(1.2, prefix="05_rune_armed")
clear()
spawn("impact/arcane_rune_detonate", at(450))
shots(0.06, 0.2, 0.5, prefix="06_rune_detonate")
clear()

# Arcane Cage and its break.
spawn("impact/arcane_cage", at(650))
shots(0.12, 0.3, 0.7, 2.0, prefix="07_cage")
steps.append({"console": "effect stop all"})
spawn("impact/arcane_cage_break", at(650))
shots(0.1, 0.35, prefix="08_cage_break")
clear()

# Mana Storm: across the view, then from the caster.
spawn("impact/arcane_mana_storm", at(750, -650), yaw=0)
shots(0.25, 0.55, 0.9, prefix="09_storm_side")
clear()
spawn("impact/arcane_mana_storm", at(60), yaw=1.5708)
shots(0.2, 0.45, 0.8, prefix="09_storm_caster")
clear()

# Auras on a goblin (friendly, so it stands still and does not fight).
steps.append({"console": f"actor spawn 271 1 {at(420)} friendly"})
steps.append({"console": "actor immobile last on"})
steps.append({"wait": 1.5})
spawn("aura/arcane_silence", at(420, 0, 80))
shots(0.15, 0.9, prefix="10_silence")
clear()
spawn("aura/arcane_mark", at(420, 0, 80))
shots(0.12, prefix="11_mark")
spawn("aura/arcane_mark_hold", at(420, 0, 80))
shots(1.3, prefix="11_mark_hold")
clear()
spawn("aura/arcane_rooted", at(420, 0, 80))
shots(0.6, prefix="12_rooted")
clear()
spawn("aura/arcane_power_draw", at(420, 0, 80))
spawn("projectile/arcane_power_thread", at(250, 0, 90))
shots(0.25, prefix="13_power_draw")
clear()
spawn("aura/arcane_power_gain", at(110, 0, 40))
shots(0.3, prefix="14_power_gain")
clear()

# Time Stop around the party: cast, held (with the goblin frozen), ending.
spawn("impact/arcane_time_stop_cast", at(0))
shots(0.15, 0.4, 0.55, 0.9, 1.5, 2.2, prefix="15_time_stop_cast")
spawn("impact/arcane_time_stop_hold", at(0))
spawn("aura/arcane_time_frozen", at(420, 0, 80))
shots(1.5, prefix="16_time_stop_hold")
steps.append({"console": "effect stop all"})
spawn("impact/arcane_time_stop_end", at(0))
shots(0.2, 0.5, 0.9, prefix="17_time_stop_end")
clear()

# Time Stop seen from outside (another party's), for its size.
spawn("impact/arcane_time_stop_cast", at(1500))
shots(0.5, 1.0, prefix="18_time_stop_far")
spawn("impact/arcane_time_stop_hold", at(1500))
shots(1.2, prefix="18_time_stop_far_hold")
clear()

tour = {"output_dir": "../captures/review", "exit": True, "steps": steps}
(STUDY / "tours" / "review.yml").write_text(yaml.safe_dump(tour, sort_keys=False, width=120))
print(f"{sum(1 for step in steps if 'capture' in step)} captures")
