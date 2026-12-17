// Summoner HUD mockups (2026-12-10): pets in the party HUD, the solo HUD and on touch screens, drawn in HUD units
// (1/480 of the screen height: 1.875 px at 900) over native captures of the installed HUD (bg/). Every view is a pure
// function of the URL: ?view=<id>&state=<id>&aspect=<id>&open=0|1&zoom=0|1&export=1.
'use strict';

const H = 900;
const K = H / 480;                         // px per HUD unit
const WIDTHS = { '16x9': 1600, '4x3': 1200, '21x9': 2100, '2x1': 1800, '20x9': 2000 };
const ASPECT_NAMES = { '16x9': '16:9', '4x3': '4:3', '21x9': '21:9', '2x1': '2:1 phone', '20x9': '20:9 phone' };

// Captures (tours/run_captures.sh). A view whose capture is missing falls back to the 16:9 one.
const BG = (kind, aspect) => `bg/${kind}_${WIDTHS[aspect]}x900.jpg`;

const px = (n) => `${(n * K).toFixed(2)}px`;
const box = (x, y, w, h) => `left:${px(x)};top:${px(y)};width:${px(w)};height:${px(h)}`;

// ---------------------------------------------------------------------------------------------------------- data

const PET_KINDS = {
    wolf: { name: 'Dire Wolf', face: 'art/pet_wolf.jpg', max: 240, beast: true },
    griffin: { name: 'Griffin', face: 'art/pet_griffin.jpg', max: 410, beast: true },
    earth: { name: 'Earth Elemental', face: 'art/pet_earth.jpg', max: 620, beast: true },
    imp: { name: 'Imp', face: 'art/pet_imp.jpg', max: 120, beast: false },
    devil: { name: 'Pit Fiend', face: 'art/pet_devil.jpg', max: 260, beast: false },
    swarm: { name: 'Swarm', face: 'art/pet_imp.jpg', max: 3 * 60, beast: false },
    lord: { name: 'Elemental Lord', face: 'art/pet_earth.jpg', max: 1100, beast: true },
};

function pet(kind, hp, stance, extra = {})
{
    return Object.assign({ kind, hp, stance, dead: false, cd: 0, aggro: false, timer: 0, timerMax: 0 }, extra);
}

const HP_COLOUR = (f) => (f >= 0.66 ? '#4fae5c' : f > 0.33 ? '#d9a93c' : '#d2543f');

const PARTY_STATES = {
    one: {
        label: 'One Summoner, one pet',
        summoners: { 1: [pet('wolf', 0.92, 'assist')] },
        selected: 1,
        status: 'Dire Wolf bites Goblin for 14 damage',
    },
    gm2: {
        label: 'Grandmaster Summoner, two pets',
        summoners: { 1: [pet('earth', 0.78, 'assist'), pet('devil', 1, 'hold')] },
        selected: 1,
        status: 'Pit Fiend casts Fire Bolt on Goblin Lord',
    },
    three: {
        label: 'Three Summoners, five pets: a dead pet on cooldown, one at low HP, one attacked, all three stances',
        summoners: {
            0: [pet('earth', 0.64, 'assist', { aggro: true }), pet('imp', 0, 'assist', { dead: true, cd: 18 })],
            2: [pet('griffin', 0.22, 'hold')],
            4: [pet('wolf', 0.9, 'passive'), pet('devil', 1, 'assist')],
        },
        selected: 2,
        status: 'Goblin Lord hits Earth Elemental for 31 damage',
    },
    mm9: {
        label: 'MM9: a Summoner with two pets and two hirelings on the rail',
        summoners: { 1: [pet('wolf', 0.85, 'assist'), pet('imp', 0.4, 'hold', { aggro: true })] },
        selected: 1,
        hirelings: [{ face: 'art/hireling_npc15.jpg', hp: 0.82 }, { face: 'art/hireling_npc07.jpg', hp: 0.46 }],
        mm9: true,
        status: 'Imp is attacked by a Ghoul',
    },
};

const SOLO_STATES = {
    one: { label: 'One pet', pets: [pet('wolf', 0.92, 'assist')], bond: 0.3 },
    two: { label: 'Two pets (Grandmaster, or Twin Bond from Master)', pets: [pet('wolf', 0.7, 'assist'), pet('imp', 1, 'assist')], bond: 0.45 },
    dead: { label: 'A pet dead, its summon on cooldown', pets: [pet('wolf', 0, 'assist', { dead: true, cd: 24 }), pet('imp', 0.6, 'assist', { aggro: true })], bond: 0.15 },
    hold: { label: 'Hold stance (the pet holds a corner)', pets: [pet('wolf', 0.86, 'hold')], bond: 0.2 },
    bond: { label: 'Command path: the bond meter filling', pets: [pet('wolf', 0.74, 'assist', { aggro: true })], bond: 0.68 },
    frenzy: { label: 'Bond meter full: Feeding Frenzy ready', pets: [pet('wolf', 0.66, 'assist', { aggro: true })], bond: 1 },
    timed: { label: 'A timed Swarm and a Champion beside the pet', pets: [pet('wolf', 0.8, 'assist'), pet('swarm', 0.7, 'assist', { timer: 14, timerMax: 20 }), pet('lord', 0.95, 'assist', { timer: 22, timerMax: 30 })], bond: 0.4 },
};

// The pet bar's buttons: Attack, the three stances, Recall, then the summoner's summon spells.
const PET_BAR = ['attack', '|', 'assist', 'hold', 'passive', '|', 'recall', '|', 'beast', 'fiend'];
const BUTTON_NAMES = {
    attack: 'Attack', assist: 'Assist', hold: 'Hold', passive: 'Passive', recall: 'Recall', beast: 'Summon Beast',
    fiend: 'Summon Fiend', mend: 'Mend Ally', frenzy: 'Feeding Frenzy', swarm: 'Conjure Swarm', champion: 'Greater Summoning',
    dismiss: 'Dismiss', pet: 'Pet', close: 'Close', defend: 'Defend', stay: 'Stay', follow: 'Follow',
};

// ------------------------------------------------------------------------------------------------ geometry

// The party frame (gameplay.yml OutdoorGameplayBasebar): 46 + 80 n wide, 104 high, flush with the bottom centre;
// slot i at (24 + 80 i, 12), 78 x 88; face (15.24, 8) 47.52 x 63.95; arcs on the ellipse (8.8, 1.57) 60.4 x 76.8.
function partyGeom(Wu, n = 5)
{
    const width = 46 + 80 * n;
    const x0 = (Wu - width) / 2;
    const y0 = 480 - 104;
    const slot = (i) => ({ x: x0 + 24 + 80 * i, y: y0 + 12, cx: x0 + 24 + 80 * i + 39, cy: y0 + 12 + 40 });
    return { Wu, n, width, x0, y0, slot };
}

// The minimap cluster (OutdoorMinimapFrame: top right, offset -14, 24, 125.44 x 130.67).
function minimapGeom(Wu)
{
    const x = Wu - 14 - 125.44, y = 24;
    return { x, y, w: 125.44, h: 130.67, cx: x + 62.72, cy: y + 65.33 };
}

// ------------------------------------------------------------------------------------------------- drawing

function arcPath(cx, cy, rx, ry, startDeg, sweepDeg)
{
    const p = (d) => [cx + rx * Math.cos(d * Math.PI / 180), cy + ry * Math.sin(d * Math.PI / 180)];
    if (Math.abs(sweepDeg) >= 359.9)
    {
        return `M${cx - rx} ${cy} A${rx} ${ry} 0 1 1 ${cx + rx} ${cy} A${rx} ${ry} 0 1 1 ${cx - rx} ${cy}`;
    }
    const [x0, y0] = p(startDeg), [x1, y1] = p(startDeg + sweepDeg);
    const large = Math.abs(sweepDeg) > 180 ? 1 : 0, sweep = sweepDeg > 0 ? 1 : 0;
    return `M${x0} ${y0} A${rx} ${ry} 0 ${large} ${sweep} ${x1} ${y1}`;
}

// A pie wedge (the cooldown's dark sweep), clockwise from the top, covering `frac` of the circle.
function wedgePath(cx, cy, r, frac)
{
    if (frac >= 0.999)
    {
        return `M${cx - r} ${cy} A${r} ${r} 0 1 1 ${cx + r} ${cy} A${r} ${r} 0 1 1 ${cx - r} ${cy} Z`;
    }
    const a0 = -90, a1 = -90 + 360 * frac;
    const p = (d) => [cx + r * Math.cos(d * Math.PI / 180), cy + r * Math.sin(d * Math.PI / 180)];
    const [x0, y0] = p(a0), [x1, y1] = p(a1);
    return `M${cx} ${cy} L${x0} ${y0} A${r} ${r} 0 ${frac > 0.5 ? 1 : 0} 1 ${x1} ${y1} Z`;
}

// An SVG layer in px over the whole stage.
function svgLayer(inner) { return `<svg style="left:0;top:0;width:1px;height:1px">${inner}</svg>`; }
const S = (n) => (n * K).toFixed(2);

function txt(x, y, cls, size, text, align = 'left', extra = '')
{
    const tx = align === 'center' ? 'translate(-50%,-50%)' : align === 'right' ? 'translate(-100%,-50%)' : 'translate(0,-50%)';
    return `<div class="txt ${cls}" style="left:${px(x)};top:${px(y)};font-size:${px(size)};transform:${tx};${extra}">${text}</div>`;
}

function img(src, x, y, w, h, extra = '')
{
    return `<img src="${src}" style="${box(x, y, w, h)};${extra}" alt="">`;
}

function icon(name, x, y, size, extra = '')
{
    return `<svg viewBox="0 0 64 64" style="${box(x, y, size, size)};${extra}">${ICONS[name]}</svg>`;
}

// A crop of the backdrop (a party member's face) in a circle: the owner tag of the rail and the pet bar.
function backdropCrop(bg, W, srcCx, srcCy, srcSize, x, y, d)
{
    const f = d / srcSize;
    const bx = -(srcCx - srcSize / 2) * K * f, by = -(srcCy - srcSize / 2) * K * f;
    return `<div class="crop" style="${box(x, y, d, d)};border-radius:50%;background-image:url(${bg});` +
        `background-size:${(W * f).toFixed(1)}px ${(H * f).toFixed(1)}px;background-position:${bx.toFixed(1)}px ${by.toFixed(1)}px;` +
        `box-shadow:0 0 0 ${px(0.8)} #c9ac6a, 0 0 0 ${px(1.4)} #1a140a, 0 1px 3px #000"></div>`;
}

// The stance as a small round chip: the stance's colour light behind its illustration, a brass rim.
function stanceChip(stance, cx, cy, d)
{
    const s = STANCES[stance];
    return `<div class="abs" style="${box(cx - d / 2, cy - d / 2, d, d)};border-radius:50%;` +
        `background:radial-gradient(circle at 50% 40%, ${s.colour}, #10140f 78%);box-shadow:0 0 0 ${px(0.7)} #d9bd7c, 0 0 0 ${px(1.2)} #18120a, 0 1px 2px #000"></div>` +
        icon(stance, cx - d * 0.38, cy - d * 0.38, d * 0.76);
}

