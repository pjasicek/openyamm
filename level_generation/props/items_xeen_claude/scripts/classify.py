"""Sorts the 64 Xeen item icons (xeen_item_*, the Xeen icon project's manifest.yml `targets`) and the contributed armour
ladder's 30 items into ground-model routes and writes routes.tsv and classification.json, the per-design record the other scripts read (key x<file suffix>:
route, builder, item ids, binding length, the icon project's HD painting and icon, and a description, the manifest's
`draw`). One design per icon; the seven base icons (katana, scimitar ...) each serve every tier of their weapon.

    python3 -I scripts/classify.py

Routes (decided by lane A2, 2026-11-20):
  blender     built from Blender components (build_xeen.py; the builder column names the kind), Codex paint + mask
  reuse       bound to an installed engine model (`reuse` below), nothing built
  meshy       sculptural: needs Meshy, which is lane S's; not built and not bound here
  dropped     not a quest item: the user's scope change of 2026-11-20 keeps ground models for quest items only (the
              new weapon bases and the artifacts are dropped or reskinned onto MM6-MM8 items with engine models)
  relief      body armour of the contributed armour ladder (DECISIONS U-20, 2026-12-01): the engine's accepted icon
              relief (build_relief.py), textured with the contributor's HD original, 1.3x the icon rule

The contributed armour ladder (tools/xeen/armour_art.yml, read only; the main session owns it) adds one design per
item: body armour route relief, helms and boots route meshy (the original is the Smart Topology master, then the same
paint + mask bake). Its paths (`master`: the HD original, `icon_file`: the installed x2 icon) are repo-relative
(`source: armour_contrib`), the icon project's are relative to that project.
The second delivery (armour_art.yml `accessories`, D-247 Q8, `source: accessories_contrib`) adds one design per item
by kind (ACCESSORY_KINDS): shields, belts and amulets route relief, gauntlets and cloaks route meshy, rings (builder
ring_xeen), Wakazashi (auto_weapon) and Nunchakas (nunchakas) route blender.
"""
import csv
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
ICON_PROJECT = HERE.parents[1] / 'ui/xeen_item_icons'
ARMOUR_ART = REPO / 'tools/xeen/armour_art.yml'
ARMOUR_ICONS = 'assets_dev/worlds/xeen/icons_x2'
ITEMS = 'assets_dev/worlds/xeen/data_tables/items.txt'
ARMOUR_SLOTS = (('armor', 'armor', 0), ('helm', 'helm', 1), ('boots', 'boots', 2))
# Per armour set (armour_art.yml n): the set's name and, per slot, the item's title and what the original shows (the
# paint brief's object and materials).
ARMOUR = {
    1: ('Wooden', {
        'armor': ('Wooden Armor', 'a sleeveless cuirass of vertical honey-coloured wooden planks with knots and grain, '
                  'bound with thick tan rope knots, a high brown leather collar, a brown leather belt with an iron '
                  'buckle, ragged cream canvas fringe at the shoulders and hem'),
        'helm': ('Wooden Helmet', 'a rounded helmet of vertical honey-coloured wooden planks tied with tan rope '
                 'knots, a riveted brown leather band round the rim, a face opening, ragged cream canvas hanging at '
                 'the sides, dark brown leather lining inside'),
        'boots': ('Wooden Boots', 'a pair of boots: red-brown suede leather feet and cuffs, the shins clad in '
                  'vertical honey-coloured wooden planks tied with tan rope, ragged cream canvas tufts, dark soles')}),
    2: ('Sheet Metal', {
        'armor': ('Sheet Metal Chainmail', 'a short-sleeved coat of battered, dented rusty-brown sheet-metal plates '
                  'riveted over grey iron chain mail, a brown leather belt with an iron buckle'),
        'helm': ('Sheet Metal Helmet', 'a helmet of overlapping dented rusty-brown sheet-metal plates with rivets and '
                 'a stitched leather seam, a T-shaped face opening, a grey iron chain-mail curtain round the neck'),
        'boots': ('Sheet Metal Boots', 'a pair of brown leather boots reinforced with rusty riveted sheet-metal plates '
                  'on the toes and shins, grey chain-mail panels, leather straps with iron buckles, dark soles')}),
    3: ('Bronze', {
        'armor': ('Bronze Chainmail', 'a sleeveless cuirass of rows of overlapping riveted bronze plates, brown '
                  'leather side straps with bronze buckles, a grey iron chain-mail collar and hem'),
        'helm': ('Bronze Helmet', 'a rounded bronze dome helmet with riveted bronze bands, a bronze brim, long '
                 'bronze cheek and neck plates, dark leather lining inside'),
        'boots': ('Bronze Boots', 'a pair of leather boots covered in horizontal riveted bronze bands, bronze toe '
                  'caps, thick dark studded soles')}),
    4: ("Wanderer's", {
        'armor': ("Wanderer's Leather Vest", 'a sleeveless vest of overlapping ragged reddish-brown weathered leather '
                  'scales and patches, stitched seams, front lacing with cream bone toggles'),
        'helm': ("Wanderer's Leather Helmet", 'a brown leather hood-helmet with a pointed tip and a short brim, '
                 'stitched leather patches, a cream bone toggle ornament, ragged leather flaps over the neck'),
        'boots': ("Wanderer's Leather Boots", 'a pair of tall patched brown leather boots with braided cords, ragged '
                  'leather fringe flaps, stitched patches, bone beads, dark soles')}),
    5: ('Glass Leather', {
        'armor': ('Glass Leather Armor', 'a sleeveless olive-green leather vest covered in iridescent teal and '
                  'green glass-shard plates, criss-cross brown cord lacing, a leather belt with a buckle'),
        'helm': ('Glass Leather Helmet', 'a conical wide hood of olive-green leather covered with iridescent '
                 'teal-green glass shards bound by brown cords, small hanging crystal chimes at the rim, ragged '
                 'green hood flaps'),
        'boots': ('Glass Leather Boots', 'a pair of tall olive-green leather boots with iridescent teal-green glass '
                  'shard plates, cord lacing and small crystal charms, dark soles')}),
    6: ('Coral', {
        'armor': ('Coral Leather Armor', 'a short-sleeved tunic of red-orange coral-textured leather with '
                  'overlapping coral plates, a red coral branch at the shoulder, small shells, an iridescent pearl, a '
                  'rope belt'),
        'helm': ('Coral Leather Helmet', 'a red coral-textured leather helm with a face opening, a pearl jewel on '
                 'the brow, a red coral branch, shells and green seaweed on top, pitted coral cheek plates'),
        'boots': ('Coral Leather Boots', 'a pair of red coral-textured leather boots with criss-cross rope '
                  'bindings, coral branches, shells, a hanging pearl charm, a seaweed tuft at one cuff')}),
    7: ('Crystalwoven', {
        'armor': ('Crystalwoven Leather Armor', 'a short-sleeved purple leather tunic covered with jagged '
                  'lilac-purple crystal shards, a brown leather belt'),
        'helm': ('Crystalwoven Leather Cap', 'a rounded purple leather cap like a turban, ragged lilac crystal '
                 'shards, a wrapped purple leather band, a pink-purple crystal jewel on the front'),
        'boots': ('Crystalwoven Leather Boots', 'a pair of purple leather boots covered with jagged lilac crystal '
                  'shards, criss-cross brown cord lacing, mauve leather feet, dark soles')}),
    8: ('Sandstrider', {
        'armor': ('Sandstrider Chainmail', 'a short-sleeved iron chain-mail shirt with brown leather shoulder plates, '
                  'a sun-bleached sand-yellow cloth scarf with a faded red sun pattern draped over one shoulder, a '
                  'gold sun pendant, a brown leather belt'),
        'helm': ('Sandstrider Helmet', 'an iron helmet with a nasal guard and a grey chain-mail face veil, under a '
                 'sand-yellow cloth hood with a red sun symbol and a ragged cloth mantle round the shoulders'),
        'boots': ('Sandstrider Boots', 'a pair of thick brown leather boots with iron toe caps, wrapped sand-yellow '
                  'cloth with red stripes and tassels, a small gold sun charm, dark soles')}),
    9: ('Pearlscale', {
        'armor': ('Pearlscale Leather Armor', 'a short-sleeved brown leather tunic with layers of overlapping '
                  'pearl-white iridescent scales, front lacing, a brown leather belt, pearl beads'),
        'helm': ('Pearlscale Leather Hat', 'a brown leather tricorn hat, pearl-white iridescent scales on the '
                 'brim, small shells, a ragged red ribbon hanging at the back'),
        'boots': ('Pearlscale Leather Boots', 'a pair of brown leather lace-up boots with pearl-white scale plates '
                  'on the shins, red ribbon ties, small shell charms, dark soles')}),
    10: ('Frostbound', {
        'armor': ('Frostbound Chainmail', 'a short-sleeved iron chain-mail coat with deep-blue lapis-lazuli plates '
                  'edged in gold at the shoulders and skirt, a thick white-grey fur collar and trim, brown leather '
                  'straps, a blue gem brooch'),
        'helm': ('Frostbound Helmet', 'a thick white-grey fur hat with a lapis-blue and gold brow band, a grey '
                 'chain-mail veil and leather ear flaps with tassels'),
        'boots': ('Frostbound Boots', 'a pair of boots with deep-blue gold-edged lapis plates on the shins and '
                  'feet, grey chain mail, thick white-grey fur cuffs, brown leather straps, dark soles')}),
    # Sets 11-15 (DECISIONS U-21, D-247 Q8, 2026-12-08); titles as items.txt.
    11: ('Nightwatch', {
        'armor': ('Nightwatch Chainmail', 'a long-sleeved battered silver chain-mail coat with dented silver '
                  'plates on the shoulders and chest, a dark red bat emblem, a brown leather belt with an iron '
                  'buckle, a torn cream tabard with red edging hanging in ragged strips'),
        'helm': ('Nightwatch Hat', "a vampire hunter's broad-brimmed dark brown leather hat, battered and creased, "
                 'a riveted leather band with an iron buckle round the crown, a ragged dark red ribbon hanging from '
                 'the brim'),
        'boots': ('Nightwatch Boots', 'a pair of tall brown leather boots with battered silver plates on the shins '
                  'and toes, leather straps with iron buckles, ragged dark red cloth bindings, thick studded '
                  'soles')}),
    12: ('Amberbark', {
        'armor': ('Amberbark Leather Armor', 'a leather tunic covered in layered orange and gold autumn leaves, '
                  'golden amber plates and twisted brown bark branches, an amber jewel at the chest'),
        'helm': ('Amberbark Helmet', 'a helmet of brown bark and leather covered in orange and gold autumn leaves, '
                 'two twisted bark antlers rising from the sides, a glowing golden amber jewel on the brow, a face '
                 'opening framed by leafy cheek guards'),
        'boots': ('Amberbark Boots', 'a pair of brown leather boots wrapped in twisted bark vines with orange and '
                  'gold autumn leaves and amber studs, dark soles')}),
    13: ('Darkstone Sentinel', {
        'armor': ('Darkstone Sentinel Chainmail', 'a long-sleeved dark grey chain-mail coat with overlapping '
                  'black-purple ebony scale plates, layered pauldrons, glowing violet rune gems'),
        'helm': ('Darkstone Sentinel Helmet', 'a closed great helm of black-purple ebony steel with faceted '
                 'plates, a glowing violet rune on the brow and cheeks, a dark mesh visor, a grey chain-mail '
                 'aventail round the neck'),
        'boots': ('Darkstone Sentinel Boots', 'a pair of plated boots of black-purple ebony steel with faceted '
                  'plates and glowing violet runes, grey chain mail, buckled straps, dark soles')}),
    14: ("Veteran's", {
        'armor': ("Veteran's Plate", 'a battered grey steel breastplate and pauldrons over chain mail, dents and '
                  'rivets, a stained cream cloth tabard hanging from the waist'),
        'helm': ("Veteran's Helmet", 'a battered grey steel close helm with a pointed visor pierced by rows of '
                 'breathing holes, dents and rivets, a riveted neck guard'),
        'boots': ("Veteran's Boots", 'a pair of battered grey steel-plated boots with overlapping riveted steel '
                  'bands on the shins, a torn steel cuff, buckled straps, dark soles')}),
    15: ('Prismatic', {
        'armor': ('Prismatic Quartzmail', 'a long-sleeved coat of lilac-white faceted quartz plates edged in gold, '
                  'gold pauldrons with quartz spikes, chain mail at the sides'),
        'helm': ('Prismatic Helmet', 'a gilded helmet with lilac-white faceted quartz plates edged in gold, a gold '
                 'face grille, a tall plume of crimson and ivory feathers sweeping back from the crest, a red '
                 'ribbon'),
        'boots': ('Prismatic Boots', 'a pair of tall boots with lilac-white faceted quartz plates edged in gold, '
                  'gold buckles, a pointed quartz crest at each knee, dark soles')}),
    # Sets 16-20 (DECISIONS U-22, 2026-12-10); titles as items.txt.
    16: ('Sunforged', {
        'armor': ('Sunforged Plate', 'a long-sleeved worn golden plate armour with layered pauldrons, a sun-rayed '
                  'breastplate with a round boss, a brown cloth collar, a ragged sand-coloured sash with faded red '
                  'and green stripes across the chest and a layered plate skirt over ragged cloth strips'),
        'helm': ('Sunforged Helmet', 'a worn golden helmet with a tall crest fin, a T-shaped face guard with narrow '
                 'eye slits, and a ragged sand-coloured cloth veil with faded red and green stripes hanging from '
                 'its rim'),
        'boots': ('Sunforged Boots', 'a pair of tall worn golden-plated boots over brown leather, brown leather '
                  'straps with iron buckles, riveted toe plates, folded cuffs, dark heels')}),
    17: ('Argent Vanguard', {
        'armor': ('Argent Vanguard Plate', 'a polished silver platinum full plate with a fluted breastplate, '
                  'layered pauldrons and articulated arms and gauntlets, gold trim, a dark green cloth skirt with '
                  'gold leaf embroidery, a brown leather belt'),
        'helm': ('Argent Vanguard Helmet', 'a polished silver platinum close helm with a pointed visor and '
                 'breathing slits, gold trim and rivets, dark green panels with gold leaf embroidery, a wide '
                 'gorget'),
        'boots': ('Argent Vanguard Boots', 'a pair of tall polished silver platinum plated boots with gold trim, '
                  'dark green cloth panels with gold leaf embroidery, small buckled straps, pointed toe plates, '
                  'dark heels')}),
    18: ('Crimson', {
        'armor': ('Crimson Warplate', 'a long-sleeved plate armour of faceted ruby-red plates framed in dark '
                  'bronze with golden knotwork, layered pauldrons and plated gauntlets, a bronze belt with a square '
                  'buckle, a dark grey pleated skirt'),
        'helm': ('Crimson Helmet', 'a closed great helm of faceted ruby-red plates framed in dark bronze, golden '
                 'knotwork bands, a red ruby on the brow and the cheeks, a barred visor, a bronze aventail'),
        'boots': ('Crimson Boots', 'a pair of tall boots of faceted ruby-red plates framed in dark bronze, golden '
                  'knotwork on the shins, bronze toe caps, thick ridged dark soles')}),
    19: ('Verdant Sovereign', {
        'armor': ('Verdant Sovereign Plate', 'a long-sleeved armour of glittering emerald-green leaf-shaped plates '
                  'edged in gold with golden vine engravings, pointed pauldrons, cream-ivory undercloth, a pointed '
                  'cream skirt with gold leaf embroidery, green plated gauntlets'),
        'helm': ('Verdant Sovereign Helmet', 'a closed helm of glittering emerald-green leaf-shaped plates edged in '
                 'gold over a cream-ivory crown, golden vine engravings, a pointed eye slit, a pointed gorget'),
        'boots': ('Verdant Sovereign Boots', 'a pair of tall boots of glittering emerald-green leaf-shaped plates '
                  'edged in gold over cream-ivory, golden vine engravings, gold soles and heels')}),
    20: ('Celestial Aegis', {
        'armor': ('Celestial Aegis Plate', 'an ornate armour of faceted glowing sapphire-blue crystal plates framed '
                  'in ivory and gold with gold star emblems, spiked pauldrons, a sapphire star on the breastplate, a '
                  'pointed layered skirt of ivory and sapphire plates'),
        'helm': ('Celestial Aegis Helmet', 'an ornate closed helm of ivory and gold plates with faceted glowing '
                 'sapphire-blue crystal plates, swept horn-like golden crests, a gold star on the brow, a dark eye '
                 'slit, a layered gorget with a sapphire point'),
        'boots': ('Celestial Aegis Boots', 'a pair of tall boots of faceted glowing sapphire-blue crystal framed in '
                  'ivory and gold, sapphire diamond gems at the knee and ankle, gold star emblems, gold soles and '
                  'heels')}),
    # Sets 21-22 (DECISIONS U-24, D-255, 2026-12-17): the ladder's end.
    21: ('Adamantine Paragon', {
        'armor': ('Adamantine Paragon Plate', 'a full plate armour of faceted clear white diamond plates framed in '
                  'polished silver steel, large cut diamonds set on the chest, shoulders and belt, layered pointed '
                  'pauldrons, plated gauntlets and a pointed skirt of diamond plates'),
        'helm': ('Adamantine Paragon Helmet', 'a closed helm of faceted clear white diamond plates framed in '
                 'polished silver steel, a calm sculpted diamond face with glowing pale blue eyes, a crown of tall '
                 'diamond crystals on top, a pointed diamond gorget'),
        'boots': ('Adamantine Paragon Boots', 'a pair of tall boots of interlocking faceted clear white diamond '
                  'plates framed in polished silver steel, a cut diamond on each shin, dark steel soles')}),
    22: ('Volcanin', {
        'armor': ('Volcanin Plate', 'a plate armour of black glossy volcanic-glass plates in sweeping curved spiky '
                  'shapes, thin glowing orange energy channels running along them, a glowing orange core on the '
                  'chest, clawed black gauntlets'),
        'helm': ('Volcanin Helmet', 'a closed helm of black glossy volcanic-glass plates in sweeping curved horn-like '
                 'shapes, a seamless black faceplate without eye openings, thin glowing orange energy channels, a '
                 'glowing orange core on the brow'),
        'boots': ('Volcanin Boots', 'a pair of tall boots of black glossy volcanic-glass plates in sweeping curved '
                  'shapes, thin glowing orange energy channels and glowing orange rings, dark ridged soles')}),
}
# The second delivery's accessories (armour_art.yml `accessories`, DECISIONS U-21, D-247 Q8): kind -> (family,
# route, builder). Shields, belts and amulets are the icon relief, gauntlets and cloaks Meshy Smart Topology, rings,
# Wakazashi and Nunchakas Blender components.
ACCESSORY_KINDS = {
    'gauntlets': ('gauntlets', 'meshy', ''), 'cloak': ('cloak', 'meshy', ''),
    'small_shield': ('shield', 'relief', 'relief'), 'large_shield': ('shield', 'relief', 'relief'),
    'belt': ('belt', 'relief', 'relief'), 'amulet': ('amulet', 'relief', 'relief'),
    'ring': ('ring', 'blender', 'ring_xeen'), 'wakazashi': ('sword', 'blender', 'auto_weapon'),
    'nunchakas': ('nunchakas', 'blender', 'nunchakas'),
    # The third delivery (U-22, D-249 Q8): weapons and the Xeen Slayer Sword's own picture on auto_weapon.
    'bardiche': ('axe2h', 'blender', 'auto_weapon'), 'flamberge': ('sword2h', 'blender', 'auto_weapon'),
    'glaive': ('spear', 'blender', 'auto_weapon'), 'naginata': ('spear', 'blender', 'auto_weapon'),
    'katana': ('sword', 'blender', 'auto_weapon'), 'staff': ('staff', 'blender', 'auto_weapon'),
    'slayer_sword': ('sword2h', 'blender', 'auto_weapon'),
    # The fourth delivery (U-24, D-255): the two-handed maces on auto_weapon (the user prefers Blender-made props);
    # the artifact armour as the ladder's: body armour the icon relief, helms and boots Meshy.
    'great_mace': ('mace', 'blender', 'auto_weapon'),
    'armor': ('armor', 'relief', 'relief'), 'helm': ('helm', 'meshy', ''), 'boots': ('boots', 'meshy', ''),
}
# Single items on another Blender builder than their kind's (D-249 Q8): the Three-Section Staff is three rods in a line
# on the nunchakas builder.
ACCESSORY_BUILDERS = {12881: 'nunchakas'}
# Moved to Meshy (the user's 2026-12-08 ruling: quality first, no credit cap): the three artifact rings, whose
# settings are sculpted (Aether's orbital cage and star, Panacea's flowers and leaves, Marrow's bone claws), which a
# band-and-setting builder cannot carry; and the five belts, painted as an oblique view of a closed loop with pouches
# and charms, which the relief flattened into a picture of a belt lying on the ground.
MESHY_ACCESSORIES = {12811, 12812, 12813, 12740, 12741, 12742, 12743, 12801,
                     # D-249 Q8: the sculpted heads (Tidebreaker's wave and sea dragon, Silverbough's leaves and vine,
                     # Amberbark's branch cage, Astral Conduit's star ring, Cataclysm's horns) as whole Meshy models.
                     12818, 12819, 12882, 12883, 12823,
                     # D-255: the artifact maces' sculpted heads (Dawnbringer's winged temple with an angel, the
                     # Many-Jawed King's three hydra skulls on a spine shaft).
                     12550, 12551}
