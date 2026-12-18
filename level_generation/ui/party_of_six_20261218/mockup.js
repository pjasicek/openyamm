// The party-of-six HUD mockups. drawMockup(element, options, scale) draws one screen in the game's HUD units (1/480 of
// the screen height) and returns its measurements. Sizes: gameplay.yml, touch_controls.yml, PetHudLayout.h,
// GameplayUiSkin.cpp (frame and end ornaments) and GameplayHudCommon::touchPanelVerticalOffset (the buttons' lift).
'use strict';

const SCREENS = {
    desktop43: { name: '4:3 desktop', width: 1200, bg: 'desktop_1200' },
    desktop169: { name: '16:9 desktop', width: 1600, bg: 'desktop_1600' },
    phone169: { name: '16:9 phone', width: 1600, bg: 'touch_1600', touch: true, inches: 5.5 },
    tablet43: { name: '4:3 tablet', width: 1200, bg: 'touch_1200', touch: true, inches: 10 },
    phone21: { name: '2:1 phone', width: 1800, bg: 'touch_1800', touch: true, inches: 6.5 },
    phone209: { name: '20:9 phone', width: 2000, bg: 'touch_2000', touch: true, inches: 6.5 },
    inventory: { name: 'Inventory', width: 1600, bg: 'full_inventory', full: true },
    house: { name: 'House and shop', width: 1600, bg: 'full_house', full: true },
};
const SMALL = 446 / 526;                 // six members in today's five-member width
const ORNAMENT = 104 * 589 / 1326 - 7;   // how far an end ornament stands out of the frame
const PET_GROWTH = 100;                  // the pet compass compartment (PetHudLayout.h barGrowth)
const MARGIN = 22;                       // touchPanelVerticalOffset's ornament margin

const MEMBERS = [
    { face: '01', hp: 0.92, sp: 0.8, buff: true }, { face: '02', hp: 1 }, { face: '03', hp: 0.55, sp: 0.6, buff: true },
    { face: '08', hp: 0.86, sp: 1 }, { face: '09', hp: 0.28, sp: 0.7, buff: true }, { face: '36', hp: 0.95, sp: 0.9, buff: true },
];
const PETS = { 0: [['earth', 0.7], ['imp', 0.5]], 2: [['griffin', 0.25]], 4: [['wolf', 0.9]], 5: [['devil', 1]] };

const at = (x, y, w, h) => `left:${x}px;top:${y}px;width:${w}px;height:${h}px`;
const image = (name, x, y, w, h, extra = '') => `<img alt="" src="art/${name}" style="${at(x, y, w, h)};${extra}">`;
const svg = (body) => `<svg style="${at(0, 0, 1, 1)}">${body}</svg>`;

function arc(cx, cy, rx, ry, from, sweep, width, colour)
{
    const point = (deg) => `${cx + rx * Math.cos(deg * Math.PI / 180)} ${cy + ry * Math.sin(deg * Math.PI / 180)}`;
    return `<path d="M${point(from)} A${rx} ${ry} 0 ${Math.abs(sweep) > 180 ? 1 : 0} ${sweep > 0 ? 1 : 0} ${point(from + sweep)}" ` +
        `fill="none" stroke="${colour}" stroke-width="${width}"/>`;
}

function gauge(box, from, sweep, share, dark, light)
{
    const [cx, cy, rx, ry] = [box[0] + box[2] / 2, box[1] + box[3] / 2, box[2] / 2, box[3] / 2];
    return arc(cx, cy, rx, ry, from, sweep, 6.3, '#8d8360') + arc(cx, cy, rx, ry, from, sweep, 5.3, '#0c1110') +
        arc(cx, cy, rx, ry, from, sweep * share, 4.6, dark) + arc(cx, cy, rx, ry, from, sweep * share, 2, light);
}

