# Head turnaround of one creature: five images

The creature is a lizardman villager from an old game. Attached images, in this order: (1) native low-resolution game sprite in five views:
it decides the character; (2) HD body master three-quarter; (3) HD body master front; (4) HD body master left side; (5) HD body master back.
In image 1 the pink and green cloth colours are placeholders: ignore them.

Make five separate square images (1254 x 1254), head and neck only down to the collarbones, the same individual in the same neutral pose, near-orthographic
camera at eye height, even soft studio light without cast shadows or strong highlights, plain flat light grey background (#c8c8c8), no text:

- `front.png` straight from the front, `three_quarter.png` 45 degrees from the front with his nose towards the right of the picture,
  `left.png` exact profile, nose pointing to the LEFT of the picture, `right.png` exact profile with the nose pointing to the RIGHT, `back.png` straight from behind.

The head, the same in all five:
- long, low, blunt reptile head (monitor lizard crossed with a python), broad cheeks, flat skull, rounded snout with two nostrils, a long mouth line that ends below
  and behind the eye, thin scaly lips, a few small teeth showing; two pairs of long ivory fangs hang down from the front of the upper lip (four in all).
- medium-size amber eyes with a vertical slit pupil, set at the sides under a scaly brow ridge. Calm, not angry. Real wet eye with lids, not a glowing spot.
- two big ear fins, one on each side at the back of the skull: a strong curved leading spine sweeping up and backwards, four thinner ribs fanning out of the same root, thin
  tan-grey membrane between them with a scalloped rear edge. They are as long as the skull, as in images 1 and 2.
- dark blue-teal scales: large plates on the top of the skull and along the lips, small round scales on the cheeks, belly-like broad scales down the throat, paler on the throat.
- round the neck a rolled brown woollen scarf in three loose folds, low on the neck. No other clothes, no feather necklace.

Write exactly these files, unresized: level_generation/creatures/mm8_lizardman_peasant_opus/references_head/{front,three_quarter,left,right,back}.png
Make `three_quarter.png` first and give it as an input for the other four, so that all show the same animal. Check that the profiles look the right way.
