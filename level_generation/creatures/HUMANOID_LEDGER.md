# MM6–MM8 humanoids: what is rebuilt and what is missing

Written by `astra_prompts/build_ledger.py` on 2026-12-23 from the [job list](astra_prompts/README.md) and the installed models. Do not edit it here: change the
State column of the job list and run the script again.

## At a glance

| Section | MM6 | MM7 | MM8 | Done | Missing |
|---|---:|---:|---:|---:|---:|
| A. Do first | 6 of 6 | 7 of 7 | 4 of 4 | 17 | 0 |
| B. Good candidates | 3 of 10 | 6 of 17 | 1 of 9 | 10 | 26 |
| C. Little to gain | 0 of 3 | 0 of 3 | 0 of 1 | 0 | 7 |
| D. Human-shaped monsters | 1 of 9 | 1 of 9 | 1 of 17 | 3 | 32 |
| E. Poor fit | 0 of 7 | 0 of 8 | 0 of 5 | 0 | 20 |
| Without an own job | 3 of 3 | 0 of 1 | - | 3 | 1 |
| **All** | **13 of 38** | **14 of 45** | **6 of 36** | **33** | **86** |

Brief = the job description of one character. Project = its README; handoff = the state notes of the maker. Triangles are near / middle / far / farthest.
Walk check = `claude_shared/gait_gate.py` on the walks and runs the game plays (sway and head bobbing; the limits are for people, so they say little about section E). Maps = random spawn lists, placed = set by hand.

## Done

### MM6

| Character | Model | Documents | Made by | Triangles | Walk check | User |
|---|---|---|---|---|---|---|
| Peasant woman with apron | `mm6_fmp` | [brief A01](astra_prompts/mm6/A01_mm6_fmp.md), [project](mm6_fmp_astra/README.md) | Astra | 11,998 / 5,998 / 2,638 / 1,440 | ok | not given yet |
| Mage with staff | `mm6_pmn2` | [brief A02](astra_prompts/mm6/A02_mm6_pmn2.md), [project](mm6_pmn2_astra/README.md) | Astra | 9,000 / 4,500 / 1,900 / 1,000 | ok | accepted |
| Cleric of Baa with staff | `mm6_cle` | [brief A03](astra_prompts/mm6/A03_mm6_cle.md), [project](mm6_cle_astra/README.md) | Astra | 12,000 / 6,478 / 1,976 / 986 | ok | not given yet |
| Fighter with axe and shield | `mm6_figc` | [brief A04](astra_prompts/mm6/A04_mm6_figc.md), [project](mm6_figc_astra/README.md) | Astra | 11,998 / 5,998 / 2,999 / 2,399 | ok | accepted |
| Druidess | `mm6_dru1` | [brief A05](astra_prompts/mm6/A05_mm6_dru1.md), [project](mm6_dru1_astra/README.md) | Astra | 12,788 / 5,764 / 2,418 / 1,308 | ok | not given yet |
| Sorcerer with staff | `mm6_sor1` | [brief A06](astra_prompts/mm6/A06_mm6_sor1.md), [project](mm6_sor1_astra/README.md) | Astra | 11,809 / 5,098 / 2,357 / 1,244 | ok | not given yet |
| Swordsman with cape | `mm6_nobl` | [brief B01](astra_prompts/mm6/B01_mm6_nobl.md), [project](mm6_nobl_astra/README.md) | Astra | 11,950 / 3,848 / 1,520 / 1,100 | ok | not given yet |
| Archer woman | `mm6_arc1` | [brief B03](astra_prompts/mm6/B03_mm6_arc1.md), [project](mm6_arc1_opus/README.md), [handoff](mm6_arc1_opus/HANDOFF.md) | Claude | 11,923 / 5,588 / 2,500 / 1,570 | ok | reviewed, committed |
| Follower of Baa with turban and staff | `mm6_mep` | [brief B05](astra_prompts/mm6/B05_mm6_mep.md), [project](mm6_mep_astra/README.md) | Astra | 10,300 / 4,768 / 1,960 / 1,000 | ok | not given yet |
| Lich | `mm6_lch` | [brief D01](astra_prompts/mm6/D01_mm6_lch.md), [project](mm6_lch_opus/README.md), [handoff](mm6_lch_opus/HANDOFF.md) | Claude | 11,851 / 6,299 / 2,259 / 1,211 | ok | reviewed, committed |
| Peasant woman | `mm6_pfem` | [project](mm6_pfem_astra/README.md) | Astra | 11,476 / 5,200 / 2,400 / 1,250 | ok | used as the example |
| New Sorpigal guard | `mm6_gua` | [project](mm6_gua_astra/README.md) | Astra | 11,948 / 5,040 / 2,200 / 1,200 | ok | used as the example |
| Peasant man | `mm6_pman_v2` | [project](mm6_pman_astra/README.md) | Astra | 11,998 / 4,500 / 1,900 / 1,000 | ok | not given yet |

