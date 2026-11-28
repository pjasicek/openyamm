#!/usr/bin/env python3
"""Lane KL: writes the review page output/hesper_hive/review/kreegan_loot/index.html (relative paths; icons copied
beside it) from the staged items.yml (lanes/KL/staged/items.yml), so its numbers are the data's."""
import html
import shutil
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
REPO = PROJECT.parents[2]
OUT = REPO / 'output/hesper_hive/review/kreegan_loot'
ICONS = REPO / 'assets_dev/engine/icons_x2'
STAGED = HERE / 'staged'
ENGINE_L5, ENGINE_L6 = 2752, 2106  # non-artifact, non-NoRandom engine weights (lanes/KL.md section 3)

# MM6-MM8 best of the class (engine items.txt rows): icon, text.
BEST = {
    11201: ('blastsg', '2201 Blaster Shotgun (engine): the same gun; it drops nowhere today'),
    11202: ('raygun2', '1667 Blaster Rifle 5d5+12 (avg 27), recovery 30, one target'),
    11203: ('item015', '15 Archangel Broadsword 3d4+15 (22.5); 502 Terminus 3d4+17 (24.5, artifact)'),
    11204: ('item010', '10 Headsman\'s Reaver 4d5+16 (28); 525 Finality 4d5+19 (31, relic)'),
    11205: ('item050', '50 Labyrinth Grapple 3d6+16 (26.5); 1311 Charele 3d9+18 (33, artifact)'),
    11206: ('ldagger3', '1624 Divine Dagger 2d3+9 (13); 529 Blade of Mercy 2d2+15 (18, relic)'),
    11207: ('item040', '40 Minotaur Herdsman Axe 3d7+16 (28); 505 Volcano 3d7+19 (31, artifact)'),
    11208: ('item075', '75 Trollish Maul 2d5+14 (20); Scepter of Kings, Ares, Justice, Mekorig\'s Hammer 21 (artifacts and relics)'),
    11209: ('bow5', '1648 Stellar Bow 6d2+12 (21); 512 Longseeker 23 (artifact), Artemis and The Perfect Bow 24, Noblebone Bow 27 (special)'),
    11300: ('item098', '98 Dragoning Plate AC 64; 2042 Zeus AC 74 (relic)'),
    11301: ('7item075', '877 Golden Chain Mail AC 42'),
    11302: ('item088', '88 Alvarian Leather AC 27'),
    11303: ('item103', '103 Dragon Hunter\'s Shield AC 22; 1321 Glory Shield 27 (relic)'),
    11304: ('6helm5', '1695 Angelic Helm AC 15; 1323 Taledon\'s Helm 17 (relic)'),
    11305: ('item120', '120 Steel Belt (belts carry no AC, only enchantments)'),
    11306: ('7item109', '911 Glorious Cloak AC 11'),
    11307: ('gontlet5', '1716 Ultimate Gauntlets AC 15'),
    11308: ('7item119', '921 Paladin Boots AC 15'),
    11320: ('item146', 'rings carry only enchantments (146 Focal Ring)'),
    11321: ('item151', 'amulets carry only enchantments (151 Locus Amulet)'),
    11010: ('item180', '253 Divine Cure: 5 HP per power (about 150 at level 6)'),
    11011: ('item180', '254 Divine Power: 5 SP per power (about 150 at level 6)'),
    11012: ('item182', '264-270 Pure potions: +50 to one stat, once per character'),
}

SLOT = {
    11201: 'Blaster, one hand', 11202: 'Blaster, one hand', 11203: 'Sword, one hand', 11204: 'Sword, two hands',
    11205: 'Spear, one or two hands', 11206: 'Dagger, one hand', 11207: 'Axe, two hands', 11208: 'Mace, one hand',
    11209: 'Bow', 11300: 'Plate armour', 11301: 'Chain armour', 11302: 'Leather armour',
    11303: 'Shield', 11304: 'Helm', 11305: 'Belt', 11306: 'Cloak', 11307: 'Gauntlets', 11308: 'Boots',
    11320: 'Ring', 11321: 'Amulet', 11010: 'Potion', 11011: 'Potion', 11012: 'Potion (rare)',
}