// A round pet medallion: the face, its HP ring, the brass rim, the stance chip, death and cooldown, aggro, timer.
// d = face diameter in units.
function petMedallion(p, cx, cy, d, opt = {})
{
    const info = PET_KINDS[p.kind];
    const ringR = d / 2 + (opt.ringGap ?? 1.4), ringW = opt.ringW ?? Math.max(1.6, d * 0.13);
    let html = '';
    if (p.aggro && !p.dead)
    {
        html += `<div class="abs aggroGlow" style="${box(cx - ringR - ringW / 2, cy - ringR - ringW / 2, 2 * ringR + ringW, 2 * ringR + ringW)}"></div>`;
    }
    if (opt.frenzy)
    {
        html += `<div class="abs frenzyGlow" style="${box(cx - ringR - ringW, cy - ringR - ringW, 2 * (ringR + ringW), 2 * (ringR + ringW))}"></div>`;
    }
    if (p.kind === 'swarm')
    {
        // three small imps in one medallion
        html += `<div class="face" style="${box(cx - d / 2, cy - d / 2, d, d)};background:#0b0f0c"></div>`;
        const s = d * 0.5;
        [[-0.24, -0.2], [0.24, -0.2], [0, 0.22]].forEach(([dx, dy]) => {
            html += `<div class="face" style="${box(cx + dx * d - s / 2, cy + dy * d - s / 2, s, s)};background-image:url(${info.face});box-shadow:0 0 0 1px #000"></div>`;
        });
    }
    else
    {
        html += `<div class="face${p.dead ? ' dead' : ''}" style="${box(cx - d / 2, cy - d / 2, d, d)};background-image:url(${info.face})"></div>`;
    }
    let svg = '';
    // HP ring: dark track, the HP share clockwise from the top
    svg += `<circle cx="${S(cx)}" cy="${S(cy)}" r="${S(ringR)}" fill="none" stroke="#0a0c0b" stroke-width="${S(ringW + 0.9)}"/>`;
    if (!p.dead)
    {
        const c = 2 * Math.PI * ringR * K;
        svg += `<circle cx="${S(cx)}" cy="${S(cy)}" r="${S(ringR)}" fill="none" stroke="${HP_COLOUR(p.hp)}" stroke-width="${S(ringW)}"` +
            ` stroke-dasharray="${(c * p.hp).toFixed(2)} ${c.toFixed(2)}" transform="rotate(-90 ${S(cx)} ${S(cy)})"/>`;
    }
    // brass rims inside and outside the ring
    svg += `<circle cx="${S(cx)}" cy="${S(cy)}" r="${S(d / 2)}" fill="none" stroke="${p.kind === 'lord' ? '#ffd76a' : '#c9ac6a'}" stroke-width="${S(p.kind === 'lord' ? 1.1 : 0.6)}"/>`;
    svg += `<circle cx="${S(cx)}" cy="${S(cy)}" r="${S(ringR + ringW / 2 + 0.35)}" fill="none" stroke="#8d7445" stroke-width="${S(0.5)}"/>`;
    if (p.timerMax)
    {
        // a timed summon: a thin gold arc outside the ring runs down
        const r2 = ringR + ringW / 2 + 1.3;
        svg += `<path d="${arcPath(cx * K, cy * K, r2 * K, r2 * K, -90, 360 * p.timer / p.timerMax)}" fill="none" stroke="#ffd76a" stroke-width="${S(1.1)}" stroke-linecap="round"/>`;
    }
    if (p.dead)
    {
        svg += `<path d="${wedgePath(cx * K, cy * K, (d / 2) * K, p.cd / 30)}" fill="rgba(0,0,0,0.6)"/>`;
    }
    if (opt.bond !== undefined)
    {
        // the Command path's bond meter: an arc round the medallion's right side (the rage arc's place and look)
        const r3 = ringR + ringW / 2 + 2.2;
        svg += `<path d="${arcPath(cx * K, cy * K, r3 * K, r3 * K, 80, -160)}" fill="none" stroke="#0a0c0b" stroke-width="${S(2.6)}" stroke-linecap="round"/>`;
        svg += `<path d="${arcPath(cx * K, cy * K, r3 * K, r3 * K, 80, -160 * opt.bond)}" fill="none" stroke="${opt.bond >= 1 ? '#ffd76a' : '#d0893a'}" stroke-width="${S(1.8)}" stroke-linecap="round"/>`;
    }
    html += svgLayer(svg);
    if (p.dead)
    {
        html += txt(cx, cy + 0.3, 't-cd', Math.max(6, d * 0.42), `${p.cd}`, 'center');
    }
    if (p.timerMax && opt.timerText !== false)
    {
        html += txt(cx, cy + d / 2 + ringW + 3.6, 't-num t-gold', Math.max(5, d * 0.24), `${p.timer} s`, 'center');
    }
    if (opt.stance !== false && !p.dead)
    {
        const sd = opt.stanceD ?? Math.max(6.4, d * 0.42);
        html += stanceChip(p.stance, cx - (ringR + ringW / 2) * 0.72, cy + (ringR + ringW / 2) * 0.72, sd);
    }
    if (p.aggro && !p.dead && opt.aggroGem !== false)
    {
        const gd = Math.max(5.5, d * 0.34);
        html += img('art/aggro_combat.png', cx + (ringR + ringW / 2) * 0.72 - gd / 2, cy - (ringR + ringW / 2) * 0.72 - gd / 2, gd, gd * 1.08);
    }
    return html;
}

// An oval pet slot in the party's portrait language (the hireling rail's): face, HP arc on the left, aggro diamond
// lower left, the stance chip in the personal-buff medallion's place lower right. fw x fh = face size in units.
function petOval(p, x, y, fw, fh, opt = {})
{
    const info = PET_KINDS[p.kind];
    const cx = x + fw / 2, cy = y + fh / 2;
    let html = `<div class="face${p.dead ? ' dead' : ''}" style="${box(x, y, fw, fh)};background-image:url(${info.face})"></div>`;
    const rx = fw / 2 + fw * 0.15, ry = fh / 2 + fw * 0.15, w = Math.max(2.2, fw * 0.12);
    let svg = `<ellipse cx="${S(cx)}" cy="${S(cy)}" rx="${S(fw / 2 + 0.5)}" ry="${S(fh / 2 + 0.5)}" fill="none" stroke="#c9ac6a" stroke-width="${S(0.8)}"/>`;
    svg += `<path d="${arcPath(cx * K, cy * K, rx * K, ry * K, 100, 160)}" fill="none" stroke="#0b0d0c" stroke-width="${S(w + 1.2)}" stroke-linecap="round"/>`;
    if (!p.dead)
    {
        svg += `<path d="${arcPath(cx * K, cy * K, rx * K, ry * K, 100, 160 * Math.max(0.02, p.hp))}" fill="none" stroke="${HP_COLOUR(p.hp)}" stroke-width="${S(w)}" stroke-linecap="round"/>`;
    }
    svg += `<path d="${arcPath(cx * K, cy * K, rx * K, ry * K, 80, -160)}" fill="none" stroke="#3b3324" stroke-width="${S(0.8)}"/>`;
    if (p.dead)
    {
        const r = Math.min(fw, fh) / 2;
        svg += `<path d="${wedgePath(cx * K, cy * K, r * K, p.cd / 30)}" fill="rgba(0,0,0,0.6)"/>`;
    }
    html += svgLayer(svg);
    if (p.dead)
    {
        html += txt(cx, cy, 't-cd', fw * 0.42, `${p.cd}`, 'center');
    }
    // aggro diamond lower left (red when attacked, unlit otherwise), stance chip lower right
    const gd = Math.max(5.6, fw * 0.3);
    const gem = p.dead ? 'aggro_unlit' : p.aggro ? 'aggro_combat' : 'aggro_explore';
    html += img(`art/${gem}.png`, x - fw * 0.22, y + fh - gd * 0.8, gd, gd * 1.08);
    if (p.aggro && !p.dead)
    {
        html += `<div class="abs aggroGlow" style="${box(x + fw * 0.05, y + fh * 0.05, fw * 0.9, fh * 0.9)};border-radius:50%;opacity:0.75"></div>`;
    }
    if (!p.dead)
    {
        const sd = Math.max(7, fw * 0.4);
        html += stanceChip(p.stance, x + fw + fw * 0.1, y + fh - sd * 0.35, sd);
    }
    return html;
}

// A round brass stud (the minimap cluster's command studs) with an illustration; on = gold rim (the hover art).
function stud(name, cx, cy, d, opt = {})
{
    const art = opt.on ? 'art/hud_stud_hover.png' : 'art/hud_stud.png';
    const c = d * 1.25;
    let html = img(art, cx - c / 2, cy - c / 2, c, c);
    html += icon(name, cx - d * 0.36, cy - d * 0.36, d * 0.72, opt.dim ? 'opacity:0.35;filter:grayscale(1)' : '');
    if (opt.cd)
    {
        html += svgLayer(`<path d="${wedgePath(cx * K, cy * K, (d * 0.43) * K, opt.cd / (opt.cdMax || 30))}" fill="rgba(0,0,0,0.62)"/>`);
        html += txt(cx, cy, 't-cd', d * 0.42, `${opt.cd}`, 'center');
    }
    if (opt.dots)
    {
        // which pets are in this stance: their faces as small dots on the stud's lower edge
        opt.dots.forEach((p, i) => {
            const dd = d * 0.36, dx = cx - (opt.dots.length - 1) * dd * 0.55 + i * dd * 1.1;
            html += `<div class="face" style="${box(dx - dd / 2, cy + d * 0.38 - dd / 2, dd, dd)};background-image:url(${PET_KINDS[p.kind].face});box-shadow:0 0 0 1px #f2d27a, 0 0 0 2px #000"></div>`;
        });
    }
    return html;
}

// A square slot as the solo action bar's (dark well, brass edge), with an illustration.
function slotSquare(name, x, y, s, opt = {})
{
    let html = `<div class="abs slotBox${opt.ready ? ' ready' : opt.on ? ' on' : ''}" style="${box(x, y, s, s)}"></div>`;
    if (name)
    {
        html += icon(name, x + s * 0.1, y + s * 0.1, s * 0.8, opt.dim ? 'opacity:0.4;filter:grayscale(1)' : '');
    }
    if (opt.cd)
    {
        html += svgLayer(`<path d="${wedgePath((x + s / 2) * K, (y + s / 2) * K, (s * 0.62) * K, opt.cd / (opt.cdMax || 30))}" fill="rgba(0,0,0,0.6)" clip-path="inset(0)"/>`);
        html += txt(x + s / 2, y + s / 2, 't-cd', s * 0.4, `${opt.cd}`, 'center');
    }
    if (opt.key)
    {
        html += txt(x + s - 1.2, y + 3.2, 't-small', Math.max(5, s * 0.22), opt.key, 'right');
    }
    if (opt.dots)
    {
        opt.dots.forEach((p, i) => {
            const dd = s * 0.3;
            html += `<div class="face" style="${box(x + s - dd - 0.8 - i * (dd + 0.6), y + s - dd - 0.8, dd, dd)};background-image:url(${PET_KINDS[p.kind].face});box-shadow:0 0 0 1px #f2d27a, 0 0 0 2px #000"></div>`;
        });
    }
    return html;
}

function panel(x, y, w, h, bw = 7, extra = '')
{
    return `<div class="panel" style="${box(x, y, w, h)};--bw:${px(bw)};border-width:${px(bw)};${extra}"></div>`;
}

// The touch screens' round button (obsidian_touch_* plate with an illustration), d in units of its group's scale.
function touchButton(inner, cx, cy, d, k, opt = {})
{
    const plate = opt.pressed ? 'art/touch_pressed.png' : opt.active ? 'art/touch_active.png' : 'art/touch_normal.png';
    let html = `<img src="${plate}" style="left:${cx - d * k / 2}px;top:${cy - d * k / 2}px;width:${d * k}px;height:${d * k}px" alt="">`;
    if (opt.gold)
    {
        html += `<div class="abs" style="left:${cx - d * k / 2}px;top:${cy - d * k / 2}px;width:${d * k}px;height:${d * k}px;border-radius:50%;box-shadow:0 0 0 ${2 * k}px #f2d27a, 0 0 ${10 * k}px ${3 * k}px rgba(242,210,122,0.7)"></div>`;
    }
    const s = d * k * (opt.iconShare ?? 0.6);
    if (inner.startsWith('art/'))
    {
        html += `<img src="${inner}" style="left:${cx - s / 2}px;top:${cy - s / 2}px;width:${s}px;height:${s}px" alt="">`;
    }
    else
    {
        html += `<svg viewBox="0 0 64 64" style="left:${cx - s / 2}px;top:${cy - s / 2}px;width:${s}px;height:${s}px">${ICONS[inner]}</svg>`;
    }
    if (opt.caption)
    {
        html += `<div class="txt t-cap" style="left:${cx}px;top:${cy + d * k / 2 + 9 * k}px;font-size:${11 * k}px;transform:translate(-50%,-50%)">${opt.caption}</div>`;
    }
    return html;
}

// The status line's plate, content-sized and centred (gameplay status text: Lucida at 0.75).
function statusPlate(Wu, bottomY, text)
{
    const w = Math.max(120, text.length * 4.4 + 16), h = 14;
    return img('art/hud_status_plate.png', Wu / 2 - w / 2, bottomY - h, w, h) +
        txt(Wu / 2, bottomY - h / 2, 't-num', 7.2, text, 'center');
}

// The status plate as the game draws a long message (GameplayHudRenderer): centred, at most 330.67 units wide,
// wrapped, its bottom where the one-line plate's is. Returns the html and the plate's box.
const STATUS_MAX_W = 330.666667;
function statusPlateWrapped(Wu, bottomY, text)
{
    const perLine = Math.floor((STATUS_MAX_W - 16) / 4.4);
    const lines = [];
    let line = '';
    text.split(' ').forEach((word) => {
        if ((line + ' ' + word).trim().length > perLine)
        {
            lines.push(line);
            line = word;
        }
        else
        {
            line = (line + ' ' + word).trim();
        }
    });
    lines.push(line);
    const w = Math.min(STATUS_MAX_W, Math.max(...lines.map((l) => l.length)) * 4.4 + 16), h = 6 + lines.length * 8;
    let html = img('art/hud_status_plate.png', Wu / 2 - w / 2, bottomY - h, w, h);
    lines.forEach((l, i) => { html += txt(Wu / 2, bottomY - h + 3 + 4 + i * 8, 't-num', 7.2, l, 'center'); });
    return { html, x: Wu / 2 - w / 2, y: bottomY - h, w, h };
}

// ------------------------------------------------------------------------------------------------ party HUD

const PARTY_PROPOSALS = {
    a: {
        title: 'A · Medallions in the frame',
        short: 'Pet medallions docked beside the Summoner\'s portrait, inside the frame; pet bar as a crest over the selected Summoner',
    },
    b: {
        title: 'B · Pet tabs over the portrait',
        short: 'A small Obsidian tab rises over each Summoner\'s portrait with its pets at hireling scale; pet bar in the bottom-right corner',
    },
    c: {
        title: 'C · One pet rail',
        short: 'All pets on one rail down the free left edge (the hireling rail mirrored), each tagged with its owner\'s face; pet bar beside the owner\'s pets',
    },
};

function summonerList(st)
{
    return Object.keys(st.summoners).map(Number).sort((a, b) => a - b).map((i) => ({ member: i, pets: st.summoners[i] }));
}

