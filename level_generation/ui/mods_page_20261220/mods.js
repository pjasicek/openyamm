// Mods page mockups: sample data, the screens and their states. Static: each page calls show('<screen>'), and the
// state comes from the URL's #name (the viewer sets it). Bloodmoon Isle is the real example mod
// (examples/mods/bloodmoon_isle/); every other mod, author, like count, comment and save here is an invented sample.
'use strict';

const A = 'assets/';
const shot = name => `${A}shots/${name}.jpg`;

const MODS = {
  bloodmoon: {
    name: 'Bloodmoon Isle', version: '1.0.0', author: 'OpenYAMM', world: 'Might and Magic VII', sample: false,
    pic: 'bloodmoon_preview', likes: 164, downloads: 1204, released: '20 Dec 2026',
    summary: "A cursed island off Evenmorn, the dungeon under its shrine and Sister Vela's quest.",
    description: [
      'Far south of Evenmorn Island lies an isle the sailors avoid. Under a blood-red moon a cult of the moon has '
        + 'raised a shrine over an old dungeon, and Sister Vela, who left the cult, waits in her hut for someone '
        + 'brave enough to go down.',
      "Take Evenmorn's boat Sacred Sails on a Monday or a Thursday, or light the signal brazier on Evenmorn's beach "
        + 'to call a rowboat any day. Fight through the cult camp and the House of the Blood Moon, find the Blood '
        + 'Moon Seal in its treasury and bring it back to Vela for her reward.',
    ],
    adds: [
      "Bloodmoon Isle: a new outdoor map with a shrine, a cult camp, Vela's hut and three chests",
      'The House of the Blood Moon: a 24-room dungeon with doors, switches, traps and five chests',
      'Sister Vela and her quest, with a journal entry and a reward',
      'Two new items: the Moonsilver Blade and the Blood Moon Seal',
      "A boat route from Evenmorn Island and a signal brazier on its beach",
    ],
    gallery: [
      ['bloodmoon_shrine', "The shrine over the dungeon's door, kept by the clerics of the moon"],
      ['bloodmoon_camp', 'The cult camp by the shore'],
      ['bloodmoon_hut', "Sister Vela's hut among the dead trees"],
      ['bloodmoon_dungeon', 'The Court of the Eclipse in the House of the Blood Moon'],
      ['bloodmoon_treasury', 'The treasury, where the Blood Moon Seal lies'],
    ],
    newMaps: 'Bloodmoon Isle, House of the Blood Moon', changedMaps: 'Evenmorn Island',
    versions: [['1.0.0', '20 Dec 2026', 'installed']],
  },
  frostwatch: {
    name: 'Frostwatch Outpost', version: '0.9.2', update: '0.9.3', previous: '0.9.1', author: 'Tharin',
    world: 'Might and Magic VI', sample: true, pic: 'frostwatch', likes: 71, downloads: 486,
    summary: 'A snowbound fort on the Frozen Highlands, its sergeant and a winter of trouble.',
    description: ['The garrison at Frostwatch has not sent word south since the first snow. Sergeant Holm holds '
      + 'the gate with six men and a short temper, and the caves under the ridge have started to howl.'],
    adds: [
      "Frostwatch: a walled outpost on the Frozen Highlands' northern ridge",
      'Sergeant Holm and four quests for the garrison',
      'The Icefang Caves: a small dungeon under the ridge',
      "Fur-lined armour sold by the quartermaster",
    ],
    gallery: [['frostwatch', 'The outpost in the first snow']],
    newMaps: 'Frostwatch, Icefang Caves', changedMaps: 'Frozen Highlands',
    versions: [['0.9.3', '18 Dec 2026', 'update'], ['0.9.2', '2 Dec 2026', 'installed'], ['0.9.1', '20 Nov 2026', '']],
    comments: [
      ['Kestrel', '19 Dec 2026', 'The Icefang Caves are a proper fight at level 20. Bring fire resistance.'],
      ['Tharin', '18 Dec 2026', '0.9.3 fixes the quartermaster selling the same armour twice.'],
      ['old_bones', '12 Dec 2026', 'Holm is my favourite NPC this year. Please give him a dog.'],
      ['Ama', '3 Dec 2026', 'Took me a while to find the gate: it is on the ridge north of the stone circle.'],
    ],
  },
  lantern: {
    name: 'Lantern Road', version: '1.0.0', author: 'Wren', world: 'Might and Magic VII', sample: true,
    pic: 'lantern_road', likes: 23, downloads: 211,
    summary: 'Lanterns along the roads of Emerald Island and Harmondale, lit at dusk.',
    adds: ['Lanterns on the roads of Emerald Island and Harmondale', 'They light at dusk and go out at dawn'],
    gallery: [['lantern_road', 'The harbour road at dusk']],
    newMaps: 'none', changedMaps: 'Emerald Island, Harmondale',
  },
  oldharbour: {
    name: 'Old Harbour', version: '1.1.0', author: 'mira_k', world: 'Might and Magic VI', sample: true,
    pic: 'old_harbour', summary: "New Sorpigal's harbour rebuilt, with a fish market and a smugglers' cellar.",
    adds: ["A fish market and a smugglers' cellar in New Sorpigal", 'Three new merchants'],
    gallery: [['old_harbour', 'The harbour front']],
    newMaps: "Smugglers' Cellar", changedMaps: 'New Sorpigal',
    problem: 'its items 14001-14020 clash with Bloodmoon Isle.', short: 'its items clash with Bloodmoon Isle.',
  },
  goblinwatch: {
    name: 'Goblinwatch Tales', version: '1.2.0', author: 'Brann Ironquill', world: 'Might and Magic VI', sample: true,
    pic: 'goblinwatch', likes: 97, downloads: 640, zip: 'goblinwatch_tales.zip', size: '7.8 MB',
    summary: "Goblinwatch's goblins have a chieftain now, and he has plans for New Sorpigal.",
    description: ['The goblins of Goblinwatch were never clever. Then Chief Grubnak came down from the hills. '
      + 'Now there are traps on the road, scouts in the trees and a war drum nobody can find.'],
    adds: ['Chief Grubnak and his war band', 'Two quests from the town guard of New Sorpigal',
      'The Drum Hollow: a cave under the hills', 'A goblin shaman family with four tiers'],
    gallery: [['goblinwatch', 'The war band at the forest edge'], ['bounty_board', 'New Sorpigal under watch']],
    newMaps: 'Drum Hollow', changedMaps: 'New Sorpigal, Goblinwatch',
    versions: [['1.2.0', '14 Dec 2026', 'fits'], ['1.1.0', '30 Nov 2026', '']],
    comments: [['Pell', '16 Dec 2026', 'The drum hunt is great. The chief cheats, as goblins should.']],
  },
  nightmarket: {
    name: 'Ravenshore Night Market', version: '2.0.0', author: 'Sable', world: 'Might and Magic VIII', sample: true,
    pic: 'night_market', likes: 212, downloads: 1630, needs: 'Needs OpenYAMM 3.28',
    summary: "After dark Ravenshore's square fills with stalls, rare goods and one honest fence.",
  },
  darkside: {
    name: 'Darkside Wells', version: '1.0.3', author: 'Corvin', world: 'World of Xeen', sample: true,
    pic: 'darkside_wells', likes: 40, downloads: 302, needs: 'Needs World of Xeen',
    summary: 'Wells across Darkside that grant a boon, if you drink in the right order.',
  },
  bounty: {
    name: 'Free Haven Bounty Board', version: '1.4.1', author: 'Hollis', world: 'Might and Magic VI', sample: true,
    pic: 'bounty_board', likes: 88, downloads: 905,
    summary: "A board in Free Haven's square posts a new bounty each week, with gold for proof.",
  },
  mirewood: {
    name: 'Mirewood Hunt', version: '0.8.0', author: 'Ysolde', world: 'Might and Magic VIII', sample: true,
    pic: 'mirewood', likes: 12, downloads: 140,
    summary: "A hunting lodge near Shadowspire and the beast its hunters won't name.",
  },
};

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const btn = (label, cls = '') => `<span class="btn ${cls}">${esc(label)}</span>`;
const sbtn = (label, cls = '') => btn(label, `small ${cls}`);
// Likes are the GitHub likes on the mod's page (no rating in the game): a brass thumbs-up glyph, the count, downloads.
const likesLine = m => `<span class="likes"><i class="glyph g-like"></i><span class="n">${m.likes}</span>`
  + `<span class="sep">·</span><span>${m.downloads.toLocaleString('en-US')} downloads</span></span>`;