### MM7

| Character | Model | Documents | Made by | Triangles | Walk check | User |
|---|---|---|---|---|---|---|
| Human peasant man | `mm7_m352` | [brief A01](astra_prompts/mm7/A01_mm7_m352.md), [project](mm7_m352_astra/README.md) | Astra | 12,000 / 3,536 / 1,900 / 1,000 | ok | not given yet |
| Human peasant woman in a laced dress | `mm7_m342` | [brief A02](astra_prompts/mm7/A02_mm7_m342.md), [project](mm7_m342_astra/README.md) | Astra | 10,152 / 5,200 / 2,400 / 1,218 | ok | accepted |
| Human peasant woman with veil | `mm7_m372` | [brief A03](astra_prompts/mm7/A03_mm7_m372.md), [project](mm7_m372_astra/README.md) | Astra | 11,976 / 4,580 / 1,934 / 1,132 | ok | not given yet |
| Human peasant man with vest and sword | `mm7_m362` | [brief A04](astra_prompts/mm7/A04_mm7_m362.md), [project](mm7_m362_astra/README.md) | Astra | 8,912 / 4,500 / 1,900 / 1,000 | ok | not given yet |
| Town guard and swordsman | `mm7_m406` | [brief A05](astra_prompts/mm7/A05_mm7_m406.md), [project](mm7_m406_astra/README.md) | Astra | 10,560 / 4,998 / 2,020 / 1,202 | ok | not given yet |
| Elven woman with staff | `mm7_m322` | [brief A06](astra_prompts/mm7/A06_mm7_m322.md), [project](mm7_m322_astra/README.md) | Astra | 11,974 / 4,500 / 1,900 / 1,000 | ok | not given yet |
| Elven man | `mm7_m332` | [brief A07](astra_prompts/mm7/A07_mm7_m332.md), [project](mm7_m332_astra/README.md) | Astra | 11,936 / 4,502 / 1,902 / 1,034 | ok | not given yet |
| Warlock woman | `mm7_m426` | [brief B01](astra_prompts/mm7/B01_mm7_m426.md), [project](mm7_m426_astra/README.md) | Astra | 11,962 / 5,792 / 2,500 / 1,014 | ok | not given yet |
| Sorcerer with staff | `mm7_m274` | [brief B02](astra_prompts/mm7/B02_mm7_m274.md), [project](mm7_m274_opus/README.md), [handoff](mm7_m274_opus/HANDOFF.md) | Claude | 11,929 / 5,489 / 2,444 / 1,197 | ok | reviewed, committed |
| Dwarf woman | `mm7_m312` | [brief B03](astra_prompts/mm7/B03_mm7_m312.md), [project](mm7_m312_opus/README.md), [handoff](mm7_m312_opus/HANDOFF.md) | Claude | 11,843 / 4,999 / 2,533 / 1,505 | ok | reviewed, committed |
| Goblin woman | `mm7_m442` | [brief B05](astra_prompts/mm7/B05_mm7_m442.md), [project](mm7_m442_opus/README.md), [handoff](mm7_m442_opus/HANDOFF.md) | Claude | 11,585 / 4,784 / 2,473 / 1,640 | ok | reviewed, committed |
| Dwarven soldier | `mm7_m190` | [brief B07](astra_prompts/mm7/B07_mm7_m190.md), [project](mm7_m190_opus/README.md), [handoff](mm7_m190_opus/HANDOFF.md) | Claude | 11,986 / 5,299 / 1,919 / 1,300 | ok | reviewed, committed |
| Cleric of the Moon | `mm7_m170` | [brief B08](astra_prompts/mm7/B08_mm7_m170.md), [project](mm7_m170_opus/README.md), [handoff](mm7_m170_opus/HANDOFF.md) | Claude | 11,937 / 5,234 / 1,761 / 859 | ok | reviewed, committed |
| Goblin soldier | `mm7_m246` | [brief D01](astra_prompts/mm7/D01_mm7_m246.md), [project](mm7_m246_opus/README.md), [handoff](mm7_m246_opus/HANDOFF.md) | Claude | 11,960 / 4,773 / 2,988 / 1,509 | ok | reviewed, committed |