STATS = {
    11201: '3d4+6 per bolt, 7 bolts over 60 degrees; recovery 35 for the volley (was 50: +43 %); Kreegan energy',
    11202: '6d8+20 (26-68, avg 47) to every monster within 512 of the impact; never misses; recovery 50 (was 60); '
           'Kreegan energy',
    11203: '3d5+18 (avg 27, +20 %); blows strike as Kreegan energy',
    11204: '4d6+20 (avg 34, +21 %); physical',
    11205: '3d7+20 (avg 32, +21 %); blows strike as Kreegan energy',
    11206: '2d4+11 (avg 16, +23 %); blows strike as Kreegan energy',
    11207: '3d8+20 (avg 33.5, +20 %); physical',
    11208: '2d6+17 (avg 24, +20 %); blows strike as Kreegan energy',
    11209: '6d2+16 (avg 25, +19 %); physical',
    11300: 'AC 18+59 = 77 (+20 %); +18 Energy resistance', 11301: 'AC 6+44 = 50 (+19 %); +12 Energy resistance',
    11302: 'AC 3+30 = 33 (+22 %); +12 Energy resistance', 11303: 'AC 4+22 = 26 (+18 %); +12 Energy resistance',
    11304: 'AC 1+17 = 18 (+20 %)', 11305: '+30 hit points', 11306: 'AC 1+12 = 13 (+18 %); +18 Fire resistance',
    11307: 'AC 1+17 = 18 (+20 %)', 11308: 'AC 1+17 = 18 (+20 %)', 11320: '+12 Fire resistance, +6 Energy resistance',
    11321: 'Coupler36: 36 % of an ordinary weapon\'s hit on a raised shield strikes it as Kreegan energy',
    11010: 'restores 300 HP, cures poison and disease', 11011: 'restores 240 SP',
    11012: 'once per character: +12 fire, air, water, earth, mind and body resistance, permanently',
}

GROUPS = [('Guns (the user\'s two)', [11201, 11202]), ('Kreegan melee arms and the bow', [11203, 11204, 11205, 11206, 11207, 11208, 11209]),
          ('Kreegan armour (the Kreegan Chitin set)', [11300, 11301, 11302, 11303, 11304, 11305, 11306, 11307, 11308]),
          ('Jewellery', [11320, 11321]), ('Consumables', [11010, 11011, 11012])]


def esc(text):
    return html.escape(str(text), quote=True)