const thumb = (pic, cls = '', sample = false) => `<div class="thumb ${cls}"><img src="${shot(pic)}" alt="">`
  + `${sample ? '<span class="badge sample">SAMPLE</span>' : ''}</div>`;
const smallThumb = (m, cls = '') => `<div class="thumb ${cls}"><img src="${shot(m.pic + '_thumb')}" alt="">`
  + `${m.sample ? '<span class="badge sample">SAMPLE</span>' : ''}</div>`;
const scrollbar = (top, height) => `<div class="scrollbar"><i style="top:${top}%;height:${height}%"></i></div>`;

function chrome(title, tabs, body, foot, extra = '') {
  return `<div id="backdrop" class="abs"></div>
  <div class="brand abs"><img src="${A}omenu_seal.png" alt=""><div><b>OpenYAMM</b><small>Universe of Might and Magic</small></div></div>
  <img class="frame abs" src="${A}omenu_frame.png" alt="">
  <div class="content abs">
    <div class="head"><h1>${title}</h1>${tabs}</div>
    <div class="body">${body}</div>
    <div class="foot">${foot}</div>
  </div>${extra}`;
}

function modsTabs(active, aside = '') {
  const t = (name, count) => `<div class="tab ${active === name ? 'on' : ''}">${name}${count ? `<span class="count">${count}</span>` : ''}</div>`;
  return `<div class="tabs">${t('Installed', '')}${t('Browse', '')}</div>${aside ? `<div class="aside">${aside}</div>` : ''}`;
}

