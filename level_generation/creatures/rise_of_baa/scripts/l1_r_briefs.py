#!/usr/bin/env python3
"""Lane L1, batch 2: write CODEX_BRIEF.md and TIERS.md for the wave-1 R (retexture) families.

Each family's base was resolved by sha256 (l1_match_base.py, 2026-12-10); the shared R rules follow ORCHESTRATOR.md
§4.1 and the review-round-1 lessons of the Soldier (edits of the base masters, outline IoU gate).

    l1_r_briefs.py [family ...]      (default: all)
"""
import hashlib
import sys
from pathlib import Path

REPO = Path("/home/pjasicek/github/OpenYAMM")
C = REPO / "level_generation/creatures"
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


FAMILIES = {
    "servant": dict(
        title="Servant of Baa (685)", world="mm7", stem="mm7_m274", export="mm7_m274_attacks_claude/export/mm7_m274.glb",
        masters="mm7_m274_claude/references_hd",
        masters_note="The export's project reuses the masters of `mm7_m274_claude` (byte-identical copies in "
                     "`mm7_m274_texpass_claude`).",
        tiers=[("A", "Servant of Baa (685)", "xm1094", ".")],
        tiers_md="One monster, one sprite set `xm1094`: one master set. The staff with the green gem is a prop "
                 "(not in the base mesh): not drawn.",
        base_desc="a long-bearded mage: tall pointed two-tone collar, gold shoulder yoke, a long closed green robe "
                  "with gold trim and a dark inner front panel, a gold belt with a red jewel, wide bell sleeves with "
                  "gold cuffs, a long magenta star cape behind, brown shoes",
        mapping="""- Head: Maestro's man: dark brown hair, a LONG dark-brown to black full beard (paint the base's
  red beard area dark brown; same beard outline), light skin.
- The tall collar: the raised collar of the coat in the coat's red plaid, darker red on its inside.
- The gold shoulder yoke: the coat's shoulders, red plaid (no gold).
- The robe: a long open RED COAT: crimson with a darker red CHECK/plaid pattern and thin gold-tan trim lines along
  its front edges, cuffs and hem; the dark inner front panel between the front edges becomes his CREAM-WHITE
  trousers/undergarment seen through the open coat.
- The belt: a dark brown leather belt with a round silver buckle (the red jewel becomes the buckle), a small leather
  pouch at the side.
- Sleeves: red plaid with a gold-tan cuff band; hands bare.
- The cape behind: the back of the same long red plaid coat (no stars, no magenta).
- Shoes: RED leather boots.""",
    ),
    "devotee": dict(
        title="Devotee and Worshipper of Baa (686-688)", world="mm6", stem="mm6_sor1",
        export="mm6_sor1_followup2_claude/export/mm6_sor1.glb", masters="mm6_sor1_codex/references_hd",
        masters_note="`mm6_sor1_followup2_claude` (the export) is a follow-up of the mesh built from the "
                     "`mm6_sor1_codex` masters (ORCHESTRATOR.md §5 names them).",
        tiers=[("A", "Devotee of Baa (686)", "xm1019", ".")],
        tiers_md="Devotee (686) and Worshipper (687, 688) all use `xm1019` with a tint: colour-only tiers, one "
                 "master set (ramps later).",
        base_desc="a bearded sorcerer: a tall stand-up collar, gold shoulder points, a long purple robe to the floor "
                  "with a red-and-gold front band, a gold belt of round discs, wide sleeves to the wrists with gold "
                  "bracers, brown shoes",
        mapping="""- Head: Maestro's man: BALD, very dark brown skin, no beard: paint the base's hair and beard areas as
  his dark skin (the outline stays; the beard area becomes a dark-skinned jaw and neck).
- The collar and shoulder points: the robe's turquoise cloth.
- The robe: a long shiny TURQUOISE / cyan robe (mottled satin), with a large GOLD ANKH on the chest and another on the
  back; along the bottom of the robe, painted orange-yellow FLAMES rising from the hem to about knee height, all
  around; the red-and-gold front band becomes plain turquoise.
- The belt of discs: a white-silver sash belt with an orange-red SUN medallion at the front.
- Sleeves: turquoise; the bracers and hands: his dark skin.
- Shoes: dark brown sandals or shoes.""",
    ),
    "prophet": dict(
        title="Prophet of Baa (693, 696-699)", world="mm7", stem="mm7_m174",
        export="mm7_m174_followup2_claude/export/mm7_m174.glb", masters="mm7_m174_claude/references_hd",
        masters_note="`mm7_m174_followup2_claude` (the export) follows the mesh built from the `mm7_m174_claude` "
                     "masters.",
        tiers=[("A", "Prophet of Baa (693, 696-699)", "xm1021", ".")],
        tiers_md="All Prophet rows use `xm1021`: one master set. The halo replaces the base's sun crown: the crown "
                 "is cut from the mesh in production and the halo is a separate attachment (ORCHESTRATOR.md §5).",
        base_desc="a sun priest: a gold sun-ray crown and gold face mask, a red stand-up collar, a gold wavy-pattern "
                  "shoulder cape to the elbows, a long red striped robe to the floor, a green-and-gold stole hanging "
                  "down the front, gold bracers, bare hands",
        mapping="""- Head: NO sun crown and NO mask: Maestro's young man's face, short curly reddish-blond hair with a
  green LAUREL wreath. The crown's rays are not drawn (this is the one allowed outline change: they are removed from
  the mesh); behind the head draw Maestro's HALO, a thin gold-red ring disc with a patterned centre, as in his frames
  (a separate attachment; in the side views it is seen edge-on, in the back view it covers the back of the head).
- The collar: orange-gold cloth.
- The gold shoulder cape: a shaggy golden-YELLOW feathered mantle with darker gold-brown feather tips (Maestro), same
  outline.
- The robe: long ORANGE-GOLD satin with a red star/flower pattern all over.
- The stole: a long golden-yellow sash hanging down the front.
- Bracers and hands: skin; sleeves (if visible) the robe's orange-gold.""",
    ),
    "recruit": dict(
        title="Recruit, Footman and Militia of Baa (700-702)", world="mm7", stem="mm7_m226",
        export="gait_rollout_20261031/h07/export/mm7_m226.glb", masters="mm7_m226_claude/references_hd",
        masters_note="The export (gait roll-out of 2026-10-31) keeps the mesh built from the `mm7_m226_claude` "
                     "masters.",
        tiers=[("A", "Recruit of Baa (700)", "xm1059", "."), ("B", "Footman of Baa (701)", "xm1058", "tier_b"),
               ("C", "Militia of Baa (702)", "xm1060", "tier_c")],
        tiers_md="The three sets differ in outfit (A sleeveless leather vest; B bare chest with a harness and studded "
                 "sleeves; C steel helmet, spiked pauldrons and leg plates): three master sets, separate paints on "
                 "the same mesh (pattern and material differ, CLAUDE_CREATURE_TEXTURES.md). The curved sword is a "
                 "prop: not drawn.",
        base_desc="a young man with a dark ponytail: a green quilted jacket with long sleeves, a spiked leather "
                  "shoulder yoke, a green scarf, spiked leather bracers, a belt with a gold dagger at the hip and a "
                  "sword hilt over the back, brown leather trousers with green lacing, tall black buckled boots",
        mapping="""All tiers: the dagger at the hip and the sword hilt on the back stay as they are (steel and leather);
the hands bare skin; muscular tanned skin where the tier is bare.

Tier A, Recruit (`xm1059`): blond slicked-back hair with the ponytail, a short blond beard; the jacket becomes a
SLEEVELESS black leather VEST with a wide brown leather belt with a round buckle; the sleeves and the scarf become
bare muscular skin (arms, neck); the shoulder yoke becomes black leather with dark studs where the spikes are; the
bracers become brown leather wrist wraps; trousers black worn leather; boots brown leather with steel SHIN plates.

Tier B, Footman (`xm1058`): dark slicked hair, ponytail, stubble; the jacket becomes a BARE CHEST crossed by black
leather HARNESS straps with a ring at the sternum; the sleeves become black leather sleeves covered in rows of small
silver STUDS, black gloves; the shoulder yoke studded black leather; the scarf bare neck; a wide black belt with a
silver band; the trousers black to the knee with brown leather knee cuffs; boots black.

Tier C, Militia (`xm1060`): the hair becomes a polished steel open HELMET with a nasal bar (inside the head outline;
the ponytail becomes the helmet's dark leather neck flap); a dark beard; the jacket becomes a black sleeveless crop
vest with a grey sash across the chest; the shoulder yoke becomes polished steel spiked PAULDRONS; the sleeves bare
skin; the bracers steel vambraces; the trousers black with steel THIGH plates; boots black with steel GREAVES.""",
    ),
    "crossbowman": dict(
        title="Crossbowman, Veteran Crossbowman and Marksman of Baa (706-708)", world="mm7", stem="mm7_m154",
        export="lod_repair_claude/export/mm7_m154.glb", masters="mm7_m154_claude/references_hd",
        masters_note="The export is the LOD repair of the `mm7_m154_claude` mesh.",
        tiers=[("A", "Crossbowman of Baa (706)", "xm1004", "."), ("B", "Veteran Crossbowman (707)", "xm1005", "tier_b"),
               ("C", "Marksman of Baa (708)", "xm1006", "tier_c")],
        tiers_md="The three sets differ in outfit (A kettle hat and white hood; B mail coif and greaves; C a yellow "
                 "tunic, pauldrons and thigh boots): three master sets on the same mesh. The crossbow, B's shield on "
                 "the back and C's red bolt case are props: not drawn.",
        base_desc="a dark-skinned archer: a steel helmet with two small horns over a mail coif, a gold gorget, steel "
                  "pauldrons, mail sleeves, a green tunic with a white tree emblem, a brown leather strap across the "
                  "chest, a belt, gold gauntlets, tall tan leather boots, a quiver of arrows on the back",
        mapping="""All tiers: the helmet keeps its shape (its small horns painted in the helmet's metal); the quiver on the
back stays a brown leather quiver with bolts; the chest strap brown leather.

Tier A, Crossbowman (`xm1004`): light skin; helmet a polished steel kettle hat; the mail coif and gorget a WHITE cloth
hood; the pauldrons the tunic's blue cloth; the tunic royal BLUE (mottled) with a white-silver rampant GRIFFIN on the
chest, a white lower panel on its hem; sleeves blue to the elbow, then skin with steel vambraces; gauntlets skin
hands; legs parti-coloured, one leg blue and one white; boots brown leather.

Tier B, Veteran (`xm1005`): light skin; helmet polished steel; coif and gorget steel MAIL; pauldrons and sleeves steel
plates over mail; the tunic royal blue with the white griffin and a jagged white dagged hem; gauntlets steel; legs
white and blue; boots with polished steel GREAVES.

Tier C, Marksman (`xm1006`): dark skin; helmet polished steel with cheek plates; coif steel mail; the gorget and
pauldrons scalloped SILVER plates; the tunic YELLOW-GREEN with a dark tree emblem and a red belt; sleeves short, then
dark skin; gauntlets brown leather gloves; legs black shorts then tall brown THIGH boots.""",
    ),
    "swordsman": dict(
        title="Swordsman and Templar of Baa (720-721)", world="mm7", stem="mm7_m406",
        export="mm7_m406_rework_codex/export/mm7_m406.glb", masters="mm7_m406_claude/references_hd",
        masters_note="The installed rework (`mm7_m406_rework_codex`, 2026-12-02) reused the five masters of "
                     "`mm7_m406_claude` (its BRIEF.md and review/gates/input_sha256.txt).",
        tiers=[("A", "Swordsman of Baa (720)", "xm1061", "."), ("B", "Templar of Baa (721)", "xm1062", "tier_b")],
        tiers_md="A and B differ in outfit (B a closed great helm with a plume, full plate arms, a white-and-magenta "
                 "tabard with a griffin): two master sets on the same mesh. The sword and B's round shield are props; "
                 "B's feather plume lies outside the base head and is a separate part: not drawn.",
        base_desc="a bearded swordsman: a spiked open helmet over a mail coif, a blue-and-white quartered tabard with "
                  "white chevrons, a brown leather belt, bare upper arms, steel vambraces and gauntlets, steel plate "
                  "legs with gold knee cops, steel sabatons",
        mapping="""Tier A, Swordsman (`xm1061`): the same as the base with Maestro's colours: the helmet and coif steel; the
tabard ROYAL BLUE and WHITE quartered with white chevrons on the blue, clean (no blood stains); a red-brown belt;
bare upper arms; black-and-steel gauntlets with black cuffs; steel plate legs with DARK steel knee cops (not gold);
the lower legs and feet black leather boots.

Tier B, Templar (`xm1062`): the head becomes a closed steel GREAT HELM with a narrow eye slit and green-trimmed edges
(inside the head and coif outline; no face, no beard visible); the bare upper arms become full steel PLATE arms; the
tabard WHITE and MAGENTA quartered with a magenta rampant GRIFFIN on the white quarter (front) and plain quarters on
the back; a red belt; steel gauntlets; steel plate legs and sabatons.""",
    ),
    "crusader": dict(
        title="Crusader of Baa (722)", world="mm6", stem="mm6_kni", export="mm6_kni_animfix_claude/export/mm6_kni.glb",
        masters="mm6_kni_codex/references_hd",
        masters_note="The export (anim fix of 2026-11-11) keeps the `ro1` cut of `mm6_kni_reduce_claude`, textured "
                     "from the v1 masters of `mm6_kni_codex` (\"they match this mesh\", that README).",
        tiers=[("A", "Crusader of Baa (722)", "xm1063", ".")],
        tiers_md="One monster, one sprite set `xm1063`: one master set. The sword is a prop: not drawn.",
        base_desc="a black-chrome knight: a closed helm with upward horns and violet ram-horn spirals at the sides, "
                  "long black hair falling down the back, skull pauldrons, spiked arm plates, violet trims, a banded "
                  "cuirass, plate legs",
        mapping="""- The helm: Maestro's dark steel closed helm with a narrow ORANGE-glowing eye slit and a ridged crest; the
  horns and the ram-horn spirals painted as dark steel ridges and side guards (no violet).
- The long hair: a long dark grey-black horsehair plume hanging from the back of the helm (same outline).
- Pauldrons: dark steel with an engraved pattern (no skulls); spikes dark steel.
- The cuirass: dark gunmetal steel with an ornate ENGRAVED breastplate pattern; plain dark steel fauld.
- Arms and gauntlets: dark steel plate; legs dark steel plate with lighter polished edges.
- No violet anywhere: dark grey steel with silver edge highlights, as Maestro.""",
    ),
    "brute_goblin": dict(
        title="Brute and Raider Goblin (796-797)", world="mm7", stem="mm7_m246",
        export="mm7_m246_lodrepair_claude/export/mm7_m246.glb", masters="mm7_m246_claude/references_hd",
        masters_note="The installed original (kept by the user; equal to `mm7_m246_rework_codex/work/before_rework/`) "
                     "is the LOD repair of the `mm7_m246_claude` mesh.",
        tiers=[("A", "Brute Goblin (796)", "xm1073", "."), ("B", "Raider Goblin (797)", "xm1074", "tier_b")],
        tiers_md="A and B differ in outfit (B a bronze helmet, bronze pauldrons and crossed chest straps): two master "
                 "sets on the same mesh. The spiked flail is a prop: not drawn.",
        base_desc="a green goblin warrior: a gold crested helmet over red hair, a blue scale vest with gold trim, a "
                  "spiked gold pauldron, gold-trimmed bracers, blue scale trousers, spiked gold greaves, brown boots",
        mapping="""Both tiers: grey-GREEN skin (Maestro's dull olive-grey green, not bright green), tusks, long greasy
BLACK hair (the red hair area); ragged BROWN leather trousers with straps (the blue scale trousers); the greaves
brown leather leg wraps; the boots painted as bare grey-green FEET with toes; bracers brown leather wraps.

Tier A, Brute (`xm1073`): no helmet: the helmet area becomes the top of his head with the long black hair; the vest
becomes his BARE muscular grey-green torso; the pauldron a ragged brown leather shoulder pad.

Tier B, Raider (`xm1074`): a bronze-gold HELMET with a studded crest; bronze-gold PAULDRONS; the vest his bare torso
crossed by two brown leather STRAPS with a round bronze buckle on the chest.""",
    ),
}
sys.path.insert(0, str(Path(__file__).resolve().parent))
from l1_r_families_b3 import FAMILIES_B3  # noqa: E402
FAMILIES.update(FAMILIES_B3)
from l1_v_families_b3 import FAMILIES_V3  # noqa: E402
FAMILIES.update(FAMILIES_V3)