# What each accessory's original shows (the paint brief's object and materials); titles come from items.txt.
ACCESSORIES = {
    12700: 'a single brown leather glove, padded knuckles, stitched seams, a buckled strap at the wrist, a flared '
           'leather cuff',
    12701: 'a single bronze gauntlet of overlapping riveted bronze plates, articulated bronze fingers, a brown '
           'leather strap with a buckle at the wrist, a flared bronze cuff',
    12702: 'a single glove of pink-red leather covered with branching red-orange coral, braided cords and a white '
           'pearl at the cuff',
    12703: 'a single silver-steel gauntlet with articulated fingers, glowing violet runes engraved on the back of '
           'the hand and round the cuff',
    12704: 'a single gauntlet of black volcanic glass with glowing orange-red fissures like lava, articulated '
           'fingers, fiery orange gems',
    12804: 'a single gauntlet of lacquered red leather plates with gold trim and fittings, a round gold medallion on '
           'the back of the hand, a green jade bead and red tassels at the cuff',
    12805: 'a huge single gauntlet of carved brown stone plates engraved with key patterns, stone fingers, a '
           'glowing orange-amber gem set in the back of the hand',
    12710: 'a round buckler of brown leather on wood with a riveted iron rim and a domed iron boss in the centre',
    12711: 'a tall oval shield of tooled tan leather with a raised gold-bronze spine and boss and scrolled ornament',
    12712: 'a leaf-shaped shield of green enamelled wood with gold vine scrollwork and a small green gem',
    12713: 'a heater shield of silver steel with a sky-blue field, white spread wings and a silver boss',
    12714: 'a hexagonal shield of black obsidian with glowing orange-red fissures, a riveted dark iron rim and boss',
    12720: 'a heater shield of brown wooden planks with an iron rim, an iron cross band and a round iron boss',
    12721: 'a heater shield with a blue and green field showing a flowing river and golden reeds in a silver frame',
    12722: 'a rectangular dwarven shield of dark steel plates in an ornate bronze frame with knotwork and an anvil',
    12723: 'a tall rectangular tower shield with a crimson field, a golden sun in the centre, gold and blue borders',
    12724: 'a curved kite shield of dark iron with overlapping crimson dragon scales and a dragon crest with ember eyes',
    12806: 'a heater shield with a blue field, a white castle in a gold frame and gold fleurs-de-lis',
    12807: 'a dark angular shield of black and red metal plates with glowing red circuit lines and a red central gem',
    12730: 'a folded coarse brown cloth cape lying in a heap of soft folds, crude patches, a simple round metal clasp',
    12731: 'a folded sand-orange cloth wrap with a faded desert-pattern border, a bronze sun-shaped clasp',
    12732: 'a folded deep green cape with pale wave-pattern embroidery along its edge, a bronze clasp and tassels',
    12733: 'a folded violet cape with pale lilac and silver floral embroidery and small crystals, a violet gem clasp '
           'with hanging charms',
    12734: 'a folded deep blue mantle with silver embroidery of a leaping stag, a sapphire clasp with tassels',
    12735: 'a folded charcoal-brown mantle with scorched ragged edges, bronze embroidery, a clasp with a fiery '
           'orange gem and dark tassels',
    12802: 'a folded cloak of iridescent teal, green and turquoise cloth shimmering like butterfly wings, silver-white '
           'embroidery, a silver gem clasp with hanging feather charms',
    12803: 'a folded deep purple cloak with silver arcane patterns and crescent moon motifs, a violet gem clasp',
    12740: 'a brown leather belt with a brass buckle, a small leather pouch and a little hanging coin sack',
    12741: 'a dark green leather belt with engraved star motifs, a silver buckle, a small pouch and a hanging compass',
    12742: 'a wide red leather girdle reinforced with riveted iron plates, a bronze buckle with a bearded face',
    12743: 'a purple cloth sash with gold and silver fittings, blue gems, glowing runes and hanging gem charms',
    12801: 'a gold belt with four coloured gems (green, red, orange, blue) and a round gold buckle with gem inlay',
    12760: 'a round silver locket framing a painted mountain landscape with a pagoda and a waterfall, blue gems',
    12761: 'a pendant of twisted green-gold vines with white flowers and a long green crystal in the centre',
    12762: 'a dark silver star-shaped amulet with a black onyx skull in the centre and violet gems',
    12763: 'a gold sun medallion with radiating points and a pyramid with an eye in the centre',
    12800: 'a large gold medallion with dragon wings, a radiant sun centre, red and blue enamel and gems',
    12750: 'a plain wide copper band engraved with a running wave scroll',
    12751: 'a silver ring with scrolled shoulders holding a large white pearl in a claw setting',
    12752: 'a gold ring with engraved scroll shoulders, an oval red ruby in a gold bezel flanked by two small green '
           'emeralds',
    12753: 'a gold signet ring with a rectangular blue enamel face bearing a gold lion and crown, blue enamel on the '
           'shoulders',
    12811: 'a silver ring with ornate scrolls holding a large round glowing violet-blue crystal, small blue gems',
    12812: 'a gold ring with floral engraving, a large oval green emerald in a gold bezel ringed by small flowers and '
           'orange gems',
    12813: 'a dark silver-purple ring whose bone-like claws grip a large purple gem, skull motifs on the band',
    12770: 'a short slightly curved Japanese sword lying flat: a polished steel blade, a small round dark iron guard, '
           'a brown cord-wrapped grip',
    12771: 'a short slightly curved Japanese sword lying flat: a polished steel blade, a small round dark guard, a '
           'blue-black cord-wrapped grip',
    12772: 'a short slightly curved Japanese sword lying flat: a polished steel blade, a gold guard, a red and black '
           'cord-wrapped grip with gold fittings',
    12773: 'a short slightly curved Japanese sword lying flat: a polished steel blade, a gold guard, a dark green and '
           'gold cord-wrapped grip',
    12809: 'a short slightly curved Japanese sword lying flat: a pale blue-white steel blade, an ornate gold guard, a '
           'dark blue and white cord-wrapped grip with gold fittings',
    12810: 'a short slightly curved Japanese sword lying flat: a dark steel blade with a red sheen, a black guard, a '
           'red cord-wrapped grip',
    12780: 'nunchakus lying flat: two plain round wooden sticks joined at one end by a short twisted rope',
    12781: 'nunchakus lying flat: two dark red wooden sticks with steel end caps and steel bands, joined by a short '
           'steel chain',
    12782: 'nunchakus lying flat: two red wooden sticks wrapped criss-cross with black cord, steel end caps, joined '
           'by a short steel chain',
    12783: 'nunchakus lying flat: two black lacquered sticks inlaid with gold dragons, gold end caps with green gems, '
           'joined by a short gold chain',
    12808: 'nunchakus lying flat: two ivory-white sticks with gold caps and bands and small blue gems, joined by a '
           'short gold chain',
    # The third delivery (U-22, D-249): weapons, artifacts and relics, the Xeen Slayer Sword's own picture.
    12830: 'a two-handed axe lying flat: a large crescent iron blade with a worn edge on a square iron socket with a '
           'top spike and a small back spike, a long round wooden haft with dark leather grip wraps and iron rings, an '
           'iron butt spike',
    12831: 'a two-handed axe lying flat: a crescent polished steel blade engraved with scrollwork on a steel socket '
           'with a top spike and a back spike, a long dark red-brown wooden haft with steel rings and a leather grip, a '
           'steel butt spike',
    12832: 'a two-handed axe lying flat: a crescent steel blade with teal enamel and gold wave engraving, a '
           'gold-trimmed socket with a gold top spike and a teal gem, a long teal haft wrapped criss-cross in gold '
           'with gold rings and teal gems, a gold butt spike',
    12833: 'a two-handed axe lying flat: a crescent steel blade with royal blue enamel and gold fleurs-de-lis, a gold '
           'lion-head socket with a gold top spike, a long royal blue haft with gold spiral bands, gold rings and a '
           'gold butt',
    12840: 'a two-handed sword lying flat: a long wavy flame-shaped steel blade, a simple steel cross guard with '
           'curled ends, a brown leather grip, a round steel pommel',
    12841: 'a two-handed sword lying flat: a long wavy flame-shaped polished steel blade, an ornate steel cross guard '
           'with curled quillons, a black leather grip with steel fittings, a steel pommel',
    12842: 'a two-handed sword lying flat: a long wavy flame-shaped steel blade with a red-brown etched centre line, '
           'an ornate steel cross guard with curled quillons and a red gem, a dark red leather grip, a steel pommel',
    12850: 'a polearm lying flat: a curved single-edged steel blade with a back hook on a long round brown wooden '
           'shaft with iron rings and a dark grip wrap, an iron butt spike',
    12851: 'a polearm lying flat: a curved polished steel blade with a back hook, a long dark red shaft with steel '
           'rings, a steel butt spike',
    12852: 'a polearm lying flat: a curved steel blade with teal enamel and gold fittings, a long teal shaft wound '
           'with gold and gold rings, a gold butt spike',
    12853: 'a polearm lying flat: a curved steel blade with blue enamel and gold, a gold collar, a long royal blue '
           'shaft wound with gold bands, a gold butt spike',
    12860: 'a long slightly curved Japanese sword lying flat: a polished steel blade, a small dark iron guard, a long '
           'brown cord-wrapped grip with a diamond pattern',
    12861: 'a long slightly curved Japanese sword lying flat: a polished steel blade with a wavy temper line, an '
           'octagonal dark steel guard, a black cord-wrapped grip with a white diamond pattern',
    12862: 'a long slightly curved Japanese sword lying flat: a polished steel blade with a wavy temper line, an '
           'ornate gold tiger-head guard, a red cord-wrapped grip with gold fittings and a red tassel',
    12863: 'a long slightly curved Japanese sword lying flat: a steel blade with an engraved gold pattern, an ornate '
           'gold dragon guard, a dark green cord-wrapped grip with gold fittings and a green tassel',
    12864: 'a long slightly curved Japanese sword lying flat: a steel blade with an engraved gold pattern, a gold '
           'flower-shaped guard, a cream-white cord-wrapped grip with a black diamond pattern, gold fittings and a '
           'cream tassel',
    12870: 'a polearm lying flat: a curved single-edged steel blade on a long thin brown wooden shaft with a dark '
           'grip wrap and iron fittings, an iron butt cap',
    12871: 'a polearm lying flat: a curved steel blade with engraved scrollwork, a steel collar, a long dark brown '
           'shaft wrapped criss-cross with leather, steel rings, a steel butt spike',
    12872: 'a polearm lying flat: a curved steel blade with teal enamel and gold edging, a gold collar with teal '
           'tassels, a long teal shaft with a gold criss-cross wrap and gold rings, a gold butt spike',
    12873: 'a polearm lying flat: a curved steel blade with royal blue enamel and gold fleurs-de-lis, a gold collar '
           'with blue tassels, a long royal blue shaft with a gold criss-cross wrap, a gold butt spike',
    12880: 'a long straight wooden walking staff lying flat: light brown wood, a darker leather grip wrap in the '
           'middle, iron end caps',
    12881: 'a three-section staff lying flat: three equal straight rods in a line joined end to end by short steel '
           'chains, red lacquered wood painted with gold dragons, gold bands at each rod end, black wrapped grips at '
           'the two outer ends',
    12882: 'a staff lying flat: a twisted golden-brown bark shaft wound with vines, its head a cage of twisted '
           'branches and orange-gold autumn leaves holding a glowing orange amber orb, a gold butt cap',
    12883: 'a slender staff lying flat: a royal blue shaft wound with silver spiral bands, its head a silver ring '
           'with star points round a glowing violet-blue crystal, a small violet crystal at the butt',
    12814: 'a huge two-handed axe lying flat: a massive crimson axe head glowing with orange cracks like embers and '
           'gold knotwork, a big glowing red-orange gem in a gold setting at its centre, a back spike, a dark red '
           'haft with gold criss-cross bands, a gold butt spike',
    12815: 'a two-handed axe lying flat: a crescent pale steel blade veined with glowing green, a green dragon head '
           'sculpted at the socket, a dark green haft with gold bands and green gems, a gold butt spike',
    12816: 'a two-handed sword lying flat: a long wavy flame-shaped steel blade with a gold centre line, an ornate '
           'gold cross guard with curled quillons and a blue gem, a dark blue grip, a gold pommel with a blue gem',
    12817: 'a two-handed sword lying flat: a long wavy flame-shaped blade glowing red and orange like fire, an ornate '
           'red-gold cross guard, a red grip, a red-gold pommel',
    12818: 'a polearm lying flat: a curved translucent turquoise crystal blade shaped like a breaking wave, a gold sea '
           'dragon coiling round the collar, a long turquoise shaft with a gold criss-cross wrap and gold rings, a gold '
           'butt with a turquoise gem',
    12819: 'a polearm lying flat: a curved silver blade with ornate engraving, green leaves sprouting round the collar '
           'with a violet gem, a long silver-white shaft wound with a green vine and leaves, a silver butt spike with '
           'a violet gem',
    12820: 'a long slightly curved Japanese sword lying flat: a gold-etched steel blade, a gold crane-shaped guard, a '
           'dark blue cord-wrapped grip with gold fittings and blue tassels, a round gold pommel',
    12821: 'a polearm lying flat: a curved gold-edged steel blade like a scorpion sting, a gold claw-shaped collar with '
           'a red gem and a red tassel, a long gold shaft with a criss-cross wrap, a gold butt spike',
    12822: 'a polearm lying flat: a short curved white-silver blade engraved with clouds, a slim white and gold shaft '
           'with black bands, small white tassels',
    12823: 'a staff lying flat: a dark red-brown shaft with gold bands, its head two curved gold horns cradling a '
           'crimson crystal, a red gem at the butt',
    12500: 'a long two-handed sword lying flat: a translucent pale blue crystal blade with glowing blue-white veins '
           'and a gold fuller, an ornate gold cross guard with blue gems and a crescent moon, a dark blue grip wound '
           'with gold, a gold pommel with a blue gem',
    # The fourth delivery (U-24, D-255).
    12790: 'a two-handed mace lying flat: a heavy flanged head of dark riveted iron with six thick flanges, a long '
           'reddish-brown wooden shaft with iron bands and a criss-cross leather wrap, an iron spike at the butt',
    12791: 'a two-handed morningstar lying flat: a round dark iron ball covered in long sharp spikes, a long dark red '
           'leather-wrapped shaft with riveted iron bands, an iron spike at the butt',
    12792: 'a two-handed hammer-mace lying flat: a massive square dark iron and bronze block head with gold knotwork '
           'panels and riveted bronze corners, a dark shaft with bronze and gold bands, a small golden anvil on the '
           'handle, a bronze butt cap',
    12793: 'a two-handed mace lying flat: a flanged head of polished silver steel with gold trim and blue sapphires '
           'in every flange, a gold crown point on top, a slim shaft wound with sapphire-blue and gold, gold collars '
           'with sapphires, a gold butt spike',
    12550: 'a two-handed artifact mace lying flat: its head a small white-gold temple with arched windows, a tiny '
           'glowing golden angel inside and a blue gem on top, two large white feathered wings spread from its sides, '
           'a gold collar of twisted wing feathers below it, a long shaft wrapped in dark blue and gold lattice, a '
           'winged gold butt with a glowing amber gem',
    12551: 'a two-handed relic mace lying flat: its head three snarling bone-white hydra skulls side by side with '
           'glowing green eyes and teeth, a long shaft of bone vertebrae and dark leather wrap with small bone '
           'spikes and green gems, a bone claw butt',
    12552: 'a samurai kabuto helmet of cream-white and gold lacquered plates with dark blue lacing, a white and gold '
           'crane crest in a golden crescent, two golden horn-like wings, a white snarling demon face mask, layered '
           'neck guards, dark blue cords with tassels below the chin',
    12521: 'a gold crown with tall ornate gold leaf points set with pearls and small diamonds, a gold sun and moon '
           'emblem with a star on top, a big oval blue sapphire on the front, a dark blue velvet cap inside, a band '
           'of gold fleurs-de-lis',
    12553: 'a closed helm of dark blue and violet star-speckled plates with ornate gold edging, two long curved gold '
           'horns, a dark T-shaped eye slit, green emeralds on the brow and cheeks, a violet inner hood, a pointed '
           'gold-edged gorget',
    12554: 'a samurai armour of cream-white and gold lacquered plates with dark blue lacing, a gold crane emblem on '
           'the chest, layered shoulder guards, a dark blue sash with a gold medallion, a long laced skirt of gold '
           'and cream plates',
    12555: 'a plate armour of violet star-speckled plates with ornate gold scrollwork, pointed winged gold-edged '
           'pauldrons, a high violet collar, green emeralds set on the chest and arms, layered sleeves',
    12556: 'a dark navy ninja robe with black lacquered shoulder and arm plates, a crossed navy wrap at the neck, gold '
           'lotus embroidery, a wide red sash knotted at the waist with hanging red ribbons, a layered dark skirt',
    12557: 'an Egyptian pharaoh robe of black cloth with gold and turquoise bands, a broad gold collar with turquoise '
           'gems, gold arm plates, gold ankh symbols, a cream shoulder drape, a long pleated turquoise and gold apron',
    12558: 'a barbarian chain-mail coat with bone-white carved plates, long curved horns on the shoulders, grey fur '
           'trim, a necklace of fangs, a bone belt with a bull skull buckle, red leather straps and tassels',
    12559: 'a long-sleeved armour of green-teal plates edged in bronze over dark blue chain mail, a glowing blue '
           'crystal set on the chest on copper rods, blue crystal shards on one shoulder, a brown leather belt with '
           'a pouch',
    12560: 'a pair of tall white boots with sweeping gold scrollwork, swirling pale blue wind patterns, a blue gem '
           'on each shin, dark blue cuffs, gold soles and heels',
    12561: 'a pair of heavy silver steel boots covered in jagged pale blue ice crystals and icicles, white fur cuffs, '
           'blue gems set in silver plates on the shins, thick ridged soles',
}
WEAPON_FAMILIES = {'sword', 'sword2h', 'dagger', 'axe', 'axe2h', 'mace', 'hammer', 'flail', 'spear', 'halberd',
                   'staff', 'bow'}