function modal(title, text, fine, buttons) {
  return `<div class="veil abs"></div><div class="modal abs"><h2>${title}</h2>${text ? `<p class="text">${text}</p>` : ''}`
    + `${fine || ''}<div class="buttons">${buttons}</div></div>`;
}

// ---------------------------------------------------------------- Installed tab

const INSTALLED_ORDER = ['bloodmoon', 'frostwatch', 'lantern', 'oldharbour'];

function installedRow(key, i, st, count) {
  const m = MODS[key];
  const on = st.on[key];
  const sel = st.sel === key;
  const first = i === 0;
  const last = i === count - 1;
  const badges = [];
  if (m.update) badges.push(`<span class="badge update">Update ${m.update}</span>`);
  if (st.changed && st.changed[key]) badges.push(`<span class="badge new">${esc(st.changed[key])}</span>`);
  if (st.fresh === key) badges.push('<span class="badge new">New</span>');
  return `<div class="row ${sel ? 'sel' : ''} ${m.problem ? 'refused' : ''} ${on ? '' : 'dim'}">
    <span class="num">${i + 1}</span>${smallThumb(m)}
    <div class="who"><div class="name">${esc(m.name)}</div>
      <div class="sub meta"><span>${m.version} · ${esc(m.author)}</span>${badges.join('')}</div>
      </div>
    <div class="ctl"><span class="toggle ${on ? 'on' : ''}">${on ? 'On' : 'Off'}</span>
      <div class="order"><span class="sq ${first ? 'off' : ''}"><i class="g-up"></i></span><span class="sq ${last ? 'off' : ''}"><i class="g-down"></i></span></div></div>
    ${m.problem ? `<div class="problem"><b>Refused:</b> ${esc(m.short)}</div>` : ''}
  </div>`;
}

function zipRow(sel) {
  const m = MODS.goblinwatch;
  return `<div class="row zip ${sel ? 'sel' : ''}"><span class="num"></span>${smallThumb(m)}
    <div class="who"><div class="name">${esc(m.zip)}</div><div class="sub meta"><span>Found in the mods folder</span></div></div>
    <div class="ctl">${sbtn('Install', sel ? 'primary' : '')}</div></div>`;
}

function installedDetail(key, st) {
  const m = MODS[key];
  const on = st.on[key];
  const zip = key === 'goblinwatch' && !st.fresh;
  const needs = m.world + (m.problem ? '' : ' <span class="ok">✓</span>');
  let actions;
  if (zip) {
    actions = `${sbtn('Install', 'primary')}<span class="meta">Checked first. It stays off until you turn it on.</span>`;
  } else {
    actions = [m.update ? sbtn('Update', 'primary') : '',
      sbtn(on ? 'Turn off' : 'Turn on'),
      m.previous ? sbtn(`Roll back to ${m.previous}`, 'quiet') : '',
      '<span class="spacer"></span>', sbtn('Remove', 'danger')].join('');
  }
  const top = `<div class="top">${thumb(m.pic, '', m.sample)}<div>
      <h2>${esc(m.name)}</h2>
      <div class="meta">${zip ? `${m.version} · ${esc(m.author)} · not installed yet` : `${m.version} · ${esc(m.author)} · ${esc(m.world)}`}</div>
      <p class="text">${esc(m.summary)}</p></div></div>`;
  const problem = m.problem ? `<div class="notice bad section"><i class="glyph g-diamond" style="background:#e39a82"></i>
      <span class="grow">Refused at the last start: ${esc(m.problem)} Turn one of them off, or ask the author for a fix.</span></div>` : '';
  const fresh = st.fresh === key ? `<div class="notice ok section"><i class="glyph g-check" style="background:#a9c98f"></i>
      <span class="grow">Installed from ${esc(m.zip)}. It stays off until you turn it on.</span></div>` : '';
  const pending = st.changed && st.changed[key] ? `<div class="notice section"><i class="glyph g-diamond"></i>
      <span class="grow">${esc(st.changed[key])}: restart the game to apply.</span></div>` : '';
  const update = m.update && !st.changed ? `<div class="notice section"><i class="glyph g-diamond"></i>
      <span class="grow">Version ${m.update} is out. Saves made with ${m.version} keep needing ${m.version}; the game keeps it for you.</span></div>` : '';
  const bullets = `<div class="section"><span class="label">Adds</span><ul class="bullets">${m.adds.map(a => `<li>${esc(a)}</li>`).join('')}</ul></div>`;
  const gallery = `<div class="section"><span class="label">Pictures</span><div class="gallery">${m.gallery.map((g, n) => `<div class="thumb ${n === 0 ? 'on' : ''}"><img src="${shot(g[0] + '_thumb')}" alt=""></div>`).join('')}</div></div>`;
  const facts = `<div class="section"><span class="label">Needs and changes</span><dl class="facts">
      <div><dt>World</dt><dd>${needs}</dd></div><div><dt>Other mods</dt><dd>none</dd></div>
      <div><dt>New maps</dt><dd>${esc(m.newMaps)}</dd></div><div><dt>Changed maps</dt><dd>${esc(m.changedMaps)}</dd></div></dl></div>`;
  return `<div class="detail">${top}
    <div class="scroll" style="margin-top:4px">${fresh}${problem}${pending}${update}${bullets}${gallery}${facts}${scrollbar(0, 48)}</div>
    <div class="actions">${actions}</div></div>`;
}

