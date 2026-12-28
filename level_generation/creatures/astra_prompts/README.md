# Prompts: rebuild the MM6–MM8 humanoids, Claude as lead and a Claude subagent in Blender

**Worker: a Claude subagent, not Astra, unless the user says otherwise** (user, 2026-12-23). The open briefs say so too; finished ones keep their old text. The folder keeps its name because many files link to it.

One file per character, 115 jobs in all. **One file = one character = one worker** under a Claude lead. Written 2026-12-18.

## How to use

Open a new Claude session in the repository and type, for example:

> Read level_generation/creatures/astra_prompts/mm6/A01_mm6_fmp.md and do it.

Each prompt allows its session to run one Claude subagent, spend up to 60 Meshy credits, and install over the current model (with a backup of the old one). It does not allow commits. Change those lines in the prompt if you want it otherwise.

- **One worker per character.** One session may lead a small group (3 to 5 characters, to keep token costs down) and ends when they are installed and committed. Heavy jobs queue through `tools/heavy.sh`.
- The MM7 troll has no job of its own: it is the same body as the MM8 troll peasant, so the `mm8_m480` job installs both.
- **Cost of the first two (Astra):** the peasant woman took nine Astra rounds, about 5.5 hours and 18 million tokens. The guard took five rounds, with rounds 2 to 5 taking 25 to 50 minutes each. Both used 20 Meshy credits.
- All of section A is 17 characters, about 340 Meshy credits at that rate. All 115 would be about 2,300.

| File | What |
|---|---|
| [ORCHESTRATOR.md](ORCHESTRATOR.md) | the guide every session reads first: steps, commands, review points, gates, install |
| [lead_ingame.py](lead_ingame.py) | in-game pictures: tiers side by side, forced far LODs, a fall and a fight, for MM6, MM7 and MM8 |
| `overview/mm6.jpg`, `mm7.jpg`, `mm8.jpg` | every character as installed on 2026-12-18 (local pictures, not in git) |

## Sections

| Section | Characters | Meaning |
|---|---:|---|
| A. Do first | 17 | People you meet often, or who look weakest beside the finished ones. The route fits them directly. |
| B. Good candidates | 36 | People too, so the route fits directly. You meet them less, or they already look decent. |
| C. Little to gain | 7 | Already good, or face and body are hidden. Each prompt tells the lead to stop if it cannot name three real improvements. |
| D. Human-shaped monsters | 35 | Two arms and two legs, but not a human body: rig, proportions and clips need adapting. The first ones win the most. |
| E. Poor fit | 20 | Wings, tails, extra arms or no legs. Human clips do not fit and most look good today. Only if everything is to be redone. |

"Maps" counts the maps where the family is on the random spawn list, "placed" the ones placed by hand. The look was judged from one standing picture at middle distance, not from close-ups or moves. Each session updates the State column of its own row.

**What is done and what is missing, with links to every character's documents: [HUMANOID_LEDGER.md](../HUMANOID_LEDGER.md).** Run `build_ledger.py` after changing a state here.

Finished on this route, so without a prompt: MM6 peasant woman (`mm6_pfem_astra`), New Sorpigal guard (`mm6_gua_astra`), MM6 male peasant (`mm6_pman_astra`).

## MM6 (35)

### MM6 A. Do first

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [A01](mm6/A01_mm6_fmp.md) `mm6_fmp` | Peasant woman with apron | Flat face, stiff arms hanging off the body, plain brown dress. She stands next to the finished peasant woman, who makes her look old. | 0 | 38 | installed 2026-12-18, waiting for the user's look (`mm6_fmp_astra`) |
| [A02](mm6/A02_mm6_pmn2.md) `mm6_pmn2` | Mage with staff | Stubby and cartoonish beside the new guard: short legs, big head, flat boots. | 2 | 5 | installed 2026-12-18 (`mm6_pmn2_astra`); new movement from MM9 donors installed, user: "much better" |
| [A03](mm6/A03_mm6_cle.md) `mm6_cle` | Cleric of Baa with staff | Flat green outfit, shapeless legs, plain mantle. | 4 | 3 | installed 2026-12-18 (`mm6_cle_astra`) |
| [A04](mm6/A04_mm6_figc.md) `mm6_figc` | Fighter with axe and shield | Solid but blocky; smooth grey limbs and a flat tabard. | 4 | 0 | installed 2026-12-18 (`mm6_figc_astra`), accepted by the user 2026-12-19 |
| [A05](mm6/A05_mm6_dru1.md) `mm6_dru1` | Druidess | Bare arms, legs and face on a simple body: exactly where this route helps most. | 4 | 0 | installed 2026-12-19 (v7: new elbows, pfem-based face, chest, far faces), waits for the user's verdict (`mm6_dru1_astra`) |
| [A06](mm6/A06_mm6_sor1.md) `mm6_sor1` | Sorcerer with staff | Decent already, but common: soft face, flat robe front, stiff sleeves. | 4 | 12 | installed 2026-12-19 (`mm6_sor1_astra`), waiting for the user's verdict |

