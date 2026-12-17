"""Lane L1, batch 3 (wave 2): the R (retexture) families for l1_r_briefs.py. Bases resolved by sha256
(rise_of_baa/work_l1/match_batch3.txt, 2026-12-10); tier outfits read from rise_of_baa/work_l1/b3/<family>.png
(Maestro's five views per tier over the base masters, l1_batch3_sheets.sh). Coordinator answers (2026-12-10): the plate
woman's tier B keeps a helmet (a retexture cannot remove the great helm); the outlaw's tiers A and B keep the base's
cloak, painted plain and dark as a travel cloak.
"""

ALLOWED_PART_NOTE = ("not drawn: it lies outside the base outline and would be a separate part (the outline stays "
                     "the base's)")

FAMILIES_B3 = {
    "plate_woman": dict(
        title="Veteran, Zealot and Executioner of Baa (718-719, 723)", world="mm7", stem="mm7_m230",
        export="gait_rollout_20261031/h07/export/mm7_m230.glb", masters="mm7_m230_claude/references_hd",
        masters_note="The export (gait roll-out of 2026-10-31) keeps the mesh built from the `mm7_m230_claude` "
                     "masters.",
        tiers=[("A", "Veteran of Baa (718)", "xm1055", "."), ("B", "Zealot of Baa (719)", "xm1056", "tier_b"),
               ("C", "Executioner of Baa (723)", "xm1057", "tier_c")],
        tiers_md="The three sets differ in outfit (A silver scale armour and an open helmet; B blue scale armour and "
                 "no helmet; C silver-and-gold plate with a closed helmet): three master sets, separate paints on the "
                 "same mesh. The base is a man in a closed great helm: the helm and its plume are mesh, so every tier "
                 "keeps a helmet (coordinator, 2026-12-10). Tier B's bare head with long dark hair cannot be painted "
                 "on it: B gets an open-faced helmet in Maestro's tier-B blue steel, a difference from Maestro. A's "
                 "and B's faces are painted in the helm's face opening; C's helm stays closed. The plume becomes a "
                 "horsehair crest in the tier's colours. The swords and C's spiked pauldron tips are not drawn.",
        base_desc="a knight in full steel plate with gold trim: a closed steel great helm with a tall green-and-white "
                  "plume, steel pauldrons and arms, a white tabard with green quarters and a red-flower and green-leaf "
                  "pattern hanging to the knees in front and behind, a brown belt, gold knee cops, steel sabatons",
        mapping="""All tiers: a WOMAN under the armour (slimmer face where the face shows); the outline stays the base's
(helm, plume, pauldrons, tabard panels, legs). The plume becomes a long horsehair crest (A white-silver, B dark blue,
C black). The tabard panels become armoured skirt panels (tassets) of the tier's armour, front and back.

Tier A, Veteran (`xm1055`): the great helm painted as a polished STEEL open-faced helmet: the face plate area shows
her face (fair skin, calm, pale blue eyes) framed by steel cheek guards, a strand of BLOND hair painted at the
temples; the chest and arms SILVER chain-scale armour (small overlapping silver scales) with polished steel plate
edges; the pauldrons polished steel; the tabard panels silver scale tassets with steel rims; the legs dark grey-black
leather with polished steel knee cops and greaves; sabatons steel; gauntlets steel.

Tier B, Zealot (`xm1056`): the great helm painted as an open-faced helmet of BLUE steel (Maestro's tier-B metallic
blue): her face (light olive skin, dark eyes) framed by the cheek guards, DARK brown hair at the temples; the whole
body BLUE metallic scale armour (overlapping blue scales, a sheen), darker blue plate edges; dark navy leather gloves;
the tabard panels blue scale tassets; legs blue scale; feet brown leather boots.

Tier C, Executioner (`xm1057`): the great helm a CLOSED polished silver helm with a gold-trimmed visor slit; the chest
a polished silver breastplate with GOLD trim and gold curved accents; the pauldrons silver with gold edges (their
spike tips are not drawn); the arms silver plate with bronze-brown leather under-sleeves; the tabard panels white-
silver CHAINMAIL skirt panels with silver plate rims; the knee cops GOLD; legs silver plate; sabatons silver.""",
    ),
    "corrupted_elf": dict(
        title="Corrupted Elf, Marksman and Sharpshooter (709-711)", world="mm7", stem="mm7_m154",
        export="lod_repair_claude/export/mm7_m154.glb", masters="mm7_m154_claude/references_hd",
        masters_note="The export is the LOD repair of the `mm7_m154_claude` mesh (the Crossbowman's base too).",
        tiers=[("A", "Corrupted Elf (709)", "xm1049", "."), ("B", "Corrupted Marksman (710)", "xm1050", "tier_b"),
               ("C", "Corrupted Sharpshooter (711)", "xm1051", "tier_c")],
        tiers_md="The three sets differ in outfit (A green tunic and bare head; B a crimson hood, breastplate and mail; "
                 "C a dark green hood and leather coat): three master sets on the same mesh. The pointed ears belong "
                 "to the head set (ORCHESTRATOR.md §5). C's ankle-long cloak lies outside the base outline: a separate "
                 "part, not drawn. The bows are props; the quiver on the back stays (it is mesh).",
        base_desc="a dark-skinned archer: a steel helmet with two small horns over a mail coif, a gold gorget, steel "
                  "pauldrons, mail sleeves, a green tunic with a white tree emblem, a brown leather strap across the "
                  "chest, a belt, gold gauntlets, tall tan leather boots, a quiver of arrows on the back",
        mapping="""All tiers: an ELF with fair skin and a narrow face; the quiver on the back stays a brown leather
quiver with arrows; the chest strap brown leather. The helmet's two small horns are painted in the colour of what
covers the head (hair or hood), not as horns.

Tier A, Corrupted Elf (`xm1049`): NO helmet: the helmet and coif become his BLOND hair, combed back and tied, down to
the neck; the gorget and pauldrons a dark BROWN leather shoulder mantle with a yellow trim line; the tunic GREEN with a
bright yellow trim at the sleeve ends and hem, a brown belt with a square buckle; the mail sleeves short green sleeves
to mid upper arm, then bare skin; the gauntlets long RED-BROWN leather gloves to the elbow; legs red-brown leggings;
boots brown leather.

Tier B, Corrupted Marksman (`xm1050`): the helmet and coif a CRIMSON hood with a gold paisley pattern; the gorget and
pauldrons polished STEEL with the hood's crimson short cape over the shoulders behind; the tunic a polished steel
breastplate over a grey CHAINMAIL tunic with a pale green hem trim; the sleeves short grey mail, then bare arms;
gauntlets brown leather gloves; legs WHITE; small blue knee pads; boots tan leather with gold trim.

Tier C, Corrupted Sharpshooter (`xm1051`): the helmet and coif a DARK GREEN hood (his face shadowed under it); the
gorget and pauldrons the dark green cloak's shoulders; the tunic a dark red-brown LEATHER long coat with buckles down
the front; sleeves dark brown leather; gauntlets black gloves; legs dark green; boots dark brown.""",
    ),
    "druid": dict(
        title="Corrupted, Blighted and Fallen Druid (712-714)", world="mm7", stem="mm7_m218",
        export="mm7_m218_lodrepair_claude/export/mm7_m218.glb", masters="mm7_m218_claude/references_hd",
        masters_note="The export is the LOD repair of the `mm7_m218_claude` mesh (its texpass project holds byte "
                     "copies of 01-04).",
        tiers=[("A", "Corrupted Druid (712)", "xm1052", "."), ("B", "Blighted Druid (713)", "xm1053", "tier_b"),
               ("C", "Fallen Druid (714)", "xm1054", "tier_c")],
        tiers_md="The three sets differ in pattern and outfit (A gold body paint and a green loincloth; B green "
                 "camouflage paint and a leather kilt; C an antler mask, leather vest and shorts): three master sets "
                 "on the same mesh. C's large antlers lie outside the base's leaf sprigs: a separate part, not drawn "
                 "(the sprigs are painted as antler bases). The spears are props; the staff on the back stays (mesh).",
        base_desc="a lean elf druid: long dark hair in a ponytail with leaf sprigs on the head, pointed ears, a bare "
                  "muscular body covered in green vine tattoos, leather bracers, a belt with a red jewel, a short blue "
                  "loincloth, a wooden staff across the back, bare feet",
        mapping="""All tiers: tanned skin; NO vine tattoos (the vines become plain skin or the tier's paint); bare feet;
the staff on the back stays plain wood.

Tier A, Corrupted Druid (`xm1052`): the leaf sprigs a bushy crown of GREEN leaves; dark brown hair; a green
face-paint band across the eyes; yellow-gold mottled body-paint patches on the shoulders, elbows and knees, faint blue
tattoo lines on the chest; the bracers gold-yellow paint bands; the belt a thin cord; the loincloth a long GREEN cloth
loincloth panel front and back.

Tier B, Blighted Druid (`xm1053`): the sprigs a green leaf crown; a green face-paint band; the whole TORSO bright
green camouflage body paint (leaf-like blotches) to the waist; the arms tanned with gold-green paint at the elbows; the
loincloth a brown LEATHER kilt with hanging strips; dark green-brown leg wraps on the shins.

Tier C, Fallen Druid (`xm1054`): the sprigs short dark brown ANTLER bases; the face under a dark brown leather MASK,
RED hair and ponytail; the torso an open brown leather VEST; the arms tanned with dark tattoos; the bracers dark
leather; the loincloth brown leather SHORTS to mid thigh; dark leg wraps on the shins.""",
    ),
    "dwarf": dict(
        title="Dwarf Brute, Raider and Warleader (715-717)", world="mm7", stem="mm7_m190",
        export="mm7_m190_rework_codex/export/mm7_m190.glb", masters="mm7_m190_claude/references_hd",
        masters_note="The installed rework (`mm7_m190_rework_codex`) keeps the original MM7 geometry built from the "
                     "`mm7_m190_claude` masters (its README).",
        tiers=[("A", "Dwarf Brute (715)", "xm1031", "."), ("B", "Dwarf Raider (716)", "xm1032", "tier_b"),
               ("C", "Dwarf Warleader (717)", "xm1033", "tier_c")],
        tiers_md="The three sets differ in outfit (A horned steel helm and leather; B a dark horned helm, bare chest "
                 "and tartan kilt; C bareheaded, white hair, red-and-gold padded armour and a mail skirt): three "
                 "master sets on the same mesh. C has no helmet: the helmet dome becomes white hair and the horns "
                 "and spike are not drawn (removed from the mesh for C or hidden; the outline's one allowed change). "
                 "The hammers and axes are props.",
        base_desc="a stocky dwarf: a steel horned helmet with a gold rim, two large cream horns and a centre spike, a "
                  "long braided red-orange beard, a chainmail shirt, a green shoulder cape, a brown belt with a "
                  "buckle, gold bracers, a green tattered skirt, steel greaves with gold bands and steel boots",
        mapping="""All tiers: muscular weathered dwarf, light skin.

Tier A, Dwarf Brute (`xm1031`): the helmet dull steel with a bronze band, the horns pale bone; the beard dark
RED-BROWN with a band of red beads; the mail shirt a dark brown LEATHER jerkin with straps and buckles; the green cape
dark leather shoulder guards; the bracers brown leather; the skirt a studded brown leather tasset skirt over
red-and-brown striped trousers; the greaves and boots dark brown leather boots.

Tier B, Dwarf Raider (`xm1032`): the helmet dark IRON, the horns black; the beard brown with red beads; the mail shirt
his BARE muscular chest with a brown leather harness; the green cape one steel pauldron on his left shoulder and
leather on the right; the bracers leather wraps; the skirt a RED TARTAN kilt; the greaves polished steel knee and shin
plates; boots brown.

Tier C, Dwarf Warleader (`xm1033`): NO helmet: the helmet dome is his long WHITE hair; the horns and the spike are not
drawn; the beard WHITE; the mail shirt a RED padded armour coat with gold trim and a golden-yellow chest panel; the
green cape red padded pauldrons with gold trim; the arms white sleeves with red stars; the skirt a long CHAINMAIL
skirt; boots brown leather.""",
    ),
    "outlaw": dict(
        title="Outlaw, Cutthroat and Master Assassin (736-738)", world="mm6", stem="mm6_thf",
        export="lod_repair_claude/export/mm6_thf.glb", masters="mm6_thf_rebuild_claude/references_hd",
        masters_note="The export is the LOD repair of the MM9-rig rebuild (`mm6_thf_rebuild_claude`), which reused the "
                     "old project's gated masters (its README).",
        tiers=[("A", "Outlaw (736)", "xm1208", "."), ("B", "Cutthroat (737)", "xm1209", "tier_b"),
               ("C", "Master Assassin (738)", "xm1210", "tier_c")],
        tiers_md="The three sets differ in outfit (A sleeveless leather vest; B studded leather over mail, purple "
                 "leggings; C all black): three master sets on the same mesh. The base wears a hooded cloak in every "
                 "view, and only Maestro's tier C has one: tiers A and B keep the base's cloak (it is mesh), painted "
                 "plain and dark so it reads as a travel cloak (coordinator, 2026-12-10), a difference from Maestro. "
                 "The daggers are props.",
        base_desc="a hooded thief: a green hooded cloak with dark star patterns over the shoulders and back to the "
                  "ankles, a man's face with a goatee, a studded leather vest with a pouch, green shirt sleeves, "
                  "leather bracers, black leggings, brown boots",
        mapping="""All tiers: the hood keeps its shape; the face under it COVERED by a black cloth mask over the nose and
mouth (only the eyes show); no star patterns anywhere.

Tier A, Outlaw (`xm1208`): the hood dark CHARCOAL; the cloak plain dark charcoal-grey wool travel cloak; the vest a
dark grey leather vest with a black belt; the sleeves BARE muscular tanned arms; bracers dark leather; leggings glossy
BLACK; boots brown leather with cuffs.

Tier B, Cutthroat (`xm1209`): the hood light GREY; the cloak plain dark grey-brown wool travel cloak; the vest a brown
STUDDED leather jerkin crossed by black straps, over a grey-blue mail tunic; the sleeves grey-blue mail; bracers
leather; leggings glossy PURPLE; boots brown leather.

Tier C, Master Assassin (`xm1210`): the hood and the cloak BLACK; the eyes a faint glow under the hood; the body BLACK
leather armour (moulded chest, belts); sleeves and gloves black; leggings black; boots black.""",
    ),
    "troll": dict(
        title="Brute, Berserker and Bonebreaker Troll (742-744)", world="mm7", stem="mm7_m461",
        export="mm7_m461_animfix_claude/export/mm7_m461.glb", masters="mm8_m480_claude/references_hd",
        masters_note="`mm7_m461` is the MM8 troll `mm8_m480` used in MM7 (ORCHESTRATOR.md §5): its masters are "
                     "`mm8_m480_claude`'s (the plain names, not the `_v1` drafts).",
        tiers=[("A", "Brute Troll (742)", "xm1250", "."), ("B", "Berserker Troll (743)", "xm1251", "tier_b"),
               ("C", "Bonebreaker Troll (744)", "xm1252", "tier_c")],
        tiers_md="The three sets differ in pattern (A spotted green skin and a leopard pelt; B purple tattoo stripes "
                 "and a black loincloth; C brown lumpy skin, a tiger pelt and a skull belt): three master sets on the "
                 "same mesh. The bone clubs are props.",
        base_desc="a hunched troll: orange-brown scaly skin with a grey scaly back and shoulders, spiky light-brown "
                  "dreadlock hair on the scalp, big pointed ears, tusks, a green tattered loincloth, long pale claws",
        mapping="""All tiers: the same body, ears, tusks and claws; the hair keeps its spiky shape.

Tier A, Brute Troll (`xm1250`): smooth OLIVE-GREEN skin with blue-grey LEOPARD-like spots on the shoulders, upper arms
and back; reddish-brown hair; white tusks; the loincloth a LEOPARD pelt; pale nails.

Tier B, Berserker Troll (`xm1251`): green skin with glowing PURPLE-violet tattoo stripes on the face, chest, arms, legs
and back; BLACK hair; the loincloth ragged BLACK cloth with a belt of bronze plates.

Tier C, Bonebreaker Troll (`xm1252`): grey-BROWN lumpy, rocky skin; BLACK hair; the loincloth a TIGER pelt (orange with
black stripes) under a belt of small white SKULLS.""",
    ),
    "troglodyte": dict(
        title="Troglodyte, Infernal and Plague Troglodyte (730-732)", world="mm9", stem="mm9_troglodyte",
        export="lod_repair_claude/export/mm9_troglodyte.glb", masters="rob_troglodyte_claude/references_hd/base_masters",
        masters_note="The base masters are `mm9_troglodyte_claude`'s `*_clean.png` set (the one its Meshy jobs used), "
                     "copied under the standard names into `base_masters/`.",
        tiers=[("A", "Troglodyte of Baa (730)", "xm1214", "."), ("B", "Infernal Troglodyte (731)", "xm1215", "tier_b"),
               ("C", "Plague Troglodyte (732)", "xm1216", "tier_c")],
        tiers_md="The three sets differ in pattern (A glossy green with orange-red hands and feet; B green with "
                 "light stripes; C yellow, purple and cyan with a loincloth): three master sets on the same mesh. "
                 "B's and C's back spikes lie outside the base outline: separate parts, not drawn. The spears are "
                 "props.",
        base_desc="a frog-like troglodyte: olive-green skin with dark spots and a fine scale pattern, a cream belly, "
                  "red eyes, a wide mouth with teeth, long clawed hands and feet",
        mapping="""All tiers: smooth glossy amphibian skin (no dark spots, no scale net), white teeth, the same eyes.

Tier A, Troglodyte of Baa (`xm1214`): bright GLOSSY GREEN, darker green on the back and head top, lighter yellow-green
belly and throat; hands and feet ORANGE-RED.

Tier B, Infernal Troglodyte (`xm1215`): green with LIGHT GREEN stripes across the back and down the spine; brownish
olive hands and feet.

Tier C, Plague Troglodyte (`xm1216`): the head top and back YELLOW with a PURPLE band below it; the body and limbs
CYAN-blue; hands and feet GREEN; a dark red-brown loincloth painted on the hips.""",
    ),
    "crimson_lord": dict(
        title="Crimson Lord (740)", world="mm7", stem="mm7_m422",
        export="gait_rollout_20261031/h08/export/mm7_m422.glb", masters="mm7_m422_claude/references_hd",
        masters_note="The export (gait roll-out of 2026-10-31) keeps the mesh built from the `mm7_m422_claude` "
                     "masters.",
        tiers=[("A", "Crimson Lord (740)", "xm1218", ".")],
        tiers_md="One monster, one sprite set `xm1218`: one master set. The feathered shoulder mantle is painted on "
                 "the base's collar and shoulders (its loose feather tips outside the outline are not drawn).",
        base_desc="a nobleman with grey swept-back hair: a long royal-blue coat with gold buttons and a gold buckle "
                  "belt, a red stand-up collar, a red cape with a gold scalloped edge, white cuffs, black boots",
        mapping="""- Head: a VAMPIRE: pale grey skin, sunken cheeks, glowing RED eyes, slick BLACK hair combed back.
- The red collar and the shoulders: a dark brown-black FEATHERED mantle on the shoulders.
- The blue coat: a BLACK tailcoat suit with small silver buttons; at the neck a white shirt collar and a black cravat.
- The gold belt: a narrow white shirt band with a SILVER buckle.
- The red cape: plain BLACK (the coat's long tails and back), no gold edge.
- Cuffs white shirt cuffs; hands pale grey with long nails; boots black shoes.""",
    ),
    "ancient_vampire": dict(
        title="Ancient Vampire (741)", world="mm9", stem="mm9_nosferatu",
        export="lod_repair_claude/export/mm9_nosferatu.glb", masters="mm9_nosferatu_claude/references_hd",
        masters_note="The masters are `mm9_nosferatu_claude`'s plain-named five (its `_clean` 00 was the Smart "
                     "Topology input only).",
        tiers=[("A", "Ancient Vampire (741)", "xm1219", ".")],
        tiers_md="One monster, one sprite set `xm1219`: one master set. Maestro's huge fringed sleeves are wider than "
                 "the base's: the fringe is painted along the base sleeves' edges (no outline change).",
        base_desc="a bald vampire with long pointed ears: a long dark-red robe with gold trim and a gold-bordered front "
                  "panel, a white ruff collar, wide bell sleeves, long claws",
        mapping="""- Head: bald, pale GREY skull-like face with dark eye sockets and pointed ears.
- The robe: a mottled GREY wool robe to the floor (no gold trim, no red).
- The front panel and the collar: an ORANGE-brown fur panel from the collar to the waist, front and back; the ruff an
  orange-brown high collar.
- The sleeves: grey, with ORANGE spiky fringe along their edges and cuffs.
- The belt: orange-brown.
- Hands: pale grey with long dark nails.""",
    ),
    "wraith": dict(
        title="Plague Wight, Fester and Tormented Wraith (769-771)", world="mm7", stem="mm7_m430",
        export="mm7_m430_animfix_claude/export/mm7_m430.glb", masters="mm7_m430_claude/references_hd",
        masters_note="The export (anim fix) keeps the mesh built from the `mm7_m430_claude` masters.",
        tiers=[("A", "Plague Wight (769)", "xm1223", "."), ("B", "Fester (770)", "xm1224", "tier_b"),
               ("C", "Tormented Wraith (771)", "xm1225", "tier_c")],
        tiers_md="The three sets differ in pattern (A dark green robe; B a blue-violet checked satin robe; C grey "
                 "wool with brown sleeves and a crown): three master sets on the same mesh. C's crown spikes lie "
                 "above the head outline: only its band is painted, the spikes are a separate part, not drawn. The "
                 "daggers are props.",
        base_desc="a skeletal undead: a skull face, long white hair down the back, a brown ragged robe with a rope "
                  "belt, holes and tatters, bony hands",
        mapping="""All tiers: a rotting dark face (dark brown-grey dried skin over the skull), bony hands; the robe keeps
its ragged hem and holes.

Tier A, Plague Wight (`xm1223`): long WHITE hair; the robe dark GREEN wool; a dark opening at the chest showing ribs;
the rope belt dark green.

Tier B, Fester (`xm1224`): BALD: the hair area painted as a high PURPLE collar and hood lining at the back; glowing
white eyes; the robe BLUE-VIOLET satin with a checked pattern and a sheen.

Tier C, Tormented Wraith (`xm1225`): long WHITE hair under a silver spiked CROWN band (the band only); glowing RED
eyes; the robe GREY wool with wide BROWN sleeves and a brown hem band.""",
    ),
    "gorgon": dict(
        title="Blight Gorgon, Huntress and Gorgon of Baa (805-807)", world="mm7", stem="mm7_m282",
        export="mm7_m282_attack_claude/export/mm7_m282.glb", masters="mm7_m282_claude/references_hd",
        masters_note="The export (attack pass) keeps the mesh built from the `mm7_m282_claude` masters.",
        canvas="1536 x 1024 landscape",
        tiers=[("A", "Blight Gorgon (805)", "xm1100", "."), ("B", "Gorgon Huntress (806)", "xm1101", "tier_b"),
               ("C", "Gorgon of Baa (807)", "xm1102", "tier_c")],
        tiers_md="The three sets differ in outfit (A a shell bra; B a gold breastplate and pleated skirt; C a gold "
                 "leaf bra and fishnet sleeves): three master sets on the same mesh. B's pleated skirt lies outside "
                 "the tail's outline: painted as a gold scale band on the tail top, the flare not drawn. The bows are "
                 "props; the quiver on the back stays (mesh).",
        base_desc="a gorgon: a woman's upper body with blue-grey skin, a head of green-and-gold snakes for hair, a "
                  "silver scale bra with a gold rim, gold armbands, a long green scaled snake tail with a lavender "
                  "belly and a ringed tip, a quiver on her back",
        mapping="""All tiers: the snake hair keeps its outline; the quiver brown leather with arrows; the tail keeps its
scales and ringed tip in the tier's colours.

Tier A, Blight Gorgon (`xm1100`): grey-GREEN skin; BROWN snake hair; a WHITE shell bra; a silver belt with a green gem
at the waist; the tail BROWN scaled with a lighter tan belly.

Tier B, Gorgon Huntress (`xm1101`): grey skin; DARK GREEN snake hair; a GOLD breastplate and gold bracers; a band of
GOLD scales round the hips; the tail brown with a pale silver-grey belly.

Tier C, Gorgon of Baa (`xm1102`): TANNED human skin; BLACK-silver snake hair; a GOLDEN leaf bra; black FISHNET sleeves
on both arms; an orange bead belt; the tail grey-green with a tan belly.""",
    ),
}
