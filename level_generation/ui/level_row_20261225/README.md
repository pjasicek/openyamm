# Level row of the character sheet: showing the trainable levels (2026-12-25)

Players missed the trainable level that GH-109 took out of the Level row in v3.30 (Discord, 2026-12-25). Three ways to
bring it back without showing it as the real level: `viewer.html`. The user chose **A** (2026-12-26); it is built in
the game, with the Level popup lines. Captures of the built game: `native/built/`.

- A: `50 / 50 +2`, green after the level. B: `Level +2`, green beside the label. C: `50 / 50 (52)`.
- A, B and C also give the Level popup the "eligible to train up to level N" lines the Experience popup has.
- C does not fit at level 1000: it runs 12 pixels into the label at 1600x900.

`native/` holds the game captures (MAW test parties `mid` and `op` with extra experience), `prepare_plates.py` makes
`assets/` from them, `mock.js` draws the variants, `check_mockups.mjs` checks both pages and writes `captures/`.
