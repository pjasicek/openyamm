"""Regenerates the effect library with the Barbarian's and the Jarl's looks (advanced_class_effects() and
fury_solo_effects() in tools/fx/generate_projectile_effects.py) and binds them.

- projectile_library.yml is written to a temporary file and renamed into place: assets_dev files may be hard-linked
  into review mirrors (output/...), and writing in place would change the mirrors too.
- engine/effects/spell_auras.yml gets the casts (party_buff of 155, 157 and 158; Second Wind's heal of 156) in
  one block after the Summoner's rows; engine/effects/projectiles.yml the recipes runes_thunderclap (impact),
  runes_thunder_rune (flight and impact), runes_thunder_bolt (flight and impact) and the Barbarian's solo fury_terrify and fury_whirlwind (impacts) after the
  Summoning area looks. Both blocks are replaced on every run, so the script can be rerun; nothing else in either
  file changes. The fury_* recipe names must be known to the game (ProjectileRecipe) before the bindings load.

No new textures: every look is drawn from the library's existing sprites.

python3 -I level_generation/ui/advanced_classes_effects_20261211/scripts/install_fx.py [--check | --into DIR]

--check writes nothing (the library is generated in a temporary folder) and lists the files that would change.
--into DIR writes the three results under DIR (engine/effects/...) instead of assets_dev, to look at or diff first.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
EFFECTS = ROOT / "assets_dev/engine/effects"
LIBRARY = EFFECTS / "authored/projectile_library.yml"
GENERATOR = ROOT / "tools/fx/generate_projectile_effects.py"

AURA_BEGIN = "  # The Barbarian and the Jarl (level_generation/ui/advanced_classes_effects_20261211/): the Fury and"
AURA_BLOCK = """\
  # The Barbarian and the Jarl (level_generation/ui/advanced_classes_effects_20261211/): the Fury and
  # Runes abilities' casts before the party (WorldFxSystem::triggerPartySpellFx: a class ability plays its party_buff,
  # Second Wind its heal); Thunderclap's cone is its area look (projectiles.yml runes_thunderclap).
  155: {party_buff: openyamm:fx/aura/fury_cleave}  # Cleave
  156: {heal: openyamm:fx/aura/fury_second_wind}  # Second Wind
  157: {party_buff: openyamm:fx/aura/fury_frenzy}  # Frenzy
  158: {party_buff: openyamm:fx/aura/runes_thunder_rune}  # Thunder Rune (Thunder Bolt's look is its hammer)
"""
AURA_ANCHOR = "talents:\n"

PROJECTILE_BEGIN = "  # The Jarl's Runes (level_generation/ui/advanced_classes_effects_20261211/): Thunderclap's cone"
PROJECTILE_BLOCK = """\
  # The Jarl's Runes (level_generation/ui/advanced_classes_effects_20261211/): Thunderclap's cone
  # along the view from the Jarl's feet, and Thunder Rune's lightning leaping from the struck monster to the next
  # (WorldFxSystem::spawnSpellJumpFx).
  runes_thunderclap: {impact: openyamm:fx/impact/runes_thunderclap}
  runes_thunder_rune:
    flight: openyamm:fx/projectile/runes_thunder_jump
    impact: openyamm:fx/impact/runes_thunder_jump
    impact_follows_target: true
  # Thunder Bolt's thrown hammer (its model: models/projectiles.yml object 13010): its trail and its strike.
  runes_thunder_bolt:
    flight: openyamm:fx/projectile/runes_thunder_bolt
    impact: openyamm:fx/impact/runes_thunder_bolt
  # The Barbarian's solo Fury: Terrify's war-cry ring at his feet (authored for 512, spawned at scale radius / 512)
  # and one Whirlwind spin round him (one each 0.5 s), both turned to the view.
  fury_terrify: {impact: openyamm:fx/impact/fury_terrify}
  fury_whirlwind: {impact: openyamm:fx/impact/fury_whirlwind_spin}
"""
PROJECTILE_ANCHOR = "  # Debuffs applied at once fly only when a map event casts them: no sprite then.\n"


def replace_file(path, text, check, into):
    if path.read_text() == text:
        return
    target = into / path.relative_to(ROOT / "assets_dev") if into else path
    print(("would write " if check else "wrote ") + str(target.relative_to(ROOT) if target.is_relative_to(ROOT)
                                                       else target))
    if check:
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".tmp")
    temporary.write_text(text)
    temporary.chmod(0o644)
    temporary.replace(target)


def with_block(text, begin, block, anchor):
    """The text with the block (whose first line is begin) placed before anchor, an earlier copy removed."""
    if begin in text:
        start = text.index(begin)
        # The block runs up to the anchor it was put before.
        end = text.index(anchor, start)
        text = text[:start] + text[end:]
    if anchor not in text:
        sys.exit(f"anchor not found: {anchor!r}")
    at = text.index(anchor)
    return text[:at] + block + text[at:]


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--into", type=Path)
    args = parser.parse_args()
    into = args.into.resolve() if args.into else None

    with tempfile.TemporaryDirectory(prefix="advanced_classes_fx_") as folder:
        temporary = Path(folder) / LIBRARY.name
        subprocess.run([sys.executable, "-I", str(GENERATOR), "--output", str(temporary)], check=True)
        generated = temporary.read_text()
    replace_file(LIBRARY, generated, args.check, into)

    auras = EFFECTS / "spell_auras.yml"
    replace_file(auras, with_block(auras.read_text(), AURA_BEGIN, AURA_BLOCK, AURA_ANCHOR), args.check, into)
    projectiles = EFFECTS / "projectiles.yml"
    replace_file(projectiles, with_block(projectiles.read_text(), PROJECTILE_BEGIN, PROJECTILE_BLOCK,
                                         PROJECTILE_ANCHOR), args.check, into)


if __name__ == "__main__":
    main()