// One portrait in its slot; `full` is the fullscreen frame's slightly smaller slot.
function portrait(member, x, y, selected, full)
{
    const face = full ? [16.33, 8, 45.33, 60.27] : [15.24, 8, 47.52, 63.95];
    const gaugeBox = full ? [9.89, 1.57, 58.21, 73.12] : [8.8, 1.57, 60.4, 76.8];
    const low = full ? 63.3 : 68, buff = full ? 63.62 : 67.3;
    const [fx, fy] = [face[0] + face[2] / 2, face[1] + face[3] / 2];
    const hp = member.hp >= 0.66 ? ['#4c8a58', '#79b883'] : member.hp > 0.33 ? ['#b0873a', '#dcb866'] : ['#a8443b', '#dc7a6d'];
    const rim = (w, c) => `<ellipse cx="${fx}" cy="${fy}" rx="${face[2] / 2 + 1.3}" ry="${face[3] / 2 + 1.3}" fill="none" stroke="${c}" stroke-width="${w}"/>`;
    let html = `<div class="slot" style="${at(x, y, 78, full ? 81 : 88)}">`;
    html += image(`face_${member.face}.png`, ...face, 'border-radius:50%;background:#0c1110');
    html += svg(rim(2.8, '#0c1110') + rim(selected ? 1.5 : 0.85, selected ? '#f0dfae' : '#9c9274') +
        gauge(gaugeBox, 100, 160, member.hp, ...hp) + (member.sp ? gauge(gaugeBox, 80, -160, member.sp, '#4f86a6', '#86b9d4') : ''));
    html += selected ? image('hud_selection_diamond.png', 29, -5.5, 20, 20) : '';
    html += image('aggro_explore.png', 5, low + 0.9, 10, 11.4);
    html += member.buff ? image('personal_buffs.png', 60.3, buff, 15.4, 15.4) : '';
    return html + '</div>';
}

// The frame as renderPanel draws it, at the party bar's 0.75 border scale unless told otherwise.
function frame(width, h = 104, border = 0.75)
{
    const c = 30.933 * border, t = 48.286 * border, i = 8.533 * border;
    const edge = (name, x, y, w, hh, vertical) => `<div style="${at(x, y, w, hh)};background:url(art/frame_${name}.png) 0 0/` +
        `${vertical ? `${c}px ${t}px` : `${t}px ${c}px`}"></div>`;
    return `<div style="${at(i, i, width - 2 * i, h - 2 * i)};background:url(art/reading_surface.png) 0 0/640px 480px"></div>` +
        edge('top', c, 0, width - 2 * c, c) + edge('bottom', c, h - c, width - 2 * c, c) +
        edge('left', 0, c, c, h - 2 * c, true) + edge('right', width - c, c, c, h - 2 * c, true) +
        image('frame_tl.png', 0, 0, c, c) + image('frame_tr.png', width - c, 0, c, c) +
        image('frame_bl.png', 0, h - c, c, c) + image('frame_br.png', width - c, h - c, c, c);
}

function petBadge(kind, hp, cx, cy)
{
    const length = 2 * Math.PI * 7.1;
    return `<img alt="" src="art/pet_${kind}.jpg" style="${at(cx - 6.2, cy - 6.2, 12.4, 12.4)};border-radius:50%">` +
        svg(`<circle cx="${cx}" cy="${cy}" r="7.1" fill="none" stroke="#0a0c0b" stroke-width="2.6"/>` +
            `<circle cx="${cx}" cy="${cy}" r="7.1" fill="none" stroke="${hp > 0.33 ? '#4fae5c' : '#d2543f'}" stroke-width="1.7" ` +
            `stroke-dasharray="${length * hp} ${length}" transform="rotate(-90 ${cx} ${cy})"/>` +
            `<circle cx="${cx}" cy="${cy}" r="8.3" fill="none" stroke="#8d7445" stroke-width="0.5"/>`);
}

