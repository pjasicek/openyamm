// Glyph-free illustrations for the pet commands, stances and Summoning spells, drawn in the Obsidian style (ivory,
// brass and steel with a soft drop shadow, coloured light for magic). viewBox 0 0 64 64; the gradients and the shadow
// live once in ICON_DEFS, which the page puts in a hidden <svg> so every icon can refer to them.
'use strict';

const ICON_DEFS = `
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
  <linearGradient id="gIvory" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="#fffaf0"/><stop offset="0.45" stop-color="#e6d6aa"/><stop offset="1" stop-color="#9c8350"/>
  </linearGradient>
  <linearGradient id="gBrass" x1="0" y1="0" x2="0.4" y2="1">
    <stop offset="0" stop-color="#ffe7a0"/><stop offset="0.5" stop-color="#c49a4c"/><stop offset="1" stop-color="#6a4c1e"/>
  </linearGradient>
  <linearGradient id="gSteel" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#f4f8fa"/><stop offset="0.5" stop-color="#a9b6bf"/><stop offset="1" stop-color="#55626c"/>
  </linearGradient>
  <linearGradient id="gBlood" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ff8a6a"/><stop offset="1" stop-color="#9c2418"/>
  </linearGradient>
  <linearGradient id="gShield" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#4f7ea6"/><stop offset="1" stop-color="#1c3550"/>
  </linearGradient>
  <radialGradient id="gArcane" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#d9f6ff" stop-opacity="0.95"/><stop offset="0.55" stop-color="#5cc3e8" stop-opacity="0.55"/>
    <stop offset="1" stop-color="#1b5e8a" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="gFire" cx="0.5" cy="0.6" r="0.55">
    <stop offset="0" stop-color="#fff1a8" stop-opacity="0.95"/><stop offset="0.5" stop-color="#f2862c" stop-opacity="0.6"/>
    <stop offset="1" stop-color="#9a2412" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="gMend" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#e9ffd0" stop-opacity="0.95"/><stop offset="0.55" stop-color="#6fcf5c" stop-opacity="0.55"/>
    <stop offset="1" stop-color="#2a7a33" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="gFrenzy" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#ffe08a" stop-opacity="0.9"/><stop offset="0.6" stop-color="#e0542c" stop-opacity="0.45"/>
    <stop offset="1" stop-color="#7a1a10" stop-opacity="0"/>
  </radialGradient>
  <filter id="fShadow" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="1.6" stdDeviation="1.3" flood-color="#000" flood-opacity="0.85"/>
  </filter>
  <filter id="fGlow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="2.2"/>
  </filter>
</defs></svg>`;

// A paw print: main pad and four toes, centred on (cx, cy), s = scale (1 = about 36 units wide).
function pawShape(cx, cy, s, fill = 'url(#gIvory)', extra = '')
{
    const t = (x, y) => `${cx + x * s} ${cy + y * s}`;
    return `<g ${extra}>
      <path d="M${t(0, 2)} C${t(-10, 2)} ${t(-16, 10)} ${t(-14, 15)} C${t(-12, 20)} ${t(-5, 18)} ${t(0, 18)}
               C${t(5, 18)} ${t(12, 20)} ${t(14, 15)} C${t(16, 10)} ${t(10, 2)} ${t(0, 2)} Z" fill="${fill}"/>
      <ellipse cx="${cx - 13 * s}" cy="${cy - 6 * s}" rx="${4.6 * s}" ry="${6.4 * s}" transform="rotate(-24 ${cx - 13 * s} ${cy - 6 * s})" fill="${fill}"/>
      <ellipse cx="${cx - 5 * s}" cy="${cy - 13 * s}" rx="${4.6 * s}" ry="${6.6 * s}" transform="rotate(-8 ${cx - 5 * s} ${cy - 13 * s})" fill="${fill}"/>
      <ellipse cx="${cx + 5 * s}" cy="${cy - 13 * s}" rx="${4.6 * s}" ry="${6.6 * s}" transform="rotate(8 ${cx + 5 * s} ${cy - 13 * s})" fill="${fill}"/>
      <ellipse cx="${cx + 13 * s}" cy="${cy - 6 * s}" rx="${4.6 * s}" ry="${6.4 * s}" transform="rotate(24 ${cx + 13 * s} ${cy - 6 * s})" fill="${fill}"/>
    </g>`;
}

