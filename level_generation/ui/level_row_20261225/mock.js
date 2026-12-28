// Draws one variant of the character sheet's Level row over a native 1600x900 capture, with the game's own Lucida.
const IVORY = '#e5dcc7', BONUS = '#85df8b';
const RIGHT = 1034, LABEL_END = 765, LEVEL_Y = 184, EXPERIENCE_Y = 218;

const VARIANTS = {
  a: { name: 'A: +2 after the level', about: 'The real level as today, then the levels you can train, in green. Nothing is added when there is nothing to train.' },
  b: { name: 'B: +2 beside the label', about: 'The same +2, but next to the word Level. The numbers on the right keep their column.' },
  c: { name: 'C: target level in brackets', about: 'Shows the level you can reach, not how many levels. It is wider: at level 1000 it runs into the label.' },
  now: { name: 'v3.30 today', about: 'Only the real level. The green Experience number is the one sign that you can train.' },
  old: { name: 'v3.29 before', about: 'The level you could train to, shown as if you had it. It looks the same as a bonus from a well (issue 109).' },
};
const STATES = {
  two: { name: 'Two levels to train', level: 50, train: 2, bonus: 0, experience: '1373524', plate: 'plate_mid.jpg' },
  none: { name: 'Nothing to train', level: 50, train: 0, bonus: 0, experience: '1225000', plate: 'plate_mid.jpg' },
  well: { name: 'Two to train, +10 from a well', level: 50, train: 2, bonus: 10, experience: '1373524', plate: 'plate_mid.jpg' },
  high: { name: 'Level 1000, fifteen to train', level: 1000, train: 15, bonus: 0, experience: '19993922', plate: 'plate_op.jpg' },
  popup: { name: 'Level popup', popup: true },
};

const font = new FontFace('OyLucida', 'url(assets/lucida.ttf)').load().then(face => { document.fonts.add(face); });
const images = {};
const image = name => images[name] ??= new Promise((resolve, reject) => {
  const picture = new Image();
  picture.onload = () => resolve(picture);
  picture.onerror = () => reject(new Error('missing ' + name));
  picture.src = 'assets/' + name;
});

// The runs of the row: [text, colour] right-aligned, and what stands beside the label.
function levelRow(variant, state) {
  const { level, train, bonus } = state;
  const own = [[String(level + bonus), bonus ? BONUS : IVORY], [` / ${level}`, IVORY]];
  if (variant === 'old') return { runs: bonus || !train ? own : [[String(level + train), BONUS], [` / ${level}`, IVORY]] };
  if (!train || variant === 'now') return { runs: own };
  if (variant === 'a') return { runs: [...own, [` +${train}`, BONUS]] };
  if (variant === 'b') return { runs: own, beside: `+${train}` };
  return { runs: [...own, [` (${level + train})`, BONUS]] };
}

async function drawMock(canvas, variant, stateId) {
  const state = STATES[stateId];
  const plate = await image(state.popup ? (variant === 'now' || variant === 'old' ? 'popup_now.jpg' : 'popup_new.jpg') : state.plate);
  await font;
  const g = canvas.getContext('2d');
  canvas.width = 1600; canvas.height = 900;
  g.drawImage(plate, 0, 0);
  if (state.popup) return { free: null };
  g.font = '33px OyLucida';
  const put = (text, x, y, colour) => {
    g.fillStyle = '#000c'; g.fillText(text, x + 2, y + 2);
    g.fillStyle = colour; g.fillText(text, x, y);
  };
  const { runs, beside } = levelRow(variant, state);
  const total = runs.reduce((sum, [text]) => sum + g.measureText(text).width, 0);
  let x = RIGHT - total;
  let left = LABEL_END;
  if (beside) { put(beside, LABEL_END + 12, LEVEL_Y, BONUS); left += 12 + g.measureText(beside).width; }
  const free = Math.round(x - left);
  for (const [text, colour] of runs) { put(text, x, LEVEL_Y, colour); x += g.measureText(text).width; }
  put(state.experience, RIGHT - g.measureText(state.experience).width, EXPERIENCE_Y, state.train ? BONUS : IVORY);
  return { free };
}
