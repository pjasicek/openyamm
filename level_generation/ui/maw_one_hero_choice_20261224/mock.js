// Mockups for the MAW party-of-one choice (issue 218). Each state draws the proposed controls over a native capture.
{
  const STYLES = [
    { id: 'party', name: 'Open party', maw: 'Recruit companions on the way.', std: 'Recruit companions on the way.' },
    { id: 'solo', name: 'Solo run', maw: 'First person, action bar and talents. No companions.', std: 'First person with an action bar. No companions.' },
    { id: 'lone', name: 'Lone hero', maw: 'MAW challenge in first person: double base HP and SP, a fifth of the XP. No companions.' },
  ];
  const rail = (on, std) => {
    let y = 342;
    const heights = { party: 72, solo: std ? 90 : 108, lone: 126 };
    const rows = STYLES.filter(s => !std || s.std).map(s => {
      const html = `<button class="row${s.id === on ? ' on' : ''}" data-go="${std ? 'std-' : ''}${s.id}" role="radio" aria-checked="${s.id === on}"
        style="top:${y}px;height:${heights[s.id]}px"><i class="r"></i>${s.id === 'party' ? '' : `<img class="mini" src="assets/emblem_${s.id}.png" alt="">`}<b>${s.name}</b><span>${std ? s.std : s.maw}</span></button>`;
      y += heights[s.id] + 7;
      return html;
    }).join('');
    const compare = std ? '' : `<button class="btn abs" data-go="compare-${on}" style="left:58px;top:${y + 4}px;width:206px;height:38px;font-size:18px">Compare</button>`;
    return `<button class="add${on === 'party' ? '' : ' dim'}">+ Add adventurer</button><div class="cap" style="top:321px">Starting alone</div>${rows}${compare}`;
  };
  const boxes = on => {
    const box = (id, y, h, name, text) => `<button class="row${on === id ? ' on' : ''}" data-go="${on === id ? 'b-none' : 'b-' + id}" role="checkbox"
      aria-checked="${on === id}" style="top:${y}px;height:${h}px"><i class="c"></i><b>${name}</b><span>${text}</span></button>`;
    return `<button class="add${on === 'none' ? '' : ' dim'}">+ Add adventurer</button>` + box('solo', 316, 108, STYLES[1].name, STYLES[1].maw)
      + box('lone', 431, 126, STYLES[2].name, STYLES[2].maw);
  };
  const table = on => {
    const col = ['party', 'solo', 'lone'].indexOf(on);
    const rows = [
      ['Companions', 'Recruit any time', 'None', 'None'],
      ['View', 'Classic party view', '^First person, action bar', '^First person, action bar'],
      ['Talents', 'None', '^Yes', 'None'],
      ['Base HP and SP', 'Normal', 'Normal', '^Double'],
      ['Training points', 'Normal', 'Normal', '^Double'],
      ['Recovery time', 'Normal', '^85 %', '^70 %'],
      ['Experience', 'Full, split as the party grows', 'Full', '!A fifth, as in a party of five'],
      ['Later', 'Can become a solo run while alone', 'Stays a solo run', 'Can become a solo run'],
    ];
    const cell = (t, i) => `<td class="${i === col + 1 ? 'sel ' : ''}${t[0] === '^' ? 'up' : t[0] === '!' ? 'down' : ''}">${t.replace(/^[\^!]/, '')}</td>`;
    return `<div class="veil" data-go="${on}"></div><div class="pop" role="dialog" style="left:280px;top:130px;width:894px"><h2>Starting alone</h2>
      <table class="cmp"><tr><th></th>${STYLES.map((s, i) => `<th class="${i === col ? 'sel' : ''}">${s.name}</th>`).join('')}</tr>
      ${rows.map(r => `<tr>${r.map(cell).join('')}</tr>`).join('')}</table>
      <div class="acts"><button class="btn" data-go="${on}">Close</button></div></div>`;
  };
  const TIPS = {
    lone: ['Lone hero', "MAW's challenge for one adventurer: double base HP and SP, a fifth of the experience, no companions."],
    solo: ['Solo run', 'One adventurer in first person, with talents in place of companions.'],
  };
  const em = (id, x, y, size, cls = '') => `<img class="abs em ${cls}" src="assets/emblem_${id}.png" alt="${TIPS[id][0]}" style="left:${x - size / 2}px;top:${y - size / 2}px;width:${size}px;height:${size}px">`;
  const corner = kind => `<img class="abs" src="assets/corner_${kind}.png" alt="" style="left:384px;top:6px;width:80px;height:80px">`;
  const hud = (id, open, kind = 'a') => corner(kind) + em(id, 424, id === 'lone' ? 41 : 40, id === 'lone' ? 30 : 32, 'hot') + `<div class="abs tip${open ? ' open' : ''}" style="left:440px;top:76px"><b>${TIPS[id][0]}</b><span>${TIPS[id][1]}</span></div>`;
  const load = id => em(id, 503, 324, 36) + em(id, 1386, 703, 72)
    + (id === 'lone' ? '<div class="abs line" style="left:1167px;top:713px">· Lone hero</div>' : '');
  const award = (id, x, y, size) => em(id, x, y, size, 'award') + `<div class="abs acap" style="left:${x - 150}px;top:${y + size / 2 + 2}px">${TIPS[id][0]}</div>`;
  const beside = (id, y, size) => `<div class="abs beside" style="left:400px;top:${y - size / 2}px;height:${size}px"><img class="em award" src="assets/emblem_${id}.png" alt="" width="${size}" height="${size}">${TIPS[id][0]}</div>`;
  const swatch = (id, name) => `<div class="sw"><h3>${name}</h3>${['a', 'b'].map(c => `<div class="cand"><em>${c.toUpperCase()}</em>
      <img src="assets/emblem_${id}_${c}.png" alt="" width="230" height="230"><span>${[96, 40, 26].map(n => `<img src="assets/emblem_${id}_${c}.png" alt="" width="${n}" height="${n}">`).join('')}</span>
      <span class="paper">${[96, 40, 26].map(n => `<img src="assets/emblem_${id}_${c}.png" alt="" width="${n}" height="${n}">`).join('')}</span></div>`).join('')}</div>`;
  const S = (label, plate, about, html) => ({ label, plate, about, html });
  const SCREENS = {
    game: { title: 'Built: in the game', states: {
      'g-lone': S('Lone hero', 'g_lone', "A new Lone hero game: arms, solo HUD, action bar, and the emblem in the corner of the name frame.", ''),
      'g-lone-tip': S('Lone hero: the explanation', 'g_lone_tip', 'The pointer on the emblem.', ''),
      'g-solo': S('Solo run', 'g_solo', 'The same corner with the round teal emblem.', ''),
      'g-open': S('Open party of one', 'g_open', 'The default: the classic view, no emblem, and companions can join.', ''),
      'g-create': S('Party creation', 'g_create', 'The three rows, with Lone hero chosen.', ''),
      'g-compare': S('Compare', 'g_compare', 'The table behind the Compare button.', ''),
      'g-std': S('Party creation, Standard', 'g_std', 'Two rows, because the challenge belongs to MAW.', ''),
      'g-inn-lone': S('Inn: Lone hero', 'g_inn_lone', 'No Hire, and one line that says why.', ''),
      'g-inn-solo': S('Inn: Solo run', 'g_inn_solo', 'No Hire, and one line that says why.', ''),
      'g-load-lone': S('Load Game: Lone hero', 'g_load_lone', 'The emblem on the save and in its details, and the name in the last line.', ''),
      'g-load-solo': S('Load Game: Solo run', 'g_load_solo', 'The same for a Solo run.', ''),
      'g-cert-mm6': S('Certificate: Enroth', 'g_cert_mm6', 'The emblem as an award under Congratulations.', ''),
      'g-cert-grand': S('Certificate: three worlds', 'g_cert_grand', 'At the lower right, like a wax seal.', ''),
    } },
    vote: { title: 'How the badge was chosen', states: {
      vote: S('Ten designs, one vote', 'vote', 'Five designers drew two finals each and then ranked all of them. All five put the corner crest first. It went into the game with the simpler wolf and sword of the corner medal, which all five asked for.', ''),
    } },
    creation: { title: 'Party creation (mockup)', states: {
      party: S('Open party, the default', 'sheet_maw', 'A MAW party of one now starts open: companions can join at any time and the hero earns full experience. This is what the player in issue 218 expected. The three rows are one choice, so nobody can combine them. Click them.', rail('party')),
      solo: S('Solo run', 'sheet_solo', 'Your Solo mode, unchanged: first person, action bar, talents and Regeneration from the start (see the skill list). Its row now says that companions stay out.', rail('solo')),
      lone: S('Lone hero', 'sheet_maw', "MAW's own challenge, now chosen on purpose. It is played in first person with the solo HUD, like Solo run, but has no talents. Its price, a fifth of the experience, is on the row.", rail('lone')),
      'compare-party': S('Compare, from Open party', 'sheet_maw', 'The Compare button opens this table. The chosen style is shaded, gains are green and the cost is red.', rail('party') + table('party')),
      'compare-solo': S('Compare, from Solo run', 'sheet_solo', 'The same table opened with Solo run chosen.', rail('solo') + table('solo')),
      'compare-lone': S('Compare, from Lone hero', 'sheet_maw', 'The same table opened with Lone hero chosen.', rail('lone') + table('lone')),
      'std-party': S('Standard: Open party', 'sheet_std', "Standard has no Lone hero, because the challenge is MAW's. It shows two rows, and its Solo run does not mention talents.", rail('party', true)),
      'std-solo': S('Standard: Solo run', 'sheet_std', "Standard's Solo run chosen. The skill list behind it is the open party's; only the rail is proposed here.", rail('solo', true)),
    } },
    play: { title: 'In play', states: {
      'play-lone': S('Lone hero: arms and solo HUD', 'play_fp', 'A real MAW challenge game with the arms and solo HUD switched on by a debug setting; nothing is drawn on top. The action bar is empty only because the setting skips the step that fills it. The finished version would fill it at the start, as Solo run does.', ''),
      'play-party': S('Open party of one, and Lone hero today', 'play_classic', 'The same game in the classic view. An open party keeps it, because companions can join at any time. A challenge hero also looks like this today.', ''),
    } },
    badges: { title: 'Badges (first drafts)', states: {
      emblems: S('The two emblems', 'load_solo', 'Two candidates of each, at certificate size and at the sizes used in the game, on dark stone and on parchment. They differ in shape as well as colour: a round medal with a sword for Solo run, a shield with a wolf for Lone hero.',
        `<div class="veil"></div><div class="pop" style="left:120px;top:60px;width:1360px"><div class="sws">${swatch('solo', 'Solo run')}${swatch('lone', 'Lone hero')}</div></div>`),
      'badge-lone': S('HUD: Lone hero', 'play_fp', "The frame's own outline swells round its top right corner and holds a small emblem, so the badge is part of the frame. The class name stays clear of it. Point at it to read what it means.", hud('lone')),
      'badge-tip': S('HUD: the explanation', 'play_fp', 'The same screen with the pointer on the emblem.', hud('lone', true)),
      'badge-solo': S('HUD: Solo run', 'play_solo', 'A Solo run in the same place. The rest of the HUD is identical, so the emblem is what tells the two apart.', hud('solo')),
      'badge-ring': S('HUD, alternative: a round socket', 'play_fp', "The frame keeps its shape and carries a brass socket on the corner, like the level's and the weapon's.", hud('lone', false, 'b')),
      'badge-ring-solo': S('HUD, alternative: Solo run', 'play_solo', 'The same socket with the Solo run emblem.', hud('solo', false, 'b')),
      'load-lone': S('Load Game: Lone hero', 'load_lone', 'The emblem marks the save in the list and in its details. The line at the bottom also names the challenge, which it does not do today.', load('lone')),
      'load-solo': S('Load Game: Solo run', 'load_solo', 'The same for a Solo run, whose line already says so today.', load('solo')),
    } },
    certs: { title: 'Certificates (mockup)', states: {
      'cert-mm6': S('Enroth, Lone hero', 'cert_mm6', 'The emblem is an award under Congratulations. One hero has one name line, so this space is always free. The painting and the text stay as they are.', beside('lone', 262, 108)),
      'cert-mm7': S('Antagarich, Solo run', 'cert_mm7', 'The same place on the MM7 certificate, with the Solo run emblem.', beside('solo', 252, 100)),
      'cert-mm8': S('Jadame, Lone hero', 'cert_mm8', 'MM8 has a taller title, so the emblem is smaller.', beside('lone', 356, 82)),
      'cert-grand': S('Three worlds, Lone hero', 'cert_grand', "On OpenYAMM's own certificate it is larger and sits at the lower right, like a wax seal.", award('lone', 1296, 628, 156)),
      'cert-grand-solo': S('Three worlds, Solo run', 'cert_grand', 'The same with the Solo run emblem.', award('solo', 1296, 628, 156)),
      'cert-today': S('Today', 'cert_grand', 'The current certificate for one hero. It names the ruleset and difficulty, but nothing says that the hero did it alone.', ''),
    } },
    boxes: { title: 'Alternative: two checkboxes', states: {
      'b-none': S('Nothing ticked', 'sheet_maw', "The smallest change: today's Solo box stays and Lone hero joins it. Unticked means an open party, but nothing on screen says so.", boxes('none')),
      'b-solo': S('Solo run ticked', 'sheet_solo', 'Ticking one box clears the other.', boxes('solo')),
      'b-lone': S('Lone hero ticked', 'sheet_maw', 'Ticking one box clears the other.', boxes('lone')),
    } },
    inn: { title: "Adventurer's Inn", states: {
      'inn-open': S('Open party', 'inn_hire', 'The ordinary inn: Hire works at once.', ''),
      'inn-solo': S('Solo run', 'inn', 'A solo run never takes companions, so there is no Hire. One line now says why.', '<div class="why">A solo run takes no companions. You can still take their belongings.</div>'),
    } },
    today: { title: 'Today', states: {
      'today-sheet': S('What players see now', 'today', 'The current game, for comparison. The two tiny gold lines under Solo run are the only notice that starting alone locks recruiting.', ''),
      'today-inn': S('The inn now', 'inn', 'The current game: no Hire button and no reason.', ''),
    } },
  };
  window.MOCK = { SCREENS };
  const stage = document.getElementById('stage');
  if (stage) {
    const all = Object.assign({}, ...Object.values(SCREENS).map(s => s.states));
    const fit = () => {
      const k = Math.min(innerWidth / 1600, innerHeight / 900);
      stage.style.transform = `translate(${(innerWidth - 1600 * k) / 2}px, ${(innerHeight - 900 * k) / 2}px) scale(${k})`;
    };
    const draw = () => {
      const id = all[location.hash.slice(1)] ? location.hash.slice(1) : 'g-lone';
      stage.style.backgroundImage = `url(assets/${all[id].plate}.jpg)`;
      stage.innerHTML = all[id].html;
      if (parent !== window) parent.postMessage({ mock: id }, '*');
    };
    stage.addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) location.hash = b.dataset.go; });
    addEventListener('resize', fit);
    addEventListener('hashchange', draw);
    fit();
    draw();
  }
}