# Weapon family per design where the manifest's (the icon's size class) is not the build family.
FAMILY = {'xkatana': 'sword2h', 'xnaginata': 'spear', 'x12366': 'mace', 'x12310': 'staff', 'x12345': 'staff',
          'x12308': 'staff'}
BUILDER = {
    **{d: 'auto_weapon' for d in ('xkatana', 'xscimitar', 'xflamberge', 'xnaginata', 'xglaive', 'xgreat_axe',
                                  'xflail', 'x12500', 'x12501', 'x12502', 'x12503', 'x12504', 'x12505', 'x12506',
                                  'x12528', 'x12530', 'x12310', 'x12345', 'x12308')},
    **{d: 'rock' for d in ('x12301', 'x12304', 'x12314', 'x12357', 'x12358', 'x12359', 'x12360', 'x12343',
                           'x12362', 'x12312')},
    **{d: 'outline_slab' for d in ('x12302', 'x12305', 'x12309')},
    'x12331': 'sphere', 'x12334': 'disc', 'x12400': 'book_generic', 'x12524': 'book_generic',
    'x12511': 'amulet_generic', 'x12523': 'amulet_generic',
    'x12353': 'vessel_upright', 'x12373': 'vessel_upright',
    **{d: 'custom' for d in ('x12313', 'x12315', 'x12352', 'x12363', 'x12364', 'x12365', 'x12527', 'x12346',
                             'x12347', 'x12192', 'x12366', 'x12510', 'x12522', 'x12525')},
}
# Standing items (bell, jar, chalice; the Meshy statuettes and dolls): the binding's horizontal length is the icon's
# width (length()).
UPRIGHT = {'x12353', 'x12373', 'x12525'}
# Engine models that already show the icon's object (the model stays in the engine; the binding copies its length).
REUSE = {'x12311': 'skull', 'x12350': 'statuet5'}
MESHY = {'x12349', 'x12351', 'x12367', 'x12368', 'x12369', 'x12370', 'x12371'}
DROPPED = {'xkatana', 'xscimitar', 'xflamberge', 'xnaginata', 'xglaive', 'xgreat_axe', 'xflail', 'x12500', 'x12501',
           'x12502', 'x12503', 'x12504', 'x12505', 'x12506', 'x12510', 'x12511', 'x12522', 'x12524', 'x12525',
           'x12526', 'x12527', 'x12528', 'x12530'}