function petCompass(panelX, pillarX)
{
    const size = 86, x = panelX + 2, y = 9;
    let html = image('pillar.png', pillarX, 6.4, 10, 91.2) + image('panel.png', panelX, 6.4, 90, 91.2) + image('compass.png', x, y, size, size);
    for (const [name, fx, fy, fd] of [['attack', 0.4986, 0.4907, 0.34], ['defend', 0.5005, 0.1716, 0.225],
        ['stay', 0.8119, 0.4869, 0.225], ['follow', 0.4995, 0.7999, 0.225], ['recall', 0.1849, 0.486, 0.225]])
    {
        const d = fd * size, cx = x + fx * size, cy = y + fy * size, lit = name === 'defend', r = d / (lit ? 0.6825 : 0.79);
        html += `<div style="${at(cx - d / 2, cy - d / 2, d, d)};border-radius:50%;background:${lit ? '#5d4a1c' : '#0b100e'}"></div>` +
            image(`glyph_${name}.png`, cx - d * 0.37, cy - d * 0.37, d * 0.74, d * 0.74) +
            image(`rim_${lit ? 'lit' : 'normal'}.png`, cx - r / 2, cy - r / 2, r, r);
    }
    return html;
}

// The party bar: n members at scale k. On touch the pet compartment grows the bar to the left and the portraits stay.
function partyBar(screenWidth, n, k, pets, touch, keepOnScreen)
{
    const plain = 46 + 80 * n, width = plain + (pets ? PET_GROWTH : 0), shift = pets && touch ? PET_GROWTH : 0;
    const centred = (screenWidth - (touch ? plain : width) * k) / 2 - shift * k, y = 480 - 104 * k;
    const x = keepOnScreen ? Math.max(centred, ORNAMENT * k + 2) : centred;
    let html = `<div class="bar" style="${at(x, y, width, 104)};transform:scale(${k})">`;
    html += image('endcap.png', -ORNAMENT, 0, ORNAMENT + 7, 104) + image('endcap.png', width - 7, 0, ORNAMENT + 7, 104, 'transform:scaleX(-1)');
    html += image('socket_scroll.png', -ORNAMENT + 18.8 - 11.5, 40.5, 23, 23) + image('socket_potion.png', width - 7 + 27.4 - 11.5, 40.5, 23, 23);
    html += frame(width);
    if (pets)
    {
        html += touch ? petCompass(10, 104) : petCompass(24 + 80 * n - 2 + 24, 24 + 80 * n - 2 + 10);
    }
    for (let i = 0; i < n; ++i)
    {
        html += portrait(MEMBERS[i], shift + 24 + 80 * i, 12, i === 0, false);
    }
    for (let i = 0; pets && i < n; ++i)
    {
        (PETS[i] || []).forEach(([kind, hp], j) => { html += petBadge(kind, hp, shift + 24 + 80 * i + 79, 25 + j * 23); });
    }
    const text = 'Goblin Lord hits Cauri for 12 damage';
    html += `<div class="status" style="${at(width / 2 - 88, -21, 176, 15)}">${text}</div></div>`;
    return { html, x, y, width: width * k, height: 104 * k, k };
}

// Where the thumb buttons stand. `stack`: Attack in the corner with Cast above it; else side by side, as today.
function touchPlaces(screenWidth, bar, stack)
{
    // Today's rule allows 22 units for an end ornament, but the ones with sockets are 39 wide: the stack allows for all.
    const margin = (stack ? ORNAMENT + 2 : MARGIN) * bar.k;
    const lift = (panel) => (panel.x + panel.w <= bar.x - margin || panel.x >= bar.x + bar.width + margin) ? 0
        : Math.min(0, bar.y - 12 * panel.k - panel.y - panel.h);
    const kl = Math.min(screenWidth / 965, 1), kr = Math.min(screenWidth / 1024, 1);
    const left = { k: kl, x: 24 * kl, y: 480 - 360 * kl, w: 80 * kl, h: 344 * kl };
    const [w, h] = stack ? [104, 220] : [220, 104];
    const right = { k: kr, x: screenWidth - (24 + w) * kr, y: 480 - (16 + h) * kr, w: w * kr, h: h * kr };
    const leftUp = lift(left) < 0, rightUp = lift(right) < 0;
    left.y += lift(left);
    right.y += lift(right);
    return { left, right, leftUp, rightUp };
}

