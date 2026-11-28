"""Lane KP's review page: one sheet per piece with every doll type and pose on the fitting bench, the sleeve ends, the
MM reference beside the Hesper piece, and the in-game captures.

    python3 scripts/review_page.py <piece> [...] --captures <capture>=<label> [...]

Writes output/hesper_hive/KP/review/index.html; the images it shows are copied or already beside it (bench/, cuffs/,
pieces/, ingame/), so the folder publishes as it is.
"""
import html
import json
import shutil
import sys

import paperdoll as P

REVIEW = P.D.ROOT / 'output/hesper_hive/KP/review'
DOLL = {0: 'Human male', 1: 'Human female', 2: 'Minotaur', 3: 'Troll', 4: 'Dwarf'}
POSE = {'weapon': 'Holding a weapon', 'empty': 'Empty hand'}

CSS = """
:root { --bg: #f6f5f2; --panel: #ffffff; --ink: #1d1d1f; --muted: #5d5d66; --line: #d9d7d0; --ok: #1f7a3a;
  --fix: #b3261e; --check: #8a5a00; --accent: #7a2e1d; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg: #141416; --panel: #1d1d21;
  --ink: #ececef; --muted: #a3a3ad; --line: #34343b; --ok: #6fcf8a; --fix: #ff8a80; --check: #e6b450;
  --accent: #e08a6b; } }
:root[data-theme="dark"] { --bg: #141416; --panel: #1d1d21; --ink: #ececef; --muted: #a3a3ad; --line: #34343b;
  --ok: #6fcf8a; --fix: #ff8a80; --check: #e6b450; --accent: #e08a6b; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.5 system-ui, sans-serif; }
main { max-width: 1280px; margin: 0 auto; padding: 24px 16px 64px; }
h1 { font-size: 26px; margin: 0 0 4px; } h2 { font-size: 21px; margin: 40px 0 8px; color: var(--accent); }
h3 { font-size: 16px; margin: 20px 0 6px; } p { margin: 6px 0; max-width: 80ch; }
.muted { color: var(--muted); }
nav { display: flex; flex-wrap: wrap; gap: 6px 14px; margin: 12px 0 0; }
nav a { color: var(--accent); }
section.piece { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 16px;
  margin-top: 28px; }
.head { display: flex; gap: 16px; align-items: flex-start; flex-wrap: wrap; }
.head img { max-width: 96px; max-height: 160px; width: auto; height: auto; background: #3a3a40; border-radius: 6px;
  padding: 4px; }
table { border-collapse: collapse; font-size: 13px; margin: 8px 0; }
th, td { border: 1px solid var(--line); padding: 4px 8px; text-align: left; vertical-align: top; }
.tablebox { overflow-x: auto; max-width: 100%; }
.ok { color: var(--ok); font-weight: 600; } .fix { color: var(--fix); font-weight: 600; }
.check { color: var(--check); }
code { font-size: 12.5px; word-break: break-all; }
.shots { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; }
figure { margin: 0; } figure img { width: 100%; height: auto; display: block; border-radius: 4px;
  background: #222; }
figcaption { font-size: 12.5px; color: var(--muted); margin-top: 3px; }
details { margin: 10px 0; } summary { cursor: pointer; font-weight: 600; }
"""


def rel(path):
    return path.relative_to(REVIEW).as_posix()


def figure(path, caption):
    return (f'<figure><a href="{html.escape(rel(path))}"><img loading="lazy" src="{html.escape(rel(path))}" '
            f'alt="{html.escape(caption)}"></a><figcaption>{html.escape(caption)}</figcaption></figure>')