def length(icon, upright=False):
    """Binding length: the icon's longest opaque side in logical pixels x 0.9 (MM9 classify.py). An upright vessel
    (bell, jar, chalice) stands as the icon shows it, so its horizontal side is the icon's width at that scale."""
    from PIL import Image
    with Image.open(icon) as image:
        box = image.getchannel('A').point(lambda alpha: 255 if alpha > 16 else 0).getbbox()
    side = box[2] - box[0] if upright else max(box[2] - box[0], box[3] - box[1])
    return round(side / 2 * 0.9, 1)


def armour_designs():
    """The contributed armour ladder's designs (armour_art.yml): body armour route relief at 1.3x the icon rule (the
    engine's armour family scale), helms and boots route meshy at the icon's width (standing items)."""
    art = yaml.safe_load(ARMOUR_ART.read_text())
    designs = {}
    for armour_set in art['sets']:
        n = armour_set['n']
        if n not in ARMOUR:
            raise SystemExit(f'armour set {n}: no description in classify.py ARMOUR')
        for slot, family, offset in ARMOUR_SLOTS:
            item = 12600 + 3 * (n - 1) + offset
            title, draw = ARMOUR[n][1][slot]
            icon = f'{ARMOUR_ICONS}/xeen_item_{item}.png'
            body = slot == 'armor'
            side = length(REPO / icon, upright=not body)
            designs[f'x{item}'] = {
                'icon': f'xeen_item_{item}', 'name': title, 'family': family,
                'route': 'relief' if body else 'meshy', 'builder': 'relief' if body else '', 'items': [item],
                'length': round(side * 1.3, 1) if body else side, 'source': 'armour_contrib', 'set': n,
                'master': f"{art['source_root']}/{armour_set['folder']}/{armour_set[slot]['icon']}",
                'icon_file': icon, 'description': f'{title}: {draw}'}
    return designs