const INSTALLED_STATES = {
  list: { label: 'Installed: a mod selected', sel: 'bloodmoon',
    about: 'The mods in the mods folder in load order (a later mod\'s files win), each with its preview, version, author, on or off and order arrows. The selected mod shows its summary, what it adds, its pictures, what it needs and which maps it adds or changes. Nothing is pending, so Restart now is off.' },
  update: { label: 'Installed: update available', sel: 'frostwatch',
    about: 'A mod whose newer release is in the mod list: an Update badge in its row, Update in its actions, the note that old saves keep needing the old version, and Roll back to the kept previous version.' },
  refused: { label: 'Installed: a refused mod', sel: 'oldharbour',
    about: 'A mod the game refused at its start (the problem line from the mod check, here an id clash naming the other mod). Its row says why in short, its details in full with the way out: turn one of the two off.' },
  zip: { label: 'Installed: a ZIP in the mods folder', sel: 'goblinwatch',
    about: 'A ZIP dropped into the mods folder by hand is listed below the mods and offered for installation through the same installer. Its listing is read from the ZIP.' },
  restart: { label: 'Installed: restart required', sel: 'lantern', on: { lantern: true }, changed: { lantern: 'Turned on', frostwatch: 'Moved up' },
    about: 'After turning Lantern Road on and moving a mod: the rows say what changed, the footer says changes need a restart, and Restart now lights up.' },
  fresh: { label: 'Installed: after Install from file', sel: 'goblinwatch', fresh: 'goblinwatch',
    about: 'Install from file opens the system file picker, then the shared installer. The new mod joins the end of the list, marked New, and stays off.' },
  remove: { label: 'Installed: remove confirmation', sel: 'lantern', dialog: 'remove',
    about: 'Remove asks first, and says what it means for saves.' },
  empty: { label: 'Installed: no mods yet', sel: null, empty: true,
    about: 'No mods in the mods folder: where to get them, and the two ways in (Browse, Install from file).' },
};

function showInstalled(name) {
  const st = Object.assign({ on: { bloodmoon: true, frostwatch: true, lantern: false, oldharbour: true } }, INSTALLED_STATES[name]);
  st.on = Object.assign({ bloodmoon: true, frostwatch: true, lantern: false, oldharbour: true }, st.on || {});
  let order = INSTALLED_ORDER.slice();
  if (name === 'restart') order = ['frostwatch', 'bloodmoon', 'lantern', 'oldharbour'];
  if (st.fresh) order.push('goblinwatch');
  let list;
  if (st.empty) {
    list = `<div class="center"><div class="consent" style="width:440px"><img class="seal" src="${A}omenu_seal.png" alt="">
      <h2>No mods yet</h2><p class="fine">Find mods on the Browse tab, or put a mod's ZIP or folder into the mods folder.</p>
      ${btn('Browse mods', 'primary')}</div></div>`;
    return chrome('Mods', modsTabs('Installed'), `<div style="position:relative;height:100%">${list}</div>`,
      `${btn('Back')}<span class="note">Mods folder: Documents/OpenYAMM/mods</span>${btn('Install from file')}${btn('Restart now', 'off')}`);
  }
  const rows = order.map((k, i) => installedRow(k, i, st, order.length));
  if (!st.fresh) rows.push(zipRow(st.sel === 'goblinwatch'));
  list = `<div class="list scroll">${rows.join('')}<p class="list-note">Mods load from the top; a later mod's files win.</p></div>`;
  const detail = installedDetail(st.sel, st);
  const pending = !!st.changed;
  const foot = `${btn('Back')}<span class="note ${pending ? 'pending' : ''}">${pending ? 'Restart required: 2 changes wait for the next start.' : 'Changes take effect when the game restarts.'}</span>`
    + `${btn('Install from file')}${btn('Restart now', pending ? 'primary' : 'off')}`;
  let extra = '';
  if (st.dialog === 'remove') {
    extra = modal('Remove Lantern Road?', 'Its files are deleted from the mods folder.',
      '<p class="fine">Saves made with it will not load until you install it again.</p>', `${btn('Cancel', 'quiet')}${btn('Remove', 'danger')}`);
  }
  return chrome('Mods', modsTabs('Installed', `${order.length} mods · 1 update`), `<div class="split">${list}${detail}</div>`, foot, extra);
}