COMMON = """# Codex brief: HD retexture masters for the {title} (`rob_{fam}`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` ({kind_line}). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_{fam}_claude/references_hd/`{subs}. Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/{world}/models/{stem}.glb`, sha256 `{gsha}`. It equals
  `level_generation/creatures/{export}` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/{masters}/` `00_three_quarter.png` … `04_right.png` (sha256 {msha}).
  {masters_note}
- The base: {base_desc}.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas ({canvas}), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.
{parts}
## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
{tier_rows}

{tiers_md}

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop
  after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an
  edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04 (after at most one uniform scale and offset); pick the closer draft.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).
{extra_runs}
## Inputs

RUN 1 (tier X): 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape: the figure
has another pose and cut and may hold a weapon). In view 0 the figure faces the camera, so ITS right hand is on the IMAGE
LEFT; views 1-3 turn its RIGHT side toward the camera.

RUN 2 (tier X): 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to
edit for the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png`
(paint authority); 6. the tier's `standing_views.png`.

## Deliverables per tier (transparent background, {canvas}, unresized returns)

`00_three_quarter.png`, `01_front.png` (the figure's RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (its LEFT side,
facing IMAGE LEFT), `04_right.png` (its RIGHT side, facing IMAGE RIGHT): the same views as the base masters of the same
names. Also `generation_runs.json` in the tier folder (id, prompt, inputs with sha256, output path, selected flag,
reason, alpha IoU against the base, superseded runs) and, after RUN 2, a `selected_views_review.png` contact sheet.
Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model. Keep every outline of the base image exactly: same body, same
pose, same proportions, same head, collar, sleeves, hem, legs and feet shapes. Only the surfaces change. Transparent
background, no floor, no shadow, no text, even soft neutral studio light (no dark vignette, no coloured glow),
semi-realistic game materials with sharp fine detail.

Mapping of the base's parts to the new outfit:

{mapping}

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; {canvas}; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
"""