def main():
    items = yaml.safe_load((STAGED / 'items.yml').read_text())['items']
    loot = {spec['id']: (key, spec) for key, spec in items.items() if spec.get('random')}
    sum5 = sum(spec['random'][4] for _, spec in loot.values())
    sum6 = sum(spec['random'][5] for _, spec in loot.values())
    (OUT / 'icons').mkdir(parents=True, exist_ok=True)
    for _, spec in loot.values():
        shutil.copy2(STAGED / 'icons_x2' / f"{spec['icon']}.png", OUT / 'icons' / f"{spec['icon']}.png")
    for icon, _ in BEST.values():
        shutil.copy2(ICONS / f'{icon}.png', OUT / 'icons' / f'mm_{icon}.png')
    sheet = PROJECT / 'art/ui/finished/kreegan_loot_sheet.png'
    if sheet.exists():
        shutil.copy2(sheet, OUT / 'kreegan_loot_sheet.png')

    def img(name, path, cls=''):
        from PIL import Image
        width, height = Image.open(OUT / path).size
        return (f'<img class="{cls}" src="{esc(path)}" alt="{esc(name)}" width="{width // 2}" height="{height // 2}" '
                f'loading="lazy">')

    cards = []
    for title, ids in GROUPS:
        cards.append(f'<h3>{esc(title)}</h3><div class="cards">')
        for item_id in ids:
            key, spec = loot[item_id]
            best_icon, best_text = BEST[item_id]
            w5, w6 = spec['random'][4], spec['random'][5]
            share6 = w6 / (ENGINE_L6 + sum6) * 100
            flags = ', '.join(flag for flag in spec.get('flags', []) if flag != 'World:hesper') or 'none'
            set_note = ' · Kreegan Chitin set' if spec.get('set') else ''
            cards.append(f'''<article class="card" id="i{item_id}">
  <div class="icons"><figure>{img(spec['name'], f"icons/{spec['icon']}.png", 'new')}<figcaption>new</figcaption></figure>
  <figure>{img(best_icon, f"icons/mm_{best_icon}.png", 'old')}<figcaption>MM best</figcaption></figure></div>
  <div class="body">
    <h4>{esc(spec['name'])} <span class="id">{item_id}</span></h4>
    <p class="slot">{esc(SLOT[item_id])}{set_note} · looks like engine item {spec['like']} · value {spec.get('value', 0)}</p>
    <p><b>Stats.</b> {esc(STATS[item_id])}</p>
    <p><b>MM6-MM8.</b> {esc(best_text)}</p>
    <p><b>Drops.</b> treasure level 5: weight {w5}; level 6: weight {w6} (about {share6:.1f} % of Hesper's level-6
      random items). Content flags: {esc(flags)}.</p>
    <p class="lore">{esc(spec['notes'])}</p>
  </div>
</article>''')
        cards.append('</div>')

    page = TEMPLATE.replace('@CARDS@', '\n'.join(cards))
    page = page.replace('@SUM5@', str(sum5)).replace('@SUM6@', str(sum6))
    page = page.replace('@SHARE5@', f'{sum5 / (ENGINE_L5 + sum5) * 100:.1f}')
    page = page.replace('@SHARE6@', f'{sum6 / (ENGINE_L6 + sum6) * 100:.1f}')
    page = page.replace('@SHOTGUN@', img('Blaster Shotgun', 'icons/hh_kl_blaster_shotgun.png', 'hero'))
    page = page.replace('@CANNON@', img('Blaster Cannon', 'icons/hh_kl_blaster_cannon.png', 'hero'))
    page = page.replace('@RIFLE@', img('Blaster Rifle', 'icons/mm_raygun2.png', 'hero'))
    (OUT / 'index.html').write_text(page, encoding='utf-8')
    print(OUT / 'index.html', 'items', len(loot), 'L5', sum5, 'L6', sum6)


TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hesper Kreegan Loot</title>
<style>
:root { --bg: #f6f3ef; --panel: #fffdfa; --ink: #241d1a; --muted: #6b5f58; --line: #ddd3ca; --accent: #b4461b;
  --chip: #efe6de; --well: #2a2124; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg: #16120f; --panel: #201a17;
  --ink: #efe6dd; --muted: #b0a399; --line: #3a302b; --accent: #f08a4b; --chip: #2c2420; --well: #120e0d; } }
:root[data-theme="dark"] { --bg: #16120f; --panel: #201a17; --ink: #efe6dd; --muted: #b0a399; --line: #3a302b;
  --accent: #f08a4b; --chip: #2c2420; --well: #120e0d; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.55 system-ui, -apple-system, "Segoe UI",
  sans-serif; }
main { max-width: 1100px; margin: 0 auto; padding: 24px 16px 64px; }
h1 { font-size: 28px; margin: 8px 0 4px; } h2 { margin: 40px 0 8px; font-size: 21px; } h3 { margin: 28px 0 10px; }
h4 { margin: 0 0 2px; font-size: 17px; }
.lede { color: var(--muted); max-width: 70ch; }
.box { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; margin: 12px 0; }
.chosen { border-left: 4px solid var(--accent); }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 500px), 1fr)); gap: 12px; }
.card { display: flex; gap: 14px; background: var(--panel); border: 1px solid var(--line); border-radius: 10px;
  padding: 12px; }
.icons { display: flex; gap: 8px; align-items: flex-start; background: var(--well); border-radius: 8px; padding: 8px;
  flex: none; }