### MM8

| Character | Model | Documents | Made by | Triangles | Walk check | User |
|---|---|---|---|---|---|---|
| Pirate with cutlass and hook | `mm8_m412` | [brief A01](astra_prompts/mm8/A01_mm8_m412.md), [project](mm8_m412_opus/README.md), [handoff](mm8_m412_opus/HANDOFF.md) | Claude | 11,933 / 4,898 / 1,358 / 727 | ok | reviewed, committed |
| Dark elf woman | `mm8_m428` | [brief A02](astra_prompts/mm8/A02_mm8_m428.md), [project](mm8_m428_opus/README.md), [handoff](mm8_m428_opus/HANDOFF.md) | Claude | 11,965 / 5,299 / 2,342 / 1,370 | ok | reviewed, committed |
| Dark elf man | `mm8_m424` | [brief A03](astra_prompts/mm8/A03_mm8_m424.md), [project](mm8_m424_opus/README.md), [handoff](mm8_m424_opus/HANDOFF.md) | Claude | 11,961 / 5,521 / 2,021 / 1,053 | ok | reviewed, committed |
| Ragged human | `mm8_m620` | [brief A04](astra_prompts/mm8/A04_mm8_m620.md), [project](mm8_m620_opus/README.md), [handoff](mm8_m620_opus/HANDOFF.md) | Claude | 11,844 / 6,029 / 2,600 / 1,800 | ok | reviewed, committed |
| Vampire townswoman | `mm8_m464` | [brief B02](astra_prompts/mm8/B02_mm8_m464.md), [project](mm8_m464_opus/README.md), [handoff](mm8_m464_opus/HANDOFF.md) | Claude | 11,990 / 5,955 / 2,116 / 1,170 | ok | reviewed, committed |
| Lizardman villager | `mm8_lizardman_peasant` | [brief D01](astra_prompts/mm8/D01_mm8_lizardman_peasant.md), [project](mm8_lizardman_peasant_opus/README.md), [handoff](mm8_lizardman_peasant_opus/HANDOFF.md) | Claude | 11,711 / 6,131 / 3,255 / 1,870 | ok | reviewed, committed |

## Missing

In the order of the job list: the section first, then how often you meet the character.

### A. Do first (0)

Nothing missing.

### B. Good candidates (26)