def item_names():
    """Item id -> name from the Xeen items.txt (generated by tools/xeen/gen_items.py)."""
    names = {}
    for line in (REPO / ITEMS).read_text().splitlines()[2:]:
        fields = line.split('\t')
        if fields[0].isdigit():
            names[int(fields[0])] = fields[2]
    return names


def accessory_designs():
    """The second delivery's accessories (armour_art.yml `accessories`, D-247 Q8): one design per item, the
    contributor's HD original as the design painting and Meshy master. Every length is the icon rule (the icon's
    longest side x 0.9): gauntlets are laid on their side and cloaks are folded heaps, so their longest side lies
    flat."""
    art = yaml.safe_load(ARMOUR_ART.read_text())
    names = item_names()
    designs = {}
    for accessory in art['accessories']:
        item = accessory['id']
        family, route, builder = ACCESSORY_KINDS[accessory['kind']]
        if item in MESHY_ACCESSORIES:
            route, builder = 'meshy', ''
        builder = ACCESSORY_BUILDERS.get(item, builder)
        if item not in ACCESSORIES:
            raise SystemExit(f'accessory {item}: no description in classify.py ACCESSORIES')
        icon = f'{ARMOUR_ICONS}/xeen_item_{item}.png'
        # Worn armour pieces (D-255's artifacts) take the ladder's lengths: body armour 1.3x the icon rule, helms and
        # boots stand at the icon's width.
        side = length(REPO / icon, upright=family in ('helm', 'boots'))
        side = round(side * 1.3, 1) if family == 'armor' else side
        designs[f'x{item}'] = {
            'icon': f'xeen_item_{item}', 'name': names[item], 'family': family, 'kind': accessory['kind'],
            'route': route, 'builder': builder, 'items': [item], 'length': side,
            'source': 'accessories_contrib',
            'master': f"{art['accessories_root']}/{accessory['folder']}/{accessory['icon']}",
            'icon_file': icon, 'description': f"{names[item]}: {ACCESSORIES[item]}"}
    return designs