def piece_section(name):
    piece = P.pieces()[name]
    bench = json.loads((P.BENCH_REVIEW / name / 'bench.json').read_text())
    fit = json.loads((P.WORK / name / 'fitted' / 'fit.json').read_text())
    reference = P.D.ENGINE_ITEMS[piece['reference']]
    pieces_dir = REVIEW / 'pieces'
    pieces_dir.mkdir(parents=True, exist_ok=True)
    icon = pieces_dir / f'{name}_icon.png'
    shutil.copyfile(P.source(name, 'icon_x2'), icon)
    sheet = pieces_dir / f'{name}_sheet.jpg'
    shutil.copyfile(P.WORK / name / 'review/sheet.jpg', sheet)
    files = sorted(path.name for path in (P.WORK / name / 'fitted').glob(f'{name}v*.png'))
    rows = []
    for type_key, entry in bench['types'].items():
        for pose, data in entry['poses'].items():
            fixes = [text for kind, text in data['checks'] if kind == 'fix']
            checks = [text for kind, text in data['checks'] if kind == 'check']
            verdict = (f'<span class="fix">FIX: {html.escape("; ".join(fixes))}</span>' if fixes
                       else '<span class="ok">pass</span>')
            note = f'<br><span class="check">{html.escape("; ".join(checks))}</span>' if checks else ''
            suffix = P.suffix(piece['slot'], int(type_key), pose == 'weapon')
            rows.append(f'<tr><td>{DOLL[int(type_key)]}</td><td>{POSE[pose]}</td><td><code>{name}{suffix}.png'
                        f'</code></td><td>{len(data["shots"])}</td><td>{entry["point"][0]}, {entry["point"][1]}</td>'
                        f'<td>{verdict}{note}</td></tr>')
    picks = ', '.join(f"{key} {record['raw'].split('/')[-1]}" for key, record in fit.items()
                      if 'shared_from' not in record['fit'])
    recut = {key: record['fit'].get('limb_recut_pixels') for key, record in fit.items()
             if record['fit'].get('limb_recut_pixels')}
    raised = {key: record['weapon_pose']['repainted_raised'] for key, record in fit.items()
              if record.get('weapon_pose', {}).get('repainted_raised')}
    parts = [f'<section class="piece" id="{name}"><div class="head"><img src="{rel(icon)}" alt="">'
             f'<div><h2 style="margin-top:0">{html.escape(piece["name"])} <span class="muted">({piece["id"]}, '
             f'{piece["slot"]})</span></h2>'
             f'<p>Reference: {html.escape(reference.name)} ({piece["reference"]}, <code>{reference.icon_name}</code>)'
             f' owns outline, pose and placement; the Kreegan icon owns the design.</p>'
             f'<p>Doll files ({len(files)}): <code>{" ".join(files)}</code></p>'
             f'<p>Codex picks: {html.escape(picks)}.'
             + (f' Sleeve recut (pixels over the arm the generation left unpainted, cut instead of smeared): '
                f'{html.escape(json.dumps(recut))}.' if recut else '')
             + (f' Raised forearm repainted from the reference in the weapon pose: {html.escape(json.dumps(raised))}.'
                if raised else '')
             + f'</p><p>Bench table row: <code>{html.escape(bench["row"])}</code> '
             f'({"matches" if bench.get("row_matches_table") else "DIFFERS FROM"} the built '
             f'<code>complex_item_pictures.txt</code>).</p></div></div>',
             '<div class="tablebox"><table><tr><th>Body</th><th>Right hand</th><th>File</th><th>Portraits</th>'
             '<th>X, Y</th><th>Bench</th></tr>' + ''.join(rows) + '</table></div>',
             '<h3>MM reference (upper row of each pose) and the Kreegan piece, table-driven previewer</h3>',
             f'<div class="shots">{figure(sheet, "Reference above, Kreegan below; empty hand, then weapon")}</div>']
    for type_key, entry in bench['types'].items():
        shots = [figure(P.BENCH_REVIEW / name / f'sheet_t{type_key}_{pose}.jpg',
                        f'{DOLL[int(type_key)]}, {POSE[pose].lower()}: all {len(data["shots"])} portraits on the bench')
                 for pose, data in entry['poses'].items()]
        parts.append(f'<h3>{DOLL[int(type_key)]}: every portrait, both poses</h3><div class="shots">'
                     + ''.join(shots) + '</div>')
    cuffs = sorted((REVIEW / 'cuffs' / name).glob('t*.jpg')) if (REVIEW / 'cuffs' / name).is_dir() else []
    if cuffs:
        what = 'boot tops against the legs' if piece['slot'] == 'Boots' else 'every sleeve end against the arm'
        parts.append(f'<details><summary>Sleeve ends: {what}, enlarged three times ({len(cuffs)} sheets; first '
                     'portrait and the darkest)</summary><div class="shots">'
                     + ''.join(figure(path, path.stem.replace('_', ' ')) for path in cuffs) + '</div></details>')
    parts.append('</section>')
    return '\n'.join(parts)