// A claw gash: a tapered curved stroke from (x0, y0) to (x1, y1).
function gash(x0, y0, x1, y1, bend, w)
{
    const mx = (x0 + x1) / 2 + bend, my = (y0 + y1) / 2 - bend;
    return `<path d="M${x0} ${y0} Q${mx} ${my} ${x1} ${y1} Q${mx + w} ${my + w} ${x0 + 1} ${y0 + 1} Z"/>`;
}

// A wolf's head in profile, facing right (the Beast): ears, brow, long muzzle, open jaw, eye of the given colour.
function WOLF_HEAD(dx, dy, eye)
{
    return `<g transform="translate(${dx} ${dy})">
      <path d="M12 47 C12 38 14 31 18 26 L17 12 L25 21 L29 11 L33 22 C39 23 44 26 48 29 L58 33 C59 35 58 37 56 38
               L46 40 L52 44 C46 47 40 47 34 45 C30 47 22 48 12 47 Z" fill="url(#gSteel)"/>
      <path d="M18 26 L17 12 L25 21 Z M29 11 L33 22 L26 22 Z" fill="#5a6670"/>
      <path d="M46 40 L52 44 C47 45.5 42 45.5 37 44 Z" fill="#6a1c14"/>
      <path d="M56 33 C57.5 33.5 58.4 34.6 58 36 L55 35 Z" fill="#1d2024"/>
      <path d="M33 30 L40 31 L35 33.5 Z" fill="${eye}"/>
      <path d="M14 40 C20 38 24 41 30 40 M15 44 C22 42 26 45 32 44" stroke="#55626c" stroke-width="1.4" fill="none"/></g>`;
}