| Character | Game | Model | Brief | Today | Placed | Maps | Walk check |
|---|---|---|---|---|---:|---:|---|
| Archer with horned helmet | MM7 | `mm7_m154` | [B09](astra_prompts/mm7/B09_mm7_m154.md) | Small flat face, simple tabard. | 14 | 4 | over the limit |
| Vampire | MM7 | `mm7_m422` | [B17](astra_prompts/mm7/B17_mm7_m422.md) | Good coat; plain pale face. | 2 | 5 | over the limit |
| Pirate woman with crossbow | MM8 | `mm8_m416` | [B05](astra_prompts/mm8/B05_mm8_m416.md) | Good outline; wide stiff pose, plain face. | 11 | 4 | over the limit |
| Elven warrior with painted vines | MM7 | `mm7_m218` | [B13](astra_prompts/mm7/B13_mm7_m218.md) | Nearly bare body, so every anatomy fault shows. | 10 | 4 | over the limit |
| Mercenary | MM8 | `mm8_m656` | [B07](astra_prompts/mm8/B07_mm8_m656.md) | Good; small dark details get lost. | 0 | 5 | over the limit |
| Necromancer woman | MM7 | `mm7_m294` | [B16](astra_prompts/mm7/B16_mm7_m294.md) | Torn streaks on the bodice, ragged skirt strips. | 6 | 4 | ok |
| Wererat in human form | MM8 | `mm8_m444` | [B06](astra_prompts/mm8/B06_mm8_m444.md) | Plain and toy-like: bald head, bright trousers. | 6 | 4 | over the limit |
| Bandit | MM7 | `mm7_m226` | [B10](astra_prompts/mm7/B10_mm7_m226.md) | Wide shoulder cape and a blurred lower face. | 9 | 3 | over the limit |
| Necromancer woman | MM8 | `mm8_m472` | [B04](astra_prompts/mm8/B04_mm8_m472.md) | Striking green-on-black robe; plain face and hands. | 14 | 2 | ok |
| Thief in a hooded cloak | MM6 | `mm6_thf` | [B02](astra_prompts/mm6/B02_mm6_thf.md) | Cloak and hood hide most of him; the body texture is weak. | 1 | 3 | over the limit |
| Soldier woman | MM7 | `mm7_m222` | [B11](astra_prompts/mm7/B11_mm7_m222.md) | Good design; face and hands are simple. | 0 | 3 | over the limit |
| Thief with mask | MM7 | `mm7_m410` | [B14](astra_prompts/mm7/B14_mm7_m410.md) | Fine; plain arms and hands. | 0 | 3 | over the limit |
| Dark elf warrior | MM8 | `mm8_m432` | [B01](astra_prompts/mm8/B01_mm8_m432.md) | Good armour; plain face, very dark body. | 20 | 1 | over the limit |
| Cleric of the Sun with staff | MM8 | `mm8_m460` | [B03](astra_prompts/mm8/B03_mm8_m460.md) | Good; flat face, stiff robe. | 18 | 1 | ok |
| Dragon hunter | MM8 | `mm8_m456` | [B08](astra_prompts/mm8/B08_mm8_m456.md) | Good; smooth dark plate, small face. | 7 | 2 | over the limit |
| Dwarf | MM6 | `mm6_dwa1` | [B09](astra_prompts/mm6/B09_mm6_dwa1.md) | Good already; hands and beard are simple. | 1 | 2 | over the limit |
| Cleric of the Sun | MM7 | `mm7_m174` | [B15](astra_prompts/mm7/B15_mm7_m174.md) | Strong look; stiff fan of a robe. | 1 | 2 | ok |
| Cutpurse woman in a sari | MM6 | `mm6_mfp` | [B04](astra_prompts/mm6/B04_mm6_mfp.md) | Flat tube of a skirt with a stamped pattern. | 0 | 2 | over the limit |
| Magyar swordswoman | MM6 | `mm6_bar1` | [B06](astra_prompts/mm6/B06_mm6_bar1.md) | Bare skin shows the old body: hard shoulders, flat stomach, stiff hair. | 0 | 2 | over the limit |
| Cannibal man with spear and shield | MM6 | `mm6_natm` | [B07](astra_prompts/mm6/B07_mm6_natm.md) | Strong idea, weak anatomy in shoulders and knees. | 0 | 2 | over the limit |
| Cannibal woman with curved blade and long shield | MM6 | `mm6_natf` | [B08](astra_prompts/mm6/B08_mm6_natf.md) | Reads well from afar; face and hands are simple. | 0 | 2 | over the limit |
| Dark dwarf with crossbow | MM8 | `mm8_m632` | [B09](astra_prompts/mm8/B09_mm8_m632.md) | Good; dark and noisy. | 0 | 2 | over the limit |
| Elven archer woman | MM7 | `mm7_m214` | [B12](astra_prompts/mm7/B12_mm7_m214.md) | Open vest on a flat torso, bare feet. | 8 | 1 | over the limit |
| Goblin man | MM7 | `mm7_7m452` | [B06](astra_prompts/mm7/B06_mm7_7m452.md) | Good outline, simple face and hands. | 11 | 0 | over the limit |
| Dwarf man with cap and beard | MM7 | `mm7_m302` | [B04](astra_prompts/mm7/B04_mm7_m302.md) | Good body, beard like a solid block. | 9 | 0 | over the limit |
| Merchant | MM6 | `mm6_mer1` | [B10](astra_prompts/mm6/B10_mm6_mer1.md) | Rebuilt on the MM9 rig and fine from afar, but you hardly ever meet him. | 1 | 0 | over the limit |

