"""Binds the Summoner's own effects (summoner_effects() in tools/fx/generate_projectile_effects.py) in place of the
ones phase 3 borrowed: engine/effects/projectiles.yml (the area looks of Swap, Bulwark, Sacrifice and the conjuring)
and engine/effects/spell_auras.yml (Ward, Mend, Empower, Spirit Link on the pets, the ward held on the body, a pet
appearing and fading by its summon spell, Feeding Frenzy on the pets).

Each file is rewritten through a temporary file and a rename (assets_dev files are hard-linked into review mirrors).
Rerunning changes nothing once bound; a line it expects but does not find stops it.

python3 -I bind_fx.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
EFFECTS = ROOT / "assets_dev/engine/effects"

PROJECTILES = [
    ("  # The Summoning spells' looks (summoner phase 3), borrowed until their own (phase 6).\n"
     "  summoning_swap: {impact: openyamm:fx/impact/spirit}\n"
     "  summoning_bulwark: {impact: openyamm:fx/impact/mind_blast}\n"
     "  summoning_sacrifice: {impact: openyamm:fx/impact/death_blossom}\n"
     "  summoning_conjure: {impact: openyamm:fx/impact/spirit}\n",
     "  # The Summoning spells' area looks (level_generation/ui/summoner_presentation_20261211/): Swap at both ends,\n"
     "  # Bulwark from each beast, Sacrifice where the pet bursts, Conjure Swarm and Greater Summoning at the summoner's\n"
     "  # feet (each creature called steps out of its own circle: spell_auras.yml creature_summon).\n"
     "  summoning_swap: {impact: openyamm:fx/impact/summoning_swap}\n"
     "  summoning_bulwark: {impact: openyamm:fx/impact/summoning_bulwark}\n"
     "  summoning_sacrifice: {impact: openyamm:fx/impact/summoning_sacrifice}\n"
     "  summoning_conjure: {impact: openyamm:fx/impact/summoning_conjure}\n"),
]

AURAS = [
    ("# default. It has no default.\n",
     "# default. It has no default.\n"
     "# creature_summon plays where a Summoner's pet appears (a summon, a catch-up, Recall, a map change) and\n"
     "# creature_dismiss where one fades (dismissed, its time up, dead), keyed by the pet's summon spell (144 Summon\n"
     "# Beast, 147 Summon Fiend, 153 Conjure Swarm, 154 Greater Summoning; SummonerPetLooks::lookSpellId); they stay\n"
     "# where they played. talents binds a solo talent's own look on a creature (creature_buff: Feeding Frenzy on each\n"
     "# pet).\n"),
    ("  # The Summoning spells on the summoner's pets (summoner phase 3; borrowed until their own, phase 6).\n"
     "  145: {creature_buff: openyamm:fx/aura/shield}  # Ward Ally\n"
     "  146: {creature_buff: openyamm:fx/aura/creature_heal}  # Mend Ally\n"
     "  148: {creature_buff: openyamm:fx/aura/hammerhands}  # Empower Ally\n"
     "  150: {creature_buff: openyamm:fx/aura/pain_reflection}  # Spirit Link\n",
     "  # The Summoner (level_generation/ui/summoner_presentation_20261211/): its pets appearing and fading, its spells\n"
     "  # on them, and the ward held on each warded pet while it lasts (IndoorWorldRuntime/OutdoorWorldRuntime\n"
     "  # showPetLooks).\n"
     "  144: {creature_summon: openyamm:fx/aura/summon_beast, creature_dismiss: openyamm:fx/aura/dismiss_beast}"
     "  # Summon Beast\n"
     "  145: {creature_buff: openyamm:fx/aura/summoning_ward, creature_hold: openyamm:fx/aura/summoning_ward_hold}"
     "  # Ward Ally\n"
     "  146: {creature_buff: openyamm:fx/aura/summoning_mend}  # Mend Ally\n"
     "  147: {creature_summon: openyamm:fx/aura/summon_fiend, creature_dismiss: openyamm:fx/aura/dismiss_fiend}"
     "  # Summon Fiend\n"
     "  148: {creature_buff: openyamm:fx/aura/summoning_empower}  # Empower Ally\n"
     "  150: {creature_buff: openyamm:fx/aura/summoning_spirit_link}  # Spirit Link\n"
     "  153: {creature_summon: openyamm:fx/aura/summon_swarm, creature_dismiss: openyamm:fx/aura/dismiss_swarm}"
     "  # Conjure Swarm\n"
     "  154: {creature_summon: openyamm:fx/aura/summon_champion, creature_dismiss: openyamm:fx/aura/dismiss_champion}"
     "  # Greater Summoning\n"
     "talents:\n"
     "  feeding_frenzy: {creature_buff: openyamm:fx/aura/summoning_frenzy}  # on each of the hero's pets\n"),
]


def rewrite(path, replacements):
    text = path.read_text()
    new = text
    for old, replacement in replacements:
        if replacement in new:
            continue
        if old not in new:
            sys.exit(f"{path.relative_to(ROOT)}: expected text not found:\n{old}")
        new = new.replace(old, replacement, 1)
    if new == text:
        print(f"{path.relative_to(ROOT)}: already bound")
        return
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(new)
    temporary.chmod(0o644)
    temporary.replace(path)
    print(f"{path.relative_to(ROOT)}: bound")


def main():
    rewrite(EFFECTS / "projectiles.yml", PROJECTILES)
    rewrite(EFFECTS / "spell_auras.yml", AURAS)


if __name__ == "__main__":
    main()
