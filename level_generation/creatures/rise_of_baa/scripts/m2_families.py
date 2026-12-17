"""Lane M2 (T2R masters, 2026-12-12): the nine beast families that turn from T (hand recolour) into R (Meshy repaint
from Codex masters of Maestro's design). Bases resolved by sha256 (rise_of_baa/work_m2/match_bases.txt); tier
decisions read from rise_of_baa/work_m2/family/<family>.png (Maestro's tiers stacked over the base masters).

Per family: the base (world, stem, the project export equal to the installed GLB, the base masters folder), the
canvas, a description of the base masters, the tiers (letter, monster, Maestro set, folder or None when the tier is a
ramp of tier A), the TIERS.md text, and per mastered tier the mapping of the base's parts to Maestro's design.
"""

FAMILIES = {
    "rat": dict(
        title="Blackfang, Blood and Plague Rat (727-729)", world="mm6", stem="mm6_rat",
        export="mm6_rat_reduce_claude/export/mm6_rat_sprint.glb", masters="mm6_rat_claude/references_hd",
        masters_note="The installed sprint build (`mm6_rat_reduce_claude`) keeps the mesh made from the "
                     "`mm6_rat_claude` masters.",
        canvas="1536 x 1024 landscape",
        base_desc="a hunched giant rat on four legs: coarse dark grey-brown fur on the back, flanks and head, a "
                  "greenish-grey bare face, bare grey-green legs and long clawed toes, big round orange eyes, two "
                  "incisors, round ears with pink insides, a spiked iron collar round the neck, and a long pink "
                  "ringed tail curled forward along the ground",
        tiers=[("A", "Blackfang Rat (727)", "xm1187", "."), ("B", "Blood Rat (728)", "xm1188", None),
               ("C", "Plague Rat (729)", "xm1189", "tier_c")],
        tiers_md="""- **A, Blackfang (`xm1187`)**: masters. Near-black shaggy fur, grey bare legs, pink-mauve tail, small
  yellow-green eyes, long ivory incisors.
- **B, Blood Rat (`xm1188`)**: colour only against A (a lighter charcoal fur, silvery-grey legs, red eyes): ramps on
  A's paint. Its larger ears are shape, which a repaint cannot change: not carried over.
- **C, Plague Rat (`xm1189`)**: masters. It differs in pattern, not only colour: blue-violet fur crossed by crackling
  electric-blue and white lightning veins, small white spikes along the nape and head, a bright blue band round the
  tail root. A ramp on A's paint cannot draw the veins or the spikes, so C is a separate paint on the same mesh
  (CLAUDE_CREATURE_TEXTURES.md: a separate base colour only for a pattern difference).

The T version removed MM6's spiked collar from the mesh (`scripts/remove_collar.py`); every master paints the collar
band and its studs as the neck's fur.""",
        mapping={
            "A": """- The spiked iron collar is NOT on the 3D model any more: paint the collar band and its studs as the
  neck's continuous fur (no iron, no studs, no band).
- Fur (back, flanks, shoulders, top of the head, the neck): NEAR-BLACK coarse shaggy rat fur, charcoal with faint
  dark-grey highlights on the hair tips, slightly greasy.
- Bare skin (face and muzzle, the legs, the belly underside): dark grey to mid-grey hairless skin with a cool silvery
  sheen on the hind legs; the toes and claws long, pale pink-grey with darker claw tips.
- Ears: dark grey outside, dusky PINK inside.
- Eyes: SMALL, dark, with a yellow-green glint (paint the base's big orange eye as a dark socket around a small
  yellow-green eye).
- Teeth: the two incisors long, ivory-yellow, as long as the base's tooth outline allows.
- Tail: long, PINK-MAUVE, finely ringed scaly skin, lighter at the tip.""",
            "C": """- The spiked iron collar is NOT on the 3D model any more: paint the collar band and its studs as the
  neck's continuous fur (no iron, no studs, no band).
- Fur (back, flanks, shoulders, top of the head, the neck): dark BLUE-VIOLET to indigo shaggy fur with a cold sheen,
  crossed all over by thin crackling ELECTRIC lightning veins: bright electric blue with white-hot cores, branching
  like cracks over the back, flanks, neck and head and running down the legs. The veins are paint on the surface
  only: no glow, haze or sparks outside the figure's outline.
- Along the nape and the top of the head: a row of small WHITE bone spikes painted on the fur (inside the outline).
- Bare skin (face, legs, belly): pale blue-grey skin with a silvery sheen, a few lightning veins on it; toes and claws
  pale lilac-grey.
- Ears: blue-grey outside, pink inside. Eyes: small, dark, with a cold blue glint. Incisors long, ivory.
- Tail: long, PALE PINK-LILAC, ringed; a bright electric-BLUE band round the tail root where it leaves the body.""",
        },
    ),
    "bat": dict(
        title="Night, Blood and Plague Bat (760-762)", world="mm6", stem="mm6_bat",
        export="mm6_bat_rework_codex/export/mm6_bat.glb", masters="mm6_bat_claude/references_hd",
        masters_note="The installed rework (`mm6_bat_rework_codex`, 2026-12-03) changed clips, UVs and cook only; the "
                     "mesh is the one made from the `mm6_bat_claude` masters (copies in `mm6_bat_reduce_claude`).",
        canvas="1536 x 1024 landscape",
        base_desc="a giant bat in flight: the wings spread wide with BLUE leathery membranes stretched between dark "
                  "brown finger bones, a stocky grey-brown furred body and chest, big pointed ears with pink insides, "
                  "glowing red eyes, white fangs, small clawed feet",
        tiers=[("A", "Night Bat (760)", "xm1007", "."), ("B", "Blood Bat (761)", "xm1008", None),
               ("C", "Plague Bat (762)", "xm1009", "tier_c")],
        tiers_md="""- **A, Night Bat (`xm1007`)**: masters. Ash-grey membranes, dark brown-black body.
- **B, Blood Bat (`xm1008`)**: colour only against A (red-orange membranes, darker red along the finger bones): ramps
  on A's paint; the membrane's shading becomes the red-to-orange streaks.
- **C, Plague Bat (`xm1009`)**: masters. Pattern differs: pale pink membranes with a network of dark red veins, red
  eyes and mouth. A ramp cannot draw the veins. Its tall ears are shape: not carried over.

The base's cook sidecar (two-sided wings) stays with the build; the masters are unaffected.""",
        mapping={
            "A": """- Wing membranes: smooth ASH-GREY to warm light-grey leather, slightly translucent-looking, with faint darker
  fold lines and soft wrinkles near the finger bones; darker grey where they meet the body. No blue anywhere.
- Arm and finger bones, wing claws: dark grey-brown, the little thumb claws pale.
- Body, chest, head: short dense DARK brown-black fur, a little lighter on the chest.
- Ears: dark grey-brown, dusky pink inside. Face: dark grey, a small dark nose.
- Eyes: dark, small, with a faint dark-red glint (not glowing). Fangs small, white. Feet dark grey, pale claws.""",
            "C": """- Wing membranes: PALE PINK-WHITE thin skin with a fine branching network of thin DARK-RED blood veins
  running from the bones to the edges; a soft rosy flush near the bones and a darker grey band where they meet the
  body. No blue anywhere.
- Arm and finger bones, wing claws: dark grey.
- Body, chest, head: short dark grey-brown fur with a reddish tinge on the chest and belly.
- Ears: grey, pink inside. Face: dark grey, a red-rimmed open mouth with white fangs.
- Eyes: glowing bright RED (paint only, no glow outside the outline). Feet dark grey, pale claws.""",
        },
    ),
    "serpentfly": dict(
        title="Serpentfly, Venom and Plague Serpentfly (724-726)", world="mm9", stem="mm9_dfly",
        export="mm9_dfly_claude/export/mm9_dfly.glb", masters="mm9_dfly_claude/references_hd",
        masters_note="The installed model is the `mm9_dfly_claude` export (the user chose this base on 2026-12-10).",
        canvas="1536 x 1024 landscape",
        base_desc="a flying serpent hanging in an S curve under four dragonfly wings: blue-scaled back, pink-magenta "
                  "belly scutes, a snake head with big glossy black eyes and a pink mouth with small teeth, a "
                  "spike-tipped tail, and four purple-pink wings with dark oval spots",
        tiers=[("A", "Serpentfly (724)", "xm1028", "."), ("B", "Venom Serpentfly (725)", "xm1029", None),
               ("C", "Plague Serpentfly (726)", "xm1030", "tier_c")],
        tiers_md="""- **A, Serpentfly (`xm1028`)**: masters. Leaf-green serpent, pale veined wings.
- **B, Venom Serpentfly (`xm1029`)**: colour only against A (dark crimson body, red head and spines, the same pale
  wings): ramps on A's paint.
- **C, Plague Serpentfly (`xm1030`)**: masters. Pattern differs: the body shades from green at the head to blue and
  violet at the tail (a gradient along the length, not a luminance ramp), and the wings are cyan with a broad dark
  teal band across each. A ramp on A's paint cannot make either.

Maestro's back spines are a part the base lacks: painted as a row of small scale points along the dorsal line, no
new geometry.""",
        mapping={
            "A": """- Scales of the back and sides: LEAF-GREEN to olive-green serpent scales, finely mottled, darker along the
  spine; a row of small pale yellow-green scale points painted along the dorsal line (the spines Maestro draws).
- Belly scutes (the base's pink-magenta belly): pale yellow-green, with darker segment lines.
- Head: green like the back, darker brows; the big round eyes glossy dark green-black; the mouth inside red-pink, the
  teeth ivory.
- Tail spike: dark olive-green, pale tip.
- Wings (all four): clear PALE PINK-WHITE dragonfly membranes with a fine dense network of thin pink-grey veins
  (dragonfly venation), a thin darker leading-edge vein; NO dark spots, no purple.""",
            "C": """- Scales: a GRADIENT along the body: bright green at the head and neck, turning to deep BLUE around the middle
  of the S and to dark VIOLET-purple at the tail end; finely mottled serpent scales throughout.
- Belly scutes: green at the front, blue-green further down, darker segment lines.
- A row of small ORANGE-RED scale points painted along the dorsal line.
- Head: violet-purple with green on the jaw; big eyes glossy black with a violet sheen; mouth pink-red, teeth ivory.
- Tail spike: violet, pale tip.
- Wings (all four): bright CYAN-TURQUOISE membranes with fine dark veins, each crossed by one BROAD DARK TEAL band
  across its middle, pale icy tips; no spots, no purple.""",
        },
    ),
    "griffin": dict(
        title="Corrupted, Razorclaw and Fallen Griffin (784-786)", world="mm7", stem="mm7_m258",
        export="mm7_m258_texpass_claude/export/mm7_m258.glb", masters="mm7_m258_claude/references_hd",
        masters_note="The installed texture pass (`mm7_m258_texpass_claude`) re-used the `mm7_m258_claude` masters "
                     "(byte-identical 01-04).",
        canvas="1536 x 1024 landscape",
        base_desc="a hovering griffin: an eagle front with a TEAL-GREEN feathered head, neck, chest and wing "
                  "coverts, bronze-brown flight feathers, a yellow eagle beak, yellow scaly taloned front legs with "
                  "dark claws, a tawny lion body and hind legs with paw pads, a long lion tail ending in a teal "
                  "feather tuft",
        tiers=[("A", "Corrupted Griffin (784)", "xm1082", "."), ("B", "Razorclaw Griffin (785)", "xm1083", None),
               ("C", "Fallen Griffin (786)", "xm1084", "tier_c")],
        tiers_md="""- **A, Corrupted (`xm1082`)**: masters. Golden-ochre and burnt-orange feathers, tawny lion body.
- **B, Razorclaw (`xm1083`)**: colour only against A (white-grey feathers everywhere A has gold, the same tawny body,
  yellow beak and legs): ramps on A's paint with the feather region.
- **C, Fallen (`xm1084`)**: masters. Pattern differs: a white eagle head over a black chest and black wings whose
  coverts are mottled with white speckles. The speckling is a pattern a ramp cannot draw.""",
        mapping={
            "A": """- Head, neck and chest feathers: rich GOLDEN-OCHRE to orange-brown feathers with darker brown flecks.
- Wing coverts (the base's teal feathers on the wings): golden ochre to orange.
- Flight feathers: deep BURNT ORANGE to rust-brown, darker brown tips and shafts.
- Beak: yellow, dark tip; eye amber. Front legs: yellow scaly skin, dark grey-black talons (as the base).
- Lion body and hind legs: TAWNY red-brown short fur, paw pads dark.
- Tail: tawny; the end tuft dark brown-black (not teal).""",
            "C": """- Head and upper neck: WHITE feathers (a bald-eagle head), soft grey shading.
- Lower neck and chest: BLACK feathers with a faint brown sheen.
- Wing coverts: BLACK feathers mottled with many small WHITE speckles and broken white patches.
- Flight feathers: black-brown with slightly lighter edges.
- Beak: yellow, dark tip; eye amber. Front legs: yellow scaly skin, dark talons.
- Lion body and hind legs: TAWNY red-brown short fur, paw pads dark.
- Tail: tawny; the end tuft black.""",
        },
    ),
    "roc": dict(
        title="Carrion, Corrupted and Fallen Roc (793-795)", world="mm7", stem="mm7_m390",
        export="mm8_m552_texpass_claude/export/mm7_m390.glb", masters="mm8_m552_claude/references_hd",
        masters_note="The MM7 Roc is the MM8 Roc's body (`mm8_m552`) with its own reduction; the texture pass "
                     "(`mm8_m552_texpass_claude`) wrote both and re-used the `mm8_m552_claude` masters "
                     "(byte-identical copies in its `references_hd/`).",
        canvas="1536 x 1024 landscape",
        base_desc="a giant eagle in flight: wings spread, olive-green flight feathers and tail, brown wing coverts, "
                  "back and body, a pale streaked brown head, a yellow hooked beak, yellow feet with dark talons",
        tiers=[("A", "Carrion Roc (793)", "xm1193", "."), ("B", "Corrupted Roc (794)", "xm1194", None),
               ("C", "Fallen Roc (795)", "xm1195", "tier_c")],
        tiers_md="""- **A, Carrion (`xm1193`)**: masters. Earth-brown body and coverts, dark olive-green flight feathers.
- **B, Corrupted (`xm1194`)**: colour only against A (golden-yellow plumage with ochre coverts): ramps on A's paint.
- **C, Fallen (`xm1195`)**: masters. Pattern differs: near-black navy plumage crossed by jagged lightning streaks
  (white, yellow, magenta, cyan). A ramp cannot draw the streaks.""",
        mapping={
            "A": """- Body, back, head and neck: dark EARTH-BROWN feathers with slightly lighter brown edges; the head a little
  lighter brown, no pale streaks.
- Wing coverts: dark brown shading into olive.
- Flight feathers and tail: very dark OLIVE-GREEN to black-green, with lighter olive-green bands on the inner wing
  feathers (a mottled green camouflage), darker tips.
- Beak: yellow-olive, dark tip; eye yellow-green. Feet: bright yellow scaly skin, dark talons.""",
            "C": """- All plumage (body, head, coverts, flight feathers, tail): NEAR-BLACK with a deep NAVY-BLUE sheen, the
  feather edges catching dark blue.
- Over the wings, tail and body: thin jagged electric LIGHTNING streaks in white, pale yellow, magenta-pink and
  cyan, branching across the feathers (paint only: no glow or sparks outside the figure's outline).
- Beak: yellow, dark tip; eye pale yellow. Feet: yellow scaly skin, dark talons.""",
        },
    ),
    "hydra": dict(
        title="Plague, Rotting and Doom Hydra (790-792)", world="mm7", stem="mm7_m266",
        export="mm7_m266_lodrepair_claude/export/mm7_m266.glb", masters="mm7_m266_claude/references_hd",
        masters_note="The installed far-LOD repair of the texture pass keeps the mesh made from the `mm7_m266_claude` "
                     "masters (byte-identical 01-04 in `mm7_m266_texpass_claude`).",
        canvas="1536 x 1024 landscape",
        base_desc="a squat four-legged hydra with five necks and heads (the heads painted blue, near-black, teal and "
                  "rust with ivory horns and frills), a blue-violet scaled body and long tail, large cream spikes "
                  "along the back and tail, grey segmented plates down the front of the necks and the belly, cream "
                  "claws, red open mouths with ivory teeth",
        tiers=[("A", "Plague Hydra (790)", "xm1088", "."), ("B", "Rotting Hydra (791)", "xm1089", None),
               ("C", "Doom Hydra (792)", "xm1090", None)],
        tiers_md="""- **A, Plague (`xm1088`)**: masters. Green body with black tiger stripes, pink-lavender neck and belly
  plates.
- **B, Rotting (`xm1089`)**: colour only against A (a brighter green with the same stripes, cyan neck and belly
  plates): ramps on A's paint with the plate region.
- **C, Doom (`xm1090`)**: colour only against A (rust-brown with the same stripes, cyan plates): ramps. Its dark red
  bat wings and B/C's pale head fins are parts the base lacks: not carried over (as in the T version).

Maestro's A has three heads, ours five: all five are painted alike.""",
        mapping={
            "A": """- Body, legs, tail, the backs and sides of all five necks, all five heads: mottled LEAF-GREEN reptile scales
  with bold BLACK-GREEN TIGER STRIPES across the back, flanks, legs, tail and the backs of the necks; every head the
  same green with darker stripes (no blue, teal, rust or black heads).
- Plates down the front of the necks and along the belly: PINK-LAVENDER (mauve) with soft darker segment lines.
- The back and tail spikes: DARK OLIVE-GREEN (not cream), paler tips.
- Horns and head frills: dark olive-bone. Claws: dark grey.
- Eyes: yellow. Mouths: red inside, ivory teeth.""",
        },
    ),
    "drake": dict(
        title="Plague, Venom and Black Drake (751-753)", world="mm8", stem="mm8_m560",
        export="mm7_m434_rework_codex/export/mm8_m560.glb", masters="mm8_m560_claude/references_hd",
        masters_note="The installed wyvern rework (`mm7_m434_rework_codex`, 2026-12-02) changed the rig and clips and "
                     "kept the mesh made from the `mm8_m560_claude` masters (byte-identical 01-04 in "
                     "`mm8_m560_texpass_claude` and `mm8_m560_reduce_claude`).",
        canvas="1536 x 1024 landscape",
        base_desc="a wyvern in flight: a green finely scaled body, neck and head, a pale yellow-green belly, two legs "
                  "with claws, a long tail with ivory spikes along the back, ORANGE wing membranes with a darker "
                  "honeycomb pattern between green finger bones, ivory claws at the wing joints, red eyes",
        tiers=[("A", "Plague Drake (751)", "xm1226", "."), ("B", "Venom Drake (752)", "xm1227", None),
               ("C", "Black Drake (753)", "xm1228", None)],
        tiers_md="""- **A, Plague (`xm1226`)**: masters. Green body, pale off-white membranes.
- **B, Venom (`xm1227`)**: colour only against A (bright green body, bright green membranes): ramps on A's paint
  with the membrane region.
- **C, Black (`xm1228`)**: colour only against A (dark olive-black body, lavender-violet membranes): ramps. Its horned
  head is shape: not carried over.""",
        mapping={
            "A": """- Body, neck, head, legs, tail and the wing arm and finger bones: mid LEAF-GREEN with a fine mottled scale
  texture, darker green on the back.
- Belly plates and throat: lighter yellow-green with segment lines.
- Wing membranes: PALE OFF-WHITE to light pinkish-grey leather with faint fine veins and soft grey shading near the
  bones; NO honeycomb pattern, no orange.
- Back and tail spikes, claws, wing-joint claws: ivory bone.
- Eyes: dark with a yellow glint. Mouth: dark red inside, ivory teeth.""",
        },
    ),
    "earth_elemental": dict(
        title="Cracked, Blight Terra and Magma Elemental (814-816)", world="mm8", stem="mm8_m504",
        export="gait_rollout_20261031/h15/export/mm8_m504.glb", masters="mm8_m504_claude/references_hd",
        masters_note="The installed gait roll-out export (2026-10-31) keeps the mesh made from the `mm8_m504_claude` "
                     "masters.",
        canvas="1024 x 1536 portrait",
        base_desc="a bulky stone giant standing with arms out: its whole body built of rounded brown stone plates "
                  "with dark cracks between them, huge stone fists, a small blocky head with a heavy brow",
        tiers=[("A", "Cracked Elemental (814)", "xm1037", "."), ("B", "Blight Terra Elemental (815)", "xm1038", None),
               ("C", "Magma Elemental (816)", "xm1039", "tier_c")],
        tiers_md="""- **A, Cracked (`xm1037`)**: masters. Sandy-brown porous, pitted stone.
- **B, Blight Terra (`xm1038`)**: colour only against A (the same pitted stone, dark grey-brown): ramps on A's paint.
- **C, Magma (`xm1039`)**: masters. Pattern differs: black basalt crossed by glowing orange-yellow lava veins. A ramp
  on A's paint cannot place the veins; the build derives C's emission mask from C's paint (the T version used the
  base's crack network).""",
        mapping={
            "A": """- Every stone plate (body, arms, fists, legs, head): weathered SANDY-BROWN to tan stone with a POROUS, PITTED
  surface: many small dark holes and craters like pumice or sponge rock, lighter worn high points, darker brown in
  the hollows. Keep the plates as forms, but the surface is pitted porous stone, not smooth cobbles.
- The cracks between the plates: dark brown, a little deeper than the pits.
- Face: two deep dark eye hollows under the brow, no glow.""",
            "C": """- Every stone plate: matte BLACK to charcoal-grey BASALT, rough and cracked.
- The cracks between the plates, and a network of veins across the larger plates (chest, belly, thighs, upper arms,
  back): glowing molten LAVA, bright yellow-orange at the centre of each vein and deep red-orange at its edges, as in
  Maestro's sheet where roughly a third of the figure is lit by veins.
- Face: black rock, the eye hollows glowing orange.
- The glow is paint only: no haze, light spill or sparks outside the figure's outline; no dark vignette.""",
        },
    ),
    "dragon": dict(
        title="Venom, Frost, Inferno, Rotting, Void and Ashen Dragon (748-750, 754-756)", world="mm7",
        stem="mm7_m182", export="mm7_m182_lodrepair_claude/export/mm7_m182.glb",
        masters="mm7_m182_claude/references_hd_v3",
        masters_note="The installed model is the far-LOD repair of the head texture pass, built on `mm7_m182_claude` "
                     "v3b: the MM6 `cdr1` body and wings with the MM7 head grafted. The v3 whole-dragon masters "
                     "(`references_hd_v3/`, byte-identical 01-04 in `mm7_m182_texpass_claude`) are the masters of "
                     "that installed paint; the older `references_hd/` are v1's.",
        canvas="1536 x 1024 landscape",
        base_desc="a winged dragon: dark green scaled body, neck, legs and long tail, yellow belly plates, yellow "
                  "spines along the back and tail and a crest of spikes round the head, pale green-grey wing "
                  "membranes with a scale pattern between dark green wing bones, ivory claws and wing-tip claws",
        tiers=[("A", "Venom Dragon (748)", "xm1025", "."), ("B", "Frost Dragon (749)", "xm1026", None),
               ("C", "Inferno Dragon (750)", "xm1027", None), ("D", "Rotting Dragon (754)", "xm1431", None),
               ("E", "Void Dragon (755)", "xm1432", None), ("F", "Ashen Dragon (756)", "xm1262", None)],
        tiers_md="""All six sets show one design in six colourings over the same four regions (body with the wing bones,
membranes, belly, spines and head crest): masters for A alone, B-F as ramps on A's paint.

- **A, Venom (`xm1025`)**: masters. Olive-khaki body and membranes, green belly, bright green spines.
- **B, Frost (`xm1026`)**: ramps: sky-blue body and membranes, violet head frill, grey-blue chest.
- **C, Inferno (`xm1027`)**: ramps: red body, violet membranes, olive-yellow belly, orange spines.
- **D, Rotting (`xm1431`)**: ramps: yellow body, pale grey membranes.
- **E, Void (`xm1432`)**: ramps: black-brown body, indigo-violet membranes, olive chest.
- **F, Ashen (`xm1262`)**: ramps: a white body with black back spines. Maestro gives it one white and one black wing;
  that is a left/right split of the membrane region, not a pattern, so it needs no paint of its own: the build can
  split the membrane region by side (or record one membrane colour as a departure, as the T version did). Its longer,
  slimmer body and narrow wings are shape: not carried over.""",
        mapping={
            "A": """- Body, neck, head, legs, tail and the wing arm and finger bones: dull OLIVE-KHAKI (brown-green) with a
  mottled, leathery scale texture, darker olive on the back.
- Wing membranes: the same olive-khaki leather, a little lighter and semi-matte, with faint veins; no scale pattern.
- Belly plates and throat: GREEN with segment lines.
- Back and tail spines and the crest of spikes round the head: BRIGHT GREEN.
- Claws, wing-tip claws, horns: ivory. Eyes: yellow-green. Mouth: dark red inside, ivory teeth.""",
        },
    ),
}