HAND = {'main': 'Main hand', 'off': 'Off hand', 'bow': 'Bow (worn on the back)'}
# Lane KP's weapons: the grips before (the like-item's) where they changed, and why each was kept or moved.
GRIP_NOTES = {
    11201: 'kept: the fist on the ribbed fore-grip, as MM\'s Blaster Shotgun of the same outline',
    11202: 'kept: on the barrel housing; the stock grip at y 163 would put the muzzle 36 px above the doll',
    11203: 'kept: on the wrapped grip above the pommel',
    11204: 'moved from (17, 171), the pommel, to the wrapped grip',
    11205: 'kept: mid-shaft, MM\'s spear height',
    11206: 'kept: on the wrapped grip',
    11207: 'kept: on the shaft under the head, MM\'s height for long axes (lower would cut the head off the doll)',
    11208: 'moved from (31, 107), the top of the handle, to mid-handle above the spike',
    11209: 'a bow takes no grip: the engine centres it on the doll\'s bow point, behind the cloak',
    11303: 'kept: Phynaxian Shield\'s point, the same outline',
    11104: 'MM\'s own icon and grip (Trollish Maul)',
    11108: 'MM\'s own icon and grip (Fanged Blade)',
    11109: 'MM\'s own icon and grip (Minotaur War Axe)',
    11110: 'MM\'s own icon and grip (MM7 Blaster Rifle)',
    11113: 'MM\'s own icon and grip (Fanged Blade)',
}


def stacked_sheet(folder, hand, types, target):
    """One sheet per weapon and hand: the per-type bench sheets, each under its body's name, at 1200 px wide."""
    from PIL import Image, ImageDraw
    parts = []
    for t in types:
        image = Image.open(folder / f'sheet_{hand}_t{t}.jpg')
        scale = min(1.0, 1200 / image.width)
        image = image.resize((round(image.width * scale), round(image.height * scale)))
        framed = Image.new('RGB', (1200, image.height + 22), (22, 22, 26))
        framed.paste(image, (0, 22))
        ImageDraw.Draw(framed).text((4, 4), f'{DOLL[int(t)]}: {len(types[t])} portraits', fill=(255, 220, 120))
        parts.append(framed)
    sheet = Image.new('RGB', (1200, sum(part.height for part in parts)), (22, 22, 26))
    y = 0
    for part in parts:
        sheet.paste(part, (0, y))
        y += part.height
    sheet.save(target, quality=84)


def weapon_section(item_id, capture):
    folder = REVIEW / 'held' / str(item_id)
    record = json.loads((folder / 'held.json').read_text())
    weapons = REVIEW / 'weapons'
    weapons.mkdir(parents=True, exist_ok=True)
    icon = weapons / f'{item_id}_icon.png'
    import held_bench
    held_bench.icon_layer(record['icon']).save(icon)
    rows, figures = [], []
    for hand, types in record['hands'].items():
        target = weapons / f'{item_id}_{hand}.jpg'
        stacked_sheet(folder, hand, types, target)
        key = 'main_anchor' if hand == 'main' else 'off_anchor' if hand == 'off' else 'bow_point'
        for t, shots in types.items():
            anchors = sorted({tuple(shot[key]) for shot in shots})
            spread = max(max(a[0] for a in anchors) - min(a[0] for a in anchors),
                         max(a[1] for a in anchors) - min(a[1] for a in anchors))
            if hand == 'bow':
                result = '<span class="ok">centred on the bow point</span>'
            elif record['alpha_at_grip'] > 0 and spread <= 2:
                result = f'<span class="ok">fist on the grip</span> (anchor spread {spread} px)'
            else:
                result = f'<span class="fix">check: alpha {record["alpha_at_grip"]}, spread {spread} px</span>'
            rows.append(f'<tr><td>{HAND[hand]}</td><td>{DOLL[int(t)]}</td><td>{len(shots)}</td>'
                        f'<td>{html.escape(", ".join(f"{a[0]}, {a[1]}" for a in anchors))}</td><td>{result}</td></tr>')
        figures.append(figure(target, f'{HAND[hand]}: every portrait of every body that can hold it ({record["set"]} set)'))
    if capture:
        source = P.PROJECT / 'review/desktop' / capture / 'sheet.jpg'
        if source.exists():
            target = weapons / f'{capture}.jpg'
            shutil.copyfile(source, target)
            figures.append(figure(target, f'In game: {capture.replace("_", " ")} (all five doll types)'))
    grip = record['grip']
    return (f'<section class="piece" id="w{item_id}"><div class="head"><img src="{rel(icon)}" alt="">'
            f'<div><h3 style="margin-top:0">{html.escape(record["name"])} <span class="muted">({item_id}, '
            f'{record["stat"]}, {record["skill"]})</span></h3><p>Grip (Equip X, Y): <b>{grip[0]}, {grip[1]}</b> on '
            f'<code>{record["icon"]}</code>; {html.escape(GRIP_NOTES.get(item_id, ""))}.</p></div></div>'
            '<div class="tablebox"><table><tr><th>Hand</th><th>Body</th><th>Portraits</th><th>Fist anchor (X, Y)'
            '</th><th>Result</th></tr>' + ''.join(rows) + '</table></div>'
            f'<div class="shots">{"".join(figures)}</div></section>')