function touchButtons(screenWidth, bar, options)
{
    const stack = options.buttons === 'stack', places = touchPlaces(screenWidth, bar, stack), { left, right } = places;
    const rects = { bar: [bar.x - ORNAMENT * bar.k, bar.y, bar.width + 2 * ORNAMENT * bar.k, bar.height], minimap: [screenWidth - 139, 24, 125, 124] };
    let html = '';
    const button = (name, icon, panel, x, y, d) => {
        const [bx, by, size] = [panel.x + x * panel.k, panel.y + y * panel.k, d * panel.k];
        rects[name] = [bx, by, size, size];
        html += image('touch_normal.png', bx, by, size, size) + image(icon, bx + size * 0.21, by + size * 0.21, size * 0.58, size * 0.58);
    };
    ['options', 'action_magnifier', 'action_pouch', 'action_pause'].forEach((icon, i) => { button(icon, `${icon}.png`, left, 0, 88 * i, 80); });
    button('attack', 'action_attack.png', right, 0, stack ? 116 : 0, 104);
    button('cast', 'action_cast.png', right, stack ? 0 : 116, 0, 104);
    button('quick', 'action_quickcast.png', right, stack ? -16 : 100, -10, 56);
    if (options.pets)
    {
        button('pet', 'glyph_attack.png', right, stack ? -92 : 140, stack ? 36 : -94, 80);
    }
    if (options.everything)
    {
        const k = right.k, px = right.x + (stack ? -242 : 0) * k, py = right.y + (stack ? -12 : options.pets ? -142 : -56) * k;
        rects.prompt = [px, py, 220 * k, 42 * k];
        html += `<div style="${at(px, py, 220, 42)};transform:scale(${k});transform-origin:0 0">${frame(220, 42, 0.45)}` +
            `${image('action_talk.png', 12, 8, 26, 26)}<div class="prompt" style="${at(40, 0, 170, 42)}">A Lonely Knight</div></div>`;
        const corner = { x: screenWidth - 128, y: 178, k: 1 };
        button('up', 'action_up.png', corner, 0, 0, 44);
        button('down', 'action_down.png', corner, 52, 0, 44);
        const fx = screenWidth - 222;
        rects.followers = [fx, 4, 66, 190];
        html += `<div style="${at(fx, 4, 66, 190)}">${frame(66, 190, 0.5)}`;
        [19, 73, 127].forEach((y, i) => {
            html += image('follower_slot_normal.png', 10, y, 46, 51) + (i < 2 ? image(`follower_${i ? '07' : '15'}.jpg`, 14, y + 3, 38, 45, 'object-fit:cover') : '');
        });
        html += '</div>';
    }
    return { html, rects, leftUp: places.leftUp, rightUp: places.rightUp };
}

// The largest size up to 100 % at which a six-member bar leaves the thumb buttons in their corners;
// where none does (below 78 %), the buttons move up and the bar is as large as the screen allows.
function touchFit(screenWidth, pets, stack)
{
    for (let percent = 100; percent >= 78; --percent)
    {
        const places = touchPlaces(screenWidth, partyBar(screenWidth, 6, percent / 100, pets, true, stack), stack);
        if (!places.leftUp && !places.rightUp)
        {
            return percent / 100;
        }
    }
    return Math.min(1, (screenWidth - 4) / (526 + (pets ? PET_GROWTH : 0) + 2 * ORNAMENT));
}

