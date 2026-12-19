# Lead review of stage 1 (Claude, 2026-12-18)

Good, keep: height and proportions, helmet shape with ridge strip and nasal, horns, the arched shoulder plates with their scalloped line, the
standing study (shield in front of the left side, bent elbow, readable axe), sword placement outside the left leg, clean topology. Plates that share the
limb surface are accepted, on the conditions in point 2. The way you scored the heads is accepted.

The numbers pass, but the points below are visible at once in the full-size renders. Fix them as **stage 1b**, then go on to stage 2 in the same round.

## Stage 1b: fixes

1. **Face** (`clay_06`, `clay_07`, `clay_08`). He smirks: the mouth is too wide, a thin black slit with corners that are cut and turned up, under a
   pointed upper lip. Masters 06–08: a level, closed, calm mouth about as wide as the distance between the pupils, with a full lower lip and soft corners
   that end in the cheek. The irises have flat lower edges and corners: make them round, partly under the upper lid, both looking straight ahead. Brows are
   thin drawn arcs: model only the soft brow ridge, the hair comes with the texture. The chin has a point in its outline and a dark pit under the lip: broad,
   square chin with a shallow rounded dimple at most, and a firm jaw. He is a weathered man of about 35–40, not a boy.
   Gate: mouth corners level within 1 mm of the centre line's height; mouth width within 4 % of master 06; iris outline fits a circle within 4 %; no face normal
   jump above 35 degrees except lid edge and lip line; overlays of 06, 07, 08 redone.
2. **Armour looks painted on** (`knee`, `straps`, `sabaton`, `clay_03`). Bracers, thigh plates, knee cops and greaves are flat colour areas on the limb; the
   thigh plate and greave end at the side in a straight line without any edge. Give each plate a real rim: standing 4–6 mm off the mail, a turned
   or bevelled edge with a dark return, also along the side edges. The knee cop stands proud of thigh plate and greave and overlaps them. The bracers flare a
   little towards the elbow. Curve the plates: thigh plate and greave are smooth bulging surfaces with one soft ridge, not faceted boards.
   Gate: in a front, side and back clay without material colours every plate can be told from the mail.
3. **Back of the lower leg** (`clay_02`, `straps`). Master 02 and the sprite's back view have a steel calf plate from below the knee to the ankle, with its
   upper rim pointed like the greave's. Build it. Front greave and calf plate meet at the inside and outside of the leg in a narrow dark gap where
   the straps sit. The side masters' wide strip of mail there is wrong.
4. **Feet** (`sabaton`, `clay_03`). Rubber boots with two ridges. Build sabatons: lower and longer, toe rounded but slimmer with a soft centre ridge, three or four
   overlapping lames that step down towards the toe, an ankle plate, a thin sole (about 8 mm), a separate low heel, and a visible instep.
5. **Torso** (`clay_00`, `clay_01`, `standing`). A blank barrel with one stray crease that looks like a scar, and pointed corners at the belt. Model the tabard as a
   garment: an armhole edge and a neckline edge with thickness lying on the mail; chest, ribs and a real waist under it; cloth gathered at the belt with 8–12
   uneven folds above and below it that fade out over 10–15 cm; two or three long soft diagonal folds from the armholes. Left and right differ. The outline
   above the belt is a soft overhang, not a corner. Remove the stray crease.
6. **Tabard panels** (`clay_02`, `clay_00`). The back panel is a wing with a hard corner at mid thigh. Follow master 02: nearly straight sides from the hips to the
   hem just above the knee, slightly narrower at the bottom. Both panels: long soft folds from the belt and a hem that waves a little; a dark binding line.
7. **Sash and belt** (`clay_03`, `sword`). The sash is a stiff hoop with air behind it. It lies on the cloth (gap ≤ 4 mm), sags lower on his left, has a soft
   rolled section with two or three wrinkles and wraps the scabbard there. The belt needs thickness and a slight curve, too.
8. **Sword** (`sword`, `straps`). The scabbard is a round pipe. Flat lens section, about 45 x 18 mm at the throat, narrowing to the brass chape; round grip with a slight
   swell, a straight guard about 18 cm wide, disc pommel.
9. **Hands** (`open_*`, `fist_*`). Open hand: long flat back without knuckles, flat palm. Add knuckle rises, a hint of the tendons, thumb and little-finger pads, and
   slightly thicker, less tube-like fingers with joints. Closed hand: both handles lie in the fingers and leave a large triangular hole at the thumb. Seat
   the handle in the palm against the thumb web, close the hole, curl the last joints onto the shaft and lay the thumb over index and middle finger.
   Gate: in `fist_knuckles` no background is visible between thumb and index finger above the handle; the shaft touches the palm; 0 penetrations; separation test again.
10. **Mail collar** (`clay_06`, `clay_07`). Two small slits under the jaw: smooth them. The lower edge lies over the tabard with a little thickness and a soft,
    uneven line. Collar and sleeves get two or three soft sags, the sleeve mouth lies over the bracer's upper rim or ends clearly under it.

**Budget** stays 12,000. Rivets, strap buckles and the emblem go to the textures (keep at most the rivet on the nasal); take the rest from the helmet
dome, the horns' inner sides and surfaces nobody sees. Spend it on the face, hands, plate rims and folds.

Re-run Gate S1 and the hands gate, keep the old pictures in `review/before_1b/`, render the same set plus `clay_grey_front`, `clay_grey_side`, `clay_grey_back`
(one grey, no material colours), and compare each with the master at full size. **Write `review/STAGE1B_REPORT.md` as soon as 1b is done and before you
start stage 2.** The lead looks at it while you go on. Before each big step of stage 2 check whether `lead_briefs/LEAD_NOTE_1B.md` exists, and do what it says first.

## Then stage 2 (rig and animation) of `BRIEF.md`, completely

Besides the brief:

- **Knee and elbow.** Plates and mail share one surface, so bend them hard early: knee 100 degrees, elbow 110 degrees. Plates stay rigid (edge lengths within 1 %),
  only mail stretches, no plate edge cuts another plate. If that fails, split the plates off as shells.
- **Shoulder plates** with the axe arm raised beside the helmet (`figcatc0`, `figcatd0`): the plate tilts up and slides, it does not pass through helmet, horn, collar
  or upper arm. Show it from the front, back and above.
- **Shield** against shoulder plate, sword hilt, thigh and tabard in every clip; **axe** against the shield in the whole Attack: the old clip cut through it.
- **Standing** feet about hip width: the A-pose stance is wider than that. Arms and shoulders from behind as well.
- **Strides.** The house measurement counts, not your own: run `claude_shared/postprocess/gait_gate.py --candidate` on a test export.
- **Tabard** over raised thighs in Jog and Sprint, and laid over the thighs in Death and Dead. The sash and sword move with the pelvis; the scabbard lags a little.
- Head look: the engine turns `B_Neck` and `B_Head` by up to 45° yaw and 25° pitch; test 60° and 35°.

Write `review/STAGE2_REPORT.md` and stop. No UVs, no Meshy.
