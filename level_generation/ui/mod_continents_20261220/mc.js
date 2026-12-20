// Mod continent mockups: the data, the states and one renderer per screen. Each screen page calls MC.page(screen);
// the state is the page's #hash. Coordinates are the game's design units (ui/gameplay/town_portal.yml,
// ui/gameplay/continent_selection.yml, data_tables/dimension_doors.yml), drawn at the game's 1.875 scale on 1600x900.
window.MC = (() => {
  // Saltwatch Reach is the proposed example mod; every other mod continent is an invented sample.
  const MODS = [
    { key: 'saltwatch_reach', name: 'Saltwatch Reach', mod: 'Saltwatch Reach', version: '1.0.0', author: 'OpenYAMM',
      example: true, start: 'Saltwatch', towns: '4 of 5 towns', landing: 'Saltwatch harbour' },
    { key: 'frostmarch', name: 'Frostmarch', mod: 'Frostmarch', version: '2.1.0', author: 'Ysolde', start: 'Rimehall',
      towns: '1 of 6 towns', landing: 'Rimehall gate' },
    { key: 'ember_isles', name: 'The Ember Isles', mod: 'Ember Isles', version: '0.9.3', author: 'cobalt_kid',
      start: 'Ashport', towns: 'not visited', landing: 'Ashport quay' },
    { key: 'mirewood', name: 'Mirewood Vale', mod: 'Mirewood Vale', version: '1.2.0', author: 'Hollin', start: 'Fenhold',
      towns: 'not visited', landing: 'Fenhold', dim: 'Not offered by MAW' },
    { key: 'thornreach', name: 'Thornreach', mod: 'Thornreach Saga', version: '3.0.1', author: 'Marrow & Co.',
      start: 'Briarwick', towns: '2 of 4 towns', landing: 'Briarwick square' },
    { key: 'duskholm', name: 'Duskholm', mod: 'Duskholm', version: '1.0.0', author: 'Tarn', start: 'Gloaming',
      towns: 'not visited', landing: 'Gloaming' },
    { key: 'gullhaven', name: 'Gullhaven', mod: 'Gullhaven', version: '1.4.2', author: 'Pell', start: 'Gullhaven',
      towns: 'not visited', landing: 'Gullhaven pier' },
    { key: 'stormspire', name: 'Stormspire Coast', mod: 'Stormspire', version: '0.5.0', author: 'Odran', start: 'Spirewatch',
      towns: 'not visited', landing: 'Spirewatch' },
    { key: 'verdant_deep', name: 'The Verdant Deep', mod: 'Verdant Deep', version: '1.1.0', author: 'Wren', start: 'Mossgate',
      towns: 'not visited', landing: 'Mossgate' },
    { key: 'cinderfall', name: 'Cinderfall', mod: 'Cinderfall', version: '2.0.0', author: 'Kael', start: 'Slagton',
      towns: 'not visited', landing: 'Slagton' },
    { key: 'ravensmoor', name: 'Ravensmoor', mod: 'Ravensmoor', version: '1.0.4', author: 'Corvin', start: 'Rookery',
      towns: 'not visited', landing: 'Rookery' },
    { key: 'glasswater', name: 'Glasswater Isles', mod: 'Glasswater', version: '0.8.0', author: 'Liss', start: 'Clearharbour',
      towns: 'not visited', landing: 'Clearharbour' },
  ];
  // The shipped cards in card.order (World of Xeen mounted).
  const CARDS = [
    { key: 'xeen', title: 'Xeen (alpha)', sub: 'Might and Magic IV and V', cap: 'Begin in Vertigo' },
    { key: 'enroth', title: 'Enroth', sub: 'Might and Magic VI', cap: 'Begin in New Sorpigal' },
    { key: 'antagarich', title: 'Antagarich', sub: 'Might and Magic VII', cap: 'Begin in Emerald Island' },
    { key: 'jadame', title: 'Jadame', sub: 'Might and Magic VIII', cap: 'Begin in Dagger Wound Islands' },
    { key: 'chedian', title: 'Chedian', sub: 'Might and Magic IX', cap: 'Begin in Ravensford' },
  ];
  const TABS = ['Enroth', 'Antagarich', 'Jadame', 'Chedian', 'Cloudside', 'Darkside'];
  const TOWNS = [
    { name: 'Saltwatch', rect: [179.5, 285, 62, 46], on: true },
    { name: 'Gullrest', rect: [356, 176, 62, 46], on: true },
    { name: 'Brinehold', rect: [292.5, 214.5, 62, 46], on: true },
    { name: 'Lanternhead', rect: [444, 312, 62, 46], on: false },
    { name: "Wrecker's Cove", rect: [139, 176, 62, 46], on: true },
  ];
  const DOORS = [[17, 100, 107, 136], [146, 99, 107, 136], [266, 99, 107, 136], [386, 99, 107, 136], [516, 99, 107, 136]];

  const SCREENS = {
    new_game: { title: 'New Game: choose the starting continent', states: {
      strip: { label: 'New Game: mod continents strip (recommended)',
        about: 'The five shipped cards keep the size they have today (Xeen mounted) and move to the top of the band; a strip under them holds every '
          + 'continent the mods that are on bring (emblems, names, Choose...). Shown only when there is at least one. '
          + 'Hover state on the strip.' },
      card: { label: 'New Game: Other continents card (first direction)',
        about: 'The first direction: a narrow sixth card at the row\'s end with the mods\' emblems fanned. The row then '
          + 'shrinks every card alike (0.70 instead of 0.80 of the template with Xeen mounted).' },
      list: { label: 'New Game: the list of mod continents',
        about: 'Choose... (strip) or the card opens a modal list in the same frame: emblem, name, the mod with its '
          + 'version and author, where the party begins. A row starts party creation at once, like a card. Back or '
          + 'Escape closes it. The example mod is marked Example, as on the Mods page.' },
      overflow: { label: 'New Game: list with twelve continents',
        about: 'Five rows show; the wheel, drag, the scroll bar, arrow and page keys or the D-pad scroll the rest. A '
          + 'continent the chosen ruleset does not offer is dimmed with its reason and cannot be chosen. Gamepad focus '
          + 'ring on a row.' },
    } },
    town_portal: { title: 'Town Portal', states: {
      closed: { label: 'Town Portal: Other continents button',
        about: 'Enroth\'s page as today (six continent tabs, Close) with the Web of Worlds button in the top right '
          + 'corner and, just under it, Other continents with a chevron: shown only when a mod continent is on.' },
      open: { label: 'Town Portal: the drop-down open',
        about: 'One row per mod continent: emblem, name, the towns the party has unlocked there. A row opens that '
          + 'continent\'s page; a continent without an unlocked town opens its map with nothing to choose, as the '
          + 'shipped tabs do. Escape, a click outside or the button again closes it.' },
      page: { label: 'Town Portal: a mod continent\'s own page',
        about: 'Saltwatch Reach\'s page from its town_portal block: the mod\'s 1280x960 map, five towns with their '
          + 'rects (four unlocked and lit, Lanternhead not yet visited), the pointer on Saltwatch with its name in the '
          + 'destination label. The button now shows the continent\'s emblem and name, selected. Opened like this '
          + 'too when the party stands on Saltwatch Reach (its home page).' },
      overflow: { label: 'Town Portal: twelve mod continents',
        about: 'Eight rows show; the rest scroll (wheel, drag, scroll bar, D-pad). The list never reaches the tab row. '
          + 'Keyboard and gamepad focus ring on a row.' },
      noweb: { label: 'Town Portal: before the Web of Worlds wakes',
        about: 'No planet unlocked yet (or no planet world mounted): the Web of Worlds button is hidden and Other '
          + 'continents takes its place in the corner.' },
    } },
    pedestal: { title: 'Dimensional travel pedestal', states: {
      closed: { label: 'Pedestal: Other continents button',
        about: 'The five portals of the World of Xeen\'s screen as today (pointer on Chedian\'s door, its name in the '
          + 'label) and Other continents... beside Close. The doors stay the shipped continents\'; mod continents '
          + 'never take a portal.' },
      open: { label: 'Pedestal: the list open',
        about: 'A list above the button: emblem, continent, where the party lands (the first landing whose QBit the '
          + 'party has, as for a door). A row travels at once, as a door does. The hovered row\'s name shows in the '
          + 'label like a door\'s.' },
      overflow: { label: 'Pedestal: twelve continents',
        about: 'Five rows show and the rest scroll; the list stays clear of the portals\' tops. Gamepad focus on a row.' },
    } },
  };

  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const box = (x, y, w, h) => `left:${x}px;top:${y}px;width:${w}px;height:${h}px`;
  const emblem = key => `assets/emblems/${key}.png`;

  // ---- Town Portal and the pedestal: a 640x480 root at x 200 on the 1600x900 stage.
  const otherButton = (y, current, hover) => {
    const cls = current ? 'tab sel' : hover ? 'tab hov' : 'tab';
    const inner = current
      ? `<img class="rowimg" src="${emblem(current.key)}" style="width:17px;height:17px" alt=""><span>${esc(current.name)}</span>`
      : '<span class="glyph-more" style="width:11px"><i></i></span><span>Other continents</span>';
    return `<div class="btn ${cls}" style="${box(528, y, 106, 28)};font-size:10.6px;color:#e8d1a4;padding:0 5px;gap:2px">`
      + `${inner}<span class="chev"></span></div>`;
  };
  const listRows = (mods, rowH, img, fontPx, detail, opt) => mods.map((m, i) => {
    const cls = ['row', i === opt.hover ? 'hov' : '', i === opt.current ? 'cur' : '', i === opt.focus ? 'focus' : '',
      m.dim && opt.allowDim ? 'dim' : ''].join(' ');
    return `<div class="${cls}" style="top:${i * rowH}px;height:${rowH}px;font-size:${fontPx}px">`
      + `<img class="rowimg" src="${emblem(m.key)}" style="width:${img}px;height:${img}px" alt="">${detail(m)}</div>`;
  }).join('');
  const scrollBar = (x, y, h, shown, total) => total <= shown ? ''
    : `<div class="scroll" style="${box(x, y, 3, h)}"><i style="top:0;height:${h * shown / total}px"></i></div>`;

  function townPortal(state) {
    const page = state === 'page';
    const web = state !== 'noweb';
    const open = state === 'open' || state === 'overflow';
    const mods = state === 'overflow' ? MODS : MODS.slice(0, 3);
    let h = `<img class="img" src="${page ? 'assets/tp_saltwatch_reach.jpg' : 'assets/tp_enroth.jpg'}" style="${box(0, 0, 640, 480)}" alt="">`;
    if (page) {
      for (const t of TOWNS) {
        if (!t.on) continue;
        const [x, y, w, hh] = t.rect;
        const hot = t.name === 'Saltwatch';
        h += `<div class="lit" style="${box(x, y, w, hh)};background-image:url(assets/tp_saltwatch_reach.jpg);`
          + `background-size:640px 480px;background-position:${-x}px ${-y}px;`
          + `filter:brightness(${hot ? 1.55 : 1.25}) saturate(1.15)${hot ? ' drop-shadow(0 0 4px #ffe9a8)' : ''}"></div>`;
      }
      h += '<div class="dest" style="left:340px;top:402px;width:240px;height:28px">Saltwatch</div>';
    }
    TABS.forEach((t, i) => {
      h += `<div class="btn tab${!page && i === 0 ? ' sel' : ''}" style="${box(6 + 85 * i, 449, 82, 26)}">${t}</div>`;
    });
    if (web) {
      h += `<div class="btn tab" style="${box(528, 5, 106, 28)};font-size:12px;color:#ffd3b0;padding:0 6px">`
        + '<span class="glyph-web"></span><span>Web of Worlds</span></div>';
    }
    const by = web ? 37 : 5;
    h += otherButton(by, page ? MODS[0] : null, open);
    if (open) {
      const shown = Math.min(mods.length, 8);
      const rowH = 28;
      const top = by + 31;
      h += `<div class="pop" style="${box(424, top, 210, shown * rowH + 18)}"></div>`;
      h += `<div class="a" style="${box(433, top + 9, 192, shown * rowH)};overflow:hidden">`
        + listRows(mods, rowH, 22, 11.5, m => `<span class="nm">${esc(m.name)}</span><span class="sub" style="font-size:8.5px">${esc(m.towns)}</span>`,
          { hover: state === 'open' ? 0 : -1, focus: state === 'overflow' ? 1 : -1 }) + '</div>';
      h += scrollBar(627, top + 10, shown * rowH - 2, shown, mods.length);
    }
    h += '<div class="btn close" style="left:554px;top:447px;width:83px;height:30px">Close</div>';
    return h;
  }

  function pedestal(state) {
    const open = state !== 'closed';
    const mods = state === 'overflow' ? MODS : MODS.slice(0, 3);
    let h = `<img class="img" src="assets/doors5.jpg" style="${box(0, 0, 640, 480)}" alt="">`;
    if (!open) {
      const [x, y, w, hh] = DOORS[4];
      h += `<img class="img" src="assets/door_chedian5.jpg" style="${box(x, y, w, hh)}" alt="">`;
    }
    const label = open ? (state === 'open' ? 'Saltwatch Reach' : '') : 'Chedian';
    if (label) h += `<div class="dest" style="left:340px;top:402px;width:240px;height:28px">${esc(label)}</div>`;
    if (open) {
      const shown = Math.min(mods.length, 5);
      const rowH = 40;
      const height = 26 + shown * rowH + 14;
      const top = 441 - height;
      h += `<div class="pop" style="${box(367, top, 270, height)}"></div>`;
      h += `<div class="a" style="${box(380, top + 9, 240, 18)};font:13px Fondamento;color:#efe0bc">Other continents</div>`;
      h += `<div class="a" style="${box(376, top + 31, 250, shown * rowH)};overflow:hidden">`
        + listRows(mods, rowH, 32, 13, m => `<span class="nm" style="display:flex;flex-direction:column;line-height:1.15">`
          + `<span>${esc(m.name)}</span><span style="font:8.5px Lucida;color:#b9bba9">Lands in ${esc(m.landing)} · ${esc(m.mod)} ${esc(m.version)}</span></span>`,
          { hover: state === 'open' ? 0 : -1, focus: state === 'overflow' ? 2 : -1 }) + '</div>';
      h += scrollBar(628, top + 32, shown * rowH - 2, shown, mods.length);
    }
    const hov = open;
    h += `<div class="btn close${hov ? ' hov' : ''}" style="${box(426, 447, 124, 30)};font-size:12.5px">Other continents…</div>`;
    h += '<div class="btn close" style="left:554px;top:447px;width:83px;height:30px">Close</div>';
    return h;
  }

  // ---- New Game: the 853.33x480 menu canvas filling the stage.
  const T = (x, y, w, hh, text, style) => `<div class="a" style="${box(x, y, w, hh)};display:flex;align-items:center;${style}">${text}</div>`;
  const fon = (px, colour) => `font-family:Fondamento;font-size:${px * 0.8}px;color:${colour};white-space:nowrap`;
  const luc = (px, colour) => `font-family:Lucida;font-size:${px}px;color:${colour};white-space:nowrap`;

  function card(c, x, y, s, picture, hover) {
    const p = (dx, dy, w, hh) => box(x + dx * s, y + dy * s, w * s, hh * s);
    return `<img class="img" src="assets/${hover ? 'omenu_world_card_selected' : 'omenu_world_card'}.png" style="${p(0, 0, 158.27, 222.4)}" alt="">`
      + `<img class="img" src="${picture}" style="${p(19.13, 11.73, 120, 120)}" alt="">`
      + T(x + 8 * s, y + 137.77 * s, 142.27 * s, 11.6 * s, esc(c.sub), luc(9 * s, '#c5c9b6') + ';justify-content:center')
      + T(x + 8 * s, y + 153.77 * s, 142.27 * s, 23.68 * s, esc(c.title), fon(24.7 * s, '#e6d1a8') + ';justify-content:center')
      + T(x + 8.8 * s, y + 197.87 * s, 140.65 * s, 11.73 * s, esc(c.cap), luc(7.2 * s, '#c8c7a7') + ';justify-content:center');
  }

  function newGame(state) {
    const variant = state === 'card' ? 'card' : 'strip';
    const maw = state === 'overflow';
    let h = `<img class="img" src="assets/backdrop.jpg" style="${box(0, 0, 853.33, 480)}" alt="">`
      + `<img class="img" src="assets/omenu_frame.png" style="${box(62.93, 48.53, 727.47, 417.07)}" alt="">`
      + `<img class="img" src="assets/omenu_seal.png" style="${box(75.2, 14.45, 24, 24)}" alt="">`
      + T(108.8, 13.33, 136.16, 16.53, 'OpenYAMM', fon(20.7, '#e9d4a6'))
      + T(108.8, 32.53, 136.16, 7.03, 'Universe of Might and Magic', 'font-family:Arrus;font-style:italic;font-size:6px;color:#c2b69b;white-space:nowrap')
      + T(91.73, 85.43, 470, 27.52, 'Choose Starting Continent', fon(28.7, '#efe0bc'))
      + T(615.74, 87.41, 145.86, 11.2, '01 · Continent &nbsp; / &nbsp; 02 · Party', luc(10.2, '#b9bba9'))
      + `<div class="a" style="${box(91.73, 123.62, 669.87, 0.53)};background:#b5a47755"></div>`
      + `<div class="a" style="${box(91.73, 403.73, 669.87, 0.53)};background:#b5a47755"></div>`
      + T(91.73, 141.87, 55.47, 12.8, 'RULESET', luc(7.8, '#c2b084') + ';letter-spacing:.8px')
      + `<div class="a" style="${box(150.4, 131.2, 265.6, 30.93)};border:1px solid #b5a477aa;background:#0c1312cc"></div>`
      + `<div class="a" style="${box(maw ? 284.4 : 153.4, 134.2, 128, 24.93)};border:1px solid #d1b274;background:linear-gradient(#5d5236cc,#3a3424cc)"></div>`
      + T(153.4, 134.2, 128, 24.93, 'Standard MMMerge', fon(13.5, maw ? '#cbc5af' : '#efe0bc') + ';justify-content:center')
      + T(284.4, 134.2, 128, 24.93, 'MAW', fon(13.5, maw ? '#efe0bc' : '#cbc5af') + ';justify-content:center')
      + T(420.27, 139.73, 234.67, 14.93, maw ? 'MAW rebalances monsters, items, skills and spells.' : 'The merged Might and Magic VI-VIII rules.', 'font-family:Arrus;font-style:italic;font-size:10.8px;color:#c8c7a7;white-space:nowrap;justify-content:flex-end')
      + `<div class="btn" style="${box(669.87, 133.33, 91.73, 26.67)};background-image:url(assets/omenu_button_small_default.png);font-size:11.7px">Rules…</div>`
      + `<div class="btn" style="${box(91.73, 414.4, 66.13, 26.13)};background-image:url(assets/omenu_button_quiet_default.png);font-size:13.9px;color:#cbc5af">Cancel</div>`
      + T(170.67, 421.33, 301.87, 12.8, 'Choose a continent to create your party.', luc(9.6, '#b9bba9') + ';justify-content:center')
      + `<div class="btn" style="${box(484.27, 414.4, 160, 26.13)};background-image:url(assets/omenu_button_small_default.png);font-size:11.7px">No scenario</div>`
      + `<div class="btn" style="${box(654.93, 414.4, 106.67, 26.13)};background-image:url(assets/omenu_button_small_default.png);font-size:11.7px">Doomfall…</div>`;
    // The cards: the template spread over the band, shrunk alike (NewGameScreen::renderContinentSelection).
    const band = { x: 91.73, y: 171.73, w: 669.87, h: 222.4 };
    const cw = 158.27, ch = 222.4, gap = 12.27, narrow = 100;
    const mods = MODS.slice(0, 3);
    if (variant === 'card') {
      const row = CARDS.length * cw + narrow + CARDS.length * gap;
      const s = Math.min(1, band.w / row);
      const x0 = band.x + (band.w - row * s) / 2, y0 = band.y + (band.h - ch * s) / 2;
      CARDS.forEach((c, i) => { h += card(c, x0 + i * (cw + gap) * s, y0, s, `assets/globe_${c.key}.png`, false); });
      const x = x0 + CARDS.length * (cw + gap) * s, w = narrow * s;
      h += `<img class="img" src="assets/omenu_world_card_selected.png" style="${box(x, y0, w, ch * s)}" alt="">`;
      mods.forEach((m, i) => {
        h += `<img class="emb" src="${emblem(m.key)}" style="${box(x + (8 + i * 14) * s, y0 + (22 + i * 26) * s, 64 * s, 64 * s)};box-shadow:0 2px 6px #000a" alt="">`;
      });
      h += T(x, y0 + 137.77 * s, w, 11.6 * s, 'From your mods', luc(9 * s, '#c5c9b6') + ';justify-content:center')
        + `<div class="a" style="${box(x, y0 + 151 * s, w, 34 * s)};${fon(19 * s, '#e6d1a8')};text-align:center;line-height:1;white-space:normal">Other continents</div>`
        + T(x, y0 + 197.87 * s, w, 11.73 * s, '3 continents', luc(7.2 * s, '#c8c7a7') + ';justify-content:center');
    } else {
      const strip = 30, stripGap = 10;
      const row = CARDS.length * cw + (CARDS.length - 1) * gap;
      const s = Math.min(1, band.w / row, (band.h - strip - stripGap) / ch);
      const x0 = band.x + (band.w - row * s) / 2, y0 = band.y;
      CARDS.forEach((c, i) => { h += card(c, x0 + i * (cw + gap) * s, y0, s, `assets/globe_${c.key}.png`, false); });
      const sy = band.y + band.h - strip;
      const hover = state === 'strip';
      h += `<img class="img" src="assets/${hover ? 'omenu_world_card_selected' : 'omenu_world_card'}.png" style="${box(band.x, sy, band.w, strip)}" alt="">`
        + T(band.x + 12, sy, 150, strip, 'Other continents', fon(17, '#e6d1a8'));
      mods.forEach((m, i) => {
        h += `<img class="emb" src="${emblem(m.key)}" style="${box(band.x + 124 + i * 17, sy + 3, 24, 24)};box-shadow:0 1px 3px #000c" alt="">`;
      });
      h += T(band.x + 188, sy, 360, strip, esc(mods.map(m => m.name).join(' · ')) + ' &nbsp;<span style="color:#9fa394">from your mods</span>', luc(9.4, '#c8c7a7'))
        + `<div class="btn" style="${box(band.x + band.w - 86, sy + 4, 80, 22)};background-image:url(assets/${hover ? 'omenu_button_small_hover' : 'omenu_button_small_default'}.png);font-size:11px">Choose…</div>`;
    }
    if (state === 'list' || state === 'overflow') {
      const all = state === 'overflow' ? MODS : mods;
      const shown = Math.min(all.length, 5);
      const rowH = 44;
      const px = 186.67, pw = 480, ph = 72 + shown * (rowH + 4) + 48;
      const py = (480 - ph) / 2;
      h += '<div class="veil"></div>'
        + `<div class="pop" style="${box(px, py, pw, ph)};border-width:14px;border-image-width:14px"></div>`
        + T(px + 22, py + 16, 300, 26, 'Continents from your mods', fon(22, '#efe0bc'))
        + T(px + 22, py + 42, pw - 44, 14, 'A game started on one of them needs its mod to load.', luc(9.2, '#b9bba9'))
        + `<div class="a" style="${box(px + 22, py + 64, pw - 44, 0.6)};background:#b5a47755"></div>`;
      const list = all.map((m, i) => {
        const hover = state === 'list' && i === 0, focus = state === 'overflow' && i === 1;
        const dim = state === 'overflow' && m.dim;
        return `<div class="a" style="${box(0, i * (rowH + 4), pw - 52, rowH)};background:url(assets/${hover ? 'omenu_save_row_selected' : 'omenu_save_row'}.png) 0 0/100% 100%;`
          + `${focus ? 'outline:1.5px solid #f0d7a2;outline-offset:-1px;' : ''}${dim ? 'opacity:.45;' : ''}display:flex;align-items:center;gap:10px;padding:0 10px">`
          + `<img class="rowimg" src="${emblem(m.key)}" style="width:36px;height:36px" alt="">`
          + `<div style="flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px">`
          + `<div style="${fon(17.5, '#efe0bc')};display:flex;align-items:center;gap:8px">${esc(m.name)}`
          + `${m.example ? '<span style="font:7.5px Lucida;color:#1d1506;background:#d8bb7c;padding:1px 4px;border-radius:2px">Example</span>' : ''}</div>`
          + `<div style="${luc(8.6, '#b9bba9')}">${esc(m.mod)} ${esc(m.version)} · ${esc(m.author)}</div></div>`
          + `<div style="${luc(8.6, dim ? '#d9a07a' : '#c8c7a7')};text-align:right">${dim ? esc(m.dim) : 'Begin in ' + esc(m.start)}</div></div>`;
      }).join('');
      h += `<div class="a" style="${box(px + 22, py + 72, pw - 44, shown * (rowH + 4))};overflow:hidden">${list}</div>`
        + scrollBar(px + pw - 26, py + 74, shown * (rowH + 4) - 6, shown, all.length)
        + `<div class="btn" style="${box(px + 22, py + ph - 37, 66.13, 24)};background-image:url(assets/omenu_button_quiet_default.png);font-size:12.8px;color:#cbc5af">Back</div>`;
    }
    return h;
  }

  function page(screen) {
    const stage = document.getElementById('stage');
    const draw = () => {
      const states = SCREENS[screen].states;
      const state = states[location.hash.slice(1)] ? location.hash.slice(1) : Object.keys(states)[0];
      document.title = SCREENS[screen].states[state].label;
      if (screen === 'new_game') {
        stage.innerHTML = `<div class="root" style="width:853.33px;height:480px;transform:scale(1.875)">${newGame(state)}</div>`;
      } else {
        const body = screen === 'town_portal' ? townPortal(state) : pedestal(state);
        stage.innerHTML = `<div class="root" style="left:200px;width:640px;height:480px;transform:scale(1.875)">${body}</div>`;
      }
      document.body.dataset.state = state;
      document.body.dataset.ready = 'true';
    };
    const fit = () => {
      const s = Math.min(innerWidth / 1600, innerHeight / 900);
      stage.style.transform = `translate(${(innerWidth - 1600 * s) / 2}px, ${(innerHeight - 900 * s) / 2}px) scale(${s})`;
    };
    addEventListener('hashchange', draw);
    addEventListener('resize', fit);
    draw();
    fit();
  }

  return { SCREENS, MODS, page };
})();