// ---------------------------------------------------------------- Browse tab

const BROWSE_ORDER = ['nightmarket', 'bloodmoon', 'goblinwatch', 'bounty', 'frostwatch', 'darkside', 'lantern', 'mirewood'];

function compat(key) {
  const m = MODS[key];
  if (m.needs) return `<span class="badge needs">${esc(m.needs)}</span>`;
  if (m.update) return `<span class="badge update">Update ${m.update}</span>`;
  if (['bloodmoon', 'lantern'].includes(key)) return '<span class="badge installed">Installed</span>';
  return '<span class="badge fits">Fits</span>';
}

function card(key, sel) {
  const m = MODS[key];
  return `<div class="card ${sel ? 'sel' : ''}">${smallThumb(m)}<div class="who">
    <div class="line1"><span class="name">${esc(m.name)}</span><span class="by">${esc(m.author)}</span></div>
    <p class="sum">${esc(m.summary)}</p>
    <div class="line3">${likesLine(m)}${compat(key)}</div></div></div>`;
}

const TAGS = ['All', 'Quest', 'Map', 'Dungeon', 'Town', 'Monsters', 'Items', 'Fix'];

function toolbar(sort, tag, open) {
  const sorts = ['Most liked', 'Newest', 'Most downloaded'];
  const menu = open ? `<div class="menu">${sorts.map(s => `<div class="${s === sort ? 'on' : ''}">${s}</div>`).join('')}</div>` : '';
  return `<div class="toolbar"><div class="select"><span class="k">Sort</span>${sort}${menu}</div>
    <div class="chips">${TAGS.map(t => `<span class="chip ${t === tag ? 'on' : ''}">${t}</span>`).join('')}</div>
    <span class="when">Mod list from today, 14:02</span></div>`;
}

function expanded(key, opts = {}) {
  const m = MODS[key];
  const pic = opts.pic || 0;
  const gal = m.gallery;
  const installed = ['bloodmoon', 'frostwatch', 'lantern'].includes(key);
  let buttons;
  if (m.update) buttons = `${compat(key)}${sbtn(`Update to ${m.update}`, 'primary')}`;
  else if (installed) buttons = `<span class="badge installed">Installed · on</span>${sbtn('Show on Installed', 'quiet')}`;
  else buttons = `${compat(key)}${sbtn('Install', 'primary')}<span class="meta">${m.size || ''}</span>`;
  const desc = `<div class="section" style="margin-top:0"><span class="label">About</span>${(m.description || []).map(p => `<p class="text" style="margin-bottom:10px">${esc(p)}</p>`).join('')}</div>`;
  const adds = `<div class="section"><span class="label">Adds</span><ul class="bullets">${m.adds.map(a => `<li>${esc(a)}</li>`).join('')}</ul></div>`;
  const versions = `<div class="section"><span class="label">Versions</span><ul class="versions">${(m.versions || []).map(v => {
    const tag = v[2] === 'update' ? '<span class="badge update">Update</span>' : v[2] === 'installed' ? '<span class="badge installed">Installed</span>'
      : v[2] === 'fits' ? '<span class="badge fits">Fits</span>' : '<span class="badge installed">Older</span>';
    return `<li><span>${v[0]}</span><span>${v[1]}</span>${tag}</li>`;
  }).join('')}</ul></div>`;
  const comments = m.comments || [];
  const comm = `<div class="section"><span class="label">Latest comments · ${comments.length}</span>${comments.map(c => `<div class="comment"><div class="who">${esc(c[0])}<span>${c[1]}</span></div><p>${esc(c[2])}</p></div>`).join('')}
    <p class="meta" style="margin-top:8px">Read-only here. Like or comment on the mod's page.</p></div>`;
  const scrolled = opts.scrolled;
  const inner = scrolled ? `${versions}${comm}` : `${desc}${adds}${versions}`;
  return `<div class="expanded"><div class="viewer-col">
      ${thumb(gal[pic][0], 'big', m.sample)}
      <div class="caption"><span>${esc(gal[pic][1])}</span><span class="count">${pic + 1} of ${gal.length}</span></div>
      <div class="gallery">${gal.map((g, n) => `<div class="thumb ${n === pic ? 'on' : ''}"><img src="${shot(g[0] + '_thumb')}" alt=""></div>`).join('')}</div>
    </div><div class="info">
      <h2>${esc(m.name)}</h2>
      <div class="meta">${m.version} · ${esc(m.author)} · ${esc(m.world)}</div>
      <div class="row2">${likesLine(m)}${sbtn('Like or comment in the browser', 'quiet')}</div>
      <div class="row2">${buttons}</div>
      <div class="scroll">${inner}${scrollbar(scrolled ? 50 : 0, 50)}</div>
    </div></div>`;
}

