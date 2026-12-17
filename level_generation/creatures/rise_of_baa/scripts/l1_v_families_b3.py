"""Lane L1, batch 3 (wave 2): the V (variant) families for l1_r_briefs.py. ORCHESTRATOR.md §4.1 lessons: the body
masters are edits of the base masters from the start; a part that would leave the base canvas (bat and manticore
wings) is drawn alone in its own prop masters and placed in 3D by landmarks, not pasted onto the body views. Parts that
stay inside the canvas and replace a base shape (the Fallen Angel's robe and hair, the water spirits' fins and fluke,
the Eye's tentacles) are drawn in place; Claude's outline gate excludes their area. Read from
rise_of_baa/work_l1/b3/<family>.png (2026-12-10).
"""

V_KIND = "kind V, a variant: the base's body and pose with new parts; a NEW PAINT for the body and the parts"

PROP_WINGS_RUN = """- **PROP RUN (after the tier 00 named below passed Claude's gate)**: `{prop}/00_three_quarter.png`, then
  `{prop}/01_front.png` and `{prop}/02_back.png` with the prop 00 as an extra input: the part ALONE, 1536 x 1024
  landscape, no body, as described in "New parts"."""

FAMILIES_V3 = {
    "fallen_angel": dict(
        title="Fallen Angel (656)", world="mm7", stem="mm7_m150", kind_line=V_KIND,
        export="lod_repair_claude/export/mm7_m150.glb", masters="mm7_m150_claude/references_hd",
        masters_note="The export is the LOD repair of the `mm7_m150_claude` mesh (the Corrupted Angel's base too).",
        canvas="1536 x 1024 landscape",
        tiers=[("A", "Fallen Angel (656)", "xm1001", ".")],
        tiers_md="One monster, one sprite set `xm1001`: one master set. The variant adds a long robe over the legs "
                 "(a moving cloth part with bones, ORCHESTRATOR.md §5) and replaces the winged helmet with long "
                 "hair. The base's spread wings keep their outline (Maestro's are folded: the base pose wins). The "
                 "sword is a prop.",
        base_desc="an armoured angel with huge spread lavender-white wings: a gold winged helmet with a crest, a "
                  "dark steel breastplate with gold trim, gold bracers, a green kilt with brown leather straps, steel "
                  "greaves, brown sandals, tanned muscular arms",
        parts="""- **Robe over the legs** (drawn in place): the kilt and the legs become one long WHITE linen robe that falls
  straight from the waist to just above the ankles, a little wider than the legs (one cloth tube, no slit), with a
  thin pale-blue hem line; only the bare feet show below it. In the side views the robe hangs as one piece in front
  of and behind the legs.
- **Head** (drawn in place): no helmet, no crest, no helmet winglets: long straight BLACK hair, parted in the middle,
  falling past the shoulders to the shoulder blades; a strong tanned face, dark eyes, no beard.
- Everything else (arms, wings, torso, the hands) keeps the base outline exactly.""",
        mapping="""- The breastplate and shoulders: the robe's upper part, WHITE linen, sleeveless (bare tanned arms from the
  shoulder), a round neck; on the chest a large royal-BLUE heraldic SHIELD with a white rampant griffin (Maestro).
- The belt: a thin white-grey cord tied at the waist, two cords hanging in front.
- The bracers: bare tanned forearms (no metal).
- The sandals: bare feet.
- The wings: soft WHITE-GREY feathers, darker ash-grey toward the outer flight feathers and tips (no lavender, no
  blue), the same feather layout and outline.""",
    ),
    "blooddrinker": dict(
        title="Blooddrinker (739)", world="mm8", stem="mm8_m468", kind_line=V_KIND,
        export="gait_rollout_20261031/h21/export/mm8_m468.glb", masters="mm8_m468_claude/references_hd",
        masters_note="The export (gait roll-out of 2026-10-31) keeps the mesh built from the `mm8_m468_claude` masters "
                     "(the plain names, not the `_v1` draft).",
        prop="prop_wings",
        tiers=[("A", "Blooddrinker (739)", "xm1217", ".")],
        tiers_md="One monster, one sprite set `xm1217`: one master set for the body and one for the wings alone "
                 "(`prop_wings/`). The bat wings reach far beyond the base canvas, so they are not drawn on the body "
                 "views (ORCHESTRATOR.md §4.1); they get bones on the base rig (§5) and are placed by the shoulder "
                 "landmarks. The base's small shoulder fins are their roots and are painted as wing membrane.",
        base_desc="a pale blue-skinned vampire ghoul: a bald head with pointed ears and fangs, a ragged red-brown "
                  "leather vest, small bat-wing fins on the shoulders, ragged green trousers with a belt, long clawed "
                  "hands and bare clawed feet",
        parts="""- **Bat wings** (NOT drawn on the body views; drawn alone in `prop_wings/`): a pair of large leathery BAT
  wings, each with a long arm bone and four long finger bones fanning out, a thin tan-brown semi-translucent membrane
  between them with a scalloped trailing edge, a small hooked thumb claw at the wrist joint. Spread wide and slightly
  lowered as in Maestro's frames (the span about three times the body's shoulder width), mirror-symmetric, joined by a
  small root plate where they meet the upper back. Prop views: 00 front-right three-quarter, 01 front, 02 back.
- On the body views the base's shoulder fins stay (their outline), painted as the same tan membrane.""",
        extra_runs=PROP_WINGS_RUN.format(prop="prop_wings") + " The tier named: A.",
        mapping="""- Head: a HUMAN man, light skin, short brown hair (painted on the bald scalp, close to the head), a normal
  face, pale with blood at the mouth and chin; the ears painted as skin (no change of outline).
- Skin everywhere: light, natural human skin (no blue); the clawed fingers and toes keep their outline, with BLOOD-RED
  hands up to the wrist.
- The ragged vest: a sleeveless WHITE-cream satin waistcoat with a high stand collar, buttoned down the front, its
  ragged edges painted as a straight hem.
- The trousers: tight glossy BLACK leather trousers with a WHITE stripe down the outer side seam; the belt black.
- Feet: bare.""",
    ),
    "manticore": dict(
        title="Venom, Corrupted and Dread Manticore (802-804)", world="mm7", stem="mm7_m278", kind_line=V_KIND,
        export="mm7_m278_lodrepair_claude/export/mm7_m278.glb", masters="mm7_m278_claude/references_hd",
        masters_note="The export is the LOD repair of the `mm7_m278_claude` mesh (its texpass project holds byte "
                     "copies of 01-04).",
        canvas="1536 x 1024 landscape", prop="prop_wings",
        tiers=[("A", "Venom Manticore (802)", "xm1097", "."), ("B", "Corrupted Manticore (803)", "xm1098", "tier_b"),
               ("C", "Dread Manticore (804)", "xm1099", "tier_c")],
        tiers_md="The three sets differ in pattern (A tan with a red mane and a goblin face; B red with a brown mane and "
                 "a goblin face; C mottled brown with a lion's face and mane): three body master sets on the same "
                 "mesh. The faces are head paint (ORCHESTRATOR.md §5). The wings are one shape in all three sets "
                 "(A tan, B red, C white membrane on red bones): one prop set from tier A, B and C by region mask and "
                 "ramps. Maestro's tier A has a thin tail with a spade tip; the variant keeps the base's scorpion tail "
                 "for all tiers (one mesh), painted as tan flesh on A, a difference from Maestro.",
        base_desc="a lion-bodied manticore: a pale cream-tan lion body, a huge shaggy mane of cream and dark red spiky "
                  "fur around the head and chest, a snarling dog-like face with fangs, a segmented bronze scorpion "
                  "tail curled up over the back, black claws",
        parts="""- **Bat wings** (NOT drawn on the body views; drawn alone in `prop_wings/` from tier A): a pair of
  large leathery bat wings raised high and spread (Maestro's standing pose), each with a long arm bone and three or
  four finger bones, a thin membrane between them, a small claw at the wrist; tier A's colour: golden TAN membrane
  with darker tan-brown bones. Mirror-symmetric, joined by a small root plate where they meet the shoulders. Prop
  views: 00 front-right three-quarter, 01 front, 02 back.
- On the body views nothing is added: the mane and back keep the base outline.""",
        extra_runs=PROP_WINGS_RUN.format(prop="prop_wings") + " The tier named: A.",
        mapping="""All tiers: the body keeps its lion outline, the mane its spiky outline, the tail its segments.

Tier A, Venom Manticore (`xm1097`): the body smooth golden-TAN hide, lighter belly; the mane dark RED shaggy hair; the
face a GOBLIN's: green-tan skin, a broad flat nose, small yellow eyes, a wide grinning mouth with small teeth, pointed
ears (painted on the base's face and ears); the tail tan FLESH with soft segments (no shell sheen); claws RED.

Tier B, Corrupted Manticore (`xm1098`): the body deep RED hide; the mane BROWN shaggy hair; the face a red-skinned
GOBLIN's (as A, in red, a lighter red muzzle); the tail glossy dark BROWN chitin segments with dark RED joints near the
body; claws dark red.

Tier C, Dread Manticore (`xm1099`): the body mottled BROWN fur with darker spots; the mane a thick shaggy brown-grey
LION mane; the face a male LION's (tawny, dark nose, pale whiskers, fangs); the tail dark brown chitin with red-brown
joints; claws dark.""",
    ),
    "water_spirit": dict(
        title="Murky, Abyssal Elemental and Sea Witch (811-813)", world="mm7", stem="mm7_m282", kind_line=V_KIND,
        export="mm7_m282_attack_claude/export/mm7_m282.glb", masters="mm7_m282_claude/references_hd",
        masters_note="The export (attack pass) keeps the mesh built from the `mm7_m282_claude` masters (the gorgon "
                     "retexture shares this base).",
        canvas="1536 x 1024 landscape",
        tiers=[("A", "Murky Elemental (811)", "xm1046", "."), ("B", "Abyssal Elemental (812)", "xm1047", "tier_b"),
               ("C", "Sea Witch (813)", "xm1048", "tier_c")],
        tiers_md="The three sets differ in outfit (A smooth aqua skin, one head crest fin; B marbled deep blue, a "
                 "spiky fin crown and hip fins; C a dark marbled body, a large frilled fin hood and a cloth sash): "
                 "three master sets. The variant cuts the snake hair, the quiver and the tail's rattle, and adds a "
                 "fish FLUKE at the tail tip and each tier's head fins (tiers hide the fins they lack). The body, "
                 "arms and tail curve keep the base outline.",
        base_desc="a gorgon: a woman's upper body with blue-grey skin, a head of green-and-gold snakes for hair, a "
                  "silver scale bra with a gold rim, gold armbands, a long green scaled snake tail with a lavender "
                  "belly ending in a ringed rattle, a quiver on her back",
        parts="""- **No snake hair, no quiver** (drawn in place): the head is a smooth bald fish-like head of the same size,
  a flat nose, a wide lipless mouth, large dark eyes; the quiver is gone (the back is plain skin).
- **Fluke** (drawn in place): the rattle at the tail tip becomes a broad two-lobed FISH TAIL FIN (a fluke as wide as
  the hips), seen edge-on where the tail points at the camera.
- **Head fins per tier** (drawn in place, above and behind the head, inside the canvas): A one tall thin CREST fin
  from the brow over the crown to the nape; B a CROWN of thin spiny fin rays standing up around the head, and a pair
  of spiny HIP fins at the waist; C a large fan-shaped FRILLED fin HOOD rising behind the head, about one and a half
  heads tall.
- Everything else keeps the base outline: arms, hands, torso, the tail's curve.""",
        mapping="""All tiers: one smooth aquatic skin over the whole body and tail, fine fish scales on the tail only; the
bra becomes smooth scaled skin plates in the body colour (no nipples, no garment); the gold armbands are skin; the
fins thin and translucent with darker rays.

Tier A, Murky Elemental (`xm1046`): pale AQUA-turquoise skin, glossy, darker turquoise on the back, a slightly deeper
blue-green fluke; no markings.

Tier B, Abyssal Elemental (`xm1047`): deep BLUE skin marbled with white-violet swirls like stormy water, a glossy
sheen; the fins dark blue with white-violet edges.

Tier C, Sea Witch (`xm1048`): dark NAVY-cyan skin marbled with bright cyan streaks; a glowing VIOLET-purple pattern
down the belly and tail front; a pale silver-white cloth SASH tied round the hips with hanging ends; the fin hood
dark navy with cyan-white rays.""",
    ),
    "eye": dict(
        title="Rotting, Plague and Eye of Baa (763-765)", world="mm9", stem="mm9_eye", kind_line=V_KIND,
        export="lod_repair_claude/export/mm9_eye.glb", masters="mm9_eye_claude/references_hd",
        masters_note="The export is the LOD repair of the `mm9_eye_claude` mesh.",
        tiers=[("A", "Rotting Eye (763)", "xm1013", "."), ("C", "Eye of Baa (765)", "xm1015", "tier_c")],
        tiers_md="The three sets differ in eyestalks (A none, B four, C seven) and colour (A pink flesh, B orange, C "
                 "red-pink with violet and yellow tips): master sets for A (no stalks) and C (the base's six stalks "
                 "kept); B (`xm1014`, Plague Eye) is C's paint with an orange ramp, showing all six stalks (Maestro "
                 "has four), a difference from Maestro. The variant replaces the base's thin spider legs by eight "
                 "thick hanging tentacles on a chain rig (ORCHESTRATOR.md §5); A hides the stalks.",
        base_desc="a floating eye tyrant: a round brown leathery head with a large central eye, a fanged mouth, six "
                  "eyestalks with small eyes, and many thin jointed spider legs with pointed tips hanging below",
        parts="""- **Tentacles** (drawn in place): the thin spider legs become EIGHT thick fleshy TENTACLES hanging from
  under the head (each as thick as the eye at the root, tapering to a blunt curled tip), the outer two on each side
  curving outward and up at the tips, the inner four hanging nearly straight down to about the same length as the base
  legs. Smooth flesh, faint wrinkles, no suckers.
- **Head** (keep the outline): a WRINKLED BRAIN-like dome (deep folds over the top and back), the one central eye and
  the fanged mouth below it.
- **Eyestalks**: tier A NONE (the head is plain where they stood); tier C keeps the base's six stalks and their
  outline, each ending in a small eye.""",
        mapping="""Tier A, Rotting Eye (`xm1013`): pale PINKISH flesh, brain folds a darker pink-brown; the central eye
pale grey with a dark pupil; the mouth dark with yellowed teeth; the tentacles pale pink-flesh.

Tier C, Eye of Baa (`xm1015`): RED-PINK flesh with darker red brain folds; the central eye MAGENTA-violet with a dark
pupil; the eyestalks pink with grey-white eyes; the tentacles red-pink fading to VIOLET at the curls and YELLOW at the
very tips.""",
    ),
}
