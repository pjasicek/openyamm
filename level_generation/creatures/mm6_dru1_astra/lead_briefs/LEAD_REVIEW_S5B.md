# Lead review of round 5a (Claude, 2026-12-19) and the order for round 5b: face and chest again

**Accepted, freeze:** arms, elbows, bracers, armlets and the corrected clips. The skin flap at the jaw is gone, the neck shadow is there. Good work.
**Not accepted:** face and chest. The numbers pass, and the user would still draw the same arrows. My ratios were part of the cause: mouth / cheek width and lip / chin cannot see a face that is too short and too round. Open `review/lead_s5/lead_5a.png` (columns: master, v4, 5a, pfem) at full size and look before you read on.

## 1. Face: what I see
- **A muzzle.** Round the lips lies a swollen ring with pads beside the corners that catch the light (5a front and 40°). The lips sit on it like a stuck-on shape with a hard rim, the corners droop, the nose sits right on top. In 06 and in pfem the corners **sink into** the cheek with a small shadow, the lip line is level with a soft
  bow, the skin between nose and lip is a calm hollow, and the lower lip casts a short shadow over a clear groove above the chin.
- **A round, short face.** Pupil line to chin divided by the distance between the pupils, by my reading: 06 1.63, 5a 1.47. The outline in 06 runs from the cheekbone straight down and inwards to a small firm chin; ours bulges out again beside the mouth and ends in a wide bowl. The cheeks have no plane.
- **A hard fold from the nose to the corner** and flat cheeks; in 06 there is a cheekbone with a soft hollow under it.

Do this:
- Rebuild the lower face from the lower lids down instead of pushing the old points further. Take the construction of pfem's mouth, chin and jaw as the model (`assets_source/worlds/mm6/models/mm6_pfem.glb`, our own; the user likes that face): its loops round the lips, lip volume, sunk corners, groove, chin. Then shape it into the woman of 06-08:
  narrower jaw, longer lower face, stern. Nose tip slightly narrower. Eyes, lids and brows stay in size and place.
- Lower face about 8-10 % longer against the pupil distance (target 1.58-1.63), chin lower and narrower, jaw corner visible under the ear at 40°. Neck, torc, hair and look gates follow.
- New triangles there are allowed (ceiling 12,600), the new part gets UVs inside the old head charts' area so that the rest of the head map stays.
- **The paint has to fit the new form.** After you accept the clay yourself you may take **one** Meshy head draw (10 credits, claim and release as before; 20 of 60 are used) from 06-10 on the new head. Use it for the lower face and cheeks only, blended softly into the present map; eyes, brows, forehead and hair stay. Lips muted rose, corners
  slightly darker, no painted highlights, no painted folds. If the draw is worse than the present paint, repair the present paint by hand and say so.
- **Gates**, besides the old ones: pupil-chin / pupil distance 1.58-1.63; face width at the height of the mouth, of the lower lip and half way to the chin, each against the pupil distance within 4 % of 06; corners of the mouth within 1 mm of the height of the lip line's middle; clay under light from above, left, right and front without a
  bright pad beside the corners.

## 2. Chest: what hides it
- **Hair too long.** In 01 and 03 the front locks end well above the fullest point, about a third of the way from torc to belt point. Ours end about 60-70 mm lower by my reading and lie exactly over the bust. Measure it and shorten both locks to the master's length, with the soft points of different length kept. Then repeat the hair contacts and the look gate.
- **The form must show from the front.** In 01 the rows of scales curve over it, the bodice is widest there and draws in to the belt, the skin in the V has a soft hollow in the middle. In 5a the rows run straight across a flat front. Give the rows that curve (move vertices and, where needed, the bodice UVs within their chart), let the bodice draw
  in below the bust, and bring the fullest points forward and a little apart, so that light from above gives a lit upper side and a soft shade under it. Still natural and modest as in 01, carried by the armour, neckline and armholes unchanged in course, nothing more uncovered.
- You may support it in the bodice's base colour and occlusion with at most 12 % darker under the form and 8 % lighter on its upper side, broad and soft, no edge.
- **Gate:** clay front view under the game's light: luma between the upper side and the underside of the form differs by at least 15 % (v4 and 5a beside it, both should fail); outline widths at bust, under it and at the belt within 4 % of 01; side outline as in 5a.

## How to judge
Show `user_view` at 2 m in **two lights**, the sheet's side light and the game's look (the user's picture `review/lead_s5/user_v4.png`: soft, bright, from the front and above). Put 06, new and pfem beside each other at the same size and ask which of them does not belong. Go on until none does. That counts more than any gate here.

Carry everything to LOD1-3 and the shadow meshes. **Deliver** `work/s5b/candidate.glb` and `review/s5b/`: the same sheets as in 5a with the columns master / v4 / 5a / 5b / pfem (faces at least 600 px high), `levels.png`, measurements, contacts, gait, winding; `review/STAGE5_REPORT.md` gets a short "Round 5b" with what is still weak and the credits used.
v4 stays in `export/`, both files. No install, nothing outside this folder. Then stop for my review.
