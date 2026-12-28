// Saved starts and ready-made parties: one renderer per screen, one entry per state (the page's #hash).
window.MOCK = (() => {
  const P = Object.fromEntries((window.PARTIES || []).map(p => [p.id, p]));
  // On Jadame Standard offers Priest and Necromancer in place of Cleric and Sorcerer.
  const hero = (party, i, jadame) => { const h = P[party].heroes[i]; return { ...h, ...(jadame && h.jadame), rs: P[party].ruleset }; };
  const team = (party, jadame) => P[party].heroes.map((_, i) => hero(party, i, jadame));
  const at = (x, y, w, h) => `left:${x}px;top:${y}px;` + (w ? `width:${w}px;` : '') + (h ? `height:${h}px;` : '');
  const text = (cls, x, y, size, t, extra = '') => `<div class="a ${cls}" style="${at(x, y)}font-size:${size}px;${extra}">${t}</div>`;
  const btn = (x, y, w, h, t, go, cls = '', size = 0) => `<button class="btn ${cls}" data-go="${go}" style="${at(x, y, w, h)}${size ? `font-size:${size}px` : ''}">${t}</button>`;
  const rule = (x, y, w) => `<div class="rule" style="${at(x, y, w)}"></div>`;
  const face = (h, cls = 'p', w = 0) => `<img class="${cls}" src="assets/pc/${h.pc}.png" alt="${h.name}"${w ? ` style="width:${w}px;height:${Math.round(w * 4 / 3)}px"` : ''}>`;
  const icon = (h, size) => `<img class="ci" src="assets/classes/${h.cls.toLowerCase()}.png" alt="" width="${size}" height="${size}">`;
  const cname = h => (window.HEROES[`${h.rs}:${h.pc}:${h.cls}`] || {}).className || h.cls;
  const logo = `<img class="a" src="assets/omenu_seal.png" alt="" style="${at(141, 27, 45, 45)}">` + text('f', 204, 17, 34, 'OpenYAMM') + text('s', 205, 61, 12.5, 'Universe of Might and Magic');
  const frame = `<img class="a" src="assets/omenu_frame.png" alt="" style="${at(118, 91, 1364, 782)}">`;

  // The player's own starts: invented samples.
  const FOUR = [0, 1, 3, 4].map(i => hero('maw2', i));
  const STARTS = [
    { id: 'last', name: 'Last start', auto: true, line: 'Yesterday · Enroth · MAW', globe: 'enroth', heroes: FOUR,
      kv: [['Begins in', 'Enroth, New Sorpigal'], ['Rules', 'MAW · Hard difficulty · Free progression'], ['Scenario', 'Original'], ['Doomfall', 'Off'], ['Party', 'Four adventurers, open to companions']] },
    { id: 'named', name: 'Enroth MAW', line: 'Enroth · MAW · Rise of Baa', globe: 'enroth', heroes: FOUR,
      kv: [['Begins in', 'Enroth, New Sorpigal'], ['Rules', 'MAW · Hard difficulty · Horizontal progression'], ['Scenario', 'Rise of Baa <i>· stays for the whole adventure</i>'], ['Doomfall', 'Density Plenty · Bosses Some'], ['Party', 'Four adventurers, open to companions']] },
    { id: 'solo', name: 'Death Knight solo', line: 'Antagarich · MAW · Solo run', globe: 'antagarich', heroes: [hero('maw2', 1)],
      kv: [['Begins in', 'Antagarich, Emerald Island'], ['Rules', 'MAW · Nightmare difficulty <i>· can never be lowered</i>'], ['Scenario', 'Original'], ['Doomfall', 'Off'], ['Party', 'Solo run <i>· no companions</i>']] },
    { id: 'classic', name: 'Enroth Standard', line: 'Enroth · Standard MMMerge', globe: 'enroth', heroes: team('std4'),
      kv: [['Begins in', 'Enroth, New Sorpigal'], ['Rules', 'Standard MMMerge'], ['Scenario', 'Original'], ['Doomfall', 'Off'], ['Party', 'Five adventurers, open to companions']] },
    { id: 'missing', name: 'Frostmarch', line: 'Needs the mod Frostmarch', bad: true, globe: '', heroes: [hero('std3', 0), hero('std3', 2), hero('std3', 3)],
      kv: [['Begins in', '<i>Frostmarch, from a mod that is off</i>'], ['Rules', 'Standard MMMerge'], ['Scenario', 'Original'], ['Doomfall', 'Off'], ['Party', 'Three adventurers, open to companions']] },
  ];

  const CARDS = [['xeen', 'Might and Magic IV and V', 'Xeen (alpha)', 'Vertigo'], ['enroth', 'Might and Magic VI', 'Enroth', 'New Sorpigal'],
    ['antagarich', 'Might and Magic VII', 'Antagarich', 'Emerald Island'], ['jadame', 'Might and Magic VIII', 'Jadame', 'Dagger Wound Islands'], ['chedian', 'Might and Magic IX', 'Chedian', 'Ravensford']];
  const continent = o => {
    const go = { enroth: o.maw ? 'maw' : 'enroth', antagarich: o.maw ? 'maw' : 'antagarich', jadame: o.maw ? 'maw' : 'jadame' };
    const card = k => o.from ? `data-go="other-continent" data-target="${k}"` : `data-go="${go[k] || ''}"`;
    return logo + frame + text('f', 172, 158, 47, 'Choose Starting Continent')
      + (o.starts ? btn(1178, 150, 250, 58, 'Saved starts…', 's-last', 'isnew') : text('s', 1155, 164, 17.5, '01 · Continent &nbsp; / &nbsp; 02 · Party'))
      + rule(172, 232, 1256) + text('s', 172, 268, 14, 'RULESET')
      + `<div class="seg" style="${at(282, 246, 498, 58)}"><span class="${o.maw ? '' : 'on'}">Standard MMMerge</span><span class="${o.maw ? 'on' : ''}">MAW</span></div>`
      + `<div class="a" style="${at(o.maw ? 788 : 828, 260, o.maw ? 440 : 600)}text-align:right;font:italic 20px Arrus;color:#e3c185">${o.maw ? 'MAW difficulty · Free progression' : 'The merged Might and Magic VI-VIII rules.'}</div>`
      + (o.maw ? btn(1256, 250, 172, 50, 'Rules…', '') : '')
      + (o.from ? `<div class="strip isnew" style="${at(172, 312, 1256, 48)}"><span class="f">Starting from “${o.from.name}”</span><span class="pcs">${o.from.heroes.map(h => face(h, '')).join('')}</span><span>Choose a continent. The party comes along.</span>${btn(0, 0, 190, 36, 'Without the party', o.maw ? 'maw' : 'enroth', 'quiet flow', 19)}</div>` : '')
      + CARDS.map(([k, game, name, town], i) => `<button class="card" ${card(k)} style="left:${172 + i * 254.7}px;${o.from ? 'top:380px' : ''}"><img src="assets/globe_${k}.png" alt=""><span>${game}</span><b>${name}</b><span class="at">Begin in ${town}</span></button>`).join('')
      + rule(172, 757, 1256) + btn(172, 777, 124, 49, 'Cancel', 'menu', 'quiet', 26)
      + `<div class="a s" style="${at(320, 791, 566)}text-align:center">${o.maw ? 'MAW rebalances monsters, items, skills and spells.' : 'Choose a continent to create your party.'}</div>`
      + btn(908, 777, 300, 49, 'Scenario · Original', '') + btn(1228, 777, 200, 49, 'Doomfall…', '');
  };

  // The start Change… carries through New Game, and the continent picked there.
  let chosen = STARTS[3], target = 'jadame';
  const starts = o => {
    const s = chosen = STARTS.find(x => x.id === o.sel);
    const wide = s.heroes.length > 4;
    return logo + frame + text('f', 172, 146, 47, 'Saved Starts') + text('s', 500, 166, 17, 'A new adventure with a party and rules you have used before.')
      + rule(172, 209, 1256)
      + STARTS.map((r, i) => `<button class="row${r === s ? ' on' : ''}${r.bad ? ' bad' : ''}" data-go="s-${r.id}" style="top:${228 + i * 86}px"><b>${r.name}</b><span>${r.line}</span><span class="pcs">${r.heroes.map(h => icon(h, 44).replace('alt=""', `alt="${cname(h)}"`)).join('')}</span></button>`).join('')
      + (s.globe ? `<img class="a" src="assets/globe_${s.globe}.png" alt="" style="${at(1318, 222, 110, 110)}">` : '')
      + text('f', 822, 232, 38, s.name)
      + (s.auto ? btn(822, 286, 214, 38, 'Keep it, with a name…', 'name-last', 'quiet', 20)
        : btn(822, 286, 112, 38, 'Rename…', 's-rename', 'quiet', 20) + btn(944, 286, 104, 38, 'Delete…', 's-delete', 'quiet red', 20))
      + `<div class="kv" style="top:350px">${s.kv.map(([k, v]) => `<span>${k}</span><div>${v}</div>`).join('')}</div>`
      + `<div class="team${wide ? ' wide' : ''}" style="${at(822, 526)}">${s.heroes.map(h => `<div>${face(h)}${icon(h, 42)}<b>${cname(h)}</b><span>${h.name}</span></div>`).join('')}</div>`
      + (s.bad ? `<div class="a" style="${at(822, 724, 606)}color:#ee9a86">Turn the mod on in Mods, or choose Change for another continent.</div>` : '')
      + rule(172, 757, 1256) + btn(172, 777, 124, 49, 'Back', 'n-starts', 'quiet', 26) + btn(316, 777, 190, 49, 'Open Folder', '', 'quiet')
      + btn(930, 777, 190, 49, 'Change…', 'n-change') + btn(1136, 777, 292, 49, 'Begin Adventure', 'begin', 'gold' + (s.bad ? ' off' : ''), 27)
      + (o.pop === 'rename' ? dialog('Rename “Enroth MAW”', 'Enroth MAW', '', [['Cancel', 's-named', 'quiet'], ['Rename', 's-named', 'gold']]) : '')
      + (o.pop === 'keep' ? dialog('Keep this start', 'Enroth · MAW', 'The last start is replaced each time you begin an adventure. A named one stays until you delete it.', [['Cancel', 's-last', 'quiet'], ['Keep', 's-named', 'gold']]) : '')
      + (o.pop === 'delete' ? dialog('Delete “Enroth MAW”?', null, 'Adventures begun from it and their saves are not touched.', [['Cancel', 's-named', 'quiet'], ['Delete', 's-last', 'red']]) : '');
  };
  const dialog = (title, value, note, acts, h = 0) => {
    const w = 700, tall = h || (value === null ? 210 : note ? 290 : 220), x = 450, y = (900 - tall) / 2;
    return `<div class="veil"></div><div class="pop" style="${at(x, y, w, tall)}">`
      + text('f', 16, 6, 32, title) + (value === null ? '' : `<input class="a" id="startname" aria-label="Name" value="${value}" style="${at(16, 58, 628, 50)}">`)
      + (note ? `<div class="txt" style="${at(16, value === null ? 58 : 122, 628)}font-size:18px;line-height:25px">${note}</div>` : '')
      + acts.map(([t, go, cls], i) => btn(660 - 16 - (acts.length - i) * 176 + 16 - 16, tall - 96, 164, 46, t, go, cls)).join('') + '</div>';
  };

  const STATS = ['Might', 'Intellect', 'Personality', 'Endurance', 'Accuracy', 'Speed', 'Luck'];
  const GRADE = { B: '#9c9e92', E: '#f0ece2', M: '#8fd8cc', G: '#f2c94c' };
  const KNIGHT = rs => ({ name: 'Suleman', pc: 'pc01', cls: 'Knight', rs, add: [0, 0, 0, 0, 0, 0, 0], picks: [], raw: true });
  let sel = 0;
  const sheet = o => {
    const heroes = o.heroes, i = Math.min(sel, heroes.length - 1), h = heroes[i];
    const data = window.HEROES[`${h.rs}:${h.pc}:${h.cls}`];
    const low = heroes.length > 4, pitch = low ? 116 : 137, ch = low ? 110 : 130, pw = low ? 69 : 82;
    const lost = x => o.lost && o.lost.includes(x.name);
    const ready = heroes.filter(x => !x.raw && !lost(x)).length;
    const groups = [['Weapons'], ['Armour', 'Magic'], ['Misc', 'Racial']];
    const columns = groups.map(col => col.flatMap(g => { const list = data.skills.filter(s => s[2] === g); return list.length ? [{ g }, ...list.map(s => ({ s }))] : []; }));
    const step = Math.min(31, 366 / Math.max(...columns.map(c => c.length)));
    const skills = columns.flatMap((column, col) => column.map((c, n) => {
      const x = 290 + col * 296, y = 418 + n * step;
      if (c.g) return `<div class="cap" style="${at(x, y + 9)}">${c.g.toUpperCase()}</div>`;
      const [id, name, , start, best] = c.s, state = start === 'F' ? 'F' : h.picks.includes(id) ? 'P' : start === 'C' ? 'C' : 'L';
      return `<div class="sk ${state}" style="${at(x, y)}height:${step - 4}px;line-height:${step - 4}px;color:${GRADE[best]}"><i></i>${name}</div>`;
    })).join('');
    const summary = `${heroes.length} / 6 adventurers · ${ready} ready`;
    const y1 = 100 + heroes.length * pitch;
    return `<img class="a" src="assets/omenu_party_frame.png" alt="" style="${at(4, 4, 1592, 892)}">`
      + text('f', 58, 36, 43, 'Create Your Party') + text('s', 400, 52, 17, o.where) + `<div class="a s" style="${at(1000, 52, 542)}text-align:right">${summary}</div>` + rule(58, 88, 1484)
      + heroes.map((x, n) => `<button class="hero${n === i ? ' on' : ''}" data-hero="${n}" style="top:${100 + n * pitch}px;height:${ch}px">${face(x, 'p', low ? 69 : 82).replace(/height:\d+px/, `height:${ch - 14}px`)}<div style="left:${pw + 16}px"><b>${x.name}</b><span>${lost(x) ? x.was : icon(x, 20) + cname(x)}</span>${x.raw ? '<span class="no">15 pts · 2 skills</span>' : lost(x) ? '<span class="no">choose a class</span>' : '<span class="ok">ready</span>'}</div></button>`).join('')
      + (heroes.length < 6 ? `<button class="btn quiet" data-go="" style="${at(58, y1, 206, heroes.length > 1 ? Math.min(69, 794 - y1) : 69)}font-size:22px">+ Add adventurer</button>` : '')
      + (heroes.length === 1 ? `<div class="cap" style="${at(58, 322)}">Starting alone</div>` + ['Open party', 'Solo run', ...(o.maw ? ['Lone hero'] : [])].map((t, n) => `<button class="alone${n === (o.solo ? 1 : 0) ? ' on' : ''}" style="top:${344 + n * 46}px">${t}</button>`).join('') : '')
      + `<div class="cap" style="${at(278, 97)}">NAME</div><div class="field" style="${at(278, 115, 282, 38)}font:italic 22px Arrus">${h.name}</div>`
      + `<div class="cap" style="${at(278, 156)}">CLASS</div><div class="field" style="${at(278, 174, 282, 44)}font:27px Fondamento${lost(h) ? ';border-color:#c96a55;color:#ee9a86' : ''}">${lost(h) ? 'Choose a class' : `<img src="assets/classes/${h.cls.toLowerCase()}.png" alt="" width="30" height="30" style="margin-right:10px">${cname(h)}`}</div>`
      + `<div class="field" style="${at(278, 224, 282, 80)}font:22px Fondamento">Voice of ${h.name}</div>`
      + `<div class="cap" style="${at(574, 103)}">ATTRIBUTES</div><div class="a" style="${at(690, 100, 180)}text-align:right;color:#b9dd9a">${h.raw ? 15 : 0} bonus points left</div>`
      + STATS.map((s, n) => `<div class="att${h.add[n] > 0 ? ' up' : h.add[n] < 0 ? ' down' : ''}" style="top:${122 + n * 34}px">${s}<i style="left:157px">-</i><b>${data.stats[n][0] + h.add[n]}</b><i style="left:253px">+</i></div>`).join('')
      + `<div class="box" style="${at(884, 100, 290, 262)}overflow:hidden">${text('f', 12, 6, 28, data.race)}<div class="a" style="${at(12, 46, 266)}font-size:15px;line-height:19px;color:#c4d6a9">${data.notes.slice(0, 7).join('<br>') || 'Even attributes'}</div></div>`
      + `<div class="box" style="${at(278, 374, 896, 420)}"></div>` + text('f', 290, 382, 28, 'Skills') + text('s', 380, 389, 16, h.raw ? '0 of 2 picked' : `${h.picks.length} of ${h.picks.length} picked`, 'color:#b9dd9a')
      + btn(966, 381, 108, 32, 'Mastery table', '', 'quiet', 16) + btn(1078, 381, 90, 32, 'Party board', '', 'quiet', 16) + skills
      + `<div class="box" style="${at(1190, 100, 352, 694)}"><img class="a" src="assets/doll/${h.pc}.jpg" alt="" style="${at(28, 11, 294, 635)}"></div>`
      + btn(1219, 754, 132, 32, 'Change portrait', '', 'quiet', 17) + btn(1357, 754, 74, 32, 'Default', '', 'quiet', 17) + btn(1437, 754, 76, 32, 'Remove', '', 'quiet', 17)
      + rule(58, 810, 1484) + btn(58, 820, 124, 44, 'Cancel', 'menu', 'quiet', 26)
      + btn(198, 820, 238, 44, 'Ready-made party…', o.ready, 'isnew' + (o.fresh ? ' gold' : ''), 23)
      + `<div class="a s" style="${at(446, 831, 662)}text-align:center;${o.warn ? 'color:#ee9a86' : o.good ? 'color:#b9dd9a' : 'color:#c8c1a8'}">${o.note}</div>`
      + btn(1122, 820, 164, 44, 'Save start…', o.save || 'save', 'isnew' + (ready === heroes.length ? '' : ' off'), 23) + btn(1300, 820, 242, 44, 'Begin Adventure', 'begin', 'gold' + (ready === heroes.length ? '' : ' off'), 27)
      + (o.over || '');
  };
  // Where Standard promotes a class, when that is not everywhere (Global_mm6_mmmerge.lua, Global_mm7_mmmerge.lua,
  // Global_mm8_promotions.lua, mm9_common.lua). Every party can be chosen; those with a class not promoted here stand last.
  const PROMOTED = { Paladin: ['enroth', 'antagarich', 'chedian'], Thief: ['antagarich', 'chedian'],
    Troll: ['jadame', 'chedian'], Minotaur: ['jadame', 'chedian'], Dragon: ['jadame', 'chedian'] };
  const unpromoted = (ctx, h) => ctx.rules === 'standard' && !!PROMOTED[h.cls] && !PROMOTED[h.cls].includes(ctx.key);
  const warned = (ctx, p) => p.heroes.filter(h => unpromoted(ctx, h));
  const warning = (ctx, p) => {
    const names = [...new Set(warned(ctx, p).map(h => h.cls))];
    const places = CARDS.filter(c => names.every(n => PROMOTED[n].includes(c[0]))).map(c => c[2]);
    const only = names.every(n => PROMOTED[n].length === places.length) ? ' only' : '';
    return `${names.join(', ')}: promoted${only} on ${places.slice(0, -1).join(', ')} or ${places.at(-1)}`;
  };
  // The picker: one row of class icons per party, and what the chosen row's heroes get.
  const picker = (ctx, id) => {
    const all = PARTIES.filter(p => p.ruleset === ctx.rules), rows = [...all.filter(p => !warned(ctx, p).length), ...all.filter(p => warned(ctx, p).length)], jadame = ctx.key === 'jadame', tall = rows.length * 80, h = tall + 380;
    const data = x => window.HEROES[`${x.rs}:${x.pc}:${x.cls}`];
    const points = x => x.add.map((v, i) => [v, STATS[i]]).filter(([v]) => v > 0).sort((p, q) => q[0] - p[0]).map(([v, s]) => `<span>${s} <i>+${v}</i></span>`).join('')
      + `<span class="less">${STATS.filter((_, i) => x.add[i] < 0).join(', ')} −2</span>`;
    const skills = x => x.picks.map(p => `<span>${data(x).skills.find(s => s[0] === p)[1]}</span>`).join('');
    return `<div class="veil"></div><div class="pop" style="${at(200, (900 - h) / 2, 1200, h)}">` + text('f', 14, 2, 36, 'Ready-made parties')
      + rows.map((p, n) => `<button class="pick${p.id === id ? ' on' : ''}" data-go="${ctx.key}-${p.id}" aria-pressed="${p.id === id}" style="top:${58 + n * 80}px">${team(p.id, jadame).map(x => `<span${unpromoted(ctx, x) ? ' class="warn"' : ''}>${icon(x, 44)}<b>${cname(x)}</b></span>`).join('')}${warned(ctx, p).length ? `<em class="warn">${warning(ctx, p)}</em>` : `<em>${p.tag}</em>`}</button>`).join('')
      + `<div class="gets" style="top:${66 + tall}px">${team(id, jadame).map(x => `<div><b>${data(x).race}</b>${points(x)}</div>`).join('')}<div class="lab">Points</div></div>`
      + `<div class="gets sk2" style="top:${222 + tall}px">${team(id, jadame).map(x => `<div>${skills(x)}</div>`).join('')}<div class="lab">Skills</div></div>`
      + btn(804, h - 98, 124, 48, 'Close', ctx.key, 'quiet') + btn(942, h - 98, 204, 48, 'Use This Party', `${ctx.key}-${id}-use`, 'gold') + '</div>';
  };

  const changed = () => {
    const maw = chosen.heroes[0].rs === 'maw', place = CARDS.find(c => c[0] === target)[2];
    const lost = !maw && target === 'jadame' ? chosen.heroes.filter(h => ['Cleric', 'Sorcerer'].includes(h.cls)).map(h => h.name) : [];
    return sheet({ heroes: chosen.heroes.map(h => ({ ...h, was: `was ${h.cls}` })), maw, solo: chosen.id === 'solo', where: `${place} · ${maw ? 'MAW' : 'Standard MMMerge'}`,
      ready: maw ? 'maw-maw1' : target === 'jadame' ? 'jadame-std1' : target === 'antagarich' ? 'antagarich-std3' : 'enroth-std4', lost, warn: !!lost.length,
      note: lost.length ? `${lost[0]} needs a class that ${place} offers. (${lost.length} not ready)` : READY });
  };
  const S = (label, about, draw, hidden) => ({ label, about, draw, hidden });
  const READY = 'Your party is ready.';
  // Where the party screen stands; `first` is the row the picker opens on.
  const CTX = {
    enroth: { key: 'enroth', rules: 'standard', where: 'Enroth · Standard MMMerge', first: 'std4' },
    antagarich: { key: 'antagarich', rules: 'standard', where: 'Antagarich · Standard MMMerge', first: 'std3' },
    jadame: { key: 'jadame', rules: 'standard', where: 'Jadame · Standard MMMerge', first: 'std1' },
    maw: { key: 'maw', rules: 'maw', where: 'Enroth · MAW', first: 'maw1' },
  };
  const fresh = (ctx, over) => sheet({ heroes: [KNIGHT(ctx.rules)], where: ctx.where, maw: ctx.rules === 'maw', fresh: true, ready: `${ctx.key}-${ctx.first}`, note: 'Suleman has 15 points and 2 skills left.', over });
  const filled = (ctx, id, over, note = READY, extra = {}) => sheet({ heroes: team(id, ctx.key === 'jadame'), where: ctx.where, ready: `${ctx.key}-${id}`, note, over, ...extra });
  const NAMES = { std1: 'Knight, Troll, Minotaur, Cleric, Sorcerer', std2: '3 Dragons, Cleric, Sorcerer', std3: 'Knight, Paladin, Thief, Cleric, Sorcerer',
    std4: '2 Knights, Paladin, Cleric, Sorcerer', maw1: '2 Dragons, Dark Elf, Cleric, Sorcerer', maw2: 'Barbarian, Death Knight, Jarl, Cleric, Sorcerer', maw3: '3 Marksmen, Cleric, Sorcerer' };
  // Every party in every place; the hidden ones are reached by clicking and still checked.
  const ready = {}, used = {};
  for (const ctx of Object.values(CTX)) for (const { id } of PARTIES.filter(p => p.ruleset === ctx.rules)) {
    const jadame = ctx.key === 'jadame', key = `${ctx.key}-${id}`, warns = !!warned(ctx, PARTIES.find(p => p.id === id)).length;
    ready[key] = S(`${ctx.rules === 'maw' ? 'MAW' : ctx.where.split(' ')[0]}: ${NAMES[id]}`,
      warns ? 'Every party can be chosen. The amber classes are not promoted on this continent; the row says where they are.'
        : jadame ? 'On Jadame the game offers Priest and Necromancer in place of Cleric and Sorcerer, so the party gets those.'
        : id === 'maw2' ? 'The berserker is called Barbarian in the game.' : ctx.rules === 'maw' ? 'Every MAW party can start on every continent.' : 'Parties with a class that is not promoted here stand last, with a warning.',
      () => fresh(ctx, picker(ctx, id)), warns ? key !== 'enroth-std1' : id === 'std4' && ctx.key !== 'enroth');
    used[`${key}-use`] = S(`${NAMES[id]}, filled in`, 'Points are spent and skills picked. Everything can still be changed. Click the heroes on the left.', () => filled(ctx, id), !['enroth-std4', 'maw-maw2'].includes(key));
  }
  let clicks = 0;
  const SCREENS = {
    ready: { title: 'Ready-made parties', states: {
      enroth: S('Party screen, untouched', 'One new button. It is gold only while nothing has been changed.', () => fresh(CTX.enroth)),
      ...ready, ...used,
      replace: S('Replacing a party you made', 'Asked only when you have already changed something on this screen.', () => filled(CTX.enroth, 'std4', dialog('Replace your party?', null, 'The five adventurers you made will be removed.', [['Cancel', 'enroth-std4-use', 'quiet'], ['Replace', 'enroth-std4-use', 'gold']]))),
    } },
    starts: { title: 'Saved starts', states: {
      save: S('Saving a start', 'Save start… stands beside Begin Adventure once the party is ready. A name is already filled in, so Enter is enough. It stores everything chosen so far, the continent included.', () => filled(CTX.maw, 'maw2', dialog('Save this start', 'Enroth · MAW', 'Keeps the continent, ruleset, difficulty, scenario, Doomfall and all five adventurers with their names, portraits, voices, points and skills.', [['Cancel', 'maw-maw2-use', 'quiet'], ['Save', 'saved', 'gold']], 316))),
      saved: S('Saved', 'The party screen stays open. The line at the bottom confirms the save.', () => filled(CTX.maw, 'maw2', '', 'Saved. Find it under New Game, Saved starts.', { good: true })),
      'n-starts': S('New Game, with saved starts', 'One new button in the title row. It appears after your first adventure, so a first-time player sees the screen as it is today.', () => continent({ starts: true })),
      's-last': S('The list: Last start', 'The newest is already selected, so the same game again is three clicks from the main menu. Last start is kept without asking, which means nobody has to save anything to use it once more.', () => starts({ sel: 'last' })),
      's-named': S('The list: a named start', 'The right side shows everything before you begin, with choices that cannot be undone in amber. That is why Begin Adventure needs no further question.', () => starts({ sel: 'named' })),
      's-solo': S('The list: a solo run', 'Solo run and Lone hero are part of the start.', () => starts({ sel: 'solo' })),
      's-classic': S('The list: a Standard start', 'A party of five under the Standard rules.', () => starts({ sel: 'classic' })),
      's-missing': S('Something it needs is missing', 'The start stays in the list and says what is wrong. Nothing is swapped behind your back.', () => starts({ sel: 'missing' })),
      'n-change': S('Change…', 'The normal New Game screen with this start filled in. Change the rules or pick another continent and the party comes along. “Without the party” keeps only the rules.', () => continent({ from: chosen, maw: chosen.heroes[0].rs === 'maw' })),
      'other-continent': S('Same party, another continent', 'A Standard party taken to Jadame, which has no clerics or sorcerers. Those two wait for a new class; the other three are ready.', () => changed()),
      'name-last': S('Keeping the last start', 'Last start is replaced by each new adventure. Giving it a name keeps it.', () => starts({ sel: 'last', pop: 'keep' })),
      's-rename': S('Rename', 'A name is only a label.', () => starts({ sel: 'named', pop: 'rename' })),
      's-delete': S('Delete', 'Deleting always asks.', () => starts({ sel: 'named', pop: 'delete' })),
    } },
    flow: { title: 'Steps between', states: {
      menu: S('Main menu, unchanged', 'No new button here. Click New Game to walk through the mockup from the beginning.', () => `<img class="a" src="assets/menu.jpg" alt="" style="${at(0, 0, 1600, 900)}"><button class="a" aria-label="New Game" data-go="n-starts" style="${at(1106, 484, 334, 42)}"></button>`),
      'n-first': S('New Game, first time', 'The screen as it is today: without a saved start there is no new button.', () => continent({})),
      antagarich: S('Party screen on Antagarich', 'The same button.', () => fresh(CTX.antagarich), true),
      jadame: S('Party screen on Jadame', 'The same button.', () => fresh(CTX.jadame), true),
      maw: S('Party screen in MAW', 'The same button leads to the MAW parties.', () => fresh(CTX.maw), true),
      begin: S('The adventure begins', 'The end of the mockup.', () => `<div class="veil"></div><div class="a f" style="${at(300, 380, 1000)}font-size:54px;text-align:center">The adventure begins</div><div class="a" style="${at(300, 456, 1000)}text-align:center;font-size:21px">${clicks ? `${clicks} ${clicks === 1 ? 'click' : 'clicks'} from the main menu. ` : ''}The mockup ends here.</div>${btn(660, 520, 280, 50, 'Back to the main menu', 'menu')}`),
    } },
  };
  const ALL = Object.assign({}, ...Object.values(SCREENS).map(s => s.states));

  function start() {
    const stage = document.getElementById('stage');
    const key = () => (ALL[location.hash.slice(1)] ? location.hash.slice(1) : 'enroth');
    let shown = null;
    const draw = () => {
      if (key() !== shown) sel = 0;
      shown = key();
      stage.innerHTML = ALL[shown].draw();
      document.title = ALL[shown].label;
      document.body.dataset.state = shown;
      document.body.dataset.ready = 'true';
      if (parent !== window) parent.postMessage({ mock: shown }, '*');
    };
    const fit = () => {
      const s = Math.min(innerWidth / 1600, innerHeight / 900);
      stage.style.transform = `translate(${(innerWidth - 1600 * s) / 2}px, ${(innerHeight - 900 * s) / 2}px) scale(${s})`;
    };
    stage.addEventListener('click', e => {
      const h = e.target.closest('[data-hero]'), b = e.target.closest('[data-go]');
      if (h) { sel = +h.dataset.hero; draw(); }
      if (!b || !b.dataset.go) return;
      if (document.body.dataset.state === 'menu') clicks = 0;
      if (b.dataset.target) target = b.dataset.target;
      clicks = b.dataset.go === 'menu' ? 0 : clicks + 1;
      location.hash = b.dataset.go;
    });
    stage.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.tagName === 'INPUT') stage.querySelector('.pop .btn.gold')?.click(); });
    addEventListener('hashchange', draw);
    addEventListener('resize', fit);
    addEventListener('message', e => { if (e.source === parent && 'marks' in (e.data || {})) document.documentElement.classList.toggle('mark', !!e.data.marks); });
    draw(); fit();
  }
  return { SCREENS, start };
})();