### C. Little to gain (7)

| Character | Game | Model | Brief | Today | Placed | Maps | Walk check |
|---|---|---|---|---|---:|---:|---|
| Pirate mage with wooden leg | MM8 | `mm8_m420` | [C01](astra_prompts/mm8/C01_mm8_m420.md) | Already one of the best of MM8. | 7 | 5 | over the limit |
| Knight of the Sword | MM7 | `mm7_m230` | [C01](astra_prompts/mm7/C01_mm7_m230.md) | Already good: full plate and closed helmet. | 11 | 4 | over the limit |
| Hooded monk | MM6 | `mm6_mnk1` | [C01](astra_prompts/mm6/C01_mm6_mnk1.md) | Already good: robe and a black hood with no face. | 1 | 3 | over the limit |
| Thug with spiked mace | MM6 | `mm6_fgt` | [C03](astra_prompts/mm6/C03_mm6_fgt.md) | Reworked and installed on 2026-12-02 (`mm6_fgt_rework_codex`). | 0 | 3 | over the limit |
| Death Knight | MM6 | `mm6_kni` | [C02](astra_prompts/mm6/C02_mm6_kni.md) | Already good: full black armour with blue glow. | 0 | 2 | over the limit |
| Hooded monk | MM7 | `mm7_m290` | [C02](astra_prompts/mm7/C02_mm7_m290.md) | Already good: robe, folded arms, face in a hood. | 0 | 2 | over the limit |
| Tolberti and Robert the Wise | MM7 | `mm7_m475` | [C03](astra_prompts/mm7/C03_mm7_m475.md) | Already good, and there are only two of them in one map. | 2 | 1 | ok |

### D. Human-shaped monsters (32)