const ICONS = {
    // Pets attack the target: three claw gashes, ivory edged in blood.
    attack: `<g filter="url(#fShadow)">
      <g fill="url(#gBlood)" transform="translate(1.2 1.2)">${gash(50, 8, 14, 50, 4, 5)}${gash(56, 18, 22, 56, 4, 5)}${gash(42, 4, 8, 40, 4, 4)}</g>
      <g fill="url(#gIvory)">${gash(50, 8, 14, 50, 4, 3.6)}${gash(56, 18, 22, 56, 4, 3.6)}${gash(42, 4, 8, 40, 4, 3)}</g></g>`,
    // Assist (the default): a raised sword over a paw, the pet fights beside its master.
    assist: `<g filter="url(#fShadow)">
      <path d="M52 6 L57 11 L31 40 L26 35 Z" fill="url(#gSteel)"/>
      <path d="M22 33 L33 44 L30 47 L19 36 Z" fill="url(#gBrass)"/>
      <path d="M24 41 L18 47 L21 50 L27 44 Z" fill="#5b3b1c"/>
      <circle cx="17" cy="51" r="3" fill="url(#gBrass)"/>
      ${pawShape(42, 44, 0.62)}</g>`,
    // Hold: a planted kite shield, the pet stays where it stands.
    hold: `<g filter="url(#fShadow)">
      <path d="M32 5 L52 12 C52 33 45 46 32 57 C19 46 12 33 12 12 Z" fill="url(#gBrass)"/>
      <path d="M32 10 L47 15.5 C47 32 41.5 42.5 32 51 C22.5 42.5 17 32 17 15.5 Z" fill="url(#gShield)"/>
      ${pawShape(32, 30, 0.5)}
      <path d="M10 58 H54" stroke="url(#gBrass)" stroke-width="3" stroke-linecap="round"/></g>`,
    // Passive: a closed eye, the pet follows and never fights.
    passive: `<g filter="url(#fShadow)" fill="none" stroke="url(#gIvory)" stroke-linecap="round">
      <path d="M8 28 Q32 50 56 28" stroke-width="5"/>
      <path d="M16 37 L12 44 M25 41 L23 49 M39 41 L41 49 M48 37 L52 44" stroke-width="3.4"/>
      <path d="M14 20 Q32 12 50 20" stroke-width="2.4" opacity="0.55"/></g>`,
    // Recall: a hunting horn, the pets come back and drop their targets.
    recall: `<g filter="url(#fShadow)">
      <path d="M9 44 C10 24 30 12 50 15 L53 25 C37 22 24 30 19 47 Z" fill="url(#gBrass)"/>
      <ellipse cx="51.5" cy="20" rx="5" ry="8" transform="rotate(-18 51.5 20)" fill="#3a2a12" stroke="url(#gIvory)" stroke-width="2.4"/>
      <path d="M8 43 L18 47 L16 52 L6 48 Z" fill="url(#gIvory)"/>
      <path d="M21 30 C28 36 36 37 44 34" fill="none" stroke="#5b3b1c" stroke-width="2"/>
      <path d="M30 52 Q40 50 46 44 M34 58 Q46 55 53 47" fill="none" stroke="url(#gIvory)" stroke-width="2.2" stroke-linecap="round" opacity="0.8"/></g>`,
    // Summon Beast: a wolf's head rising from a blue summoning circle.
    beast: `<ellipse cx="32" cy="50" rx="26" ry="9" fill="url(#gArcane)"/>
      <ellipse cx="32" cy="50" rx="22" ry="6.5" fill="none" stroke="#bdeeff" stroke-width="1.6" stroke-dasharray="3 2.5"/>
      <g filter="url(#fShadow)">
      ${WOLF_HEAD(0, 0, '#9cff6a')}</g>`,
    // Summon Fiend: a horned head over a circle of fire.
    fiend: `<ellipse cx="32" cy="50" rx="26" ry="9" fill="url(#gFire)"/>
      <ellipse cx="32" cy="50" rx="22" ry="6.5" fill="none" stroke="#ffd58a" stroke-width="1.6" stroke-dasharray="3 2.5"/>
      <g filter="url(#fShadow)">
      <path d="M20 26 C12 22 10 12 14 6 C16 14 21 18 26 20 Z M44 26 C52 22 54 12 50 6 C48 14 43 18 38 20 Z" fill="url(#gIvory)"/>
      <path d="M32 16 C42 16 47 24 46 33 C45 41 39 47 32 48 C25 47 19 41 18 33 C17 24 22 16 32 16 Z" fill="#9a3a5c"/>
      <path d="M24 31 L29 33 M40 31 L35 33" stroke="#ffe36a" stroke-width="3" stroke-linecap="round"/>
      <path d="M26 40 Q32 44 38 40 L36 43 L34 41 L32 44 L30 41 L28 43 Z" fill="url(#gIvory)"/></g>`,
    // Conjure Swarm: three small paws.
    swarm: `<g filter="url(#fShadow)">${pawShape(20, 24, 0.42)}${pawShape(44, 24, 0.42)}${pawShape(32, 46, 0.42)}</g>`,
    // Greater Summoning: a crowned beast head in a gold circle.
    champion: `<ellipse cx="32" cy="51" rx="26" ry="9" fill="url(#gFire)" opacity="0.8"/>
      <g filter="url(#fShadow)">
      <path d="M18 18 L22 8 L28 15 L32 5 L36 15 L42 8 L46 18 Z" fill="url(#gBrass)"/>
      ${WOLF_HEAD(0, 5, '#ffd34a')}</g>`,
    // Mend Ally: a paw in green healing light.
    mend: `<circle cx="32" cy="34" r="26" fill="url(#gMend)"/>
      <g filter="url(#fShadow)">${pawShape(32, 36, 0.78)}</g>
      <path d="M50 12 l1.6 4.4 4.4 1.6 -4.4 1.6 -1.6 4.4 -1.6 -4.4 -4.4 -1.6 4.4 -1.6 Z M13 46 l1.2 3.2 3.2 1.2 -3.2 1.2 -1.2 3.2 -1.2 -3.2 -3.2 -1.2 3.2 -1.2 Z" fill="#effff0"/>`,
    // Feeding Frenzy: an open fanged maw in a hot aura.
    frenzy: `<circle cx="32" cy="32" r="28" fill="url(#gFrenzy)"/>
      <g filter="url(#fShadow)">
      <path d="M8 26 Q32 4 56 26 Q46 22 32 22 Q18 22 8 26 Z" fill="url(#gSteel)"/>
      <path d="M10 38 Q32 60 54 38 Q44 43 32 43 Q20 43 10 38 Z" fill="url(#gSteel)"/>
      <path d="M12 27 Q32 21 52 27 Q48 34 52 38 Q32 44 12 38 Q16 33 12 27 Z" fill="#7a1410"/>
      <path d="M16 26 L19 33 L22 25 Z M26 24 L28 31 L30 24 Z M34 24 L36 31 L38 24 Z M42 25 L45 33 L48 26 Z
               M17 39 L20 33 L23 40 Z M27 41 L29 35 L31 41 Z M33 41 L35 35 L37 41 Z M41 40 L44 33 L47 39 Z" fill="url(#gIvory)"/></g>`,
    // Dismiss: a paw fading into motes.
    dismiss: `<g filter="url(#fShadow)" opacity="0.9">${pawShape(28, 38, 0.7, 'url(#gIvory)', 'opacity="0.75"')}
      <circle cx="46" cy="18" r="2.6" fill="#e6d6aa"/><circle cx="52" cy="26" r="1.8" fill="#e6d6aa" opacity="0.8"/>
      <circle cx="40" cy="10" r="1.6" fill="#e6d6aa" opacity="0.7"/><circle cx="55" cy="14" r="1.3" fill="#e6d6aa" opacity="0.6"/></g>`,
    // The Pet button on touch screens: a brass paw.
    pet: `<g filter="url(#fShadow)">${pawShape(32, 36, 0.95, 'url(#gBrass)')}</g>`,
    // Close (the ring's middle button): two crossed bars as the menu ring's Close plate draws them.
    // The global orders (CLASSES.md "How the pet behaves"): Defend, the default mode: a round buckler over a paw,
    // the pets guard the party and fight only threats.
    defend: `<g filter="url(#fShadow)">
      <circle cx="32" cy="31" r="24" fill="url(#gBrass)"/>
      <circle cx="32" cy="31" r="19.5" fill="url(#gShield)"/>
      <circle cx="32" cy="31" r="19.5" fill="none" stroke="#0e1c2a" stroke-width="1.2"/>
      ${pawShape(32, 30, 0.58)}
      <circle cx="32" cy="9" r="2" fill="url(#gIvory)"/><circle cx="32" cy="53" r="2" fill="url(#gIvory)"/>
      <circle cx="10" cy="31" r="2" fill="url(#gIvory)"/><circle cx="54" cy="31" r="2" fill="url(#gIvory)"/></g>`,
    // Stay: a paw on a staked ring in the ground, the pets stop where they are.
    stay: `<g filter="url(#fShadow)">
      <ellipse cx="32" cy="50" rx="25" ry="8" fill="none" stroke="url(#gBrass)" stroke-width="3.4"/>
      <path d="M29 36 H35 L33.5 56 L32 59 L30.5 56 Z" fill="url(#gSteel)"/>
      <rect x="26" y="33" width="12" height="4.5" rx="1.5" fill="url(#gBrass)"/>
      ${pawShape(32, 20, 0.6)}</g>`,
    // Follow: a paw on a slack leash running up to its handle, the pets keep to the party and never attack.
    follow: `<g filter="url(#fShadow)">
      <path d="M26 40 C30 26 40 30 44 22 C47 16 46 12 47 10" fill="none" stroke="#3a2a12" stroke-width="5.4" stroke-linecap="round"/>
      <path d="M26 40 C30 26 40 30 44 22 C47 16 46 12 47 10" fill="none" stroke="url(#gBrass)" stroke-width="3.4" stroke-linecap="round"/>
      <ellipse cx="50" cy="9" rx="8" ry="5.5" transform="rotate(-25 50 9)" fill="none" stroke="url(#gBrass)" stroke-width="3.6"/>
      <circle cx="26" cy="41" r="3.2" fill="url(#gIvory)"/>
      ${pawShape(21, 48, 0.5)}</g>`,
    close: `<path d="M18 18 L46 46 M46 18 L18 46" stroke="url(#gIvory)" stroke-width="6" stroke-linecap="round" filter="url(#fShadow)"/>`,
};

// The global pet modes: one for all the party's pets (Attack is a one-shot command, Recall a regroup).
const MODES = {
    defend: { name: 'Defend', colour: '#5f8fc4', note: 'the default: fight threats only, each kind from its own spot' },
    stay: { name: 'Stay', colour: '#c49a4c', note: 'stop where they are and fight the threats that reach them' },
    follow: { name: 'Follow', colour: '#9aa79a', note: 'disengage, follow and never attack, even when hit' },
};

const STANCES = {
    assist: { name: 'Assist', colour: '#e3b64c', note: 'attacks the summoner\'s target, or what attacks either of them' },
    hold: { name: 'Hold', colour: '#6fa3d2', note: 'stays where it stands and fights what reaches it' },
    passive: { name: 'Passive', colour: '#9aa79a', note: 'follows and never fights' },
};

function iconSvg(name, size, extraStyle = '')
{
    return `<svg class="icon" viewBox="0 0 64 64" style="width:${size}px;height:${size}px;${extraStyle}">${ICONS[name]}</svg>`;
}