def write(fam: str) -> None:
    f = FAMILIES[fam]
    proj = C / f"rob_{fam}_claude"
    ref = proj / "references_hd"
    ref.mkdir(parents=True, exist_ok=True)
    glb = REPO / f"assets_source/worlds/{f['world']}/models/{f['stem']}.glb"
    gsha = sha(glb)
    esha = sha(C / f["export"])
    assert gsha == esha, (fam, gsha, esha)
    msha = ", ".join(f"{v[:2]} `{sha(C / f['masters'] / v)[:8]}`" for v in VIEWS)
    rows = "\n".join(f"| {t} | {m} | `{s}` | `references_hd/{'' if sub == '.' else sub + '/'}` |"
                     for t, m, s, sub in f["tiers"])
    subs = "".join(f" (and its `{sub}/`)" for _, _, _, sub in f["tiers"] if sub != ".")
    kind_line = f.get("kind_line", "kind R, a retexture: a NEW PAINT on an existing 3D model's exact geometry")
    parts = f"\n## New parts (kind V)\n\n{f['parts']}\n" if "parts" in f else ""
    extra_runs = f"{f['extra_runs']}\n" if "extra_runs" in f else ""
    if "prop" in f:
        subs += f" (and its `{f['prop']}/`)"
    text = COMMON.format(canvas=f.get("canvas", "1024 x 1536 portrait"), title=f["title"], fam=fam, subs=subs,
                         world=f["world"], stem=f["stem"], gsha=gsha, kind_line=kind_line, parts=parts,
                         extra_runs=extra_runs,
                         export=f["export"], masters=f["masters"], msha=msha, masters_note=f["masters_note"],
                         base_desc=f["base_desc"], tier_rows=rows, tiers_md=f["tiers_md"], mapping=f["mapping"])
    (ref / "CODEX_BRIEF.md").write_text(text)
    tiers = "\n".join(f"- {t}: {m}, Maestro `{s}`, folder `references_hd/{'' if sub == '.' else sub + '/'}`"
                      for t, m, s, sub in f["tiers"])
    (ref / "TIERS.md").write_text(f"# rob_{fam} tiers (lane L1, 2026-12-10)\n\n{tiers}\n\n{f['tiers_md']}\n\n"
                                  f"Read from each tier's `standing_views.png` beside the base masters "
                                  f"(`rise_of_baa/work_l1/{fam}.png`-style sheets, l1_family_sheet.py).\n")
    for _, _, _, sub in f["tiers"]:
        (ref / sub / "raw").mkdir(parents=True, exist_ok=True)
    if "prop" in f:
        (ref / f["prop"] / "raw").mkdir(parents=True, exist_ok=True)
    print(f"rob_{fam}: base {gsha[:8]} = {f['export']}; tiers {[t[2] for t in f['tiers']]}")


for fam in sys.argv[1:] or FAMILIES:
    write(fam)