// Pet bar contents for a summoner: stance studs lit with the faces of the pets in that stance; the summon spell of
// a dead pet's kind on cooldown.
function petBarModel(pets)
{
    return PET_BAR.map((name) => {
        if (name === '|')
        {
            return { sep: true };
        }
        const b = { name };
        if (STANCES[name])
        {
            b.dots = pets.filter((p) => !p.dead && p.stance === name);
            b.on = b.dots.length > 0;
        }
        const dead = pets.find((p) => p.dead);
        if (dead && ((name === 'beast' && PET_KINDS[dead.kind].beast) || (name === 'fiend' && !PET_KINDS[dead.kind].beast)))
        {
            b.cd = dead.cd;
        }
        return b;
    });
}

// The pet bar as a row of studs on an Obsidian plate; returns html and its size.
function petBarRow(pets, x, y, d = 17, gap = 2.2, sepW = 4)
{
    const model = petBarModel(pets);
    const pad = 5;
    let w = pad * 2;
    model.forEach((b, i) => { w += b.sep ? sepW : d + (i < model.length - 1 && !model[i + 1].sep ? gap : 0); });
    const h = d + pad * 2;
    let html = panel(x, y, w, h, 6);
    let cx = x + pad;
    model.forEach((b, i) => {
        if (b.sep)
        {
            html += `<div class="abs" style="${box(cx + sepW / 2 - 0.3, y + pad + 2, 0.6, d - 4)};background:#8d7445;opacity:0.7"></div>`;
            cx += sepW;
            return;
        }
        html += stud(b.name, cx + d / 2, y + pad + d / 2, d, b);
        cx += d + (i < model.length - 1 && !model[i + 1].sep ? gap : 0);
    });
    return { html, w, h };
}

function petBarSize(d = 17, gap = 2.2, sepW = 4)
{
    const model = petBarModel([]);
    let w = 10;
    model.forEach((b, i) => { w += b.sep ? sepW : d + (i < model.length - 1 && !model[i + 1].sep ? gap : 0); });
    return { w, h: d + 10 };
}

// A pet bar as a grid (columns x rows) on a panel, with the owner's face on top.
function petBarGrid(pets, x, y, cols, d, gap, ownerHtml)
{
    const model = petBarModel(pets).filter((b) => !b.sep);
    const rows = Math.ceil(model.length / cols);
    const pad = 5, head = ownerHtml ? 17 : 0;
    const w = pad * 2 + cols * d + (cols - 1) * gap, h = pad * 2 + head + rows * d + (rows - 1) * gap;
    let html = panel(x, y, w, h, 6);
    if (ownerHtml)
    {
        html += ownerHtml(x + w / 2, y + pad + 7);
    }
    model.forEach((b, i) => {
        const c = i % cols, r = Math.floor(i / cols);
        html += stud(b.name, x + pad + c * (d + gap) + d / 2, y + pad + head + r * (d + gap) + d / 2, d, b);
    });
    return { html, w, h };
}

// The MM9 hireling rail (gameplay.yml Mm9HirelingRail, revision 2), drawn when the backdrop has none.
function hirelingRail(Wu, hirelings)
{
    const top = 178, w = 70, h = 8 + hirelings.length * 58 + (hirelings.length - 1) * 2 + 8;
    let html = panel(Wu - w, top, w + 6, h, 6);
    hirelings.forEach((hh, i) => {
        const fx = Wu - w + 12.3 + 6, fy = top + 8 + i * 60 + 6;
        html += `<div class="face" style="${box(fx, fy, 34, 46)};background-image:url(${hh.face})"></div>`;
        const cx = fx + 17, cy = fy + 23;
        html += svgLayer(`<ellipse cx="${S(cx)}" cy="${S(cy)}" rx="${S(17.5)}" ry="${S(23.5)}" fill="none" stroke="#c9ac6a" stroke-width="${S(0.8)}"/>` +
            `<path d="${arcPath(cx * K, cy * K, 21.5 * K, 27.5 * K, 100, 160)}" fill="none" stroke="#0b0d0c" stroke-width="${S(4.6)}" stroke-linecap="round"/>` +
            `<path d="${arcPath(cx * K, cy * K, 21.5 * K, 27.5 * K, 100, 160 * hh.hp)}" fill="none" stroke="${HP_COLOUR(hh.hp)}" stroke-width="${S(3.6)}" stroke-linecap="round"/>`);
        html += img('art/aggro_explore.png', fx - 6, fy + 40, 6.4, 7);
    });
    return html;
}

function partyScene(prop, stateId, aspect, opt = {})
{
    const W = WIDTHS[aspect], Wu = W / K;
    const st = PARTY_STATES[stateId];
    const g = partyGeom(Wu);
    const bgKind = st.mm9 && opt.haveMm9 ? 'mm9' : 'party';
    const bg = BG(bgKind, aspect);
    const faceCrop = (member, x, y, d) => {
        const s = g.slot(member);
        return backdropCrop(bg, W, s.cx, s.cy - 2, 40, x, y, d);
    };
    let html = '';
    const sums = summonerList(st);
    const sel = sums.find((s) => s.member === st.selected);
    let statusBottom = g.y0 - 6;

    if (prop === 'a')
    {
        sums.forEach(({ member, pets }) => {
            const s = g.slot(member);
            const gx = s.x + 79;
            pets.forEach((p, j) => {
                html += petMedallion(p, gx, s.y + 13 + j * 23, 12.4, { ringW: 1.7, ringGap: 0.9, stanceD: 6.6 });
            });
        });
        if (sel)
        {
            const size = petBarSize();
            const s = g.slot(sel.member);
            const x = Math.min(Math.max(s.cx - size.w / 2, g.x0), g.x0 + g.width - size.w);
            const y = g.y0 - size.h + 2;
            html += petBarRow(sel.pets, x, y).html;
            statusBottom = y - 5;
        }
    }
    else if (prop === 'b')
    {
        let tabTop = g.y0;
        sums.forEach(({ member, pets }) => {
            const s = g.slot(member);
            const cellW = 32, fw = 20, fh = 27;
            const w = 8 + pets.length * cellW + (pets.length - 1) * 2;
            const h = 48;
            const x = s.cx - w / 2, y = g.y0 - h + 3;
            tabTop = Math.min(tabTop, y);
            html += panel(x, y, w, h, 6);
            pets.forEach((p, j) => {
                const fx = x + 4 + j * (cellW + 2) + (cellW - fw) / 2 + 1, fy = y + 7;
                html += petOval(p, fx, fy, fw, fh);
            });
        });
        // the status line stands above the tabs where one is under it
        statusBottom = tabTop - 5;
        if (sel)
        {
            const mm = minimapGeom(Wu);
            const d = 16, gap = 2.4;
            const grid = petBarGrid(sel.pets, 0, 0, 2, d, gap, null);
            const x = Wu - grid.w - 5, y = 480 - grid.h - 17 - 4;
            html += petBarGrid(sel.pets, x, y, 2, d, gap, (cx, cy) => faceCrop(sel.member, cx - 7, cy - 7, 14)).html;
        }
    }
    else if (prop === 'c')
    {
        const railX = 0, railW = 70, top = 10;
        const slotH = 58, gap = 2, divider = 7;
        let total = 16;
        sums.forEach((sm, i) => { total += sm.pets.length * slotH + (sm.pets.length - 1) * gap + (i ? divider : 0); });
        html += panel(railX - 6, top, railW + 6, total, 6);
        let y = top + 8;
        let selTop = null;
        sums.forEach(({ member, pets }, i) => {
            if (i)
            {
                html += `<div class="abs" style="${box(railX + 8, y + divider / 2 - 0.4, railW - 16, 0.8)};background:linear-gradient(90deg,transparent,#c9ac6a,transparent)"></div>`;
                y += divider;
            }
            if (member === st.selected)
            {
                selTop = y;
            }
            pets.forEach((p, j) => {
                html += petOval(p, railX + 18, y + 5, 34, 46);
                html += faceCrop(member, railX + 50, y + 1, 15);
                y += slotH + gap;
            });
            y -= gap;
        });
        if (sel)
        {
            const d = 16, gap2 = 2.2;
            const model = petBarModel(sel.pets).filter((b) => !b.sep);
            const h = 10 + model.length * d + (model.length - 1) * gap2;
            const x = railW + 2;
            const yy = Math.min(selTop, 480 - 110 - h);
            html += panel(x, yy, d + 10, h, 6);
            model.forEach((b, i) => { html += stud(b.name, x + 5 + d / 2, yy + 5 + i * (d + gap2) + d / 2, d, b); });
        }
    }

    if (st.hirelings && !(st.mm9 && opt.haveMm9))
    {
        html += hirelingRail(Wu, st.hirelings);
    }
    if (st.status)
    {
        html += statusPlate(Wu, statusBottom, st.status);
    }
    return { bg, html, W };
}

// ------------------------------------------------------------------------------------------------ global pet bar

// The user's decision (2026-12-10): orders are global, one for all of the party's pets (CLASSES.md "How the pet
// behaves"). Five buttons: Attack (a one-shot command), the three modes (the active one lit) and Recall (15 s cooldown).
const GLOBAL_BAR = ['attack', '|', 'defend', 'stay', 'follow', '|', 'recall'];
const RECALL_COOLDOWN = 15;
const PARTY_GLOBAL = {
    three: { mode: 'defend', recallCd: 9 },
    mm9: { mode: 'stay', recallCd: 0 },
};
const LONG_STATUS = 'Goblin Lord hits Earth Elemental for 31 damage. The Griffin is badly wounded and falls back to guard the party';

// The bar as a row or a column of brass studs on an Obsidian plate: d stud size, gap between studs, sep between groups.
function globalBarSize(orient, d = 16, gap = 2.2, sep = 4)
{
    const along = 10 + 5 * d + 2 * gap + 2 * sep;
    return orient === 'col' ? { w: d + 10, h: along } : { w: along, h: d + 10 };
}

function globalBar(x, y, orient, mode, recallCd, d = 16, gap = 2.2, sep = 4)
{
    const size = globalBarSize(orient, d, gap, sep);
    let html = panel(x, y, size.w, size.h, 6);
    let t = 5;
    GLOBAL_BAR.forEach((n, i) => {
        if (n === '|')
        {
            const line = orient === 'col'
                ? box(x + 7, y + t - gap + sep / 2 - 0.3, d - 4, 0.6)
                : box(x + t - gap + sep / 2 - 0.3, y + 7, 0.6, d - 4);
            html += `<div class="abs" style="${line};background:#8d7445;opacity:0.7"></div>`;
            t += sep - gap;
            return;
        }
        const cx = orient === 'col' ? x + 5 + d / 2 : x + t + d / 2;
        const cy = orient === 'col' ? y + t + d / 2 : y + 5 + d / 2;
        html += stud(n, cx, cy, d, { on: n === mode, cd: n === 'recall' && recallCd ? recallCd : 0, cdMax: RECALL_COOLDOWN });
        t += d + gap;
    });
    return { html, ...size };
}

const GLOBAL_PROPOSALS = {
    g1: { title: 'G1 · Docked on the basebar, left end', short: 'A row of the five studs standing on the basebar\'s top edge at its left end, over the scroll socket\'s ornament, ending left of the status plate\'s widest extent (330.67 units, centred)' },
    g2: { title: 'G2 · Column under the minimap cluster', short: 'A column of the five studs under the minimap, left of the follower toggle and formation button and of the MM9 hireling rail' },
    g3: { title: 'G3 · Column on the right end ornament', short: 'A column of the five studs standing on the basebar\'s right end ornament, above the potion socket' },
};

// Where each placement puts the bar (HUD units), for a screen Wu units wide.
function globalBarPlace(prop, Wu)
{
    const g = partyGeom(Wu);
    if (prop === 'g1')
    {
        const size = globalBarSize('row');
        return { x: Wu / 2 - STATUS_MAX_W / 2 - 3 - size.w, y: g.y0 - size.h + 2, orient: 'row' };
    }
    if (prop === 'g2')
    {
        const size = globalBarSize('col');
        return { x: Wu - 70 - 3 - size.w, y: 158, orient: 'col' };
    }
    const size = globalBarSize('col');
    return { x: g.x0 + g.width + 22 - size.w / 2, y: g.y0 - 3 - size.h, orient: 'col' };
}

// Proposal A's pet badges without stance chips (the mode is global, shown on the bar).
function globalBadges(st, Wu)
{
    const g = partyGeom(Wu);
    let html = '';
    summonerList(st).forEach(({ member, pets }) => {
        const s = g.slot(member);
        pets.forEach((p, j) => { html += petMedallion(p, s.x + 79, s.y + 13 + j * 23, 12.4, { ringW: 1.7, ringGap: 0.9, stance: false }); });
    });
    return html;
}

function globalScene(prop, stateId, aspect)
{
    const W = WIDTHS[aspect], Wu = W / K;
    const st = PARTY_STATES[stateId];
    const gs = PARTY_GLOBAL[stateId];
    const g = partyGeom(Wu);
    let html = globalBadges(st, Wu);
    const at = globalBarPlace(prop, Wu);
    html += globalBar(at.x, at.y, at.orient, gs.mode, gs.recallCd).html;
    if (st.hirelings)
    {
        html += hirelingRail(Wu, st.hirelings);
    }
    // the status plate at its widest, with a long message (two lines)
    html += statusPlateWrapped(Wu, g.y0 - 6, LONG_STATUS).html;
    return { bg: BG('party', aspect), html, W };
}