const BROWSE_STATES = {
  consent: { label: 'Browse: before Check for mods',
    about: 'Nothing is fetched until the player asks. The privacy sentence says that checking contacts GitHub.' },
  loading: { label: 'Browse: loading the mod list',
    about: 'Fetching the signed mod list, then likes, downloads and comments.' },
  grid: { label: 'Browse: the cards',
    about: 'Eight cards, most liked first: preview, name, author, summary, likes (GitHub likes on the mod\'s page), downloads and the compatibility badge (fits, installed, update, needs a newer OpenYAMM, needs a world).' },
  filter: { label: 'Browse: sort menu and a tag',
    about: 'The sort menu open (most liked, newest, most downloaded) with the Dungeon tag picked: only dungeon mods remain.' },
  card: { label: 'Browse: expanded card (installed)',
    about: 'A card opened: a large picture with its strip, likes and downloads with Like or comment in the browser (opens the mod\'s page), its state, description and what it adds.' },
  cardmore: { label: 'Browse: versions and comments',
    about: 'Scrolled down an installed mod with an update: the versions with their state, the latest comments, read-only.' },
  cardnew: { label: 'Browse: expanded card (not installed)',
    about: 'A mod not installed yet: Install and its download size.' },
  gallery: { label: 'Browse: full-size picture',
    about: 'A gallery picture at full size with its caption, arrows, its number and Close (Escape).' },
  installing: { label: 'Browse: installing',
    about: 'Install progress: download, check size and checksum, install. Cancel leaves nothing behind.' },
  done: { label: 'Browse: installed',
    about: 'The mod is installed and stays off; the dialog offers the Installed tab.' },
  failed: { label: 'Browse: install failed',
    about: 'The install failed with its reason; nothing changed.' },
  updatewarn: { label: 'Browse: update warning',
    about: 'Before an update: saves made with the old version need it, the game keeps it and the player can roll back.' },
  offline: { label: 'Browse: offline or error',
    about: 'The mod list could not be reached. Installed mods are not affected.' },
  signature: { label: 'Browse: refused signature',
    about: 'The mod list\'s signature is wrong, so the whole list is refused.' },
};

