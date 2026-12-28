# Material paint-over for the MM7 skeleton warrior (a dead soldier in battered armour)

Use the built-in image generation tool in edit mode. The attached images of your set are plain renders of a finished game model, in the order front, left, back, right.
The LAST attached image is the original game sprite, enlarged: take from it only the materials, their colours and the mood, never its pose, outline, light or background.
Paint realistic materials over EACH of the four renders and save them next to this brief as `<set>_front.png`, `<set>_left.png`, `<set>_back.png`, `<set>_right.png`
(square, same size and framing as the input, the same plain slate-blue background).

Hard rules for all sets
- Keep the outline, position, scale and every rim, dent, hole, tear, tooth, joint and finger exactly where it is in the render: the images are projected back onto the model. Add no object, no body, no text, no engraving,
  no rivet, no buckle. Do not close openings and do not add parts that are missing (a set shows only some parts of the figure, set apart from each other; that is intended). Where the background shows through a hole, it stays background.
- This is an ALBEDO texture: flat even light. No highlight, no glow spot, no gradient from bright centre to dark sides, no cast shadow. A smooth plain plate has nearly the same brightness everywhere.
- Paint `front` first, then use it as the material reference for the other three, so that colour, grain size and wear match. Marks that lie at the edge of one view go on in the next. Check each result against its render;
  redo an image once if its outline moved or the materials differ.
- Every bit of the object is covered with painted material, right up to its outline. Save the generated picture as it is (only scaled to size); never cut it out and paste it over the render with a mask of your own.
- Each material looks like itself: metal has worn edges, tarnish clouds and a few scratches, bone has grain and cracks, cloth has threads. NEVER one common speckle, splatter or mottling over everything. Large calm areas between the marks.
- The marks are placed with a reason: rust sits in corners, along the foot of the rims and in the dents; wear sits on raised edges; blood sits round wounds and runs down from them.
- Strong, clear contrast: it must still read at a quarter of the size. Dark, grim, old. Not cartoon, not glossy fantasy art.

