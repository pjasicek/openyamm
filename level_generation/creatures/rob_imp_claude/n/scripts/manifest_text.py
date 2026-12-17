"""Rewrite the PROVENANCE and SOURCES lines of make_viewer_manifest.py (copied from the Horned Demon) for the Imp."""
import re
from pathlib import Path
F = Path(__file__).resolve().parent / 'make_viewer_manifest.py'
s = F.read_text()
prov = ("PROVENANCE = ('LoMM GARGOYLE flight clip (Legends of Might and Magic) on our fitted bind pose: body bones rest-offset, '\n"
        "              'wing bones as authored; our tail follow-through; flier floor rule (hover lowered to the floor, corpse grounded).')\n")
src = ("SOURCES = {'Standing': 'Standair', 'Walking': 'Flap', 'Fidget': 'Fidgetair1', 'AttackMelee': 'HAttackair1', "
       "'AttackRanged': 'HAttackair2', 'Hit': 'Winceair1', 'Hit2': 'Winceair2', 'Death': 'DieAir1 + FallDown1', "
       "'Death2': 'DieAir2 + FallDown2', 'Dead': 'FallDown1 end pose', 'GroundStand': 'Stand (review only)'}\n")
s = re.sub(r"^PROVENANCE = \(.*?\)\n", prov, s, flags=re.S | re.M)
s = re.sub(r"^SOURCES = \{.*?\}\n", src, s, flags=re.S | re.M)
F.write_text(s)
print('MANIFEST TEXT', F)