figure { margin: 0; text-align: center; } figcaption { color: #b0a399; font-size: 11px; }
.icons img { max-height: 290px; max-width: 120px; width: auto; height: auto; object-fit: contain; }
.body { flex: 1; min-width: 0; }
.icons img.old { opacity: .85; }
.body p { margin: 4px 0; } .slot, .id { color: var(--muted); font-size: 13px; }
.lore { font-style: italic; color: var(--muted); }
table { border-collapse: collapse; width: 100%; font-size: 14px; } th, td { border-bottom: 1px solid var(--line);
  padding: 6px 8px; text-align: left; vertical-align: top; } th { background: var(--chip); }
.scroll { overflow-x: auto; }
.heroes { display: flex; gap: 20px; align-items: flex-end; background: var(--well); border-radius: 10px; padding: 16px;
  flex-wrap: wrap; } .heroes figure { color: #efe6dd; }
.heroes img { height: 230px; width: auto; }
code { background: var(--chip); padding: 1px 4px; border-radius: 4px; font-size: 13px; overflow-wrap: anywhere; }
.sheet { max-width: 100%; height: auto; border-radius: 8px; }
@media (max-width: 560px) { .card { flex-direction: column; } }
</style>
</head>
<body>
<main>
<p class="slot">Hesper program · lane KL · 2026-11-26 · v1 installed at 14:43 · <b>v2 (this page) staged</b></p>
<h1>Kreegan loot: Hesper-only random drops</h1>
<p class="lede">Twenty-three new items that drop only on Hesper's maps: the Blaster Shotgun and a new Blaster Cannon,
seven Kreegan weapons (sword, greatsword, spear, dagger, axe, mace, bow), a nine-piece chitin armour set, two pieces of
jewellery and three draughts. Most are ordinary bases that take MM's random enchantments, and they use only the existing
skills.</p>
<div class="box chosen"><p><b>v2, the user's review:</b> "make them 20% more powerful, cannon recovery = 50, shotgun = 35,
make also dagger, axe, mace, bow". On average every item is now about <b>20 % stronger than the strongest ordinary
(non-artifact) MM6-MM8 item of its class</b>. That covers weapon damage, armour AC, the resistance and hit point amounts,
the Coupler share, the set bonuses and the draughts. The guns get their +20 % from recovery: Blaster Cannon 50, Blaster
Shotgun 35 for the whole volley. A decider then made two changes: the shotgun's bolts stay 3d4+6 (35 is already +43 %
over 50), and MAW strength is capped at 1.25. Four weapons now pass an MM artifact or relic of their class by 8-14 %
(Ember Blade, Harrower Warglaive, Pit Cleaver, Crucible Maul); the decider judged that harmless against Hesper's
monsters.</p></div>

<h2>The two guns</h2>
<div class="heroes">
  <figure>@SHOTGUN@<figcaption>Blaster Shotgun 11201</figcaption></figure>
  <figure>@CANNON@<figcaption>Blaster Cannon 11202</figcaption></figure>
  <figure>@RIFLE@<figcaption>for scale: MM6's Blaster Rifle</figcaption></figure>
</div>
<div class="box scroll"><table>
<tr><th>Gun</th><th>Shot</th><th>Recovery</th><th>Role</th><th>Per tick, GM Blaster 20</th></tr>
<tr><td>Blaster Rifle (engine 867/1667)</td><td>5d5+12 (avg 27), one target</td><td>30</td><td>single target at range</td>
  <td>1.57 on one monster</td></tr>
<tr><td><b>Blaster Shotgun</b></td><td>7 bolts of 3d4+6 (avg 13.5) over 60 degrees</td><td>35</td>
  <td>a close cone</td><td>2.9-3.8 on one big target at point-blank (3-4 bolts land), more on a close pack</td></tr>
<tr><td><b>Blaster Cannon</b></td><td>6d8+20 (avg 47) to every monster within 512, never misses</td><td>50</td>
  <td>a pack at range</td><td>1.34 on one, 2.7 on two, 5.4 on four</td></tr>
</table>
<p>The cannon is a heavy gun with a slow shot. It fires an ember orb (a copy of the Fireball orb, slower than a blaster
bolt) that bursts like a Carnage arrow, using Fireball's explosion animation. Ember orange is the colour of Kreegan energy
(DECISIONS H-3). Its damage stays the blaster's irresistible energy and hits Kreegan shields as Kreegan energy. The orb
reaches the party's gun through Hesper's <code>monster_projectiles.yml</code>, which is loaded for every mounted world, so
the gun works the same in MM6-MM8.</p>
<p>The shotgun gets its own recovery from the existing flag pair <code>EnergyGun|Recovery35</code>, which replaces the
blaster's 30 and the volley's +20. As a side effect, its bolts now hit Kreegan shields as Kreegan energy. No code
change.</p></div>

<h3>Engine change for the cannon (staged, not built)</h3>
<div class="box"><p>One opt-in content flag, <code>BlastBlaster</code>, used in the same way as <code>ScatterBlaster</code>:
a blaster flagged with it fires a Carnage-style shot. <code>GameMechanics::applyExplosiveArrows</code> marks the shot
explosive but does not turn it into fire, as it does for a Carnage arrow. The action controller then gives the shot
Fireball's explosion, unless a world missile names another. Radius 512, a separate damage roll for each monster and no
hit roll come from the Carnage arrow's existing code. MAW's Carnage quarter
(<code>MawCombatRules.cpp</code>) is limited to bows, so MAW's base sizes the cannon at full damage. Unflagged blasters,
bows and blows are unchanged. <b>Installed with v1 (14:43); v2 needs no further code.</b> The patch adds a unit test to <code>tests/InventoryEquipRegressionTests.cpp</code> and passes
<code>-fsyntax-only</code> on all four translation units. A runtime scenario is staged as
<code>lanes/KL/staged/tests/kl_blaster_cannon.yml</code>. The recovery (<code>EnergyGun|Recovery60</code>) and the
projectile use existing data paths.</p>
<p>Patch: <code>level_generation/projects/hesper_hive/lanes/KL/staged/engine_blast_blaster.patch</code> (five files,
applies cleanly to the working tree).</p></div>

<h3>The Blaster Shotgun: where it comes from</h3>
<div class="box"><p>Engine item 2201 (<code>items.txt:2204</code>, package <code>engine</code>) <b>drops nowhere today</b>.
It has no random weights and no chest, scene, shop, Lua, Xeen or MAW reference; only the console and one unit test use
it.</p>
<p>(A) Flag 2201 <code>World:hesper</code>: rejected. That edits an engine table for a world, and a world may weight only
ids inside its own range.<br>
<b>(B) A Hesper twin, 11201 "Blaster Shotgun": chosen.</b> It copies 2201's art, sprite and seven-bolt
volley, adds <code>World:hesper</code>, and is weighted in Hesper's pool. 2201 is untouched: saves that hold one keep it,
the unit test keeps its item, and mods can still place it. The only cost is two rows with the same name in console
search.<br>
(C) An engine overlay that weights engine items per world: rejected, too much engine for one item.</p></div>

<h2>How "drops only on Hesper" works (no engine change)</h2>
<div class="box"><p>Every random item (monster drop, random chest slot, <code>evt.GiveItem</code> with a level, map
treasure) goes through <code>ItemGenerator::generateRandomInventoryItem</code> with the world of the current map. An item
flagged <code>World:hesper</code> passes the filter only on Hesper's maps (<code>ItemDefinition::availableInWorld</code>):
never in MM6-MM8, MM9 or Xeen, whatever the "MM9 loot in MM6-MM8" setting says. Hesper weights its own ids through a
<code>random_items</code> table contribution, as MM9 and Xeen do. Hesper's random pool stays its own items plus the merged
MM6-MM8 base.</p>
<p>Hesper's monsters drop at treasure levels 5 (map 1's Drudges, Troopers, Pyre-Gogs) and 6 (everything else, and every
boss); its chests use levels 5 and 6. The set weighs @SUM5@ at level 5 and @SUM6@ at level 6, against the engine's 2752 and
2106. So on Hesper about <b>@SHARE5@ %</b> of level-5 random items and <b>@SHARE6@ %</b> of level-6 ones are Kreegan.
A dungeon gives about 7 Kreegan items, a full run about 100, and the two guns 6-7 times between them. A Blaster Cannon is
also guaranteed in D08's armoury; that is a request for D08's builder.</p>
<p><b>MAW:</b> the same filter applies. MAW gives rarity, item power and enchantments only to items with a MAW base, so a
staged <code>maw_item_bases.yml</code> mirrors each like-item's base (rung 6, strength 1.25, the cap). The guns use
<code>[6, 1, ...]</code> (shotgun, one die per bolt) and <code>[6, 4, ...]</code> (cannon). Lane KB's MAW tool must check
them before install.</p></div>