def build_family(design, target):
    family = FAMILY.get(design, target['family'])
    if family in WEAPON_FAMILIES or family in ('ring', 'amulet', 'book'):
        return family
    return 'bottle' if BUILDER.get(design) == 'vessel_upright' else 'misc'


def main():
    manifest = yaml.safe_load((ICON_PROJECT / 'manifest.yml').read_text())
    rows = [['design', 'icon', 'family', 'name', 'items', 'route', 'builder']]
    classification = {}
    contributed = {**armour_designs(), **accessory_designs()}
    for target in manifest['targets']:
        design = 'x' + target['file'].removeprefix('xeen_item_')
        if design in contributed:
            continue   # the contributor's own picture replaced the icon project's (12500, D-249 Q5)
        items = target.get('ids') or [target['id']]
        route = 'dropped' if design in DROPPED else 'reuse' if design in REUSE else \
            'meshy' if design in MESHY else 'blender'
        builder = REUSE.get(design) if route == 'reuse' else BUILDER.get(design, '') if route == 'blender' else ''
        if route == 'blender' and not builder:
            raise SystemExit(f'{design}: no builder')
        folder = f"items/{target['file']}"
        classification[design] = {
            'icon': target['file'], 'name': target['name'], 'family': build_family(design, target),
            'route': route, 'builder': builder, 'items': items,
            'length': length(ICON_PROJECT / folder / 'icon_a_x2.png', design in UPRIGHT | MESHY),
            'master': f'{folder}/paint_a.png', 'icon_file': f'{folder}/icon_a_x2.png',
            'description': f"{target['name']}: {' '.join(target['draw'].split())}"}
        rows.append([design, target['file'], classification[design]['family'], target['name'],
                     ' '.join(str(item) for item in items), route, builder])
    for design, entry in contributed.items():
        classification[design] = entry
        rows.append([design, entry['icon'], entry['family'], entry['name'], str(entry['items'][0]), entry['route'],
                     entry['builder']])
    (HERE / 'classification.json').write_text(json.dumps(classification, indent=1) + '\n')
    with (HERE / 'routes.tsv').open('w', newline='') as stream:
        csv.writer(stream, delimiter='\t', lineterminator='\n').writerows(rows)
    totals = {}
    for row in rows[1:]:
        totals[row[5]] = totals.get(row[5], 0) + 1
    print(totals, 'total', len(rows) - 1)


if __name__ == '__main__':
    main()
