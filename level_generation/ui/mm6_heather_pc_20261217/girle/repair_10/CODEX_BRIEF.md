# Codex brief: repair slots 10 of MM9 girle

Scope: image generation only, built-in image generation tool. Write only into `level_generation/ui/mm6_heather_pc_20261217/girle/repair_10`. No pixel edits, no builds.

## Inputs (attached in this order)

1. `template.png`: framing target, 1 windows of 118x158 in 156x182 slots, left to right = slots 10
   of an existing game character (not the new one). Copy head size, position, angle and crop (short neck stub, no
   shoulders) from it.
2. `consensus.png`: the wanted look, one row per slot in the same order as input 1, each row showing that slot
   in existing families (pc01, pc05, 7pc08, 7pc07):
   - row 1: slot 10 (paralyzed: eyes opened unnaturally wide in a fixed, unblinking stare straight ahead, the white of the eye showing all around each iris, upper lids raised far above her neutral frame 01, brows slightly raised, lips slightly parted)
3. `../raw_A.png` and 4. `../raw_B.png`: the accepted sheets of the NEW character
   (transparent; view over a solid colour). They are the identity master: same face, hair, horns, ears, beard,
   skin, lighting and rendering. The result must be indistinguishable in identity and style from these sheets.

## Produce

One image with exactly 1 portraits of the new character side by side, left to right in the order above, on a
genuinely transparent RGBA background (alpha 0 outside the heads), with wide transparent gaps between them, no
text or borders, around 1024x1024 or larger:

- slot 10: paralyzed: eyes opened unnaturally wide in a fixed, unblinking stare straight ahead, the white of the eye showing all around each iris, upper lids raised far above her neutral frame 01, brows slightly raised, lips slightly parted, as in row 1 of `consensus.png`, with the head as in input 1's window 1.

The character: a woman in her early twenties: long, thick, tousled wavy hair with flyaway strands, darker brown at the roots and crown turning golden caramel and honey toward the ends, swept back from the forehead, parted slightly on her own right (viewer's left), the fuller mass falling on the viewer's right; a longish oval face with a defined jaw and chin, strong straight dark-brown brows, deep-set warm brown eyes under slightly heavy lids, a strong straight nose, full lips in a deep natural red, light skin with a warm golden tan and a few faint freckles; a calm, serious look; small simple gold drop earrings; no headband, no circlet, no necklace. Keep eye colour, hair colour and every feature exactly as in the identity master.
Hair, horns and ears keep exactly the size, length and shape they have in the identity master: do not shrink
long ears or horns, and do not let hair grow wider than in the master.

## Records

Copy the exact generated file to `raw.png`; write `generation.json` (prompt, inputs with sha256, output sha256,
size, mode, self-check). One corrective regeneration at most; keep a rejected first result as `raw_rejected.png`.
Transparency can look brown or grey in a preview: check the alpha channel before rejecting for background.