// The fullscreen frame's left part (484 of 640 units) over a native capture, whose right part stays.
function fullscreenBar(screenWidth, n, k, frameArt)
{
    const pitch = n === 6 ? 77 : 94, first = n === 6 ? 58.5 : 58;
    let html = `<div style="${at((screenWidth - 640) / 2, 366, 484, 114)};overflow:hidden">` + image(`full_${frameArt}.png`, 0, 0, 640, 114);
    for (let i = 0; i < n; ++i)
    {
        html += `<div style="${at(first + pitch * i - 39, 28, 78, 81)};transform:scale(${k});transform-origin:50% 50%">` +
            portrait(MEMBERS[i], 0, 0, i === 0, true) + '</div>';
    }
    return html + '</div>';
}

// options: screen (SCREENS), party ('5' today, '6' full size, '6fit' only as much smaller as needed, '6small' 85 % on
// the bar and 95 % on the fullscreen frame), pets, frame ('6', 'plain' or 'old', fullscreen only), guide, and on touch
// screens buttons ('stack' or 'side') and everything (follower panel, flight arrows and action prompt).
function drawMockup(element, options, scale = 1)
{
    const screen = SCREENS[options.screen], units = screen.width / 900 * 480;
    const n = options.party === '5' ? 5 : 6, facts = [];
    let html, percent, rects = {};
    if (screen.full)
    {
        const k = options.party === '6small' ? 0.95 : 1;
        html = fullscreenBar(units, n, k, n === 5 ? '5' : options.frame === 'old' ? '5' : options.frame === 'plain' ? 'plain' : '6');
        percent = Math.round(k * 100);
        facts.push(`Portraits ${n === 5 ? 94 : 77} units apart, at ${percent} % size`);
    }
    else
    {
        const total = 46 + 80 * n + (options.pets ? PET_GROWTH : 0) + 2 * ORNAMENT;
        const fit = Math.min(1, (units - 4) / total);
        const stack = screen.touch && options.buttons === 'stack';
        const k = options.party === '6small' ? SMALL : options.party !== '6fit' ? 1
            : screen.touch ? touchFit(units, options.pets, stack) : Math.max(SMALL, fit);
        const bar = partyBar(units, n, k, options.pets, screen.touch, stack);
        percent = Math.round(k * 100);
        html = bar.html;
        const left = bar.x - ORNAMENT * k, right = units - bar.x - bar.width - ORNAMENT * k, over = Math.max(0, -left) + Math.max(0, -right);
        facts.push(`Portraits at ${percent} % size`);
        facts.push(`The bar with its ornaments is ${Math.round(total * k)} of the screen's ${Math.round(units)} units` + (over > 0.5 ? `: ${Math.round(over)} units are cut off` : ''));
        if (screen.touch)
        {
            const buttons = touchButtons(units, bar, options);
            html += buttons.html;
            rects = buttons.rects;
            facts.push(`Left buttons ${buttons.leftUp ? 'pushed up above the bar' : 'in the corner beside the bar'}`);
            facts.push(`Attack and Cast ${buttons.rightUp ? 'pushed up above the bar' : 'in the corner beside the bar'}`);
            const aspect = screen.width / 900, height = screen.inches * 25.4 / Math.hypot(aspect, 1);
            facts.push(`A portrait's touch area is about ${(78 * k / 480 * height).toFixed(0)} mm wide on a ${screen.inches}-inch screen`);
        }
        if (options.guide)
        {
            const today = 446 + (options.pets ? PET_GROWTH : 0), x = screen.touch ? units / 2 - 223 - (options.pets ? PET_GROWTH : 0) : (units - today) / 2;
            html += `<div class="guide" style="${at(x, 376, today, 103)}"></div>`;
        }
    }
    const zoom = scale * 900 / 480;
    element.className = 'screen';
    element.style.cssText = `width:${screen.width * scale}px;height:${900 * scale}px`;
    element.innerHTML = `<div class="units" style="width:${units}px;height:480px;transform:scale(${zoom});background-image:url(bg/${screen.bg}.jpg)">${html}</div>`;
    return { facts, percent, rects };
}