// ------------------------------------------------------------------------------------------------ G4: built into the bar

// G4 (2026-12-10, the user: "built into this art ... I don't much like stealing the space above the party HUD"):
// while the party has a pet, the basebar grows a carved compartment at its right end, inside the frame's full height:
// a divider pillar, a recessed panel and on it the orders. The art is art/g4/*.png (CODEX_BRIEF.md). Sizes in HUD
// units; the portrait face (47.52 x 63.95) is the scale reference.
const G4_LAYOUTS = {
    compass: {
        title: 'G4 · Built into the basebar: the pet compass',
        short: 'While the party has a pet, the basebar grows a carved compartment at its right end, inside the frame\'s full height: a divider pillar, a recessed panel and a brass pet compass. Attack is the large centre button (29 units, 0.61 of a face\'s width); Defend, Stay, Follow and Recall round it (19.4 units, 0.41 of a face). The lit button is the mode; Recall shows its cooldown as a sweep. The bar grows 100 units, and nothing stands above it',
        panelW: 90, // the recessed panel; the medallion (86) on it
    },
    grid: {
        title: 'G4 alternative · Built into the basebar: a 2 x 3 grid',
        short: 'The same compartment with a recessed plate of six wells, two by three: Attack and Recall on top, Defend and Stay, then Follow and a mode gem in the mode\'s colour. Square buttons of 20 units (0.42 of a face\'s width), all the same size; the bar grows only 69 units',
        panelW: 59,
    },
};

// The compartment's parts from the last portrait's box to the frame's inner right border: a gap clear of the pet
// badges, the pillar, a gap, the panel, a gap.
const G4_GAP_BADGES = 10, G4_PILLAR_W = 10, G4_GAP_PILLAR = 4, G4_GAP_BORDER = 3;
// The compartment's frame from the capture of today's bar: its top and bottom bands copied unstretched from a
// portrait-free run (from x0 + 110), so they meet the bar's own bands with no step; only the plain interior between
// them is a stretched 4-unit column (between the third and fourth portraits). The frame's inner edge, where the
// gold rails are, is 6.4 units in from the top and bottom (renderPanel's inset at the basebar's 0.75 border scale).
const G4_BAND_SRC = 110, G4_INTERIOR_SRC = 259, G4_INSET = 6.4;

function g4Span(layout) { return G4_GAP_BADGES + G4_PILLAR_W + G4_GAP_PILLAR + G4_LAYOUTS[layout].panelW + G4_GAP_BORDER; }
// How much wider the bar is: the compartment replaces the 17 units between the last portrait and the border.
function g4Growth(layout) { return g4Span(layout) - 17; }

// The party states of G4 (n members; the Summoners and their pets; the global mode; Recall's cooldown).
const G4_STATES = {
    one: { label: 'One member: a Summoner alone, one pet; Defend', n: 1, summoners: { 0: [pet('wolf', 0.92, 'assist')] }, selected: 0, mode: 'defend', recallCd: 0 },
    trio: { label: 'Three members: one Grandmaster Summoner, two pets; Stay, and Attack just pressed', n: 3, summoners: { 1: [pet('earth', 0.78, 'assist'), pet('devil', 1, 'assist', { aggro: true })] }, selected: 1, mode: 'stay', recallCd: 0, pressed: 'attack' },
    three: { label: 'Five members, three Summoners, five pets; Defend, Recall cooling down (9 s left)', n: 5, summoners: PARTY_STATES.three.summoners, selected: 2, mode: 'defend', recallCd: 9 },
    follow: { label: 'Five members, three Summoners; Follow', n: 5, summoners: PARTY_STATES.three.summoners, selected: 2, mode: 'follow', recallCd: 0 },
    nopet: { label: 'No pet: no compartment, today\'s bar', n: 5, summoners: {}, selected: 0, mode: null, recallCd: 0 },
};

// The bar composed from the capture of today's five-member bar (the backdrop at this width): the left ornament and
// border, n portrait slots, then the compartment over a stretched strip of the frame, then the right border and
// ornament. side 'right' (desktop) centres the grown bar; 'left' (touch) puts the compartment at the left end and
// keeps the portraits where they are. Returns the html and where everything went.
function g4Bar(aspect, n, layout, side = 'right')
{
    const W = WIDTHS[aspect], Wu = W / K;
    const on = BG('party', aspect), off = BG('party_hudoff', aspect);
    const cap = partyGeom(Wu);           // today's bar in the capture
    const X0 = cap.x0, top = cap.y0 - 8, h = 480 - top;
    const crop = (src, sx, dx, w) => `<div class="crop" style="${box(dx, top, w, h)};background-image:url(${src});` +
        `background-size:${W}px ${H}px;background-position:${(-sx * K).toFixed(2)}px ${(-top * K).toFixed(2)}px"></div>`;
    const band = (sx, dx, w, y, hh) => `<div class="crop" style="${box(dx, y, w, hh)};background-image:url(${on});` +
        `background-size:${W}px ${H}px;background-position:${(-sx * K).toFixed(2)}px ${(-y * K).toFixed(2)}px"></div>`;
    const strip = (dx, w) => {
        const f = w / 4, iy = cap.y0 + G4_INSET, ih = 104 - 2 * G4_INSET;
        let out = `<div class="crop" style="${box(dx, iy, w, ih)};background-image:url(${on});` +
            `background-size:${(W * f).toFixed(1)}px ${H}px;background-position:${(-(X0 + G4_INTERIOR_SRC) * K * f).toFixed(2)}px ${(-iy * K).toFixed(2)}px"></div>`;
        out += band(X0 + G4_BAND_SRC, dx, w, cap.y0, G4_INSET);
        out += band(X0 + G4_BAND_SRC, dx, w, cap.y0 + 104 - G4_INSET, G4_INSET);
        return out;
    };
    // the HUD-off capture where today's bar stands, then the new bar's pieces
    let html = crop(off, X0 - 50, X0 - 50, 446 + 100);
    const span = g4Span(layout);
    const slots = [];
    let x, comp;
    if (side === 'right')
    {
        const frameW = 29 + 80 * n + span;
        x = (Wu - frameW) / 2;
        const x0 = x;
        html += crop(on, X0 - 44, x0 - 44, 68);
        for (let i = 0; i < n; ++i)
        {
            html += crop(on, X0 + 24 + 80 * i, x0 + 24 + 80 * i, 80);
            slots.push(x0 + 24 + 80 * i);
        }
        const c0 = x0 + 24 + 80 * n;   // the strip starts after the last slot's 2-unit gap
        html += strip(c0, span - 2);
        html += crop(on, X0 + 439, c0 + span - 2, 51);
        comp = { x: c0 - 2, pillarX: c0 - 2 + G4_GAP_BADGES, panelX: c0 - 2 + G4_GAP_BADGES + G4_PILLAR_W + G4_GAP_PILLAR };
        return { html, x0, width: frameW, slots, comp, y0: cap.y0, side };
    }
    // touch: the portraits stay; the compartment grows the bar to the left (border, gap, panel, gap, pillar, gap)
    const growth = g4Growth(layout);
    const x0 = X0 - growth;
    html += crop(on, X0 - 44, x0 - 44, 51);
    html += strip(x0 + 7, span);
    const panelX = x0 + 7 + G4_GAP_BORDER;
    comp = { x: x0 + 7, panelX, pillarX: panelX + G4_LAYOUTS[layout].panelW + G4_GAP_PILLAR };
    for (let i = 0; i < n; ++i)
    {
        html += crop(on, X0 + 24 + 80 * i, X0 + 24 + 80 * i, 80);
        slots.push(X0 + 24 + 80 * i);
    }
    html += crop(on, X0 + 424, X0 + 424, 66);
    return { html, x0, width: 446 + growth, slots, comp, y0: cap.y0, side };
}

// One order button in a well: the mode's light (lit), the illustration, the brass rim (normal, lit or pressed) and
// Recall's cooldown sweep. Round (d = the well's diameter) or square (the grid's wells).
function g4Button(name, cx, cy, d, opt = {})
{
    let html = '';
    const square = opt.square;
    const radius = square ? '18%' : '50%';
    html += `<div class="abs" style="${box(cx - d / 2, cy - d / 2, d, d)};border-radius:${radius};background:radial-gradient(circle at 50% 38%, #1c2620, #050706 78%);box-shadow:inset 0 ${px(0.8)} ${px(2)} #000"></div>`;
    if (opt.lit)
    {
        html += `<div class="abs" style="${box(cx - d / 2, cy - d / 2, d, d)};border-radius:${radius};background:radial-gradient(circle at 50% 45%, ${MODES[name] ? MODES[name].colour : '#e3b64c'} 0%, rgba(0,0,0,0) 72%);opacity:0.9"></div>`;
    }
    const gs = d * 0.74, dy = opt.pressed ? d * 0.04 : 0;
    html += img(`art/g4/glyph_${name}.png`, cx - gs / 2, cy - gs / 2 + dy, gs, gs, opt.pressed ? 'filter:brightness(0.78)' : '');
    if (opt.cd)
    {
        html += svgLayer(`<path d="${wedgePath(cx * K, cy * K, (d * 0.5) * K, opt.cd / RECALL_COOLDOWN)}" fill="rgba(0,0,0,0.64)"/>`);
        html += txt(cx, cy + 0.2, 't-cd', d * 0.42, `${opt.cd}`, 'center');
    }
    if (square)
    {
        // the grid plate's own brass lips are the rims: lit adds a gold inner edge and glow, pressed a dark inset
        const edge = opt.lit ? `inset 0 0 0 ${px(1.1)} #f2d27a, inset 0 0 ${px(4)} rgba(242,210,122,0.7), 0 0 ${px(4)} rgba(242,210,122,0.65)`
            : opt.pressed ? `inset 0 ${px(1.2)} ${px(3)} rgba(0,0,0,0.95)` : 'none';
        html += `<div class="abs" style="${box(cx - d / 2, cy - d / 2, d, d)};border-radius:${radius};box-shadow:${edge}"></div>`;
        return html;
    }
    const rim = opt.pressed ? 'pressed' : opt.lit ? 'lit' : 'normal';
    const rs = d / G4_RIM_HOLE[rim];
    html += img(`art/g4/rim_${rim}.png`, cx - rs / 2, cy - rs / 2, rs, rs);
    return html;
}

// Where the wells are, as fractions of the art's size (measured on the masters by art/g4/make_masters.py).
// Wells as (centre x, centre y, diameter) in fractions of the art (masters.json); the rims' holes likewise.
const G4_COMPASS = {
    d: 86,
    wells: { attack: [0.4986, 0.4907, 0.34], defend: [0.5005, 0.1716, 0.225], stay: [0.8119, 0.4869, 0.225],
        follow: [0.4995, 0.7999, 0.225], recall: [0.1849, 0.486, 0.225] },
};
const G4_GRID = {
    w: 59, h: 86, well: [0.355, 0.23],
    wells: { attack: [0.2854, 0.2305], recall: [0.7121, 0.2304], defend: [0.2858, 0.5019], stay: [0.7122, 0.5019],
        follow: [0.2858, 0.7723], gem: [0.7105, 0.7764] },
};
const G4_RIM_HOLE = { normal: 0.79, lit: 0.6825, pressed: 0.7717 };

// The compartment's contents: pillar, panel and the compass or the grid. touch: one tap target showing the mode.
function g4Compartment(bar, layout, st, opt = {})
{
    const y0 = bar.y0;
    const c = bar.comp;
    const panelW = G4_LAYOUTS[layout].panelW;
    // the pillar and the panel stand on the frame's inner edge, between its gold rails
    const ih = 104 - 2 * G4_INSET;
    let html = img('art/g4/pillar.png', c.pillarX, y0 + G4_INSET, G4_PILLAR_W, ih);
    html += img('art/g4/panel.png', c.panelX, y0 + G4_INSET, panelW, ih);
    const cx = c.panelX + panelW / 2, cy = y0 + 52;
    if (layout === 'compass')
    {
        const D = G4_COMPASS.d, x = cx - D / 2, y = cy - D / 2;
        html += img('art/g4/compass.png', x, y, D, D);
        Object.entries(G4_COMPASS.wells).forEach(([name, [fx, fy, fd]]) => {
            // touch: the whole compartment is one tap target that opens the ring; it shows the mode and the cooldown
            html += g4Button(name, x + fx * D, y + fy * D, fd * D, {
                lit: name === st.mode, pressed: !opt.touch && st.pressed === name, cd: name === 'recall' ? st.recallCd : 0,
            });
        });
        return html;
    }
    const G = G4_GRID, x = cx - G.w / 2, y = cy - G.h / 2;
    html += img('art/g4/grid.png', x, y, G.w, G.h);
    const ww = G.well[0] * G.w, wh = G.well[1] * G.h;
    Object.entries(G.wells).forEach(([name, [fx, fy]]) => {
        const bx = x + fx * G.w, by = y + fy * G.h;
        if (name === 'gem')
        {
            // the plate's clear gem, lit in the mode's colour
            const gd = 0.42 * ww;
            html += `<div class="abs" style="${box(bx - gd / 2, by - gd / 2, gd, gd)};border-radius:50%;background:${MODES[st.mode].colour};mix-blend-mode:color;opacity:0.95"></div>`;
            html += `<div class="abs" style="${box(bx - gd / 2, by - gd / 2, gd, gd)};border-radius:50%;box-shadow:0 0 ${px(3)} ${px(1)} ${MODES[st.mode].colour}"></div>`;
            return;
        }
        html += g4Button(name, bx, by, Math.min(ww, wh), { square: true, lit: name === st.mode, pressed: st.pressed === name, cd: name === 'recall' ? st.recallCd : 0 });
    });
    return html;
}

