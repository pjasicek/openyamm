#!/usr/bin/env python3
"""Discord overview of the 13 Hesper implants (H-91): writes overview.html and renders overview.png with headless Chrome.
Values follow lanes/KI2/staged/new/items.yml (REDESIGN_20261126.md). Run: python3 make_overview.py"""
import html
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
ICONS = PROJECT / 'art/ui/finished'
FONTS = PROJECT.parents[2] / 'assets_dev/engine/fonts/truetype'


def pct(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return f'{s} %'


def ramp(base, per):
    return f'{pct(base)} + {pct(per)}/level <b>({pct(base + 50 * per)} at 50)</b>'


SOCKETS = {'cranial': '#c58cff', 'neural': '#7fd6ff', 'cardiac': '#ff6b5a', 'dermal': '#e0a35a', 'spinal': '#9fe07a',
           'optic': '#ffd25a'}

# name, socket, icon, flavour, stage I line, stage II line (extra: list of note lines)
IMPLANTS = [
    ('Neural Loom', 'cranial', 'neural_loom', 'Violet filaments woven round an alloy node.',
     f'+{ramp(5, 0.5)} total Intellect and Personality', f'+{ramp(10, 1)}', []),
    ("Berserker's Seed", 'cranial', 'berserkers_seed', 'A chitin pod that wakes the old killing rage.',
     f'+{ramp(5, 1)} damage', f'+{ramp(10, 2)}',
     ['Only while an enemy is in melee reach, and then it drains 5 % of max HP and SP per second (never below 1 HP).']),
    ('Converter', 'neural', 'converter', 'Every colour runs together into one bright channel.',
     f'{ramp(3, 0.3)} of each other stat moves into your highest stat', f'{ramp(6, 0.6)}', []),
    ('Kreegan Heart', 'cardiac', 'kreegan_heart', 'A second heart in a chitin shell, still beating.',
     f'+{ramp(4, 0.4)} max hit points', f'+{ramp(8, 0.8)}', []),
    ('Mana Gland', 'cardiac', 'mana_gland', 'A translucent gland swollen with cold mana.',
     f'+{ramp(4, 0.4)} max spell points', f'+{ramp(8, 0.8)}', []),
    ('Siphoner', 'cardiac', 'blood_siphon', 'Drinks from every wound you deal.',
     f'{ramp(1.5, 0.15)} of damage dealt returns as HP and SP', f'{ramp(3, 0.3)}',
     ['Paid out over 2 seconds, not at once. Spells count.']),
    ('Adrenaline Gland', 'cardiac', 'adrenaline_gland', 'Makes the body very fast, and burns it down to do so.',
     f'{ramp(3, 0.3)} shorter recovery', f'{ramp(6, 0.6)}',
     ['Costs, at 50: stage I −25 % all stats except Speed and −12.5 % max HP; stage II −50 % and −25 %.',
      'MAW: 33 % / 40 % shorter recovery at 50, stats −16.5 % / −33 %, no HP cost.']),
    ('Ember Lattice', 'dermal', 'ember_lattice', 'Chitin plates with ember seams. It drinks heat.',
     f'+{ramp(5, 0.5)} total fire resistance', f'+{ramp(10, 1)}', []),
    ('Chitin Graft', 'dermal', 'chitin_graft', 'Plum chitin with bone hooks that bite into the flesh.',
     f'+{ramp(2, 0.2)} total armour class', f'+{ramp(4, 0.4)}', []),
    ('Mirror Carapace', 'dermal', 'mirror_carapace', 'Polished chitin that throws back what strikes it.',
     f'{ramp(3, 0.3)} chance to send a missile back at its shooter', f'{ramp(6, 0.6)}', []),
    ('Reflex Mesh', 'spinal', 'reflex_mesh', 'Alloy vertebrae that answer before the nerves do.',
     f'{ramp(1, 0.1)} shorter recovery', f'{ramp(2, 0.2)}', []),
    ('Kinetic Coil', 'spinal', 'kinetic_coil', 'A tight alloy coil crackling with cold sparks.',
     f'+{ramp(5, 1)} speed of your missiles and spells', f'+{ramp(10, 2)}', []),
    ("Hunter's Eye", 'optic', 'hunters_eye', 'An amber slit eye that never blinks.',
     f'+{ramp(5, 0.5)} total Accuracy', f'+{ramp(10, 1)}', []),
]


def card(name, socket, icon, flavour, s1, s2, notes):
    colour = SOCKETS[socket]
    note_html = ''.join(f'<p class="note">{n}</p>' for n in notes)
    return f'''<div class="card" style="--sock:{colour}">
  <div class="head"><img src="{(ICONS / f'hh_implant_{icon}_master.png').as_uri()}">
    <div><div class="name">{html.escape(name)}</div><div class="sock">{socket.capitalize()} socket</div>
    <div class="flav">{html.escape(flavour)}</div></div></div>
  <div class="stage"><span class="tag">I</span><span>{s1}</span></div>
  <div class="stage"><span class="tag two">II</span><span>{s2}</span></div>{note_html}
</div>'''


def page():
    cards = '\n'.join(card(*i) for i in IMPLANTS)
    legend = ''.join(f'<span class="leg" style="--sock:{c}">{s.capitalize()}</span>' for s, c in SOCKETS.items())
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Alegreya; src: url("{(FONTS / 'alegreya_variable.ttf').as_uri()}"); }}
@font-face {{ font-family: Fondamento; src: url("{(FONTS / 'fondamento_regular.ttf').as_uri()}"); }}
* {{ box-sizing: border-box; margin: 0; }}
body {{ width: 1600px; background: radial-gradient(ellipse at top, #2a1218 0%, #120a0d 55%, #0b0709 100%);
  color: #e9dcc6; font-family: Alegreya, serif; font-size: 19px; padding: 40px 44px 34px; }}
h1 {{ font-family: Fondamento, serif; font-size: 58px; color: #f0c977; letter-spacing: 1px; font-weight: normal; }}
.sub {{ color: #c9a98a; font-size: 22px; margin-top: 4px; }}
.rules {{ display: flex; gap: 26px; margin: 22px 0 24px; padding: 14px 20px; border: 1px solid #5a3a2a;
  background: #1a0f12cc; border-radius: 10px; font-size: 19px; line-height: 1.4; }}
.rules div {{ flex: 1; }}
.rules b {{ color: #f0c977; }}
.grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }}
.card {{ background: linear-gradient(180deg, #24161a 0%, #170e11 100%); border: 1px solid #4a3026;
  border-top: 4px solid var(--sock); border-radius: 10px; padding: 14px 16px 14px; }}
.head {{ display: flex; gap: 14px; align-items: center; margin-bottom: 10px; }}
.head img {{ width: 86px; height: 95px; object-fit: contain; filter: drop-shadow(0 0 8px #000); }}
.name {{ font-family: Fondamento, serif; font-size: 28px; color: #f3d9a4; }}
.sock {{ color: var(--sock); font-size: 16px; text-transform: uppercase; letter-spacing: 2px; }}
.flav {{ color: #a8907c; font-style: italic; font-size: 17px; margin-top: 2px; }}
.stage {{ display: flex; gap: 10px; align-items: baseline; margin-top: 6px; line-height: 1.3; }}
.stage b {{ color: #f0c977; font-weight: 600; }}
.tag {{ flex: none; width: 34px; text-align: center; border: 1px solid #8a6a40; border-radius: 5px; color: #e9c98a;
  font-size: 16px; padding: 1px 0; font-weight: 600; }}
.tag.two {{ border-color: #b48cff; color: #d6c2ff; }}
.note {{ color: #c9b39c; font-size: 16.5px; margin-top: 7px; padding-left: 44px; line-height: 1.3; }}
.foot {{ margin-top: 22px; display: flex; justify-content: space-between; color: #8f7764; font-size: 17px; }}
.leg {{ margin-left: 16px; color: var(--sock); }}
</style></head><body>
<h1>Kreegan Implants</h1>
<div class="sub">Hesper, the Kreegan hive world · a new per-character skill with its own six sockets · work in progress</div>
<div class="rules">
  <div><b>One implant per socket.</b> Cranial, Neural, Cardiac, Dermal, Spinal and Optic: the Implants skill opens all six.</div>
  <div><b>Effects grow with the Implants skill</b>, up to 50 points. Percentages are of your totals.</div>
  <div><b>Evolution:</b> an implant becomes stage II after 250 kills while fitted (750 in MAW; Hesper bosses count 10).</div>
</div>
<div class="grid">
{cards}
</div>
<div class="foot"><span>Values: Standard rules unless marked MAW. Only found on Hesper.</span><span>{legend}</span></div>
</body></html>'''


def main():
    out_html = HERE / 'overview.html'
    out_html.write_text(page(), encoding='utf-8')
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--allow-file-access-from-files', '--window-size=1600,2800', '--force-device-scale-factor=1',
                    f'--screenshot={HERE / "overview_full.png"}', out_html.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


if __name__ == '__main__':
    main()