<h2>All twenty-three items</h2>
<p class="lede">Each card shows the new icon (left) and MM6-MM8's best ordinary item of the same class (right) at in-game
size. "+N %" is measured against that strongest ordinary (non-artifact) row of the class; the artifacts and relics are
listed as the ceiling. Then drop weights and the description text.
Weapon and shield icons keep their like-item's canvas, so they fit the paper doll's hand.</p>
@CARDS@

<h3>Kreegan Chitin set</h3>
<div class="box"><p>The pieces are Chitin Plate, Chitin Mail and Hellhound Hide (one of the three), Carapace Shield,
Horned Helm, Sinew Girdle, Ashwing Cloak, Talon Gauntlets and Clawed Greaves. <b>3 pieces:</b> +12 Energy resistance.
<b>5 pieces:</b> +12 AC and +24 Fire resistance (v2: x1.2). The cloak and girdle count, so a two-hander without a shield can still
reach 5. Energy resistance (the item effect <code>energy_resistance</code>) is the one stat only Hesper gear gives: it
resists the Kreegan's <code>Ener</code> bolts, which nothing in MM6-MM8 resists. A full kit reaches about 40-70.</p></div>

<h2>Decider's rulings</h2>
<div class="box chosen"><p><b>v2 (the +20 %):</b> apply the user's +20 % to every item, with two changes. (1) The
shotgun keeps 3d4+6 bolts: recovery 35 is already +43 %, and raising the dice as well would make it about 1.7 times
stronger, roughly 2.5 times the Blaster Rifle at point-blank. (2) MAW strength is 1.25, the highest value MAW bases use,
not 1.38. The four weapons that pass an artifact are 8-14 % past it: a gain of 2.5-3 damage per hit, which is noise
against monsters that hit for 210-280, have 1,950-3,050 HP and resist 45-65 % of physical damage. Confidence high
(shotgun cap medium-high).</p>
<p><b>Proposed DECISIONS row (v2):</b> Kreegan loot +20 % (decider) | the user's +20 % over MM6-MM8's best ordinary row
applied to every item (Ember Blade 3d5+18, Harrower Warglaive 4d6+20, Ion Pike 3d7+20; new Hive Sting 2d4+11, Pit
Cleaver 3d8+20, Crucible Maul 2d6+17, Spinebow 6d2+16; armour, resistances, set, Coupler36, draughts 300/240 x1.2). The
four weapons past an artifact are 8-14 % past it, harmless against KB's 1.5-2x damage and phys 45-65. Cannon
<code>Recovery50</code> and shotgun <code>EnergyGun|Recovery35</code> are their +20 %; the shotgun's bolts stay 3d4+6.
MAW strength 1.25 (cap) | KL, KB</p></div>
<div class="box"><p><b>v1:</b></p><p>The decider approved the set with changes, and every change is in the data above. Same name
for the shotgun twin, which stays a classic blaster. Cannon recovery cut from 80 to 60, since Speed shortens the rifle's
recovery much more. Gun weights raised to 4/20 and 0/14 (the first proposal gave about 3 guns a run). Ember Blade cut to
3d5+15 and the Warglaive to 4d6+16, renamed "Harrower Warglaive", so neither beats an artifact or relic. Helm, gauntlets
and greaves at 16 and the cloak at 12, so none equals a relic. Royal Jelly raised to 2/10. Set and D08 cannon: yes, with
the cloak and girdle in the set. Values 1.5 times the class's best ordinary item; the guns stay at 0, like MM7's blasters.
MAW's Carnage quarter is limited to bows. Ember Draught renamed Vent Draught, since "Ember" already named five things.
The decider was highly confident on the shotgun, the list, the weights and the values, and moderately confident on the
cannon's recovery and the MAW handling.</p>
<p><b>Proposed DECISIONS row:</b> Kreegan loot (decider) | 19 <code>World:hesper</code> random items (lanes/KL.md) in
Hesper's random_items, about 1 in 18 at treasure level 5 and 1 in 6 at level 6. Blaster Shotgun 11201 is a same-name
classic twin of 2201 (engine row untouched), 4/20. Blaster Cannon 11202: 6d8+20 to every monster within 512,
<code>EnergyGun|Recovery60|BlastBlaster</code>, ember orb and Fireball burst, 0/14, one guaranteed in D08. Melee and small
armour slots stay below artifacts. Kreegan Chitin set of nine. Values 1.5 times the like-item, guns 0. MAW's Carnage
quarter applies to bows only | KL, KB, D08</p></div>