// Proposal A's pet badges at the composed bar's slots (no stance chips: the mode is global).
function g4Badges(bar, st)
{
    let html = '';
    Object.keys(st.summoners).map(Number).forEach((member) => {
        if (member >= bar.slots.length)
        {
            return;
        }
        st.summoners[member].forEach((p, j) => { html += petMedallion(p, bar.slots[member] + 79, bar.y0 + 12 + 13 + j * 23, 12.4, { ringW: 1.7, ringGap: 0.9, stance: false }); });
    });
    return html;
}

// The 2x zoom's origin: the compartment's middle at the bar's bottom (the whole bar's middle without one).
function g4ZoomOrigin(layout, stateId, aspect)
{
    const st = G4_STATES[stateId];
    if (!st.mode)
    {
        return '50% 100%';
    }
    const bar = g4Bar(aspect, st.n, layout);
    const Wu = WIDTHS[aspect] / K;
    const cx = bar.comp.x + g4Span(layout) / 2;
    // with scale 2 about an origin o, the point o stays put: pick o so the compartment ends up near the middle
    return `${(Math.min(100, Math.max(0, (cx - Wu / 4) / (Wu / 2) * 100))).toFixed(1)}% 100%`;
}

function g4Scene(layout, stateId, aspect)
{
    const W = WIDTHS[aspect], Wu = W / K;
    const st = G4_STATES[stateId];
    const cap = partyGeom(Wu);
    let html = '';
    if (st.mode)
    {
        const bar = g4Bar(aspect, st.n, layout);
        html += bar.html + g4Badges(bar, st) + g4Compartment(bar, layout, st);
    }
    // the status plate at its widest, with a long message (two lines), where it stands today
    html += statusPlateWrapped(Wu, cap.y0 - 6, LONG_STATUS).html;
    return { bg: BG('party', aspect), html, W };
}

// Touch: the compartment at the bar's left end (the right end would meet Attack and Spell on a 2:1 phone), one large
// tap target that opens the orders' ring; Attack is a tap on the Pet button over Spell (T2).
function androidBuiltinScene(aspect, open)
{
    const W = WIDTHS[aspect];
    const back = touchBackdrop('party', aspect);
    const st = G4_STATES.three;
    const bar = g4Bar(aspect, st.n, 'compass', 'left');
    let html = back.html + bar.html + g4Badges(bar, st) + g4Compartment(bar, 'compass', st, { touch: true });
    const layer = touchLayer(W, {});
    html += layer.html;
    const R = layer.t.right;
    const bx = R.x + 180 * R.k, by = R.y - 54 * R.k;
    html += touchButton('art/g4/glyph_attack.png', bx, by, 80, R.k, { iconShare: 0.62 });
    if (open)
    {
        html += petRingGlobal(W, summonerList(PARTY_STATES.three).flatMap((sm) => sm.pets), st.mode, st.recallCd);
    }
    else
    {
        // the tap target's outline, as a hint in the mockup only
        const c = bar.comp;
        html += `<div class="callout" style="${box(c.x - 1, bar.y0 + 4, G4_GAP_BORDER + G4_LAYOUTS.compass.panelW + G4_GAP_PILLAR + G4_PILLAR_W + 2, 96)}"></div>`;
        html += `<div class="note" style="left:${(c.x) * K}px;top:${(bar.y0 - 34) * K}px">tap: the orders' ring (pauses)</div>`;
        html += `<div class="note" style="left:${bx - 210}px;top:${by - 90}px">tap: the pets attack the target</div>`;
    }
    return { bg: back.bg, html, W };
}

// ------------------------------------------------------------------------------------------------ solo HUD

// The unit frame (SoloHudLayout.h): origin (7.47, 6.4); medallion 64 x 83.2; box (50.1, 15.5) 168.5 x 52.3;
// buffs from (71.5, 73.1); the left action column (7.47, 94.9) 51.2 x 382.4, slots 34.13 at a 36.8 pitch.
const UF = { x: 7.47, y: 6.4 };
const MEDALLION = { cx: UF.x + 32, cy: UF.y + 41.6, rx: 32, ry: 41.6 };
const COLUMN = { x: 7.47 + 8.53, y: 94.9 + 8.53, s: 34.13, pitch: 36.8 };

// The global mode and Recall's cooldown in each solo state of the global bar (view solo_sg).
const SOLO_GLOBAL = {
    one: { mode: 'defend', recallCd: 0 }, two: { mode: 'defend', recallCd: 9 }, dead: { mode: 'defend', recallCd: 0 },
    hold: { mode: 'stay', recallCd: 0 }, bond: { mode: 'defend', recallCd: 4 }, frenzy: { mode: 'defend', recallCd: 0 },
    timed: { mode: 'follow', recallCd: 0 },
};

const SOLO_PROPOSALS = {
    s1: { title: 'S1 · WoW pet frame', short: 'A pet frame under the unit frame, right of the action column, and a pet bar under it; the bond meter in the rage arc\'s place round the hero\'s medallion' },
    s2: { title: 'S2 · Pet moons', short: 'Round pet medallions hung under the unit frame\'s box; pet commands are keys on the action column (PetCommand slots); the bond meter round the pet' },
    sg: { title: 'S1 with the global bar', short: 'S1\'s pet frames (without stance chips) and a row of the five global buttons under them: Attack, Defend, Stay, Follow, Recall; the active mode lit, Recall\'s 15 s cooldown on its button. The summons and Feeding Frenzy are keys 1 to 3 of the action column' },
    s3: { title: 'S3 · Bottom-centre pet panel', short: 'Pet frames and the pet bar at the bottom centre (free in a solo run), near the crosshair\'s line of sight; the bond meter as a bar over the pet bar' },
};

// The bond meter round the hero's medallion: the rage arc (GameplaySoloHud: 3.8 out, stroke 3.4, from 85 deg, -165).
function bondArc(bond)
{
    const rx = MEDALLION.rx + 3.8, ry = MEDALLION.ry + 3.8;
    const c = { x: MEDALLION.cx * K, y: MEDALLION.cy * K };
    let svg = `<path d="${arcPath(c.x, c.y, rx * K, ry * K, 85, -165)}" fill="none" stroke="#0a0c0b" stroke-width="${S(5.1)}" stroke-linecap="round"/>`;
    svg += `<path d="${arcPath(c.x, c.y, rx * K, ry * K, 85, -165)}" fill="none" stroke="#2a2416" stroke-width="${S(3.9)}" stroke-linecap="round"/>`;
    if (bond > 0)
    {
        svg += `<path d="${arcPath(c.x, c.y, rx * K, ry * K, 85, -165 * bond)}" fill="none" stroke="${bond >= 1 ? '#ffd76a' : '#d0893a'}" stroke-width="${S(3.4)}" stroke-linecap="round"${bond >= 1 ? ' filter="url(#fGlowArc)"' : ''}/>`;
    }
    const glow = bond >= 1 ? `<defs><filter id="fGlowArc" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>` : '';
    return svgLayer(glow + svg);
}

// A WoW-style pet frame: round medallion overlapping a small box with the name and an HP bar with numbers.
function petFrame(p, x, y, opt = {})
{
    const info = PET_KINDS[p.kind];
    const d = 26, boxX = x + 15, boxW = 118, boxY = y + 4, boxH = 26;
    let html = `<div class="abs plateBox" style="${box(boxX, boxY, boxW, boxH)}"></div>`;
    const ix = boxX + 15, iw = boxW - 15 - 13;
    html += txt(ix, boxY + 6.6, 't-name', 7.4, info.name + (p.kind === 'swarm' ? ' (3)' : ''));
    // HP bar
    html += `<div class="abs" style="${box(ix, boxY + 12.5, iw, 9.5)};background:#060807;box-shadow:inset 0 0 0 1px #3a3020"></div>`;
    if (!p.dead)
    {
        html += `<div class="abs" style="${box(ix + 0.6, boxY + 13.1, (iw - 1.2) * p.hp, 8.3)};background:linear-gradient(180deg, ${HP_COLOUR(p.hp)}, #1d3d22 160%)"></div>`;
        const max = info.max;
        html += txt(ix + iw / 2, boxY + 17.4, 't-num', 6.4, `${Math.round(max * p.hp)} / ${max}`, 'center');
    }
    else
    {
        html += txt(ix + iw / 2, boxY + 17.4, 't-num', 6.2, `summon ready in ${p.cd} s`, 'center', 'color:#cfc6ae');
    }
    if (p.timerMax)
    {
        const tw = iw * p.timer / p.timerMax;
        html += `<div class="abs" style="${box(ix, boxY + boxH - 2.6, iw, 1.6)};background:#1a160c"></div>`;
        html += `<div class="abs" style="${box(ix, boxY + boxH - 2.6, tw, 1.6)};background:#ffd76a;box-shadow:0 0 3px #ffb84a"></div>`;
        html += txt(boxX + boxW - 2.5, boxY + 6.6, 't-num t-gold', 6.4, `${p.timer} s`, 'right');
    }
    if (!p.dead && !opt.noStance)
    {
        html += stanceChip(p.stance, boxX + boxW - 6.5, boxY + 17.3, 9.5);
    }
    html += petMedallion(p, x + d / 2 + 1, y + d / 2 + 4, d, { ringW: 2.2, stance: false, timerText: false, aggroGem: true, frenzy: opt.frenzy });
    return html;
}

function soloScene(prop, stateId, aspect, opt = {})
{
    const W = WIDTHS[aspect], Wu = W / K;
    const st = SOLO_STATES[stateId];
    const touch = !!opt.touch;
    const bg = BG('solo', aspect);
    let html = '';
    const frenzyReady = st.bond >= 1;
    const commandSlots = (stance) => ['attack', stance, 'recall', 'frenzy'];
    const livePets = st.pets.filter((p) => !p.dead);
    const stanceOf = livePets.length ? livePets[0].stance : 'assist';

    if (prop === 's1')
    {
        html += bondArc(st.bond);
        const x0 = touch ? 114 : 64;
        let y = 104;
        st.pets.forEach((p) => { html += petFrame(p, x0, y, { frenzy: frenzyReady && !p.dead && p.kind === 'wolf' }); y += 34; });
        if (!touch)
        {
            // the pet bar: Attack | Assist Hold Passive | Recall | Feeding Frenzy
            const s = 19, gap = 2.2;
            const names = ['attack', null, 'assist', 'hold', 'passive', null, 'recall', null, 'frenzy'];
            let x = x0 + 15;
            const pets = st.pets.filter((p) => !p.dead && p.kind !== 'swarm' && p.kind !== 'lord');
            names.forEach((n) => {
                if (!n)
                {
                    x += 3;
                    return;
                }
                const dots = STANCES[n] ? pets.filter((p) => p.stance === n) : null;
                html += slotSquare(n, x, y + 2, s, { on: dots && dots.length > 0, dots: dots && pets.length > 1 ? dots : null, ready: n === 'frenzy' && frenzyReady, dim: n === 'frenzy' && !frenzyReady });
                x += s + gap;
            });
        }
    }
    else if (prop === 'sg')
    {
        // S1 with the global bar's five buttons: Attack | Defend Stay Follow | Recall; no per-pet stance chips
        const gs = SOLO_GLOBAL[stateId];
        html += bondArc(st.bond);
        const x0 = touch ? 114 : 64;
        let y = 104;
        st.pets.forEach((p) => { html += petFrame(p, x0, y, { frenzy: frenzyReady && !p.dead && p.kind === 'wolf', noStance: true }); y += 34; });
        if (!touch)
        {
            const s = 19, gap = 2.2;
            let x = x0 + 15;
            GLOBAL_BAR.forEach((n) => {
                if (n === '|')
                {
                    x += 3;
                    return;
                }
                html += slotSquare(n, x, y + 2, s, { on: n === gs.mode, cd: n === 'recall' ? gs.recallCd : 0, cdMax: RECALL_COOLDOWN });
                x += s + gap;
            });
            // the summons and Feeding Frenzy are spells and abilities: keys 1 to 3 of the action column
            ['beast', 'fiend', 'frenzy'].forEach((n, i) => {
                html += slotSquare(n, COLUMN.x, COLUMN.y + i * COLUMN.pitch, COLUMN.s, { key: `${i + 1}`, ready: n === 'frenzy' && frenzyReady, dim: n === 'frenzy' && !frenzyReady });
            });
        }
    }
    else if (prop === 's2')
    {
        const d = 21;
        let x = 70;
        st.pets.forEach((p) => {
            html += petMedallion(p, x + d / 2, 86, d, { ringW: 2.1, stanceD: 8.5, bond: p.kind === 'wolf' || p === st.pets[0] ? st.bond : undefined, frenzy: frenzyReady && p === st.pets[0] });
            x += d + 14;
        });
        if (!touch)
        {
            // keys 7, 8, 9 and 0 of the left column hold the pet commands (PetCommand slots); 8 shows the stance
            commandSlots(stanceOf).forEach((n, i) => {
                const k = 6 + i;
                html += slotSquare(n, COLUMN.x, COLUMN.y + k * COLUMN.pitch, COLUMN.s, { key: `${(k + 1) % 10}`, on: STANCES[n] !== undefined, ready: n === 'frenzy' && frenzyReady, dim: n === 'frenzy' && !frenzyReady });
            });
        }
    }
    else if (prop === 's3')
    {
        const fw = 136, gap = 6;
        const n = st.pets.length;
        const total = n * fw + (n - 1) * gap;
        let x = Wu / 2 - total / 2;
        const yFrames = touch ? 480 - 100 - 2 - 40 : 418;
        st.pets.forEach((p) => { html += petFrame(p, x, yFrames, { frenzy: frenzyReady && p === st.pets[0] }); x += fw + gap; });
        if (!touch)
        {
            // bond bar and pet bar under the frames
            const s = 18, g2 = 2.2;
            const names = ['attack', 'assist', 'hold', 'passive', 'recall', 'frenzy'];
            const bw = names.length * s + (names.length - 1) * g2;
            const bx = Wu / 2 - bw / 2, by = 456;
            html += `<div class="abs" style="${box(bx, by - 4.6, bw, 2.6)};background:#0a0c0b;box-shadow:0 0 0 1px #3a3020"></div>`;
            html += `<div class="abs" style="${box(bx, by - 4.6, bw * st.bond, 2.6)};background:${frenzyReady ? '#ffd76a' : '#d0893a'};${frenzyReady ? 'box-shadow:0 0 6px #ffc04a' : ''}"></div>`;
            const pets = st.pets.filter((p) => !p.dead && p.kind !== 'swarm' && p.kind !== 'lord');
            names.forEach((nm, i) => {
                const dots = STANCES[nm] ? pets.filter((p) => p.stance === nm) : null;
                html += slotSquare(nm, bx + i * (s + g2), by, s, { on: dots && dots.length > 0, dots: dots && pets.length > 1 ? dots : null, ready: nm === 'frenzy' && frenzyReady, dim: nm === 'frenzy' && !frenzyReady });
            });
            html += statusPlate(Wu, yFrames - 4, 'Dire Wolf bites Goblin for 14 damage');
        }
    }
    return { bg, html, W };
}