def main():
    arguments = sys.argv[1:]
    weapons = []
    if '--weapons' in arguments:
        index = arguments.index('--weapons')
        weapons = [pair.split('=', 1) for pair in arguments[index + 1:]]
        arguments = arguments[:index]
    split = arguments.index('--captures') if '--captures' in arguments else len(arguments)
    names, captures = arguments[:split], [pair.split('=', 1) for pair in arguments[split + 1:]]
    ingame = REVIEW / 'ingame'
    ingame.mkdir(parents=True, exist_ok=True)
    capture_figures = []
    for capture, label in captures:
        source = P.PROJECT / 'review/desktop' / capture / 'sheet.jpg'
        if source.exists():
            target = ingame / f'{capture}.jpg'
            shutil.copyfile(source, target)
            capture_figures.append(figure(target, label))
    weapons_block = ''
    if weapons:
        weapons_block = (
            '<section id="weapons"><h2>Weapons</h2><p>Every Hesper item a character can hold: lane KL\'s nine, the '
            'boss weapons and the Carapace Shield. The fitting bench has no weapon slot, so scripts/held_bench.py '
            'stacks the bench\'s portraits in the game\'s order with the engine\'s placement '
            '(GameplayScreenRuntime::resolveCharacterEquipmentRenderRect): a main-hand item\'s grip on the fist '
            '(fingers x plus half the portrait\'s fingers width, closed-hand y plus the main-hand offset), a shield '
            'on the closed left hand plus the shield offset, an off-hand weapon a quarter turn counter-clockwise on '
            'the left fist, a bow centred on the bow point behind the cloak. Off hand: one-handed daggers and swords '
            '(Dagger Expert, Sword Master) on every body, axes under MAW on the minotaur and dwarf. Every grip sits on '
            'an opaque pixel of its icon\'s handle; the fist moves at most 2 px between portraits of a body. Two grips '
            'changed (items.yml <code>grip</code>): Harrower Warglaive and Crucible Maul.</p></section>'
            + ''.join(weapon_section(int(item_id), capture) for item_id, capture in weapons))
    nav = ''.join(f'<a href="#{name}">{html.escape(P.pieces()[name]["name"])}</a>' for name in names)
    body = f"""<main>
<h1>Kreegan armour on the paperdoll</h1>
<p class="muted">Lane KP, Hesper hive, 2026-11-27. Doll art for lane KL's seven worn Kreegan pieces, fitted through
level_generation/ui/hesper_paperdoll and checked on the paperdoll fitting bench (oyeditor.jasicek.net/paperdoll):
every body type at the item's table point, every portrait of that body, both right-hand poses.</p>
<nav>{nav}<a href="#ingame">In game</a><a href="#sleeves">Sleeves</a>{'<a href="#weapons">Weapons</a>' if weapons else ''}</nav>
<section id="sleeves"><h2>Sleeves</h2>
<p>The doll's forearms and hands are their own layers, drawn under the armour. A sleeve painted as a tube with a dark
inside would make the hand come out of a black hole, so every sleeve, cuff and boot top here is the piece's outer
surface lying over the limb and ending on it. The rule is in the prompt and in CODEX_BRIEF.md (an open dark cuff is a
retry: Codex retried two plate masters for it). Where a reference sleeve ran further down the arm than the generation
painted, the fitter used to fill it with stretched rows and blocks; those parts are now cut, so the sleeve ends on its
own painted edge (Hellhound Hide, Chitin Plate). Noble Plate keeps a vambrace on the raised forearm in the weapon pose,
so the Chitin Plate's is MM's own there, recoloured to the chitin. The weapon pose cuts Golden Chain Mail's sleeve
where MM does; its cut edge shows scales, not an opening. The close-ups under each piece show every sleeve end.</p>
<p class="muted">Bench "check" lines compare shape and height with the bench's own sample item (MM9 Full Plate, a
plain cap helm), not with each piece's MM reference; no piece has a "fix" line on any body.</p></section>
<section id="ingame"><h2>In game</h2>
<p>A party of all five doll types (human male, human female, minotaur, troll, dwarf; the minotaur wears no helm or
boots) in the full Kreegan set, captured from the character screen.</p>
<div class="shots">{''.join(capture_figures)}</div></section>
{''.join(piece_section(name) for name in names)}
{weapons_block}
</main>"""
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width, initial-scale=1"><title>Kreegan Paperdoll Review</title>'
            f'<style>{CSS}</style></head><body>{body}</body></html>\n')
    (REVIEW / 'index.html').write_text(page)
    print(REVIEW / 'index.html')


if __name__ == '__main__':
    main()