function showBrowse(name) {
  const aside = ['consent', 'loading', 'offline', 'signature'].includes(name) ? '' : '8 mods · 1 update';
  const back = btn('Back');
  const standardFoot = `${back}<span class="note">Installed mods stay off until you turn them on.</span>${btn('Refresh', 'quiet')}`;
  let body = '';
  let foot = standardFoot;
  let extra = '';
  const center = inner => `<div class="center"><div class="consent">${inner}</div></div>`;
  const grid = (keys, sort = 'Most liked', tag = 'All', open = false, sel = null) => `${toolbar(sort, tag, open)}<div class="grid scroll">${keys.map(k => card(k, k === sel)).join('')}</div>`;
  const privacy = 'Checking for mods contacts GitHub.';
  switch (name) {
    case 'consent':
      body = center(`<img class="seal" src="${A}omenu_seal.png" alt=""><h2>Find new mods</h2>
        <p class="text">Every mod in the list was checked and approved before it was added.</p>
        ${btn('Check for mods', 'primary')}<p class="fine">${privacy}</p>`);
      foot = `${back}<span class="note">Nothing is fetched until you press Check for mods.</span>`;
      break;
    case 'loading':
      body = center(`<div class="spinner"></div><h2>Fetching the mod list</h2><div class="bar"><i style="width:62%"></i></div>
        <p class="fine">Checking its signature, then likes and comments.</p>`);
      foot = `${back}<span class="note"></span>${btn('Cancel', 'quiet')}`;
      break;
    case 'offline':
      body = center(`<img class="seal" src="${A}omenu_seal.png" alt=""><h2>The mod list could not be reached</h2>
        <p class="text">Check your connection and try again.</p>${btn('Try again', 'primary')}
        <p class="fine">Your installed mods work without it.</p>`);
      foot = `${back}<span class="note"></span>`;
      break;
    case 'signature':
      body = center(`<img class="seal" src="${A}omenu_seal.png" alt=""><h2>The mod list was refused</h2>
        <p class="text">Its signature does not match, so nothing from it was used.</p>${btn('Try again', 'primary')}
        <p class="fine">This can mean a broken download or a tampered copy. Try again later. Your installed mods are not affected.</p>`);
      foot = `${back}<span class="note"></span>`;
      break;
    case 'grid':
      body = grid(BROWSE_ORDER);
      break;
    case 'filter':
      body = grid(['bloodmoon', 'goblinwatch', 'frostwatch'], 'Most liked', 'Dungeon', true);
      break;
    case 'card':
      body = expanded('bloodmoon');
      foot = `${btn('Back')}<span class="note">Back returns to the cards.</span>`;
      break;
    case 'cardmore':
      body = expanded('frostwatch', { scrolled: true });
      foot = `${btn('Back')}<span class="note">Like or comment on the mod's page in your browser.</span>`;
      break;
    case 'cardnew':
    case 'installing':
    case 'done':
    case 'failed':
      body = expanded('goblinwatch');
      foot = `${btn('Back')}<span class="note">Installed mods stay off until you turn them on.</span>`;
      break;
    case 'updatewarn':
      body = expanded('frostwatch');
      foot = `${btn('Back')}<span class="note"></span>`;
      break;
    case 'gallery':
      body = expanded('bloodmoon', { pic: 3 });
      break;
    default:
      body = '';
  }
  if (name === 'installing') {
    extra = modal('Installing Goblinwatch Tales', '', `<ul class="modlist" style="margin-top:14px">
      <li><i class="glyph g-check" style="background:#a9c98f;width:18px;height:18px"></i>Download<span class="s ok">7.8 MB</span></li>
      <li><i class="glyph g-diamond" style="width:18px;height:18px"></i>Check size and checksum<span class="s">working</span></li>
      <li style="color:#8e948b"><i class="glyph g-diamond" style="background:#5d6359;width:18px;height:18px"></i>Check the mod and install<span class="s"></span></li></ul>
      <div class="bar" style="width:100%;margin-top:16px"><i style="width:71%"></i></div>`, btn('Cancel', 'quiet'));
  } else if (name === 'done') {
    extra = modal('Goblinwatch Tales is installed', 'It stays off until you turn it on on the Installed tab.',
      '<p class="fine">Turning it on needs a restart. Saves made without it stay as they are.</p>', `${btn('Stay here', 'quiet')}${btn('Go to Installed', 'primary')}`);
  } else if (name === 'failed') {
    extra = modal('Goblinwatch Tales was not installed', 'The download does not match the mod list: its checksum differs.',
      '<p class="fine">Nothing was changed. The author may have replaced the file; try again later.</p>', `${btn('Close', 'quiet')}${btn('Try again', 'primary')}`);
  } else if (name === 'updatewarn') {
    extra = modal('Update Frostwatch Outpost to 0.9.3?', 'Saves made with 0.9.2 need 0.9.2 to load.',
      '<p class="fine">The game keeps 0.9.2. To play an old save, roll back on the Installed tab. The update takes effect at the next start.</p>',
      `${btn('Cancel', 'quiet')}${btn('Update', 'primary')}`);
  } else if (name === 'gallery') {
    const g = MODS.bloodmoon.gallery[3];
    extra = `<div class="lightbox abs">${thumb(g[0])}<div class="bar2"><span class="caption">${esc(g[1])}</span>
      <span class="count">4 of 5</span>${sbtn('Close')}</div>
      <span class="arrow l" style="left:58px"><i></i></span><span class="arrow r" style="right:58px"><i></i></span></div>`;
  }
  return chrome('Mods', modsTabs('Browse', aside), body, foot, extra);
}

// ---------------------------------------------------------------- Load game list

const SAVES = [
  { name: 'Blood Moon', where: 'Bloodmoon Isle', world: 'Antagarich', kind: 'Manual', pic: 'bloodmoon_preview', date: '14 March 1172', time: 'Monday 09:40 PM',
    saved: '2026-12-20 13:51', mods: [['Bloodmoon Isle', '1.0.0', 'ok'], ['Frostwatch Outpost', '0.9.2', 'ok']] },
  { name: 'Winter march', where: 'Frozen Highlands', world: 'Enroth', kind: 'Manual', pic: 'frostwatch', date: '2 January 1166', time: 'Friday 07:15 AM',
    saved: '2026-12-02 22:08', mods: [['Frostwatch Outpost', '0.9.1', 'version'], ['Lantern Road', '1.0.0', 'off'], ['Winter Wolves', '1.0.0', 'missing']] },
  { name: 'Autosave', where: 'Free Haven', world: 'Enroth', kind: 'Auto', pic: 'bounty_board', date: '9 May 1165', time: 'Sunday 02:30 PM',
    saved: '2026-12-19 18:20', mods: [] },
  { name: 'Quicksave', where: 'Harmondale', world: 'Antagarich', kind: 'Quick', pic: 'lantern_road', date: '20 June 1170', time: 'Tuesday 11:02 AM',
    saved: '2026-12-18 21:44', mods: [] },
];