// ------------------------------------------------------------------------------------------------ touch screens

// Touch groups (touch_controls.yml): each scales by min(W / reference width, H / 480) px per unit. Left column
// (bottom left, 24 / -16, 80 x 344, reference 965): bottom to top Turn Mode, Inventory, Inspect, Menu. Right group
// (bottom right, -24 / -16, 220 x 104, reference 1024): Attack (0, 0, 104), Spell (116, 0, 104), Quick Cast
// (100, -10, 56); the context popup at (0, -56) 220 x 42.
function touchGeom(W)
{
    const kl = Math.min(W / 965, H / 480), kr = Math.min(W / 1024, H / 480);
    const left = { k: kl, x: 24 * kl, y: H - 16 * kl - 344 * kl };
    const right = { k: kr, x: W - 24 * kr - 220 * kr, y: H - 16 * kr - 104 * kr };
    return { left, right };
}

const ANDROID_PROPOSALS = {
    t1: { title: 'T1 · Pet button and thumb fan', short: 'A Pet button over Spell: tap sends the pets at the target; hold and slide opens a fan of six commands under the thumb, release to choose (no pause)' },
    t2: { title: 'T2 · Pet button and pet ring', short: 'The same Pet button: tap sends the pets at the target; a long press opens the pet ring in the middle of the paused screen, as the menu ring: the pets\' faces inside, eight commands round them' },
    tb: { title: 'G4 on touch · The compartment as one tap target', short: 'The compartment moves to the bar\'s left end (at its right end it would meet Attack and Spell on a 2:1 phone) and the portraits stay where they are. The whole compartment is one tap target (117 x 92 units): it shows the mode lit and Recall\'s cooldown, and a tap pauses and opens the orders\' ring (Defend, Stay, Follow, Recall). Attack is a tap on the Pet button over Spell, which now always shows the claws' },
    tg: { title: 'T2 with the global orders', short: 'The Pet button over Spell shows the current mode\'s icon; a tap sends all pets at the party\'s target (Attack); a long press pauses and opens the ring: Defend, Stay, Follow and Recall (its cooldown on its button) round all the party\'s pets. No desktop bar on touch' },
    t3: { title: 'T3 · Pet plates on the thumb', short: 'No new button: the selected Summoner\'s pets sit as two plates over Attack and Spell, the pet frame and the control in one; tap cycles the stance, a long press opens T2\'s ring' },
};

function touchLayer(W, opt)
{
    const t = touchGeom(W);
    let html = '';
    const L = t.left, R = t.right;
    // left column: Menu, Inspect, Inventory, Turn Mode
    [['art/options.png', 0], ['art/action_magnifier.png', 88], ['art/action_pouch.png', 176], ['art/action_pause.png', 264]].forEach(([art, oy]) => {
        html += touchButton(art, L.x + 40 * L.k, L.y + (oy + 40) * L.k, 80, L.k, { iconShare: 0.56 });
    });
    // right group
    html += touchButton('art/action_attack.png', R.x + 52 * R.k, R.y + 52 * R.k, 104, R.k, { iconShare: 0.62 });
    html += touchButton('art/action_cast.png', R.x + 168 * R.k, R.y + 52 * R.k, 104, R.k, { iconShare: 0.62 });
    html += touchButton('art/action_quickcast.png', R.x + 128 * R.k, R.y + 18 * R.k, 56, R.k, { iconShare: 0.6 });
    return { html, t };
}

// The composite for touch screens: the HUD-off capture, with the HUD-on capture shown only where the touch HUD
// keeps the desktop's parts (the party frame or the unit frame, the minimap without its command studs, the plate).
function touchBackdrop(kind, aspect)
{
    const W = WIDTHS[aspect], Wu = W / K;
    const on = BG(kind, aspect);
    const piece = (x, y, w, h, round) => `<div class="crop" style="${box(x, y, w, h)};background-image:url(${on});` +
        `background-size:${W}px ${H}px;background-position:${-x * K}px ${-y * K}px;${round ? 'border-radius:50%' : ''}"></div>`;
    const mm = minimapGeom(Wu);
    let html = '';
    if (kind === 'party')
    {
        const g = partyGeom(Wu);
        html += piece(g.x0 - 44, g.y0 - 8, g.width + 88, 112);
    }
    else
    {
        html += piece(0, 0, 232, 92);
    }
    // the minimap without the studs on its right rim: the map's disc, then a brass rim drawn here
    const r = 57.5;
    html += piece(mm.cx - r, mm.cy - r, 2 * r, 2 * r, true);
    html += svgLayer(`<circle cx="${S(mm.cx)}" cy="${S(mm.cy)}" r="${S(r - 0.6)}" fill="none" stroke="#1a140a" stroke-width="${S(2.6)}"/>` +
        `<circle cx="${S(mm.cx)}" cy="${S(mm.cy)}" r="${S(r - 0.6)}" fill="none" stroke="url(#gBrass)" stroke-width="${S(1.6)}"/>`);
    html += piece(Wu - 160, 2, 158, 20);
    if (kind === 'party')
    {
        html += piece(Wu - 60, 144, 58, 30);
    }
    return { bg: BG(`${kind}_hudoff`, aspect), html };
}

// The 2 x 5 touch action bar of a solo run (touch_controls.yml SoloActionBar: 232 x 100 at the bottom centre).
function soloTouchBar(Wu)
{
    const x = Wu / 2 - 116, y = 480 - 2 - 100;
    let html = panel(x, y, 232, 100, 8);
    const names = ['beast', 'fiend', 'mend', null, null, null, null, null, null, null];
    names.forEach((n, i) => {
        const c = i % 5, r = Math.floor(i / 5);
        html += slotSquare(n, x + 8 + c * 44 + 4, y + 8 + r * 44 + 4, 40, { key: `${(i + 1) % 10}` });
    });
    return html;
}

// The pet ring (T2, T3's long press): centred on the dimmed, paused screen as GameplayMenuRing (radius 150, plates
// 78, captions under them; its own units fit 84 % of the shorter side).
function petRing(W, pets, ownerHtml)
{
    const ku = 0.84 * H / (2 * (150 + 39 + 3 + 12 + 4));
    const cx = W / 2, cy = H / 2;
    let html = `<div class="dim"></div>`;
    const entries = ['attack', 'assist', 'hold', 'passive', 'recall', 'mend', 'fiend', 'beast'];
    const live = pets.filter((p) => !p.dead);
    entries.forEach((n, i) => {
        const a = -90 + i * 45;
        const x = cx + Math.cos(a * Math.PI / 180) * 150 * ku, y = cy + Math.sin(a * Math.PI / 180) * 150 * ku;
        const on = STANCES[n] && live.some((p) => p.stance === n);
        html += touchButton(n, x, y, 78, ku, { caption: BUTTON_NAMES[n], gold: on, iconShare: 0.64 });
    });
    // the pets inside: tap a face to choose which pet the commands go to (both chosen here)
    const d = 62 * ku / K;
    pets.forEach((p, i) => {
        const ox = (i - (pets.length - 1) / 2) * 74 * ku;
        html += petMedallion(p, (cx + ox) / K, (cy - 8 * ku) / K, d, { ringW: 4, stanceD: 22 });
        html += `<div class="abs" style="left:${cx + ox - 36 * ku}px;top:${cy - 8 * ku - 36 * ku}px;width:${72 * ku}px;height:${72 * ku}px;border-radius:50%;box-shadow:0 0 0 ${2 * ku}px #f2d27a"></div>`;
    });
    html += `<div class="txt t-cap" style="left:${cx}px;top:${cy + 44 * ku}px;font-size:${11 * ku}px;transform:translate(-50%,-50%)">both pets chosen · tap a face for one</div>`;
    html += touchButton('close', cx, cy + 74 * ku, 40, ku, { iconShare: 0.5 });
    if (ownerHtml)
    {
        html += ownerHtml(cx / K, (cy - 64 * ku) / K);
    }
    return html;
}

// The global orders' ring (T2 updated): the four orders on the diagonals, all the party's pets inside, Close below.
function petRingGlobal(W, pets, mode, recallCd)
{
    const ku = 0.84 * H / (2 * (150 + 39 + 3 + 12 + 4));
    const cx = W / 2, cy = H / 2;
    let html = `<div class="dim"></div>`;
    [['defend', -135], ['stay', -45], ['follow', 45], ['recall', 135]].forEach(([n, a]) => {
        const x = cx + Math.cos(a * Math.PI / 180) * 150 * ku, y = cy + Math.sin(a * Math.PI / 180) * 150 * ku;
        html += touchButton(`art/g4/glyph_${n}.png`, x, y, 78, ku, { caption: BUTTON_NAMES[n], gold: n === mode, active: n === mode, iconShare: 0.64 });
        if (n === 'recall' && recallCd)
        {
            const r = 33 * ku;
            html += `<svg style="left:0;top:0;width:${W}px;height:${H}px"><path d="${wedgePath(x, y, r, recallCd / RECALL_COOLDOWN)}" fill="rgba(0,0,0,0.62)"/></svg>`;
            html += `<div class="txt t-cd" style="left:${x}px;top:${y}px;font-size:${30 * ku}px;transform:translate(-50%,-50%)">${recallCd}</div>`;
        }
    });
    const n = pets.length, step = n > 2 ? 52 : 74, d = (n > 2 ? 44 : 62) * ku / K;
    pets.forEach((p, i) => {
        const ox = (i - (n - 1) / 2) * step * ku;
        html += petMedallion(p, (cx + ox) / K, (cy - 8 * ku) / K, d, { ringW: n > 2 ? 3.2 : 4, stance: false });
    });
    html += `<div class="txt t-cap" style="left:${cx}px;top:${cy + (n > 2 ? 32 : 44) * ku}px;font-size:${11 * ku}px;transform:translate(-50%,-50%)">orders go to all the party's pets</div>`;
    html += touchButton('close', cx, cy + 74 * ku, 40, ku, { iconShare: 0.5 });
    return html;
}