STEEL: old dull iron-grey armour steel with a faint violet cast (middle tone about #7C767C), large uneven clouds of darker and lighter tarnish (about #5F585C to #908889) with no light spot in the middle of a form, dark smoky brown-grey in the dents
  (about #3A3134). Only a few scratches, each of its own length and direction, some crossing, some curved (never rows of parallel strokes); the raised edges of dents and plates rubbed bright. Brown RUST (about #5E4032, deep #38241C) in a few patches of clear shape: in corners, along the rims, in the bottom of dents, covering about one sixth of the surface. Never blue, never clean chrome.
GOLD (the thick rolled rims): warm dark old gold (about #96702F), the crest of the roll rubbed bright (a line of about #E2BE78), its flanks and the groove beside it brown-black (about #33210F). Small nicks. Never lemon yellow, never orange.
BONE: old ivory bone (about #B3A48C), smooth worn places lighter (about #D9CDB4), lengthwise grain, fine cracks and small pores, brown (about #6B4C38) in hollows, holes and round the joint ends. Never white, never yellow plastic.
DRIED FLESH: brick-red to dark brown-red dried muscle and sinew (about #8A3426, light strands #B05C46, dark #3E1410), stringy fibres along the pull, sticking to the bone in ragged shreds with thin torn edges. Dry, not wet, not glossy.
BLOOD: old dried blood, dark red (about #5C120E), at the edges of a wound a little brighter (about #8E1D14); thin runs downwards that end in a drop. Flat stain, no gloss, no splashes, no spray of dots.

Set `skull`: a gaunt human skull with a dropped jaw, torn dried flesh between cheekbone and jaw
- Skull and jaw: BONE, greyer and darker than fresh bone, brown stains from the helmet line down, cracks at the temple. The two EYE SOCKETS, the nose hole and the inside of the mouth: nearly BLACK (about #0C0706), only their outer rim bone.
- Remains of dry GREY-BROWN skin like old parchment (about #857868, dark #54493E) cling to the bone in thin patches at temples, cheekbones and jaw. Only a FEW narrow red-brown streaks of dried flesh (about #7E3A2C): two or three ragged ones over the brow,
  one or two short ones on each cheekbone and along the jaw. Together at most one tenth of the front of the skull is red; bone and grey-brown skin are what one sees.
- The sheet between cheekbone and jaw, with its holes: dried SINEW, NOT a red muscle. Its middle tone is grey-brown leather (about #75614F), with dark brown gaps between the strands (about #2E221B) and pale bone-coloured tendons (about #A8937A), fibres running from
  cheekbone to jaw, torn, stringy and uneven; between them only four to six THIN dark red strands (about #7A2E24). Seen from two metres it must look brown-grey, never red. Dark at the holes' edges.
- Teeth: stained yellow-brown ivory (about #B59B6C), dark brown at the roots and between them, one or two nearly black.
Set `helmet`: a round steel cap with a thin spike and one thick rolled rim
- Cap, collar and spike: STEEL, rust above the rim and round the foot of the spike, dark in the cut. Rim: GOLD.
Set `cuirass`: a dented steel breast and back plate, open at neck, arms and waist, with thick rolled rims, a long torn gash across the front, a smaller hole, small arrow holes
- Plate: STEEL, a little darker and browner toward the waist, rubbed bright along the edges of the dents, rust along the rims and the seam at the back. All rims: GOLD.
- The torn lips of the gash and of the holes: bright torn metal edge, right behind it a broad ragged border of BLOOD on the plate (two to four fingers wide), with a few runs down from the lower lip. Clean of blood elsewhere.
Set `breeches`: torn cloth breeches of a dead soldier, short on one leg, longer on the other, hanging in rags
- Coarse WOOL-LINEN weave with visible threads, faded BLUE-VIOLET (middle tone about #5A5478, light worn folds #8780A0, dark folds #26223A), frayed threads at every torn edge, a little dirt. The torn hems, a hand's breadth up, are soaked with BLOOD: dark red, soft uneven border into the cloth; two or three smaller stains on the thighs.
  Everything that is not blood stays clearly blue-violet.
Set `ribs`: a rib cage with breastbone, and at each side a shoulder blade with its collar bone (three separate things)
- BONE, browner and darker than on the skull, dark brown between the ribs and at their ends, thin shreds of DRIED FLESH between some ribs and at the breastbone.
Set `spine`: a neck column and a lower spine, set apart
- BONE, brown and dark between the vertebrae, thin dark-red shreds of DRIED FLESH along both sides.
Set `arms`: two bare upper arm bones, each with the bones of the elbow and the top of the forearm, set apart
- BONE with lengthwise grain. The arm on the RIGHT of the front picture: from the shoulder down one long shred of DRIED FLESH along the bone and the whole elbow wrapped in red shreds, bone showing between. The arm on the LEFT of the front picture: darker, browner bone, dark dried shreds at shoulder and elbow only.
Set `legs`: two bare legs of bone: thigh bone, knee with kneecap, two shin bones, set apart
- BONE, light on the shafts, with lengthwise grain and cracks; both KNEES wrapped in DRIED FLESH in ragged strands that run up and down onto the shafts; blood-brown stains on the upper thigh; the lower ends of the shins dark and dirty.
Set `gauntlets`: two steel gauntlets, a flared cuff with a rolled rim and a plated hand, set apart
- STEEL, rust at the rim and the wrist, dark between the fingers and finger plates, bright worn knuckles and finger tips. Rim: GOLD.
Set `boot_r` and set `boot_l`: one steel boot, a tube that ends in a plain foot, with a rolled rim at the top (the other boot looks the same, never a mirror copy in its marks)
- It is ARMOUR of the same STEEL as a battered breastplate, not cloth, leather or rubber: warm grey, slightly brown (middle tone about #7C756D, worn places #B5ADA0, dark hollows #37302A, no violet). A long band rubbed bright and nearly bare runs down the front of the shaft and
  one down the calf, with fine scratches in it; round it darker tarnish clouds. Two or three hammered DENTS on the shaft, each a dark hollow with a thin bright worn edge on one side.
- One thin dark overlap line with a bright worn plate edge across the INSTEP, where the shaft plate lies over the foot plate; a dark narrow SEAM all round, just above the sole; sole edge nearly black.
- RUST: about a dozen separate small round-edged spots of brown (about #5E3A26, core #38241C), of different size (a pea to a coin), scattered over shaft and foot, and a thin line of rust under the rim and at the heel. Soft natural borders. NEVER jagged, branching or
  fractal shapes, never one big patch. Toe cap scratched bright. Rim: GOLD, dirtier.
Set `sword`: a straight sword in two pieces set apart: at one side the bare blade with a shallow fuller, tip up; at the other the hilt: plain cross guard, leather grip, ring pommel
- Blade: bright clean STEEL (about #A9A39A, no violet), fine scratches along it, small nicks in the edge, a little brown at the guard end. BLOOD ON ONE EDGE ONLY, the one that cuts: in `front` that is the edge on the RIGHT, in `back` the edge on the LEFT. There it starts as a few
  small dull smears about a quarter of the way up from the guard end, grows into an irregular stain, now wide, now nearly gone, reaches the fuller at two thirds, and covers the whole width over the last fifth: the TIP is all red on both faces.
  It is a SMEAR left by cutting into flesh, wiped along the blade: soft-edged streaks parallel to the blade, a dry brush drag that thins out so that steel shows through, broken places, a darker crust along the very edge, two or three single drops. NO pointed tongues, NO flames, NO branching,
  no hard cartoon outline. Fresh places deep red (about #8E1A12), dried ones brown-red (about #4E140E). The other edge stays bare bright steel up to the last fifth.
- In `left` one looks straight at the bloody edge: red from a quarter up to the tip, broken near the guard. In `right` one looks at the clean edge: steel, red only at the last fifth.
- Guard: dark warm-grey steel with small brown rust spots. Grip: black-brown leather, wound. Ring: GOLD, dark.
Set `arrows`: two arrows, set apart
- Shaft: grey-brown ash wood with grain. Feathers: dirty WHITE goose feathers with fine barbs, light grey quill, a small brown stain; never coloured.