<h2>What installing needs</h2>
<div class="box chosen"><p><b>v2 (data only, no build):</b> apply
<code>lanes/KL/staged/v2/world_v2.patch</code> (items.yml only) and copy <code>lanes/KL/staged/v2/icons_x2/*.png</code>
(the four new weapons) to <code>art/ui/install/icons_x2/</code>. Then run build_world.py and build.py, and rerun
<code>kl_loot_hesper.yml</code>, <code>kl_loot_mm7.yml</code> and <code>kl_blaster_cannon.yml</code>.</p></div>
<div class="box"><p><b>v1 (installed 14:43):</b></p><ol>
<li><b>A build</b> for the cannon only: apply <code>staged/engine_blast_blaster.patch</code>, then build openyamm and the
unit tests (build-hesper). Everything else is data and needs no build. Without the patch the cannon fires a plain energy
orb with no burst.</li>
<li>Apply <code>staged/world.patch</code> (build_world.py: <code>damage</code>/<code>bonus</code>/<code>random</code>/<code>set</code>/<code>maw</code>
fields, random_items and item_sets outputs, <code>source/maw_item_bases.yml</code>; world.yml's two contributions;
items.yml's 19 rows and the set; objects.yml's orb 23010; monster_projectiles.yml's <code>HHCannonOrb</code> and the
<code>party</code> entry) and <code>staged/build.py.patch</code> (MAW item bases into the private engine package).
<code>staged/items.yml</code> is the full staged items.yml.</li>
<li>Copy <code>staged/icons_x2/hh_kl_*.png</code> to <code>art/ui/install/icons_x2/</code>, then run build_world.py and
build.py.</li>
<li>Run <code>staged/tests/kl_loot_hesper.yml</code>, <code>kl_loot_mm7.yml</code> and <code>kl_blaster_cannon.yml</code>
on the Hesper root, then the unit test <code>*BlastBlaster*</code>.</li>
<li>Lane KB runs the MAW numbers; D08's builder places the cannon.</li>
</ol></div>

<h2>Contact sheet</h2>
<p class="lede">For each item, left to right: like-item, new icon, MM6-MM8's best of the class (all at in-game size), then
the new icon at 2x.</p>
<img class="sheet" src="kreegan_loot_sheet.png" alt="Contact sheet of the nineteen new icons beside MM6-MM8 icons"
 loading="lazy">
</main>
</body>
</html>
'''

if __name__ == '__main__':
    main()