function androidScene(prop, mode, aspect, open)
{
    if (prop === 'tg')
    {
        return androidGlobalScene(mode, aspect, open);
    }
    if (prop === 'tb')
    {
        return androidBuiltinScene(aspect, open);
    }
    const W = WIDTHS[aspect], Wu = W / K;
    const back = touchBackdrop(mode, aspect);
    let html = back.html;
    let pets;
    let ownerHtml = null;
    if (mode === 'party')
    {
        // the party HUD keeps proposal A's medallions (no desktop pet bar: touch has the Pet controls instead); one
        // Grandmaster Summoner with two pets, selected
        const st = PARTY_STATES.gm2;
        const g = partyGeom(Wu);
        const s = g.slot(st.selected);
        st.summoners[st.selected].forEach((p, j) => { html += petMedallion(p, s.x + 79, s.y + 13 + j * 23, 12.4, { ringW: 1.7, ringGap: 0.9, stanceD: 6.6 }); });
        pets = st.summoners[st.selected];
        ownerHtml = (x, y) => backdropCrop(BG('party', aspect), W, s.cx, s.cy - 2, 40, x - 9, y - 9, 18);
    }
    else
    {
        html += soloTouchBar(Wu);
        pets = SOLO_STATES.two.pets;
        if (prop !== 't3')
        {
            // S1's pet frames, right of the Menu button (the touch column reaches the top left)
            let y = 104;
            pets.forEach((p) => { html += petFrame(p, 114, y); y += 34; });
        }
    }
    const layer = touchLayer(W, {});
    html += layer.html;
    const R = layer.t.right;
    const petBtn = { x: R.x + 180 * R.k, y: R.y - 54 * R.k };
    if (prop === 't1' || prop === 't2')
    {
        html += touchButton('pet', petBtn.x, petBtn.y, 80, R.k, { iconShare: 0.66, pressed: open });
        if (prop === 't1' && open)
        {
            // two arcs up and left of the thumb: the stances inside, Recall and the summons outside
            const fan = [['assist', 100, 196], ['hold', 100, 232], ['passive', 100, 268],
                ['recall', 172, 182], ['fiend', 172, 206], ['beast', 172, 230]];
            const at = (r, a) => [petBtn.x + Math.cos(a * Math.PI / 180) * r * R.k, petBtn.y + Math.sin(a * Math.PI / 180) * r * R.k];
            html += `<div class="abs" style="left:${petBtn.x - 215 * R.k}px;top:${petBtn.y - 215 * R.k}px;width:${430 * R.k}px;height:${430 * R.k}px;border-radius:50%;background:radial-gradient(circle, rgba(0,0,0,0.55) 30%, rgba(0,0,0,0.35) 62%, transparent 72%)"></div>`;
            fan.forEach(([n, r, a]) => {
                const [x, y] = at(r, a);
                html += touchButton(n, x, y, 64, R.k, { active: n === 'hold', gold: n === 'hold', iconShare: 0.64 });
            });
            const [fx, fy] = at(100, 232);
            html += `<div class="finger" style="left:${fx - 26 * R.k}px;top:${fy - 6 * R.k}px;width:${52 * R.k}px;height:${52 * R.k}px"></div>`;
            html += `<div class="txt t-cap" style="left:${fx}px;top:${fy - 46 * R.k}px;font-size:${16 * R.k}px;transform:translate(-50%,-50%);color:#f2d27a">Hold</div>`;
            html += `<div class="txt t-cap" style="left:${petBtn.x - 225 * R.k}px;top:${petBtn.y + 4 * R.k}px;font-size:${11 * R.k}px;transform:translate(-100%,-50%);text-align:right">hold Pet, slide to a command,<br>let go to choose</div>`;
        }
        if (prop === 't2' && open)
        {
            html += petRing(W, pets, mode === 'party' ? ownerHtml : null);
        }
    }
    else if (prop === 't3')
    {
        // a plate per pet over Attack and over Spell (104 x 50), the context popup above them
        pets.slice(0, 2).forEach((p, i) => {
            const px0 = R.x + (i ? 116 : 0) * R.k, py0 = R.y - 66 * R.k;
            html += `<div class="panel" style="left:${px0}px;top:${py0}px;width:${104 * R.k}px;height:${52 * R.k}px;--bw:${7 * R.k}px;border-width:${7 * R.k}px"></div>`;
            html += petMedallion(p, (px0 + 30 * R.k) / K, (py0 + 26 * R.k) / K, 30 * R.k / K, { ringW: 3, stance: false });
            const s = STANCES[p.stance];
            html += `<div class="abs" style="left:${px0 + 58 * R.k}px;top:${py0 + 8 * R.k}px;width:${38 * R.k}px;height:${36 * R.k}px;border-radius:${6 * R.k}px;background:radial-gradient(circle at 50% 40%, ${s.colour}, #10140f 80%);box-shadow:0 0 0 ${1.2 * R.k}px #d9bd7c"></div>`;
            html += `<svg viewBox="0 0 64 64" style="left:${px0 + 61 * R.k}px;top:${py0 + 10 * R.k}px;width:${32 * R.k}px;height:${32 * R.k}px">${ICONS[p.stance]}</svg>`;
        });
        if (open)
        {
            html += petRing(W, pets, mode === 'party' ? ownerHtml : null);
        }
    }
    return { bg: back.bg, html, W };
}

// T2 with the global orders: the Pet button shows the mode, a tap is Attack, a long press the ring.
function androidGlobalScene(mode, aspect, open)
{
    const W = WIDTHS[aspect], Wu = W / K;
    const back = touchBackdrop(mode, aspect);
    let html = back.html;
    let pets;
    const gm = mode === 'party' ? PARTY_GLOBAL.three : SOLO_GLOBAL.two;
    if (mode === 'party')
    {
        const st = PARTY_STATES.three;
        html += globalBadges(st, Wu);
        pets = summonerList(st).flatMap((sm) => sm.pets);
    }
    else
    {
        html += soloTouchBar(Wu);
        pets = SOLO_STATES.two.pets;
        let y = 104;
        pets.forEach((p) => { html += petFrame(p, 114, y, { noStance: true }); y += 34; });
    }
    const layer = touchLayer(W, {});
    html += layer.html;
    const R = layer.t.right;
    const bx = R.x + 180 * R.k, by = R.y - 54 * R.k;
    html += touchButton(gm.mode, bx, by, 80, R.k, { iconShare: 0.62, pressed: open });
    // a small claws pip on the rim: a tap sends the pets at the target
    const pip = 26 * R.k, px0 = bx - 40 * R.k * 0.78, py0 = by - 40 * R.k * 0.78;
    html += `<img src="art/touch_normal.png" style="left:${px0 - pip / 2}px;top:${py0 - pip / 2}px;width:${pip}px;height:${pip}px" alt="">`;
    html += `<svg viewBox="0 0 64 64" style="left:${px0 - pip * 0.32}px;top:${py0 - pip * 0.32}px;width:${pip * 0.64}px;height:${pip * 0.64}px">${ICONS.attack}</svg>`;
    if (open)
    {
        html += petRingGlobal(W, pets, gm.mode, gm.recallCd);
    }
    return { bg: back.bg, html, W };
}

// ------------------------------------------------------------------------------------------------ gamepad

function gamepadScene()
{
    const W = 1600;
    let html = `<div class="sheet"></div>`;
    // the pad, drawn from plain shapes as the Keyboard tab's Gamepad layout does
    const pad = `
      <path d="M520 300 C470 300 430 330 410 390 L350 600 C335 660 380 700 430 690 C470 680 500 640 530 600 L560 560 H1040 L1070 600 C1100 640 1130 680 1170 690 C1220 700 1265 660 1250 600 L1190 390 C1170 330 1130 300 1080 300 Z" fill="#1d2420" stroke="#8d7445" stroke-width="3"/>
      <circle cx="560" cy="420" r="48" fill="#0d110f" stroke="#5d4a28" stroke-width="3"/>
      <circle cx="930" cy="510" r="48" fill="#0d110f" stroke="#5d4a28" stroke-width="3"/>
      <g fill="#0d110f" stroke="#f2d27a" stroke-width="3">
        <rect x="650" y="480" width="34" height="34" rx="4"/><rect x="650" y="548" width="34" height="34" rx="4" stroke="#5d4a28"/>
        <rect x="616" y="514" width="34" height="34" rx="4"/><rect x="684" y="514" width="34" height="34" rx="4"/></g>
      <rect x="650" y="514" width="34" height="34" fill="#0d110f"/>
      <g fill="#0d110f" stroke="#5d4a28" stroke-width="3">
        <circle cx="1040" cy="380" r="24"/><circle cx="1090" cy="430" r="24"/><circle cx="990" cy="430" r="24"/><circle cx="1040" cy="480" r="24"/></g>
      <rect x="735" y="400" width="44" height="22" rx="11" fill="#3a2c10" stroke="#f2d27a" stroke-width="3"/>
      <rect x="821" y="400" width="44" height="22" rx="11" fill="#0d110f" stroke="#5d4a28" stroke-width="3"/>
      <path d="M470 290 C480 262 540 252 600 262 L604 292 Z M1130 290 C1120 262 1060 252 1000 262 L996 292 Z" fill="#0d110f" stroke="#5d4a28" stroke-width="3"/>`;
    // leader lines from each callout to its buttons, and the Back button's label
    const leaders = [['M388 455 L408 474 H742 V531 H722', 722, 531, true], ['M388 600 L612 531', 612, 531, true],
        ['M598 722 L667 586', 667, 586, false], ['M1210 332 L1064 400', 1064, 400, false],
        ['M1210 470 L1125 285', 1125, 285, false], ['M1210 490 L962 506', 962, 506, false]];
    const lines = leaders.map(([d, x2, y2, gold]) => `<path d="${d}" stroke="${gold ? '#f2d27a' : '#8d7445'}" stroke-width="2" fill="none"/><circle cx="${x2}" cy="${y2}" r="4" fill="${gold ? '#f2d27a' : '#8d7445'}"/>`).join('');
    const backLabel = `<path d="M757 398 L757 352" stroke="#f2d27a" stroke-width="2"/><text x="757" y="342" text-anchor="middle" font-family="Alegreya" font-size="17" fill="#f2d27a">Back: hold for the second layer</text>`;
    html += `<svg style="left:0;top:0;width:${W}px;height:${H}px" viewBox="0 0 ${W} ${H}">${pad}${lines}${backLabel}</svg>`;
    const callout = (x, y, w, title, lines, gold) => `<div class="note" style="left:${x}px;top:${y}px;width:${w}px;font-size:14px;font-weight:400;line-height:1.4;${gold ? 'border-color:#f2d27a' : ''}"><b style="color:${gold ? '#f2d27a' : '#cfc6ae'}">${title}</b><br>${lines}</div>`;
    html += `<div class="txt t-cap" style="left:800px;top:60px;font-size:30px;transform:translate(-50%,-50%);color:#f2d27a">Gamepad: pet commands on the Back layer</div>`;
    html += `<div class="txt t-cap" style="left:800px;top:100px;font-size:17px;transform:translate(-50%,-50%);color:#cfc6ae">hold Back (the layer button), then press: the second layer of devdocs/GAMEPAD.md</div>`;
    html += callout(120, 360, 250, 'Back + D-pad right', 'tap: <b>Attack</b>, all pets attack the party\'s target<br>hold: <b>Recall</b> (15 s cooldown)<br><i>was Always Run (stays a setting and a rebindable action)</i>', true);
    html += callout(120, 520, 250, 'Back + D-pad left', 'tap: <b>cycle the mode</b>: Defend, Stay, Follow<br>hold: the <b>pet ring</b> (Defend, Stay, Follow, Recall), chosen with the right stick, A to confirm (as the quick item ring)<br><i>was Land (Fly Down held lands, as on touch)</i>', true);
    html += callout(250, 700, 330, 'Back + D-pad up / down', 'Fly Up / Fly Down, unchanged', false);
    html += callout(1210, 300, 300, 'Back + A, B, X, Y', 'quick spells 1-4 (put Summon Beast, Summon Fiend, Mend Ally there)', false);
    html += callout(1210, 440, 300, 'Back + LB / RB, LT / RT, sticks, Start', 'quick load / save, quest book / double speed, gather loot / pass, statistics: unchanged', false);
    html += callout(1210, 600, 300, 'Orders are global', 'one order covers all of the party\'s pets, whoever summoned them: no member to select first', false);
    // a small pet ring (as T2) for the hold
    const ring = (cx, cy, r) => {
        let s = `<circle cx="${cx}" cy="${cy}" r="${r + 30}" fill="rgba(0,0,0,0.55)"/>`;
        ['defend', 'stay', 'follow', 'recall'].forEach((n, i) => {
            const a = (-135 + i * 90) * Math.PI / 180;
            const x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r;
            s += `<image href="art/touch_normal.png" x="${x - 22}" y="${y - 22}" width="44" height="44"/>`;
            s += `<g transform="translate(${x - 14} ${y - 14}) scale(0.4375)">${ICONS[n]}</g>`;
            if (n === 'stay')
            {
                s += `<circle cx="${x}" cy="${y}" r="23" fill="none" stroke="#f2d27a" stroke-width="3"/>`;
            }
        });
        const pa = -45 * Math.PI / 180;
        s += `<line x1="${cx}" y1="${cy}" x2="${cx + Math.cos(pa) * (r - 26)}" y2="${cy + Math.sin(pa) * (r - 26)}" stroke="#f2d27a" stroke-width="3" stroke-linecap="round"/>`;
        s += `<circle cx="${cx}" cy="${cy}" r="9" fill="#f2d27a"/>`;
        return s;
    };
    html += `<svg style="left:0;top:0;width:${W}px;height:${H}px" viewBox="0 0 ${W} ${H}">${ring(800, 760, 70)}</svg>`;
    html += `<div class="txt t-cap" style="left:800px;top:868px;font-size:14px;transform:translate(-50%,-50%);color:#cfc6ae">Back + D-pad left held: the pet ring; the right stick points, A chooses (here Stay)</div>`;
    return { bg: '', html, W };
}

// ------------------------------------------------------------------------------------------------ icon sheet