| Character | Game | Model | Brief | Today | Placed | Maps | Walk check |
|---|---|---|---|---|---:|---:|---|
| Ghoul | MM7 | `mm7_m470` | [D02](astra_prompts/mm7/D02_mm7_m470.md) | Good; laced leather suit, claws. | 0 | 6 | over the limit |
| Wight | MM7 | `mm7_m430` | [D04](astra_prompts/mm7/D04_mm7_m430.md) | Good: skull, rags, long robe. | 0 | 6 | over the limit |
| Ogre warrior | MM8 | `mm8_m440` | [D06](astra_prompts/mm8/D06_mm8_m440.md) | Good. | 2 | 5 | over the limit |
| Ratman with sword | MM8 | `mm8_ratman` | [D11](astra_prompts/mm8/D11_mm8_ratman.md) | Good pose; body lost in brown. | 2 | 5 | over the limit |
| Zombie holding his own arm | MM7 | `mm7_m438` | [D03](astra_prompts/mm7/D03_mm7_m438.md) | Plain grey body, painted wounds. | 0 | 5 | over the limit |
| Skeleton warrior | MM7 | `mm7_m398` | [D06](astra_prompts/mm7/D06_mm7_m398.md) | Good: rotten armour, arrows in the back. | 0 | 5 | over the limit |
| Ether Knight | MM8 | `mm8_m604` | [D14](astra_prompts/mm8/D14_mm8_m604.md) | Good. Wrapped like a mummy, fur collar. | 0 | 5 | over the limit |
| Golem | MM7 | `mm7_m254` | [D07](astra_prompts/mm7/D07_mm7_m254.md) | Good. Large smooth body. | 7 | 4 | over the limit |
| Skeleton with sword | MM6 | `mm6_ske` | [D04](astra_prompts/mm6/D04_mm6_ske.md) | Already good. | 0 | 4 | over the limit |
| Lich with staff | MM7 | `mm7_m270` | [D05](astra_prompts/mm7/D05_mm7_m270.md) | Good. | 0 | 4 | over the limit |
| Gog | MM8 | `mm8_m612` | [D16](astra_prompts/mm8/D16_mm8_m612.md) | Good. MM7 uses the same model. | 0 | 4 | over the limit |
| Goblin | MM6 | `mm6_gob2` | [D03](astra_prompts/mm6/D03_mm6_gob2.md) | Good, rebuilt on 2026-10-10; big ears, hands and feet. | 2 | 3 | over the limit |
| Minotaur with axe | MM6 | `mm6_min1` | [D05](astra_prompts/mm6/D05_mm6_min1.md) | Already good. | 1 | 3 | over the limit |
| Ogre mage | MM8 | `mm8_m540` | [D07](astra_prompts/mm8/D07_mm8_m540.md) | Good. | 1 | 3 | over the limit |
| Ogre | MM6 | `mm6_ogr` | [D02](astra_prompts/mm6/D02_mm6_ogr.md) | Good outline, rubbery skin and simple hands. | 0 | 3 | over the limit |
| Vampire monster | MM8 | `mm8_m468` | [D10](astra_prompts/mm8/D10_mm8_m468.md) | Good. Blue-grey, hunched, ragged cape. | 0 | 3 | over the limit |
| Triton with trident | MM8 | `mm8_m576` | [D12](astra_prompts/mm8/D12_mm8_m576.md) | Good. | 0 | 3 | over the limit |
| Skeleton archer | MM8 | `mm8_m628` | [D13](astra_prompts/mm8/D13_mm8_m628.md) | Good. | 0 | 3 | ok |
| Plane Guardian | MM8 | `mm8_m592` | [D17](astra_prompts/mm8/D17_mm8_m592.md) | Good. A beast more than a man. | 0 | 3 | over the limit |
| Troll peasant | MM8 | `mm8_m480` | [D03](astra_prompts/mm8/D03_mm8_m480.md) | Good. 28 placed by hand. | 28 | 0 | ok |
| Werewolf | MM6 | `mm6_wwf` | [D07](astra_prompts/mm6/D07_mm6_wwf.md) | Fine, and **you chose to keep it**. | 1 | 2 | over the limit |
| Minotaur with axe | MM7 | `mm7_m286` | [D08](astra_prompts/mm7/D08_mm7_m286.md) | Good and reworked after your review. | 1 | 2 | over the limit |
| Lizard man archer | MM6 | `mm6_lzd` | [D06](astra_prompts/mm6/D06_mm6_lzd.md) | Good; face and scales are simple. | 0 | 2 | over the limit |
| Titan | MM6 | `mm6_ttn` | [D08](astra_prompts/mm6/D08_mm6_ttn.md) | Good; very large, so textures are seen close to the feet. | 0 | 2 | over the limit |
| Titan | MM7 | `mm7_m414` | [D10](astra_prompts/mm7/D10_mm7_m414.md) | Good. Giant. | 0 | 2 | ok |
| Cyclops | MM8 | `mm8_m520` | [D15](astra_prompts/mm8/D15_mm8_m520.md) | Good. One eye. | 0 | 2 | over the limit |
| Lizardman warrior | MM8 | `mm8_m404` | [D02](astra_prompts/mm8/D02_mm8_m404.md) | Reworked recently (`mm8_m404_rework_codex`). | 8 | 1 | over the limit |
| Minotaur guard | MM8 | `mm8_m484` | [D09](astra_prompts/mm8/D09_mm8_m484.md) | Good. | 6 | 1 | over the limit |
| Troll warrior | MM8 | `mm8_m476` | [D08](astra_prompts/mm8/D08_mm8_m476.md) | Good body; plain brown clothes. | 5 | 1 | over the limit |
| Guardian of VARN | MM6 | `mm6_jak1` | [D09](astra_prompts/mm6/D09_mm6_jak1.md) | One of the best of MM6. | 2 | 1 | over the limit |
| Minotaur villager | MM8 | `mm8_m488` | [D04](astra_prompts/mm8/D04_mm8_m488.md) | Flat kilt, smooth plastic body. | 10 | 0 | over the limit |
| Ogre villager | MM8 | `mm8_m436` | [D05](astra_prompts/mm8/D05_mm8_m436.md) | Good body; hair like straw, hard green cloth. | 6 | 0 | over the limit |

### E. Poor fit (20)

