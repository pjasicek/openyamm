# Lizardfolk portraits and dolls: requests for the artist

Thanks for the four sets (lizman 1, lizman 2, lizwoman 1, lizwoman 2). They fit the game's male and female dolls
well, and the 56 face frames are in the right order. What is still needed is listed below, for **all four
characters**. Please keep everything else the same as the current renders: camera, lights, canvas size
(faces 2048×2090, poses 2048×1559), position on the canvas, transparent background, and file names
(`face_00NN.png`, `PoseX.png`). We crop the head out of the bust ourselves, so leave the crest and frill fully in
frame, as now.

## 1. Faces: condition frames (required)

These frames show a condition through the skin and face, not only through the head pose. Keep the head pose and
expression the current frame already has, and add:

| Frame | Meaning | What to add |
|---|---|---|
| 08 | poisoned | sickly skin: a pale, yellow-grey or olive cast over the scales (it must read as sick next to the healthy green or tan), dull eyes, slack mouth |
| 09 | diseased | pustules or blotchy lesions across the face and neck scales, tired eyes |
| 11 | unconscious | eyes closed, head tilted, a dark bruise around one eye |
| 12 | petrified | the whole head turned to plain grey stone (scales, crest, frill and eyes); no colour left; eyes closed |
| 37 | hit, minor | a wince (eyes squeezed, mouth tight) and a small bruise or scrape |
| 38 | hit, moderate | head turned away from the blow, a cut with some blood on the snout or cheek |
| 39 | hit, major | battered: several cuts and blood, eyes half closed, mouth open in pain |
| 54 | enraged | red flush across the face, snarl showing teeth, narrowed eyes |

## 2. Faces: dodge frames (required)

Frames 34, 35 and 36 are a dodge played in sequence. In lizman 1 and lizman 2 all three are the same image, and in
lizwoman 1 frames 34 and 36 are the same image.

| Frame | Meaning | Pose |
|---|---|---|
| 34 | dodge, start | head tilted sharply to one side |
| 35 | ducking | head ducked low: about the lower third of the head drops below the usual chin line |
| 36 | almost gone | head ducked so far that only the top of the head and the crest or frill show at the bottom of the face area |

## 3. Faces: stronger expressions (nice to have)

The mouth and eye changes are faint at portrait size (the game shows the head at about 60×80 pixels). If the rig
allows, please push these further: 05 fear (wide eyes, open mouth), 07 manic grin, 13 blink (eyes fully shut),
14 wink, 23 open smile with teeth, 24 "O" mouth, 41 wide smile, 43 eyes squeezed shut (casting a spell),
49 tongue out (disgust), 56 shouting with the mouth wide open.

## 4. Dolls: separate arm renders (optional)

We can cut the arms out of PoseA–D ourselves and it works. The shoulder deforms when the right arm rises, though,
which leaves a seam we would paint over by hand. If your tool can render passes with the body as a holdout (the
body hides the arm where it passes behind, but is not drawn itself), these renders would remove all hand work:

- body alone with both arms hidden from the shoulder down and the tail on, using the PoseB shoulder,
- right arm alone, from the shoulder: PoseA (hanging, open hand) and PoseB (raised fist),
- left forearm alone, from the elbow: PoseA (open), PoseB (relaxed), PoseC (fist).

All on the same canvas and camera as the current pose renders.