function iconsScene()
{
    const W = 1600;
    let html = `<div class="sheet"></div>`;
    html += `<div class="txt t-cap" style="left:800px;top:50px;font-size:28px;transform:translate(-50%,-50%);color:#f2d27a">Pet orders, earlier stances and Summoning spells: glyph-free illustrations</div>`;
    const names = ['attack', 'defend', 'stay', 'follow', 'recall', 'beast', 'fiend', 'mend', 'swarm', 'champion', 'frenzy', 'assist', 'hold', 'passive'];
    names.forEach((n, i) => {
        const c = i % 7, r = Math.floor(i / 7);
        const x = 160 + c * 213, y = 200 + r * 250;
        html += `<img src="art/touch_normal.png" style="left:${x - 70}px;top:${y - 70}px;width:140px;height:140px" alt="">`;
        html += `<svg viewBox="0 0 64 64" style="left:${x - 46}px;top:${y - 46}px;width:92px;height:92px">${ICONS[n]}</svg>`;
        html += `<img src="art/hud_stud.png" style="left:${x - 25}px;top:${y + 88}px;width:50px;height:50px" alt="">`;
        html += `<svg viewBox="0 0 64 64" style="left:${x - 14.4}px;top:${y + 98.6}px;width:28.8px;height:28.8px">${ICONS[n]}</svg>`;
        html += `<div class="txt t-cap" style="left:${x}px;top:${y + 160}px;font-size:17px;transform:translate(-50%,-50%)">${BUTTON_NAMES[n]}</div>`;
    });
    Object.entries(MODES).forEach(([k, s], i) => {
        const x = 200 + i * 480, y = 760;
        html += `<div class="abs" style="left:${x - 26}px;top:${y - 26}px;width:52px;height:52px;border-radius:50%;background:radial-gradient(circle at 50% 40%, ${s.colour}, #10140f 78%);box-shadow:0 0 0 2px #d9bd7c, 0 0 0 4px #18120a"></div>`;
        html += `<svg viewBox="0 0 64 64" style="left:${x - 20}px;top:${y - 20}px;width:40px;height:40px">${ICONS[k]}</svg>`;
        html += `<div class="txt t-cap" style="left:${x + 40}px;top:${y - 8}px;font-size:18px;transform:translate(0,-50%)">${s.name} (global mode)</div>`;
        html += `<div class="txt" style="left:${x + 40}px;top:${y + 16}px;font-size:13px;color:#cfc6ae;transform:translate(0,-50%);white-space:normal;width:340px;line-height:1.25">${s.note}</div>`;
    });
    return { bg: '', html, W };
}

// ------------------------------------------------------------------------------------------------ views and page

const VIEWS = {
    party_a: { tab: 'Party A', kind: 'party', prop: 'a' },
    party_b: { tab: 'Party B', kind: 'party', prop: 'b' },
    party_c: { tab: 'Party C', kind: 'party', prop: 'c' },
    solo_s1: { tab: 'Solo S1', kind: 'solo', prop: 's1' },
    solo_s2: { tab: 'Solo S2', kind: 'solo', prop: 's2' },
    solo_s3: { tab: 'Solo S3', kind: 'solo', prop: 's3' },
    touch_t1: { tab: 'Touch T1', kind: 'touch', prop: 't1' },
    touch_t2: { tab: 'Touch T2', kind: 'touch', prop: 't2' },
    touch_t3: { tab: 'Touch T3', kind: 'touch', prop: 't3' },
    global_g1: { tab: 'Global G1', kind: 'global', prop: 'g1' },
    global_g2: { tab: 'Global G2', kind: 'global', prop: 'g2' },
    global_g3: { tab: 'Global G3', kind: 'global', prop: 'g3' },
    solo_sg: { tab: 'Solo global', kind: 'solo', prop: 'sg' },
    touch_tg: { tab: 'Touch global', kind: 'touch', prop: 'tg' },
    global_g4: { tab: 'G4 compass', kind: 'builtin', prop: 'compass' },
    global_g4g: { tab: 'G4 grid', kind: 'builtin', prop: 'grid' },
    touch_tb: { tab: 'Touch G4', kind: 'touch', prop: 'tb' },
    gamepad: { tab: 'Gamepad', kind: 'gamepad' },
    icons: { tab: 'Icons', kind: 'icons' },
};

const params = new URLSearchParams(location.search);
const state = {
    view: VIEWS[params.get('view')] ? params.get('view') : 'party_a',
    state: params.get('state'),
    aspect: params.get('aspect'),
    mode: params.get('mode') || 'party',
    open: params.get('open') === '1',
    zoom: params.get('zoom') === '1',
    exportMode: params.get('export') === '1',
};

function defaults()
{
    const v = VIEWS[state.view];
    if (v.kind === 'party')
    {
        state.state = PARTY_STATES[state.state] ? state.state : 'three';
        state.aspect = ['16x9', '4x3', '21x9'].includes(state.aspect) ? state.aspect : '16x9';
    }
    else if (v.kind === 'global')
    {
        state.state = PARTY_GLOBAL[state.state] ? state.state : 'three';
        state.aspect = ['16x9', '4x3', '21x9'].includes(state.aspect) ? state.aspect : '16x9';
    }
    else if (v.kind === 'builtin')
    {
        state.state = G4_STATES[state.state] ? state.state : 'three';
        state.aspect = ['16x9', '4x3', '21x9'].includes(state.aspect) ? state.aspect : '16x9';
    }
    else if (v.kind === 'solo')
    {
        state.state = SOLO_STATES[state.state] ? state.state : 'two';
        state.aspect = '16x9';
    }
    else if (v.kind === 'touch')
    {
        state.aspect = ['2x1', '20x9'].includes(state.aspect) ? state.aspect : '2x1';
        state.mode = state.mode === 'solo' && v.prop !== 'tb' ? 'solo' : 'party';
    }
    else
    {
        state.aspect = '16x9';
    }
}

function build()
{
    const v = VIEWS[state.view];
    if (v.kind === 'party')
    {
        // no MM9 capture (bg/mm9_*.jpg) could be taken: the MM9 state draws the hireling rail over the MM6 backdrop
        return partyScene(v.prop, state.state, state.aspect, { haveMm9: false });
    }
    if (v.kind === 'global')
    {
        return globalScene(v.prop, state.state, state.aspect);
    }
    if (v.kind === 'builtin')
    {
        return g4Scene(v.prop, state.state, state.aspect);
    }
    if (v.kind === 'solo')
    {
        return soloScene(v.prop, state.state, state.aspect);
    }
    if (v.kind === 'touch')
    {
        return androidScene(v.prop, state.mode, state.aspect, state.open);
    }
    if (v.kind === 'gamepad')
    {
        return gamepadScene();
    }
    return iconsScene();
}

function url(over = {})
{
    const s = Object.assign({}, state, over);
    const q = new URLSearchParams({ view: s.view });
    const v = VIEWS[s.view];
    if (v.kind === 'party' || v.kind === 'solo' || v.kind === 'global' || v.kind === 'builtin')
    {
        q.set('state', s.state);
    }
    if (v.kind === 'party' || v.kind === 'touch' || v.kind === 'global' || v.kind === 'builtin')
    {
        q.set('aspect', s.aspect);
    }
    if (v.kind === 'touch')
    {
        q.set('mode', s.mode);
        q.set('open', s.open ? '1' : '0');
    }
    if (s.zoom && (v.kind === 'party' || v.kind === 'builtin'))
    {
        q.set('zoom', '1');
    }
    if (s.exportMode)
    {
        q.set('export', '1');
    }
    return `?${q}`;
}

function go(over)
{
    if (over.view && over.view !== state.view)
    {
        state.state = null;
        state.aspect = null;
    }
    Object.assign(state, over);
    defaults();
    history.replaceState(null, '', url());
    render();
}

function button(label, on, over)
{
    return `<button class="${on ? 'on' : ''}" data-go='${JSON.stringify(over)}'>${label}</button>`;
}

function renderChrome()
{
    document.getElementById('tabs').innerHTML = Object.entries(VIEWS).map(([id, v]) => button(v.tab, id === state.view, { view: id })).join('');
    const v = VIEWS[state.view];
    let c = '';
    if (v.kind === 'party')
    {
        c += `<div class="group"><span>state</span>${Object.entries(PARTY_STATES).map(([id, s]) => button(id, id === state.state, { state: id })).join('')}</div>`;
        c += `<div class="group"><span>width</span>${['16x9', '4x3', '21x9'].map((a) => button(ASPECT_NAMES[a], a === state.aspect, { aspect: a })).join('')}</div>`;
        c += `<div class="group"><span>zoom</span>${button('2x on the pets', state.zoom, { zoom: !state.zoom })}</div>`;
    }
    else if (v.kind === 'global')
    {
        c += `<div class="group"><span>state</span>${Object.keys(PARTY_GLOBAL).map((id) => button(id, id === state.state, { state: id })).join('')}</div>`;
        c += `<div class="group"><span>width</span>${['16x9', '4x3', '21x9'].map((a) => button(ASPECT_NAMES[a], a === state.aspect, { aspect: a })).join('')}</div>`;
    }
    else if (v.kind === 'builtin')
    {
        c += `<div class="group"><span>state</span>${Object.keys(G4_STATES).map((id) => button(id, id === state.state, { state: id })).join('')}</div>`;
        c += `<div class="group"><span>width</span>${['16x9', '4x3', '21x9'].map((a) => button(ASPECT_NAMES[a], a === state.aspect, { aspect: a })).join('')}</div>`;
        c += `<div class="group"><span>zoom</span>${button('2x on the compartment', state.zoom, { zoom: !state.zoom })}</div>`;
    }
    else if (v.kind === 'solo')
    {
        c += `<div class="group"><span>state</span>${Object.entries(SOLO_STATES).map(([id, s]) => button(id, id === state.state, { state: id })).join('')}</div>`;
    }
    else if (v.kind === 'touch')
    {
        if (v.prop !== 'tb')
        {
            c += `<div class="group"><span>game</span>${['party', 'solo'].map((m) => button(m, m === state.mode, { mode: m })).join('')}</div>`;
        }
        c += `<div class="group"><span>width</span>${['2x1', '20x9'].map((a) => button(ASPECT_NAMES[a], a === state.aspect, { aspect: a })).join('')}</div>`;
        c += `<div class="group"><span>pet controls</span>${button('closed', !state.open, { open: false })}${button(state.view === 'touch_t1' ? 'fan open' : 'ring open', state.open, { open: true })}</div>`;
    }
    document.getElementById('controls').innerHTML = c;
    document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', () => go(JSON.parse(b.dataset.go))));
}

function describe()
{
    const v = VIEWS[state.view];
    if (v.kind === 'party')
    {
        const p = PARTY_PROPOSALS[v.prop];
        return `<h3>${p.title}</h3><p>${p.short}.</p><p><b>State:</b> ${PARTY_STATES[state.state].label}. <b>Width:</b> ${ASPECT_NAMES[state.aspect]}.</p>`;
    }
    if (v.kind === 'global')
    {
        const p = GLOBAL_PROPOSALS[v.prop];
        return `<h3>${p.title}</h3><p>${p.short}. Shown only while the party has a pet.</p><p><b>State:</b> ${PARTY_STATES[state.state].label}. <b>Width:</b> ${ASPECT_NAMES[state.aspect]}.</p>`;
    }
    if (v.kind === 'builtin')
    {
        const p = G4_LAYOUTS[v.prop];
        return `<h3>${p.title}</h3><p>${p.short}.</p><p><b>State:</b> ${G4_STATES[state.state].label}. <b>Width:</b> ${ASPECT_NAMES[state.aspect]}.</p>`;
    }
    if (v.kind === 'solo')
    {
        const p = SOLO_PROPOSALS[v.prop];
        return `<h3>${p.title}</h3><p>${p.short}.</p><p><b>State:</b> ${SOLO_STATES[state.state].label}.</p>`;
    }
    if (v.kind === 'touch')
    {
        const p = ANDROID_PROPOSALS[v.prop];
        return `<h3>${p.title}</h3><p>${p.short}.</p>`;
    }
    return '';
}

function render()
{
    document.body.classList.toggle('export', state.exportMode);
    if (!state.exportMode)
    {
        renderChrome();
        document.getElementById('notes').innerHTML = describe();
    }
    const scene = build();
    const stage = `<div class="stage" id="stage" style="width:${scene.W}px;height:${H}px;${scene.bg ? `background-image:url(${scene.bg})` : ''}">${scene.html}</div>`;
    const wrap = document.getElementById('stageScale');
    const v = VIEWS[state.view];
    if (state.zoom && (v.kind === 'party' || v.kind === 'builtin'))
    {
        const origin = v.kind === 'builtin' ? g4ZoomOrigin(v.prop, state.state, state.aspect) : v.prop === 'c' ? '0% 0%' : '50% 100%';
        wrap.innerHTML = `<div class="zoomBox" style="width:${scene.W}px;height:${H}px">${stage}</div>`;
        wrap.querySelector('.stage').style.transformOrigin = origin;
    }
    else
    {
        wrap.innerHTML = stage;
    }
    fit(scene.W);
}

function fit(W)
{
    const wrap = document.getElementById('stageScale');
    if (state.exportMode)
    {
        wrap.style.transform = '';
        return;
    }
    const avail = Math.max(320, window.innerWidth - 40);
    const s = Math.min(1, avail / W);
    wrap.style.transform = `scale(${s})`;
    wrap.parentElement.style.height = `${H * s + 16}px`;
}

document.body.insertAdjacentHTML('afterbegin', ICON_DEFS);
defaults();
render();
window.addEventListener('resize', () => fit(build().W));