| Character | Game | Model | Brief | Today | Placed | Maps | Walk check |
|---|---|---|---|---|---:|---:|---|
| Devil (walking) | MM6 | `mm6_demon` | [E03](astra_prompts/mm6/E03_mm6_demon.md) | Good, and other work depends on it. | 1 | 5 | over the limit |
| Angel | MM7 | `mm7_m150` | [E01](astra_prompts/mm7/E01_mm7_m150.md) | Good. 16 placed by hand in one map. | 16 | 3 | over the limit |
| Ghost | MM7 | `mm7_m242` | [E06](astra_prompts/mm7/E06_mm7_m242.md) | Good. Torn shroud. | 4 | 4 | over the limit |
| Naga | MM8 | `mm8_m624` | [E02](astra_prompts/mm8/E02_mm8_m624.md) | Good. Six arms with six swords, snake tail. | 4 | 3 | over the limit |
| Devil | MM7 | `mm7_m178` | [E07](astra_prompts/mm7/E07_mm7_m178.md) | Good; reworked once (`mm7_m178_rework_codex`). | 1 | 3 | over the limit |
| Ghost | MM6 | `mm6_gst` | [E07](astra_prompts/mm6/E07_mm6_gst.md) | Good. Torn shroud, skull and bone hands. | 0 | 3 | ok |
| Gargoyle | MM7 | `mm7_m234` | [E04](astra_prompts/mm7/E04_mm7_m234.md) | Good. Wings, tail, horns. | 0 | 3 | ok |
| Troglodyte | MM7 | `mm7_m418` | [E08](astra_prompts/mm7/E08_mm7_m418.md) | Good. A hunched lizard, hardly a human shape. | 0 | 3 | over the limit |
| Genie | MM6 | `mm6_djn` | [E06](astra_prompts/mm6/E06_mm6_djn.md) | Good. Smoke tail instead of legs. | 1 | 2 | over the limit |
| Medusa with bow | MM7 | `mm7_m282` | [E02](astra_prompts/mm7/E02_mm7_m282.md) | Good. Snake tail. | 1 | 2 | over the limit |
| Harpy | MM6 | `mm6_hrp` | [E01](astra_prompts/mm6/E01_mm6_hrp.md) | Good. Wings instead of a normal upper back; bird legs. | 0 | 2 | ok |
| Devil (flying) | MM6 | `mm6_wdm` | [E04](astra_prompts/mm6/E04_mm6_wdm.md) | Good, and other work depends on it. | 0 | 2 | not measured |
| Medusa | MM6 | `mm6_med` | [E05](astra_prompts/mm6/E05_mm6_med.md) | Good. Snake tail instead of legs, snakes for hair. | 0 | 2 | over the limit |
| Harpy | MM7 | `mm7_m262` | [E03](astra_prompts/mm7/E03_mm7_m262.md) | Good. Wings and bird legs. | 0 | 2 | ok |
| Salamander with polearm | MM8 | `mm8_m568` | [E04](astra_prompts/mm8/E04_mm8_m568.md) | Good. Snake lower body. | 0 | 2 | over the limit |
| Serpentman | MM8 | `mm8_m524` | [E05](astra_prompts/mm8/E05_mm8_m524.md) | Good. Cobra hood, long tail. | 0 | 2 | not measured |
| Gargoyle | MM6 | `mm6_gar` | [E02](astra_prompts/mm6/E02_mm6_gar.md) | Good. Stone skin, large bat wings. | 0 | 1 | not measured |
| Djinni | MM7 | `mm7_m238` | [E05](astra_prompts/mm7/E05_mm7_m238.md) | Good. Whirlwind instead of legs. | 0 | 1 | ok |
| Raven man | MM8 | `mm8_m584` | [E01](astra_prompts/mm8/E01_mm8_m584.md) | Good. Wings, beak, bird legs. | 0 | 1 | ok |
| Centaur archer | MM8 | `mm8_centaur` | [E03](astra_prompts/mm8/E03_mm8_centaur.md) | Good. Horse body. | 0 | 1 | ok |

### Without an own job

- Troll (`mm7_m461`, MM7): Same body as the MM8 troll peasant: done by [mm8 D03](astra_prompts/mm8/D03_mm8_m480.md), no job of its own.

## Not in this list

Animals, insects, dragons, oozes, robots, beholders, trees, elementals and the like: no human shape, so this route has nothing to offer.