### MM6 B. Good candidates

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [B01](mm6/B01_mm6_nobl.md) `mm6_nobl` | Swordsman with cape | Good design, weak detail in face and hands; the cape is stiff. | 3 | 13 | installed 2026-12-19 (`mm6_nobl_astra`), waiting for the user's verdict |
| [B02](mm6/B02_mm6_thf.md) `mm6_thf` | Thief in a hooded cloak | Cloak and hood hide most of him; the body texture is weak. | 3 | 1 | installed 2026-12-24 (`mm6_thf_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |
| [B03](mm6/B03_mm6_arc1.md) `mm6_arc1` | Archer woman | Very thin legs, doll-like outline, flat hair. | 2 | 6 | installed 2026-12-23 (`mm6_arc1_opus`), made by Claude instead of Astra; new head after the user's feedback installed the same day; reviewed by the user and committed 2026-12-23 |
| [B04](mm6/B04_mm6_mfp.md) `mm6_mfp` | Cutpurse woman in a sari | Flat tube of a skirt with a stamped pattern. | 2 | 0 | installed 2026-12-25 (`mm6_mfp_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B05](mm6/B05_mm6_mep.md) `mm6_mep` | Follower of Baa with turban and staff | Good identity, thin arms, staff floats beside the hand. | 2 | 0 | installed 2026-12-20 ([mm6_mep_astra](../mm6_mep_astra/README.md)), awaiting user review |
| [B06](mm6/B06_mm6_bar1.md) `mm6_bar1` | Magyar swordswoman | Bare skin shows the old body: hard shoulders, flat stomach, stiff hair. | 2 | 0 | installed 2026-12-25 (`mm6_bar1_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B07](mm6/B07_mm6_natm.md) `mm6_natm` | Cannibal man with spear and shield | Strong idea, weak anatomy in shoulders and knees. | 2 | 0 | installed 2026-12-25 (`mm6_natm_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B08](mm6/B08_mm6_natf.md) `mm6_natf` | Cannibal woman with curved blade and long shield | Reads well from afar; face and hands are simple. | 2 | 0 | installed 2026-12-28 (`mm6_natf_astra`), made by Claude instead of Astra; accepted by the user and installed |
| [B09](mm6/B09_mm6_dwa1.md) `mm6_dwa1` | Dwarf | Good already; hands and beard are simple. | 2 | 1 | installed 2026-12-25 (`mm6_dwa1_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B10](mm6/B10_mm6_mer1.md) `mm6_mer1` | Merchant | Rebuilt on the MM9 rig and fine from afar, but you hardly ever meet him. | 0 | 1 | installed 2026-12-27 (`mm6_mer1_astra`), Claude and Astra, lead F; accepted by the user, committed 2026-12-28 |

### MM6 C. Little to gain

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [C01](mm6/C01_mm6_mnk1.md) `mm6_mnk1` | Hooded monk | Already good: robe and a black hood with no face. | 3 | 1 | open |
| [C02](mm6/C02_mm6_kni.md) `mm6_kni` | Death Knight | Already good: full black armour with blue glow. | 2 | 0 | open |
| [C03](mm6/C03_mm6_fgt.md) `mm6_fgt` | Thug with spiked mace | Reworked and installed on 2026-12-02 (`mm6_fgt_rework_codex`). | 3 | 0 | open |

### MM6 D. Human-shaped monsters

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [D01](mm6/D01_mm6_lch.md) `mm6_lch` | Lich | Thin bones in oversized red boots; looks clownish. | 4 | 3 | installed 2026-12-23 (`mm6_lch_opus`), made by Claude instead of Astra, also on the three Xeen liches; reviewed by the user and committed 2026-12-23 |
| [D02](mm6/D02_mm6_ogr.md) `mm6_ogr` | Ogre | Good outline, rubbery skin and simple hands. | 3 | 0 | planned, lead I (after G and H) |
| [D03](mm6/D03_mm6_gob2.md) `mm6_gob2` | Goblin | Good, rebuilt on 2026-10-10; big ears, hands and feet. | 3 | 2 | open |
| [D04](mm6/D04_mm6_ske.md) `mm6_ske` | Skeleton with sword | Already good. | 4 | 0 | installed 2026-12-28 (lead G) |
| [D05](mm6/D05_mm6_min1.md) `mm6_min1` | Minotaur with axe | Already good. | 3 | 1 | planned, lead J (after G and H) |
| [D06](mm6/D06_mm6_lzd.md) `mm6_lzd` | Lizard man archer | Good; face and scales are simple. | 2 | 0 | open |
| [D07](mm6/D07_mm6_wwf.md) `mm6_wwf` | Werewolf | Fine, and **you chose to keep it**. | 2 | 1 | open |
| [D08](mm6/D08_mm6_ttn.md) `mm6_ttn` | Titan | Good; very large, so textures are seen close to the feet. | 2 | 0 | open |
| [D09](mm6/D09_mm6_jak1.md) `mm6_jak1` | Guardian of VARN | One of the best of MM6. | 1 | 2 | open |

### MM6 E. Poor fit

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [E01](mm6/E01_mm6_hrp.md) `mm6_hrp` | Harpy | Good. Wings instead of a normal upper back; bird legs. | 2 | 0 | open |
| [E02](mm6/E02_mm6_gar.md) `mm6_gar` | Gargoyle | Good. Stone skin, large bat wings. | 1 | 0 | open |
| [E03](mm6/E03_mm6_demon.md) `mm6_demon` | Devil (walking) | Good, and other work depends on it. | 5 | 1 | open |
| [E04](mm6/E04_mm6_wdm.md) `mm6_wdm` | Devil (flying) | Good, and other work depends on it. | 2 | 0 | open |
| [E05](mm6/E05_mm6_med.md) `mm6_med` | Medusa | Good. Snake tail instead of legs, snakes for hair. | 2 | 0 | open |
| [E06](mm6/E06_mm6_djn.md) `mm6_djn` | Genie | Good. Smoke tail instead of legs. | 2 | 1 | open |
| [E07](mm6/E07_mm6_gst.md) `mm6_gst` | Ghost | Good. Torn shroud, skull and bone hands. | 3 | 0 | open |

## MM7 (44)

### MM7 A. Do first

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [A01](mm7/A01_mm7_m352.md) `mm7_m352` | Human peasant man | The weakest townsman of MM7 and the one you meet most: flat tunic, shapeless legs, painted hair. | 0 | 122 | installed 2026-12-19, waiting for the user's look (`mm7_m352_astra`) |
| [A02](mm7/A02_mm7_m342.md) `mm7_m342` | Human peasant woman in a laced dress | Odd face with a clay look, stiff skirt. | 0 | 71 | done: installed 2026-12-19, user accepted after the texture pass against the waxy look (`mm7_m342_astra`) |
| [A03](mm7/A03_mm7_m372.md) `mm7_m372` | Human peasant woman with veil | Plain mask of a face in a simple green gown. | 0 | 40 | installed 2026-12-19 (`mm7_m372_astra`) |
| [A04](mm7/A04_mm7_m362.md) `mm7_m362` | Human peasant man with vest and sword | Better outline, but the face and hair still look wrong. | 0 | 44 | installed 2026-12-19 (`mm7_m362_astra`); stage 5 wax repair and stage 6 reduction (8,912 tris) installed the same day, waiting for the user |
| [A05](mm7/A05_mm7_m406.md) `mm7_m406` | Town guard and swordsman | 67 placed by hand in 4 maps: the guard of MM7. Bare upper arms between plate and cloth look odd; mail and tabard are flat. | 3 | 67 | **installed 2026-12-19** (`mm7_m406_astra`; 20 Meshy credits; LOD0 10,560 after reduction, Attack arm reworked) |
| [A06](mm7/A06_mm7_m322.md) `mm7_m322` | Elven woman with staff | Thin, simple face, flat trousers. | 0 | 40 | jaw, hairline and facial shading revised and installed 2026-12-19 (`mm7_m322_astra/review/s7/game/`), awaiting review |
| [A07](mm7/A07_mm7_m332.md) `mm7_m332` | Elven man | Wide, human body with jeans-like trousers; does not read as an elf. | 0 | 42 | Stage 5 skin and hair revision installed 2026-12-19 (`mm7_m332_astra`), awaiting user review |

### MM7 B. Good candidates

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [B01](mm7/B01_mm7_m426.md) `mm7_m426` | Warlock woman | Torn-looking dark patches on the red skirt, hard folds, plain face. | 4 | 9 | installed 2026-12-19 (`mm7_m426_astra`), waiting for the user's verdict |
| [B02](mm7/B02_mm7_m274.md) `mm7_m274` | Sorcerer with staff | Rich outfit; beard, hair and face are weak. | 4 | 15 | installed 2026-12-23 (`mm7_m274_opus`), made by Claude instead of Astra, new staff `mm7_m274_staff_opus`; reviewed by the user and committed 2026-12-23 |
| [B03](mm7/B03_mm7_m312.md) `mm7_m312` | Dwarf woman | Ragged white edges on the apron, simple face. | 0 | 21 | installed 2026-12-23 (`mm7_m312_opus`), made by Claude instead of Astra; new scissors attack, also on the nine Rise of Baa rows; reviewed by the user and committed 2026-12-23 |
| [B04](mm7/B04_mm7_m302.md) `mm7_m302` | Dwarf man with cap and beard | Good body, beard like a solid block. | 0 | 9 | installed 2026-12-28 (`mm7_m302_astra`), made by Claude instead of Astra; accepted by the user and installed |
| [B05](mm7/B05_mm7_m442.md) `mm7_m442` | Goblin woman | Stiff pose, ragged white shirt, blocky face. | 0 | 26 | installed 2026-12-23 (`mm7_m442_opus`), made by Claude instead of Astra; new sickle attack, also on the nine Rise of Baa rows; reviewed by the user and committed 2026-12-23 |
| [B06](mm7/B06_mm7_7m452.md) `mm7_7m452` | Goblin man | Good outline, simple face and hands. | 0 | 11 | installed 2026-12-28 (`mm7_7m452_astra`), made by Claude instead of Astra; accepted by the user and installed |
| [B07](mm7/B07_mm7_m190.md) `mm7_m190` | Dwarven soldier | Good; beard, mail and hands are simple. | 2 | 22 | installed 2026-12-23 (`mm7_m190_opus`), made by Claude instead of Astra; axe unchanged; reviewed by the user and committed 2026-12-23 |
| [B08](mm7/B08_mm7_m170.md) `mm7_m170` | Cleric of the Moon | Striking outfit; the hanging banner cloth and the sleeves are stiff. | 3 | 36 | installed 2026-12-23 (`mm7_m170_opus`), made by Claude instead of Astra; also the co-op party cleric; reviewed by the user and committed 2026-12-23 |
| [B09](mm7/B09_mm7_m154.md) `mm7_m154` | Archer with horned helmet | Small flat face, simple tabard. | 4 | 14 | installed 2026-12-24 (`mm7_m154_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |
| [B10](mm7/B10_mm7_m226.md) `mm7_m226` | Bandit | Wide shoulder cape and a blurred lower face. | 3 | 9 | installed 2026-12-24 (`mm7_m226_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |
| [B11](mm7/B11_mm7_m222.md) `mm7_m222` | Soldier woman | Good design; face and hands are simple. | 3 | 0 | installed 2026-12-25 (`mm7_m222_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B12](mm7/B12_mm7_m214.md) `mm7_m214` | Elven archer woman | Open vest on a flat torso, bare feet. | 1 | 8 | installed 2026-12-28 (`mm7_m214_astra`), made by Claude instead of Astra; accepted by the user and installed |
| [B13](mm7/B13_mm7_m218.md) `mm7_m218` | Elven warrior with painted vines | Nearly bare body, so every anatomy fault shows. | 4 | 10 | installed 2026-12-24 (`mm7_m218_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |
| [B14](mm7/B14_mm7_m410.md) `mm7_m410` | Thief with mask | Fine; plain arms and hands. | 3 | 0 | installed 2026-12-25 (`mm7_m410_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B15](mm7/B15_mm7_m174.md) `mm7_m174` | Cleric of the Sun | Strong look; stiff fan of a robe. | 2 | 1 | installed 2026-12-25 (`mm7_m174_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B16](mm7/B16_mm7_m294.md) `mm7_m294` | Necromancer woman | Torn streaks on the bodice, ragged skirt strips. | 4 | 6 | installed 2026-12-24 (`mm7_m294_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |
| [B17](mm7/B17_mm7_m422.md) `mm7_m422` | Vampire | Good coat; plain pale face. | 5 | 2 | installed 2026-12-24 (`mm7_m422_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |

### MM7 C. Little to gain

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [C01](mm7/C01_mm7_m230.md) `mm7_m230` | Knight of the Sword | Already good: full plate and closed helmet. | 4 | 11 | open |
| [C02](mm7/C02_mm7_m290.md) `mm7_m290` | Hooded monk | Already good: robe, folded arms, face in a hood. | 2 | 0 | open |
| [C03](mm7/C03_mm7_m475.md) `mm7_m475` | Tolberti and Robert the Wise | Already good, and there are only two of them in one map. | 1 | 2 | open |

### MM7 D. Human-shaped monsters

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [D01](mm7/D01_mm7_m246.md) `mm7_m246` | Goblin soldier | 122 placed by hand: you meet him constantly. Very noisy gold and green texture; hard to read. | 2 | 122 | installed 2026-12-23 (`mm7_m246_opus`), made by Claude instead of Astra on the LoMM `ORC` rig clips; reviewed by the user and committed 2026-12-23 |
| [D02](mm7/D02_mm7_m470.md) `mm7_m470` | Ghoul | Good; laced leather suit, claws. | 6 | 0 | installed 2026-12-27 (`mm7_m470_astra`), Claude and Astra, lead F; accepted by the user, committed 2026-12-28 |
| [D03](mm7/D03_mm7_m438.md) `mm7_m438` | Zombie holding his own arm | Plain grey body, painted wounds. | 5 | 0 | installed 2026-12-27 (`mm7_m438_astra`), Claude and Astra, lead F; accepted by the user, committed 2026-12-28 |
| [D04](mm7/D04_mm7_m430.md) `mm7_m430` | Wight | Good: skull, rags, long robe. | 6 | 0 | installed 2026-12-27 (`mm7_m430_astra`), Claude and Astra, lead F; accepted by the user, committed 2026-12-28 |
| [D05](mm7/D05_mm7_m270.md) `mm7_m270` | Lich with staff | Good. | 4 | 0 | installed 2026-12-28 (lead G) |
| [D06](mm7/D06_mm7_m398.md) `mm7_m398` | Skeleton warrior | Good: rotten armour, arrows in the back. | 5 | 0 | installed 2026-12-28 (lead G) |
| [D07](mm7/D07_mm7_m254.md) `mm7_m254` | Golem | Good. Large smooth body. | 4 | 7 | finished by lead H, in mm7_m254_opus/ready, not installed (2026-12-28) |
| [D08](mm7/D08_mm7_m286.md) `mm7_m286` | Minotaur with axe | Good and reworked after your review. | 2 | 1 | planned, lead J (after G and H) |
| `mm7_m461` | Troll | Same body as the MM8 troll peasant: done by [mm8 D03](mm8/D03_mm8_m480.md), no job of its own. | 1 | 0 | with mm8 D03 |
| [D10](mm7/D10_mm7_m414.md) `mm7_m414` | Titan | Good. Giant. | 2 | 0 | open |

### MM7 E. Poor fit

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [E01](mm7/E01_mm7_m150.md) `mm7_m150` | Angel | Good. 16 placed by hand in one map. | 3 | 16 | open |
| [E02](mm7/E02_mm7_m282.md) `mm7_m282` | Medusa with bow | Good. Snake tail. | 2 | 1 | open |
| [E03](mm7/E03_mm7_m262.md) `mm7_m262` | Harpy | Good. Wings and bird legs. | 2 | 0 | open |
| [E04](mm7/E04_mm7_m234.md) `mm7_m234` | Gargoyle | Good. Wings, tail, horns. | 3 | 0 | open |
| [E05](mm7/E05_mm7_m238.md) `mm7_m238` | Djinni | Good. Whirlwind instead of legs. | 1 | 0 | open |
| [E06](mm7/E06_mm7_m242.md) `mm7_m242` | Ghost | Good. Torn shroud. | 4 | 4 | open |
| [E07](mm7/E07_mm7_m178.md) `mm7_m178` | Devil | Good; reworked once (`mm7_m178_rework_codex`). | 3 | 1 | open |
| [E08](mm7/E08_mm7_m418.md) `mm7_m418` | Troglodyte | Good. A hunched lizard, hardly a human shape. | 3 | 0 | open |

## MM8 (36)

### MM8 A. Do first

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [A01](mm8/A01_mm8_m412.md) `mm8_m412` | Pirate with cutlass and hook | 144 placed by hand and on 7 maps: the human enemy you meet most in MM8. Good design, simple face, bulging shirt. | 7 | 144 | installed 2026-12-22, repaired and installed again 2026-12-23 (`mm8_m412_opus`), made by Claude instead of Astra on the LoMM `BANDIT` rig clips; reviewed by the user and committed 2026-12-23 |
| [A02](mm8/A02_mm8_m428.md) `mm8_m428` | Dark elf woman | Flat face, hard folds and triangles on the skirt. | 1 | 51 | installed 2026-12-23 (`mm8_m428_opus`), made by Claude instead of Astra; reviewed by the user and committed 2026-12-23 |
| [A03](mm8/A03_mm8_m424.md) `mm8_m424` | Dark elf man | Blocky face and hands, arms stick out. | 1 | 34 | installed 2026-12-23 (`mm8_m424_opus`), made by Claude instead of Astra, new dagger `mm8_m424_dagger_opus`; reviewed by the user and committed 2026-12-23 |
| [A04](mm8/A04_mm8_m620.md) `mm8_m620` | Ragged human | Rough, dark, noisy vest; thin arms. | 1 | 16 | installed 2026-12-23 (`mm8_m620_opus`); reviewed by the user and committed 2026-12-23 |

### MM8 B. Good candidates

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [B01](mm8/B01_mm8_m432.md) `mm8_m432` | Dark elf warrior | Good armour; plain face, very dark body. | 1 | 20 | installed 2026-12-25 (`mm8_m432_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B02](mm8/B02_mm8_m464.md) `mm8_m464` | Vampire townswoman | Smooth doll body; the embroidery looks smeared. | 0 | 19 | installed 2026-12-23 (`mm8_m464_opus`), made by Claude instead of Astra; own attack clip, hair per tier; reviewed by the user and committed 2026-12-23 |
| [B03](mm8/B03_mm8_m460.md) `mm8_m460` | Cleric of the Sun with staff | Good; flat face, stiff robe. | 1 | 18 | installed 2026-12-25 (`mm8_m460_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B04](mm8/B04_mm8_m472.md) `mm8_m472` | Necromancer (old man) | Striking green-on-black robe; plain face and hands. | 2 | 14 | installed 2026-12-24 (`mm8_m472_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |
| [B05](mm8/B05_mm8_m416.md) `mm8_m416` | Pirate woman with crossbow | Good outline; wide stiff pose, plain face. | 4 | 11 | installed 2026-12-24 (`mm8_m416_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |
| [B06](mm8/B06_mm8_m444.md) `mm8_m444` | Wererat in human form | Plain and toy-like: bald head, bright trousers. | 4 | 6 | installed 2026-12-24 (`mm8_m444_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |
| [B07](mm8/B07_mm8_m656.md) `mm8_m656` | Mercenary | Good; small dark details get lost. | 5 | 0 | installed 2026-12-24 (`mm8_m656_opus`), made by Claude instead of Astra; accepted by the user and committed 2026-12-24 |
| [B08](mm8/B08_mm8_m456.md) `mm8_m456` | Dragon hunter | Good; smooth dark plate, small face. | 2 | 7 | installed 2026-12-25 (`mm8_m456_opus`), made by Claude instead of Astra; reduced and installed on the user's word |
| [B09](mm8/B09_mm8_m632.md) `mm8_m632` | Dark dwarf with crossbow | Good; dark and noisy. | 2 | 0 | installed 2026-12-28 (`mm8_m632_astra`), made by Claude instead of Astra; accepted by the user and installed |

### MM8 C. Little to gain

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [C01](mm8/C01_mm8_m420.md) `mm8_m420` | Pirate mage with wooden leg | Already one of the best of MM8. | 5 | 7 | open |

### MM8 D. Human-shaped monsters

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [D01](mm8/D01_mm8_lizardman_peasant.md) `mm8_lizardman_peasant` | Lizardman villager | 51 placed by hand in the first town: the first people you see in MM8. Simple body, rough cloth edges. | 0 | 51 | installed 2026-12-23 (`mm8_lizardman_peasant_opus`); reviewed by the user and committed 2026-12-23 |
| [D02](mm8/D02_mm8_m404.md) `mm8_m404` | Lizardman warrior | Reworked recently (`mm8_m404_rework_codex`). | 1 | 8 | open |
| [D03](mm8/D03_mm8_m480.md) `mm8_m480` | Troll peasant | Good. 28 placed by hand. | 0 | 28 | planned, lead I (after G and H) |
| [D04](mm8/D04_mm8_m488.md) `mm8_m488` | Minotaur villager | Flat kilt, smooth plastic body. | 0 | 10 | planned, lead J (after G and H) |
| [D05](mm8/D05_mm8_m436.md) `mm8_m436` | Ogre villager | Good body; hair like straw, hard green cloth. | 0 | 6 | planned, lead I (after G and H) |
| [D06](mm8/D06_mm8_m440.md) `mm8_m440` | Ogre warrior | Good. | 5 | 2 | installed 2026-12-27 (`mm8_m440_astra`), Claude and Astra, lead F; accepted by the user, committed 2026-12-28 |
| [D07](mm8/D07_mm8_m540.md) `mm8_m540` | Ogre mage | Good. | 3 | 1 | planned, lead I (after G and H) |
| [D08](mm8/D08_mm8_m476.md) `mm8_m476` | Troll warrior | Good body; plain brown clothes. | 1 | 5 | planned, lead I (after G and H) |
| [D09](mm8/D09_mm8_m484.md) `mm8_m484` | Minotaur guard | Good. | 1 | 6 | planned, lead J (after G and H) |
| [D10](mm8/D10_mm8_m468.md) `mm8_m468` | Vampire monster | Good. Blue-grey, hunched, ragged cape. | 3 | 0 | installed 2026-12-28 (lead G) |
| [D11](mm8/D11_mm8_ratman.md) `mm8_ratman` | Ratman with sword | Good pose; body lost in brown. | 5 | 2 | finished by lead H, in mm8_ratman_opus/ready, not installed (2026-12-28) |
| [D12](mm8/D12_mm8_m576.md) `mm8_m576` | Triton with trident | Good. | 3 | 0 | planned, lead J (after G and H) |
| [D13](mm8/D13_mm8_m628.md) `mm8_m628` | Skeleton archer | Good. | 3 | 0 | installed 2026-12-28 (lead G) |
| [D14](mm8/D14_mm8_m604.md) `mm8_m604` | Ether Knight | Good. Wrapped like a mummy, fur collar. | 5 | 0 | finished by lead H, in mm8_m604_opus/ready, not installed (2026-12-28) |
| [D15](mm8/D15_mm8_m520.md) `mm8_m520` | Cyclops | Good. One eye. | 2 | 0 | finished by lead H, in mm8_m520_opus/ready, not installed (2026-12-28) |
| [D16](mm8/D16_mm8_m612.md) `mm8_m612` | Gog | Good. MM7 uses the same model. | 4 | 0 | finished by lead H, in mm8_m612_opus/ready, not installed (2026-12-28) |
| [D17](mm8/D17_mm8_m592.md) `mm8_m592` | Plane Guardian | Good. A beast more than a man. | 3 | 0 | open |

### MM8 E. Poor fit

| Prompt | Character | Today | Maps | Placed | State |
|---|---|---|---:|---:|---|
| [E01](mm8/E01_mm8_m584.md) `mm8_m584` | Raven man | Good. Wings, beak, bird legs. | 1 | 0 | open |
| [E02](mm8/E02_mm8_m624.md) `mm8_m624` | Naga | Good. Six arms with six swords, snake tail. | 3 | 4 | open |
| [E03](mm8/E03_mm8_centaur.md) `mm8_centaur` | Centaur archer | Good. Horse body. | 1 | 0 | open |
| [E04](mm8/E04_mm8_m568.md) `mm8_m568` | Salamander with polearm | Good. Snake lower body. | 2 | 0 | open |
| [E05](mm8/E05_mm8_m524.md) `mm8_m524` | Serpentman | Good. Cobra hood, long tail. | 2 | 0 | open |

## Left out

No human shape, so this route has nothing to offer: animals, insects, dragons, hydras, oozes, robots, beholders, trees and elementals of all three games, and MM8's efreet (a column of fire), wasp warrior and nightmare.