function showLoad(name) {
  const selIndex = name === 'missing' ? 1 : 0;
  const rows = SAVES.map((s, i) => {
    const missing = s.mods.some(m => m[2] !== 'ok');
    const tags = [];
    if (s.mods.length) tags.push(`<span class="badge ${missing ? 'refused' : 'installed'}">${missing ? 'Mods missing' : `${s.mods.length} mods`}</span>`);
    return `<div class="save ${i === selIndex ? 'sel' : ''} ${missing ? 'grey' : ''}"><span class="n">${i + 1}</span>
      <div class="who"><div class="name">${esc(s.name)}</div><div class="where">${esc(s.where)}</div></div><div class="tags">${tags.join('')}</div></div>`;
  }).join('');
  const s = SAVES[selIndex];
  const missing = s.mods.some(m => m[2] !== 'ok');
  const status = { ok: '<span class="s ok">✓ installed, on</span>', version: '<span class="s warn">you have 0.9.2<br>roll back in Mods</span>',
    off: '<span class="s warn">installed, off</span>', missing: '<span class="s bad">not installed</span>' };
  const mods = s.mods.length ? `<div class="section"><span class="label">Mods this save needs</span><ul class="modlist">${s.mods.map(m => `<li>${esc(m[0])} <span class="v">${m[1]}</span>${status[m[2]]}</li>`).join('')}</ul></div>` : '';
  const detail = `<div class="save-detail ${missing ? 'grey' : ''}"><div class="meta">${s.world} · ${s.kind}</div><h2>${esc(s.name)}</h2>
    ${thumb(s.pic)}
    <dl class="facts" style="margin-top:12px"><div><dt>Game date</dt><dd>${s.date}</dd></div><div><dt>Game time</dt><dd>${s.time}</dd></div></dl>
    <div class="meta">${esc(s.where)} · saved ${s.saved}</div>${mods}</div>`;
  const foot = missing
    ? `${btn('Cancel')}<span class="note pending">Install or turn on these mods in Mods, then restart.</span>${btn('Open Mods', 'quiet')}${btn('Load Adventure', 'off')}`
    : `${btn('Cancel')}<span class="note"></span>${btn('Load Adventure', 'primary')}`;
  return chrome('Load Game', '', `<div class="split" style="grid-template-columns:594px 1fr;gap:56px"><div class="saves scroll">${rows}</div>
    <div class="scroll" style="padding-right:12px">${detail}</div></div>`, foot);
}

const LOAD_STATES = {
  ok: { label: 'Load: a save with mods', about: 'The selected save lists the mods it was made with; all are installed and on, so it loads.' },
  missing: { label: 'Load: a save whose mods are missing', about: 'A save made with mods that are now another version, off or not installed: greyed in the list, each mod says what is wrong, Load is off and Open Mods leads to the fix.' },
};

// ---------------------------------------------------------------- Main menu entry

function showMenu() {
  const b = (label, top, h, left = 1102, w = 342, cls = '', dot = '') => `<div class="abs" style="left:${left}px;top:${top}px;width:${w}px;height:${h}px">`
    + `<span class="btn ${cls}" style="width:100%;height:${h}px">${label}</span>${dot}</div>`;
  return `<div id="backdrop" class="abs title"></div>
    <img class="title-seal abs" src="${A}omenu_seal.png" alt=""><div class="wordmark abs">OpenYAMM</div>
    <div class="wordsub abs">Universe of Might and Magic</div><div class="title-panel abs"></div>
    ${b('Continue', 386, 54, 1102, 342, 'primary')}<div class="title-info abs">Bloodmoon Isle</div>
    ${b('New Game', 480, 50)}${b('Load Game', 536, 50)}${b('Multiplayer', 592, 50)}
    ${b('Settings', 648, 50, 1102, 166)}${b('Mods', 648, 50, 1278, 166, '', '<span class="dot">1</span>')}
    ${b('Credits', 712, 46, 1102, 166)}${b('Quit', 712, 46, 1278, 166)}`;
}

const MENU_STATES = {
  main: { label: 'Main menu: the way in', about: 'Mods shares the Settings row of the main menu. Its mark counts updates waiting (from the last check; the menu itself fetches nothing).' },
};

// ---------------------------------------------------------------- page plumbing

const SCREENS = {
  menu: { title: 'Main menu', states: MENU_STATES, render: showMenu },
  installed: { title: 'Installed tab', states: INSTALLED_STATES, render: showInstalled },
  browse: { title: 'Browse tab', states: BROWSE_STATES, render: showBrowse },
  load: { title: 'Load game list', states: LOAD_STATES, render: showLoad },
};

function fit() {
  const stage = document.getElementById('stage');
  const s = Math.min(innerWidth / 1600, innerHeight / 900);
  stage.style.transform = `scale(${s})`;
  stage.style.left = `${(innerWidth - 1600 * s) / 2}px`;
  stage.style.top = `${(innerHeight - 900 * s) / 2}px`;
}

function show(screen) {
  const def = SCREENS[screen];
  const names = Object.keys(def.states);
  const draw = () => {
    const state = names.includes(location.hash.slice(1)) ? location.hash.slice(1) : names[0];
    document.getElementById('stage').innerHTML = def.render(state);
    document.body.dataset.state = state;
    document.title = `Mods mockup: ${def.states[state].label}`;
    document.body.dataset.ready = 'true';
  };
  addEventListener('hashchange', draw);
  addEventListener('resize', fit);
  fit();
  draw();
}

if (typeof window !== 'undefined') window.MODS_MOCKUP = { SCREENS };
