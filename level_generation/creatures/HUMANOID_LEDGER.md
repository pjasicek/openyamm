# MM6–MM8 humanoids: what is rebuilt and what is missing

Written by `astra_prompts/build_ledger.py` on 2026-12-28 from the [job list](astra_prompts/README.md) and the installed models. Do not edit it here: change the
State column of the job list and run the script again.

## At a glance

| Section | MM6 | MM7 | MM8 | Done | Missing |
|---|---:|---:|---:|---:|---:|
| A. Do first | 6 of 6 | 7 of 7 | 4 of 4 | 17 | 0 |
| B. Good candidates | 10 of 10 | 17 of 17 | 9 of 9 | 36 | 0 |
| C. Little to gain | 0 of 3 | 0 of 3 | 0 of 1 | 0 | 7 |
| D. Human-shaped monsters | 2 of 9 | 7 of 9 | 8 of 17 | 17 | 18 |
| E. Poor fit | 0 of 7 | 0 of 8 | 0 of 5 | 0 | 20 |
| Without an own job | 3 of 3 | 0 of 1 | - | 3 | 1 |
| **All** | **21 of 38** | **31 of 45** | **21 of 36** | **73** | **46** |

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
| Thief in a hooded cloak | `mm6_thf` | [brief B02](astra_prompts/mm6/B02_mm6_thf.md), [project](mm6_thf_opus/README.md), [handoff](mm6_thf_opus/HANDOFF.md) | Claude | 11,872 / 4,799 / 2,149 / 1,300 | ok | accepted |
| Archer woman | `mm6_arc1` | [brief B03](astra_prompts/mm6/B03_mm6_arc1.md), [project](mm6_arc1_opus/README.md), [handoff](mm6_arc1_opus/HANDOFF.md) | Claude | 11,923 / 5,588 / 2,500 / 1,570 | ok | reviewed, committed |
| Cutpurse woman in a sari | `mm6_mfp` | [brief B04](astra_prompts/mm6/B04_mm6_mfp.md), [project](mm6_mfp_opus/README.md), [handoff](mm6_mfp_opus/HANDOFF.md) | Claude | 11,967 / 3,699 / 1,599 / 800 | ok | not given yet |
| Follower of Baa with turban and staff | `mm6_mep` | [brief B05](astra_prompts/mm6/B05_mm6_mep.md), [project](mm6_mep_astra/README.md) | Astra | 10,300 / 4,768 / 1,960 / 1,000 | ok | not given yet |
| Magyar swordswoman | `mm6_bar1` | [brief B06](astra_prompts/mm6/B06_mm6_bar1.md), [project](mm6_bar1_opus/README.md), [handoff](mm6_bar1_opus/HANDOFF.md) | Claude | 11,888 / 3,846 / 1,529 / 830 | ok | not given yet |
| Cannibal man with spear and shield | `mm6_natm` | [brief B07](astra_prompts/mm6/B07_mm6_natm.md), [project](mm6_natm_opus/README.md), [handoff](mm6_natm_opus/HANDOFF.md) | Claude | 11,990 / 3,841 / 1,609 / 898 | ok | not given yet |
| Cannibal woman with curved blade and long shield | `mm6_natf` | [brief B08](astra_prompts/mm6/B08_mm6_natf.md), [project](mm6_natf_astra/README.md), [handoff](mm6_natf_astra/HANDOFF.md) | Astra | 12,000 / 3,989 / 1,600 / 900 | ok | accepted |
| Dwarf | `mm6_dwa1` | [brief B09](astra_prompts/mm6/B09_mm6_dwa1.md), [project](mm6_dwa1_opus/README.md), [handoff](mm6_dwa1_opus/HANDOFF.md) | Claude | 10,834 / 3,485 / 1,500 / 904 | ok | not given yet |
| Merchant | `mm6_mer1` | [brief B10](astra_prompts/mm6/B10_mm6_mer1.md), [project](mm6_mer1_astra/README.md), [handoff](mm6_mer1_astra/HANDOFF.md) | Astra | 11,944 / 4,004 / 1,678 / 997 | ok | accepted |
| Lich | `mm6_lch` | [brief D01](astra_prompts/mm6/D01_mm6_lch.md), [project](mm6_lch_opus/README.md), [handoff](mm6_lch_opus/HANDOFF.md) | Claude | 11,851 / 6,299 / 2,259 / 1,211 | ok | reviewed, committed |
| Skeleton with sword | `mm6_ske` | [brief D04](astra_prompts/mm6/D04_mm6_ske.md), [project](mm6_ske_opus/README.md), [handoff](mm6_ske_opus/HANDOFF.md) | Claude | 12,000 / 3,712 / 1,406 / 767 | ok | not given yet |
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
| Dwarf man with cap and beard | `mm7_m302` | [brief B04](astra_prompts/mm7/B04_mm7_m302.md), [project](mm7_m302_astra/README.md), [handoff](mm7_m302_astra/HANDOFF.md) | Astra | 11,952 / 3,353 / 1,381 / 760 | ok | accepted |
| Goblin woman | `mm7_m442` | [brief B05](astra_prompts/mm7/B05_mm7_m442.md), [project](mm7_m442_opus/README.md), [handoff](mm7_m442_opus/HANDOFF.md) | Claude | 11,585 / 4,784 / 2,473 / 1,640 | ok | reviewed, committed |
| Goblin man | `mm7_7m452` | [brief B06](astra_prompts/mm7/B06_mm7_7m452.md), [project](mm7_7m452_astra/README.md), [handoff](mm7_7m452_astra/HANDOFF.md) | Astra | 11,368 / 3,494 / 1,446 / 823 | ok | accepted |
| Dwarven soldier | `mm7_m190` | [brief B07](astra_prompts/mm7/B07_mm7_m190.md), [project](mm7_m190_opus/README.md), [handoff](mm7_m190_opus/HANDOFF.md) | Claude | 11,986 / 5,299 / 1,919 / 1,300 | ok | reviewed, committed |
| Cleric of the Moon | `mm7_m170` | [brief B08](astra_prompts/mm7/B08_mm7_m170.md), [project](mm7_m170_opus/README.md), [handoff](mm7_m170_opus/HANDOFF.md) | Claude | 11,937 / 5,234 / 1,761 / 859 | ok | reviewed, committed |
| Archer with horned helmet | `mm7_m154` | [brief B09](astra_prompts/mm7/B09_mm7_m154.md), [project](mm7_m154_opus/README.md) | Claude | 11,661 / 4,998 / 2,295 / 1,298 | ok | accepted |
| Bandit | `mm7_m226` | [brief B10](astra_prompts/mm7/B10_mm7_m226.md), [project](mm7_m226_opus/README.md), [handoff](mm7_m226_opus/HANDOFF.md) | Claude | 11,956 / 4,799 / 2,366 / 1,577 | ok | accepted |
| Soldier woman | `mm7_m222` | [brief B11](astra_prompts/mm7/B11_mm7_m222.md), [project](mm7_m222_opus/README.md), [handoff](mm7_m222_opus/HANDOFF.md) | Claude | 11,887 / 3,399 / 1,349 / 789 | ok | not given yet |
| Elven archer woman | `mm7_m214` | [brief B12](astra_prompts/mm7/B12_mm7_m214.md), [project](mm7_m214_astra/README.md), [handoff](mm7_m214_astra/HANDOFF.md) | Astra | 11,971 / 3,885 / 1,599 / 899 | ok | accepted |
| Elven warrior with painted vines | `mm7_m218` | [brief B13](astra_prompts/mm7/B13_mm7_m218.md), [project](mm7_m218_opus/README.md) | Claude | 11,730 / 4,965 / 1,871 / 987 | ok | accepted |
| Thief with mask | `mm7_m410` | [brief B14](astra_prompts/mm7/B14_mm7_m410.md), [project](mm7_m410_opus/README.md), [handoff](mm7_m410_opus/HANDOFF.md) | Claude | 11,267 / 3,900 / 1,500 / 840 | ok | not given yet |
| Cleric of the Sun | `mm7_m174` | [brief B15](astra_prompts/mm7/B15_mm7_m174.md), [project](mm7_m174_opus/README.md), [handoff](mm7_m174_opus/HANDOFF.md) | Claude | 11,732 / 3,484 / 1,594 / 883 | ok | not given yet |
| Necromancer woman | `mm7_m294` | [brief B16](astra_prompts/mm7/B16_mm7_m294.md), [project](mm7_m294_opus/README.md), [handoff](mm7_m294_opus/HANDOFF.md) | Claude | 11,911 / 5,027 / 2,237 / 1,457 | ok | accepted |
| Vampire | `mm7_m422` | [brief B17](astra_prompts/mm7/B17_mm7_m422.md), [project](mm7_m422_opus/README.md) | Claude | 11,898 / 5,046 / 2,258 / 1,176 | ok | accepted |
| Goblin soldier | `mm7_m246` | [brief D01](astra_prompts/mm7/D01_mm7_m246.md), [project](mm7_m246_opus/README.md), [handoff](mm7_m246_opus/HANDOFF.md) | Claude | 11,960 / 4,773 / 2,988 / 1,509 | ok | reviewed, committed |
| Ghoul | `mm7_m470` | [brief D02](astra_prompts/mm7/D02_mm7_m470.md), [project](mm7_m470_astra/README.md), [handoff](mm7_m470_astra/HANDOFF.md) | Astra | 11,948 / 3,531 / 1,416 / 724 | ok | accepted |
| Zombie holding his own arm | `mm7_m438` | [brief D03](astra_prompts/mm7/D03_mm7_m438.md), [project](mm7_m438_astra/README.md), [handoff](mm7_m438_astra/HANDOFF.md) | Astra | 11,746 / 3,599 / 1,497 / 897 | over the limit | accepted |
| Wight | `mm7_m430` | [brief D04](astra_prompts/mm7/D04_mm7_m430.md), [project](mm7_m430_astra/README.md), [handoff](mm7_m430_astra/HANDOFF.md) | Astra | 11,993 / 3,924 / 1,571 / 888 | ok | accepted |
| Lich with staff | `mm7_m270` | [brief D05](astra_prompts/mm7/D05_mm7_m270.md), [project](mm7_m270_opus/README.md), [handoff](mm7_m270_opus/HANDOFF.md) | Claude | 11,932 / 3,397 / 1,348 / 699 | ok | not given yet |
| Skeleton warrior | `mm7_m398` | [brief D06](astra_prompts/mm7/D06_mm7_m398.md), [project](mm7_m398_opus/README.md), [handoff](mm7_m398_opus/HANDOFF.md) | Claude | 11,995 / 3,579 / 1,350 / 889 | ok | not given yet |
| Golem | `mm7_m254` | [brief D07](astra_prompts/mm7/D07_mm7_m254.md), [project](mm7_m254_opus/README.md), [handoff](mm7_m254_opus/HANDOFF.md) | Claude | 8,043 / 4,021 / 2,011 / 1,005 | over the limit | not given yet |

### MM8

| Character | Model | Documents | Made by | Triangles | Walk check | User |
|---|---|---|---|---|---|---|
| Pirate with cutlass and hook | `mm8_m412` | [brief A01](astra_prompts/mm8/A01_mm8_m412.md), [project](mm8_m412_opus/README.md), [handoff](mm8_m412_opus/HANDOFF.md) | Claude | 11,933 / 4,898 / 1,358 / 727 | ok | reviewed, committed |
| Dark elf woman | `mm8_m428` | [brief A02](astra_prompts/mm8/A02_mm8_m428.md), [project](mm8_m428_opus/README.md), [handoff](mm8_m428_opus/HANDOFF.md) | Claude | 11,965 / 5,299 / 2,342 / 1,370 | ok | reviewed, committed |
| Dark elf man | `mm8_m424` | [brief A03](astra_prompts/mm8/A03_mm8_m424.md), [project](mm8_m424_opus/README.md), [handoff](mm8_m424_opus/HANDOFF.md) | Claude | 11,961 / 5,521 / 2,021 / 1,053 | ok | reviewed, committed |
| Ragged human | `mm8_m620` | [brief A04](astra_prompts/mm8/A04_mm8_m620.md), [project](mm8_m620_opus/README.md), [handoff](mm8_m620_opus/HANDOFF.md) | Claude | 11,844 / 6,029 / 2,600 / 1,800 | ok | reviewed, committed |
| Dark elf warrior | `mm8_m432` | [brief B01](astra_prompts/mm8/B01_mm8_m432.md), [project](mm8_m432_opus/README.md), [handoff](mm8_m432_opus/HANDOFF.md) | Claude | 11,810 / 3,449 / 1,399 / 799 | ok | not given yet |
| Vampire townswoman | `mm8_m464` | [brief B02](astra_prompts/mm8/B02_mm8_m464.md), [project](mm8_m464_opus/README.md), [handoff](mm8_m464_opus/HANDOFF.md) | Claude | 11,990 / 5,955 / 2,116 / 1,170 | ok | reviewed, committed |
| Cleric of the Sun with staff | `mm8_m460` | [brief B03](astra_prompts/mm8/B03_mm8_m460.md), [project](mm8_m460_opus/README.md), [handoff](mm8_m460_opus/HANDOFF.md) | Claude | 10,800 / 3,399 / 1,443 / 873 | ok | not given yet |
| Necromancer (old man) | `mm8_m472` | [brief B04](astra_prompts/mm8/B04_mm8_m472.md), [project](mm8_m472_opus/README.md), [handoff](mm8_m472_opus/HANDOFF.md) | Claude | 11,964 / 5,065 / 2,148 / 1,227 | ok | accepted |
| Pirate woman with crossbow | `mm8_m416` | [brief B05](astra_prompts/mm8/B05_mm8_m416.md), [project](mm8_m416_opus/README.md) | Claude | 11,985 / 5,454 / 1,900 / 1,300 | ok | accepted |
| Wererat in human form | `mm8_m444` | [brief B06](astra_prompts/mm8/B06_mm8_m444.md), [project](mm8_m444_opus/README.md), [handoff](mm8_m444_opus/HANDOFF.md) | Claude | 11,860 / 5,000 / 1,900 / 1,200 | ok | accepted |
| Mercenary | `mm8_m656` | [brief B07](astra_prompts/mm8/B07_mm8_m656.md), [project](mm8_m656_opus/README.md) | Claude | 11,778 / 4,800 / 2,300 / 1,289 | ok | accepted |
| Dragon hunter | `mm8_m456` | [brief B08](astra_prompts/mm8/B08_mm8_m456.md), [project](mm8_m456_opus/README.md), [handoff](mm8_m456_opus/HANDOFF.md) | Claude | 10,073 / 3,699 / 1,380 / 799 | ok | not given yet |
| Dark dwarf with crossbow | `mm8_m632` | [brief B09](astra_prompts/mm8/B09_mm8_m632.md), [project](mm8_m632_astra/README.md), [handoff](mm8_m632_astra/HANDOFF.md) | Astra | 12,000 / 3,993 / 1,598 / 900 | ok | accepted |
| Lizardman villager | `mm8_lizardman_peasant` | [brief D01](astra_prompts/mm8/D01_mm8_lizardman_peasant.md), [project](mm8_lizardman_peasant_opus/README.md), [handoff](mm8_lizardman_peasant_opus/HANDOFF.md) | Claude | 11,711 / 6,131 / 3,255 / 1,870 | ok | reviewed, committed |
| Ogre warrior | `mm8_m440` | [brief D06](astra_prompts/mm8/D06_mm8_m440.md), [project](mm8_m440_astra/README.md), [handoff](mm8_m440_astra/HANDOFF.md) | Astra | 11,986 / 3,399 / 1,421 / 808 | over the limit | accepted |
| Vampire monster | `mm8_m468` | [brief D10](astra_prompts/mm8/D10_mm8_m468.md), [project](mm8_m468_opus/README.md), [handoff](mm8_m468_opus/HANDOFF.md) | Claude | 11,986 / 3,512 / 1,357 / 698 | ok | not given yet |
| Ratman with sword | `mm8_ratman` | [brief D11](astra_prompts/mm8/D11_mm8_ratman.md), [project](mm8_ratman_opus/README.md), [handoff](mm8_ratman_opus/HANDOFF.md) | Claude | 7,831 / 3,871 / 1,884 / 940 | over the limit | not given yet |
| Skeleton archer | `mm8_m628` | [brief D13](astra_prompts/mm8/D13_mm8_m628.md), [project](mm8_m628_opus/README.md), [handoff](mm8_m628_opus/HANDOFF.md) | Claude | 11,964 / 3,885 / 1,563 / 774 | ok | not given yet |
| Ether Knight | `mm8_m604` | [brief D14](astra_prompts/mm8/D14_mm8_m604.md), [project](mm8_m604_opus/README.md), [handoff](mm8_m604_opus/HANDOFF.md) | Claude | 8,332 / 4,151 / 2,075 / 1,039 | over the limit | not given yet |
| Cyclops | `mm8_m520` | [brief D15](astra_prompts/mm8/D15_mm8_m520.md), [project](mm8_m520_opus/README.md), [handoff](mm8_m520_opus/HANDOFF.md) | Claude | 11,645 / 5,821 / 2,910 / 1,456 | over the limit | not given yet |
| Gog | `mm8_m612` | [brief D16](astra_prompts/mm8/D16_mm8_m612.md), [project](mm8_m612_opus/README.md), [handoff](mm8_m612_opus/HANDOFF.md) | Claude | 7,147 / 3,573 / 1,771 / 1,126 | over the limit | not given yet |

## Missing

In the order of the job list: the section first, then how often you meet the character.

### A. Do first (0)

Nothing missing.

### B. Good candidates (0)

Nothing missing.

### C. Little to gain (7)

| Character | Game | Model | Brief | State | Today | Placed | Maps | Walk check |
|---|---|---|---|---|---|---:|---:|---|
| Pirate mage with wooden leg | MM8 | `mm8_m420` | [C01](astra_prompts/mm8/C01_mm8_m420.md) | open | Already one of the best of MM8. | 7 | 5 | over the limit |
| Knight of the Sword | MM7 | `mm7_m230` | [C01](astra_prompts/mm7/C01_mm7_m230.md) | open | Already good: full plate and closed helmet. | 11 | 4 | over the limit |
| Hooded monk | MM6 | `mm6_mnk1` | [C01](astra_prompts/mm6/C01_mm6_mnk1.md) | open | Already good: robe and a black hood with no face. | 1 | 3 | over the limit |
| Thug with spiked mace | MM6 | `mm6_fgt` | [C03](astra_prompts/mm6/C03_mm6_fgt.md) | open | Reworked and installed on 2026-12-02 (`mm6_fgt_rework_codex`). | 0 | 3 | over the limit |
| Death Knight | MM6 | `mm6_kni` | [C02](astra_prompts/mm6/C02_mm6_kni.md) | open | Already good: full black armour with blue glow. | 0 | 2 | over the limit |
| Hooded monk | MM7 | `mm7_m290` | [C02](astra_prompts/mm7/C02_mm7_m290.md) | open | Already good: robe, folded arms, face in a hood. | 0 | 2 | over the limit |
| Tolberti and Robert the Wise | MM7 | `mm7_m475` | [C03](astra_prompts/mm7/C03_mm7_m475.md) | open | Already good, and there are only two of them in one map. | 2 | 1 | ok |

### D. Human-shaped monsters (18)

| Character | Game | Model | Brief | State | Today | Placed | Maps | Walk check |
|---|---|---|---|---|---|---:|---:|---|
| Goblin | MM6 | `mm6_gob2` | [D03](astra_prompts/mm6/D03_mm6_gob2.md) | open | Good, rebuilt on 2026-10-10; big ears, hands and feet. | 2 | 3 | over the limit |
| Minotaur with axe | MM6 | `mm6_min1` | [D05](astra_prompts/mm6/D05_mm6_min1.md) | planned, lead J (after G and H) | Already good. | 1 | 3 | over the limit |
| Ogre mage | MM8 | `mm8_m540` | [D07](astra_prompts/mm8/D07_mm8_m540.md) | planned, lead I (after G and H) | Good. | 1 | 3 | over the limit |
| Ogre | MM6 | `mm6_ogr` | [D02](astra_prompts/mm6/D02_mm6_ogr.md) | planned, lead I (after G and H) | Good outline, rubbery skin and simple hands. | 0 | 3 | over the limit |
| Triton with trident | MM8 | `mm8_m576` | [D12](astra_prompts/mm8/D12_mm8_m576.md) | planned, lead J (after G and H) | Good. | 0 | 3 | over the limit |
| Plane Guardian | MM8 | `mm8_m592` | [D17](astra_prompts/mm8/D17_mm8_m592.md) | open | Good. A beast more than a man. | 0 | 3 | over the limit |
| Troll peasant | MM8 | `mm8_m480` | [D03](astra_prompts/mm8/D03_mm8_m480.md) | planned, lead I (after G and H) | Good. 28 placed by hand. | 28 | 0 | ok |
| Werewolf | MM6 | `mm6_wwf` | [D07](astra_prompts/mm6/D07_mm6_wwf.md) | open | Fine, and **you chose to keep it**. | 1 | 2 | over the limit |
| Minotaur with axe | MM7 | `mm7_m286` | [D08](astra_prompts/mm7/D08_mm7_m286.md) | planned, lead J (after G and H) | Good and reworked after your review. | 1 | 2 | over the limit |
| Lizard man archer | MM6 | `mm6_lzd` | [D06](astra_prompts/mm6/D06_mm6_lzd.md) | open | Good; face and scales are simple. | 0 | 2 | over the limit |
| Titan | MM6 | `mm6_ttn` | [D08](astra_prompts/mm6/D08_mm6_ttn.md) | open | Good; very large, so textures are seen close to the feet. | 0 | 2 | over the limit |
| Titan | MM7 | `mm7_m414` | [D10](astra_prompts/mm7/D10_mm7_m414.md) | open | Good. Giant. | 0 | 2 | ok |
| Lizardman warrior | MM8 | `mm8_m404` | [D02](astra_prompts/mm8/D02_mm8_m404.md) | open | Reworked recently (`mm8_m404_rework_codex`). | 8 | 1 | over the limit |
| Minotaur guard | MM8 | `mm8_m484` | [D09](astra_prompts/mm8/D09_mm8_m484.md) | planned, lead J (after G and H) | Good. | 6 | 1 | over the limit |
| Troll warrior | MM8 | `mm8_m476` | [D08](astra_prompts/mm8/D08_mm8_m476.md) | planned, lead I (after G and H) | Good body; plain brown clothes. | 5 | 1 | over the limit |
| Guardian of VARN | MM6 | `mm6_jak1` | [D09](astra_prompts/mm6/D09_mm6_jak1.md) | open | One of the best of MM6. | 2 | 1 | over the limit |
| Minotaur villager | MM8 | `mm8_m488` | [D04](astra_prompts/mm8/D04_mm8_m488.md) | planned, lead J (after G and H) | Flat kilt, smooth plastic body. | 10 | 0 | over the limit |
| Ogre villager | MM8 | `mm8_m436` | [D05](astra_prompts/mm8/D05_mm8_m436.md) | planned, lead I (after G and H) | Good body; hair like straw, hard green cloth. | 6 | 0 | over the limit |

### E. Poor fit (20)

| Character | Game | Model | Brief | State | Today | Placed | Maps | Walk check |
|---|---|---|---|---|---|---:|---:|---|
| Devil (walking) | MM6 | `mm6_demon` | [E03](astra_prompts/mm6/E03_mm6_demon.md) | open | Good, and other work depends on it. | 1 | 5 | over the limit |
| Angel | MM7 | `mm7_m150` | [E01](astra_prompts/mm7/E01_mm7_m150.md) | open | Good. 16 placed by hand in one map. | 16 | 3 | over the limit |
| Ghost | MM7 | `mm7_m242` | [E06](astra_prompts/mm7/E06_mm7_m242.md) | open | Good. Torn shroud. | 4 | 4 | over the limit |
| Naga | MM8 | `mm8_m624` | [E02](astra_prompts/mm8/E02_mm8_m624.md) | open | Good. Six arms with six swords, snake tail. | 4 | 3 | over the limit |
| Devil | MM7 | `mm7_m178` | [E07](astra_prompts/mm7/E07_mm7_m178.md) | open | Good; reworked once (`mm7_m178_rework_codex`). | 1 | 3 | over the limit |
| Ghost | MM6 | `mm6_gst` | [E07](astra_prompts/mm6/E07_mm6_gst.md) | open | Good. Torn shroud, skull and bone hands. | 0 | 3 | ok |
| Gargoyle | MM7 | `mm7_m234` | [E04](astra_prompts/mm7/E04_mm7_m234.md) | open | Good. Wings, tail, horns. | 0 | 3 | ok |
| Troglodyte | MM7 | `mm7_m418` | [E08](astra_prompts/mm7/E08_mm7_m418.md) | open | Good. A hunched lizard, hardly a human shape. | 0 | 3 | over the limit |
| Genie | MM6 | `mm6_djn` | [E06](astra_prompts/mm6/E06_mm6_djn.md) | open | Good. Smoke tail instead of legs. | 1 | 2 | over the limit |
| Medusa with bow | MM7 | `mm7_m282` | [E02](astra_prompts/mm7/E02_mm7_m282.md) | open | Good. Snake tail. | 1 | 2 | over the limit |
| Harpy | MM6 | `mm6_hrp` | [E01](astra_prompts/mm6/E01_mm6_hrp.md) | open | Good. Wings instead of a normal upper back; bird legs. | 0 | 2 | ok |
| Devil (flying) | MM6 | `mm6_wdm` | [E04](astra_prompts/mm6/E04_mm6_wdm.md) | open | Good, and other work depends on it. | 0 | 2 | not measured |
| Medusa | MM6 | `mm6_med` | [E05](astra_prompts/mm6/E05_mm6_med.md) | open | Good. Snake tail instead of legs, snakes for hair. | 0 | 2 | over the limit |
| Harpy | MM7 | `mm7_m262` | [E03](astra_prompts/mm7/E03_mm7_m262.md) | open | Good. Wings and bird legs. | 0 | 2 | ok |
| Salamander with polearm | MM8 | `mm8_m568` | [E04](astra_prompts/mm8/E04_mm8_m568.md) | open | Good. Snake lower body. | 0 | 2 | over the limit |
| Serpentman | MM8 | `mm8_m524` | [E05](astra_prompts/mm8/E05_mm8_m524.md) | open | Good. Cobra hood, long tail. | 0 | 2 | not measured |
| Gargoyle | MM6 | `mm6_gar` | [E02](astra_prompts/mm6/E02_mm6_gar.md) | open | Good. Stone skin, large bat wings. | 0 | 1 | not measured |
| Djinni | MM7 | `mm7_m238` | [E05](astra_prompts/mm7/E05_mm7_m238.md) | open | Good. Whirlwind instead of legs. | 0 | 1 | ok |
| Raven man | MM8 | `mm8_m584` | [E01](astra_prompts/mm8/E01_mm8_m584.md) | open | Good. Wings, beak, bird legs. | 0 | 1 | ok |
| Centaur archer | MM8 | `mm8_centaur` | [E03](astra_prompts/mm8/E03_mm8_centaur.md) | open | Good. Horse body. | 0 | 1 | ok |

### Without an own job

- Troll (`mm7_m461`, MM7): Same body as the MM8 troll peasant: done by [mm8 D03](astra_prompts/mm8/D03_mm8_m480.md), no job of its own.

## Other creatures (66)

Not human-shaped: animals, insects, dragons, oozes, machines, elementals and the like. The user wants every creature hand-made in Blender in the end (2026-12-23);
these have no brief yet, and the human clips and the limits of the walk check do not apply to them.

| Creature (name in `actors.yml`) | Game | Model | Projects so far |
|---|---|---|---|
| ElemAir | MM6 | `mm6_aie1` | [mm6_aie1](mm6_aie1/README.md), [mm6_aie1_claude](mm6_aie1_claude/README.md) |
| BBat | MM6 | `mm6_bat` | [mm6_bat](mm6_bat/README.md), [mm6_bat_claude](mm6_bat_claude/README.md), [mm6_bat_reduce_claude](mm6_bat_reduce_claude/README.md), [mm6_bat_rework_codex](mm6_bat_rework_codex/README.md) |
| BBeholder | MM6 | `mm6_bh` | [mm6_bh](mm6_bh/README.md), [mm6_bh_claude](mm6_bh_claude/README.md), [mm6_bh_reduce_claude](mm6_bh_reduce_claude/README.md), [mm6_bh_rework_codex](mm6_bh_rework_codex/README.md), [mm6_bh_texpass_claude](mm6_bh_texpass_claude/README.md) |
| Bloodsucker | MM6 | `mm6_bld` | [mm6_bld](mm6_bld/README.md), [mm6_bld_claude](mm6_bld_claude/README.md), [mm6_bld_head_claude](mm6_bld_head_claude/README.md), [mm6_bld_reduce_claude](mm6_bld_reduce_claude/README.md) |
| DragonCover | MM6 | `mm6_cdr1` | [mm6_cdr1](mm6_cdr1/README.md), [mm6_cdr1_claude](mm6_cdr1_claude/README.md), [mm6_cdr1_reduce_claude](mm6_cdr1_reduce_claude/README.md), [mm6_cdr1_texpass_claude](mm6_cdr1_texpass_claude/README.md) |
| Cockatrice | MM6 | `mm6_ckt` | [mm6_ckt](mm6_ckt/README.md), [mm6_ckt_claude](mm6_ckt_claude/README.md), [mm6_ckt_reduce_claude](mm6_ckt_reduce_claude/README.md), [mm6_ckt_texpass_claude](mm6_ckt_texpass_claude/README.md) |
| Cobra | MM6 | `mm6_cob` | [mm6_cob](mm6_cob/README.md), [mm6_cob_claude](mm6_cob_claude/README.md), [mm6_cob_texpass_claude](mm6_cob_texpass_claude/README.md) |
| DragonCave | MM6 | `mm6_drag` | [mm6_drag](mm6_drag/README.md), [mm6_drag_claude](mm6_drag_claude/README.md), [mm6_drag_reduce_claude](mm6_drag_reduce_claude/README.md) |
| BDragonFly | MM6 | `mm6_drg1` | [mm6_drg1](mm6_drg1/README.md), [mm6_drg1_claude](mm6_drg1_claude/README.md), [mm6_drg1_reduce_claude](mm6_drg1_reduce_claude/README.md), [mm6_drg1_texpass_claude](mm6_drg1_texpass_claude/README.md) |
| ElemEarth | MM6 | `mm6_ert` | [mm6_ert](mm6_ert/README.md), [mm6_ert_codex](mm6_ert_codex/README.md) |
| ElemFire | MM6 | `mm6_fie1` | [mm6_fie1](mm6_fie1/README.md), [mm6_fie1_claude](mm6_fie1_claude/README.md) |
| BHydra | MM6 | `mm6_hyd` | [mm6_hyd](mm6_hyd/README.md), [mm6_hyd_claude](mm6_hyd_claude/README.md), [mm6_hyd_reduce_claude](mm6_hyd_reduce_claude/README.md), [mm6_hyd_texpass_claude](mm6_hyd_texpass_claude/README.md) |
| BOoze | MM6 | `mm6_ooz` | [mm6_ooz](mm6_ooz/README.md), [mm6_ooz_claude](mm6_ooz_claude/README.md) |
| zDemonQueen | MM6 | `mm6_qfi` | [mm6_qfi](mm6_qfi/README.md), [mm6_qfi_claude](mm6_qfi_claude/README.md), [mm6_qfi_texpass_claude](mm6_qfi_texpass_claude/README.md) |
| BRat | MM6 | `mm6_rat` | [mm6_rat](mm6_rat/README.md), [mm6_rat_claude](mm6_rat_claude/README.md), [mm6_rat_reduce_claude](mm6_rat_reduce_claude/README.md) |
| zReactor | MM6 | `mm6_rea` | [mm6_rea](mm6_rea/README.md), [mm6_rea_claude](mm6_rea_claude/README.md) |
| BRobot | MM6 | `mm6_rob1` | [mm6_rob1](mm6_rob1/README.md), [mm6_rob1_claude](mm6_rob1_claude/README.md) |
| SeaSerpent | MM6 | `mm6_seas` | [mm6_seas](mm6_seas/README.md), [mm6_seas_claude](mm6_seas_claude/README.md), [mm6_seas_reduce_claude](mm6_seas_reduce_claude/README.md), [mm6_seas_texpass_claude](mm6_seas_texpass_claude/README.md) |
| BSpider | MM6 | `mm6_spi1` | [mm6_spi1](mm6_spi1/README.md), [mm6_spi1_claude](mm6_spi1_claude/README.md), [mm6_spi1_reduce_claude](mm6_spi1_reduce_claude/README.md), [mm6_spi1_rework_codex](mm6_spi1_rework_codex/README.md) |
| ElemWater | MM6 | `mm6_wel` | [mm6_wel](mm6_wel/README.md), [mm6_wel_codex](mm6_wel_codex/README.md), [mm6_wel_reduce_claude](mm6_wel_reduce_claude/README.md) |
| DragonLand | MM6 | `mm6_wyrm` | [mm6_wyrm_attack_claude](mm6_wyrm_attack_claude/README.md), [mm6_wyrm_texpass_claude](mm6_wyrm_texpass_claude/README.md) |
| zcat a, zcat b, zcat c | MM7 | `mm7_7m500` | [mm7_7m500](mm7_7m500/README.md), [mm7_7m500_claude](mm7_7m500_claude/README.md), [mm7_7m500_texpass_claude](mm7_7m500_texpass_claude/README.md) |
| zchicken a, zchicken b, zchicken c | MM7 | `mm7_7m504` | [mm7_7m504](mm7_7m504/README.md), [mm7_7m504_claude](mm7_7m504_claude/README.md) |
| Bat | MM7 | `mm7_m158` | [mm7_m158](mm7_m158/README.md), [mm7_m158_claude](mm7_m158_claude/README.md), [mm7_m158_lodrepair_claude](mm7_m158_lodrepair_claude/README.md), [mm7_m158_reduce_claude](mm7_m158_reduce_claude/README.md), [mm7_m158_texpass_claude](mm7_m158_texpass_claude/README.md) |
| Behemoth | MM7 | `mm7_m162` | [mm7_m162](mm7_m162/README.md), [mm7_m162_animfix_claude](mm7_m162_animfix_claude/README.md), [mm7_m162_claude](mm7_m162_claude/README.md), [mm7_m162_reduce_claude](mm7_m162_reduce_claude/README.md), [mm7_m162_texpass_claude](mm7_m162_texpass_claude/README.md) |
| Beholder | MM7 | `mm7_m166` | [mm7_m166](mm7_m166/README.md), [mm7_m166_claude](mm7_m166_claude/README.md), [mm7_m166_reduce_claude](mm7_m166_reduce_claude/README.md), [mm7_m166_texpass_claude](mm7_m166_texpass_claude/README.md) |
| ADragon | MM7 | `mm7_m182` | [mm7_m182](mm7_m182/README.md), [mm7_m182_claude](mm7_m182_claude/README.md), [mm7_m182_texpass_claude](mm7_m182_texpass_claude/README.md) |
| Dragonfly | MM7 | `mm7_m186` | [mm7_m186](mm7_m186/README.md), [mm7_m186_claude](mm7_m186_claude/README.md), [mm7_m186_reduce_claude](mm7_m186_reduce_claude/README.md), [mm7_m186_texpass_claude](mm7_m186_texpass_claude/README.md) |
| Elemental Water | MM7 | `mm7_m210` | [mm7_m210](mm7_m210/README.md), [mm7_m210_attack_claude](mm7_m210_attack_claude/README.md), [mm7_m210_claude](mm7_m210_claude/README.md) |
| Griffin | MM7 | `mm7_m258` | [mm7_m258](mm7_m258/README.md), [mm7_m258_claude](mm7_m258_claude/README.md), [mm7_m258_reduce_claude](mm7_m258_reduce_claude/README.md), [mm7_m258_texpass_claude](mm7_m258_texpass_claude/README.md) |
| Hydra | MM7 | `mm7_m266` | [mm7_m266_claude](mm7_m266_claude/README.md), [mm7_m266_reduce2_codex](mm7_m266_reduce2_codex/README.md), [mm7_m266_reduce_claude](mm7_m266_reduce_claude/README.md), [mm7_m266_texpass_claude](mm7_m266_texpass_claude/README.md) |
| Manticore | MM7 | `mm7_m278` | [mm7_m278_claude](mm7_m278_claude/README.md), [mm7_m278_reduce_claude](mm7_m278_reduce_claude/README.md), [mm7_m278_texpass_claude](mm7_m278_texpass_claude/README.md) |
| Ooze | MM7 | `mm7_m298` | [mm7_m298_claude](mm7_m298_claude/README.md), [mm7_m298_reduce_claude](mm7_m298_reduce_claude/README.md) |
| Rat, zrat a, zrat b, zrat c | MM7 | `mm7_m382` | [mm7_m382_claude](mm7_m382_claude/README.md), [mm7_m382_reduce_claude](mm7_m382_reduce_claude/README.md), [mm7_m382_texpass_claude](mm7_m382_texpass_claude/README.md) |
| Robot | MM7 | `mm7_m386` | [mm7_m386_attack_claude](mm7_m386_attack_claude/README.md), [mm7_m386_claude](mm7_m386_claude/README.md), [mm7_m386_lodrepair_claude](mm7_m386_lodrepair_claude/README.md), [mm7_m386_texpass_claude](mm7_m386_texpass_claude/README.md), [mm7_m386_v2_claude](mm7_m386_v2_claude/README.md) |
| Roc | MM7 | `mm7_m390` | [mm7_m390_claude](mm7_m390_claude/README.md), [mm7_m390_lodrepair_claude](mm7_m390_lodrepair_claude/README.md), [mm7_m390_reduce_claude](mm7_m390_reduce_claude/README.md), [mm7_m390_texpass_claude](mm7_m390_texpass_claude/README.md) |
| Sea Monster | MM7 | `mm7_m394` | [mm7_m394_claude](mm7_m394_claude/README.md), [mm7_m394_rework_codex](mm7_m394_rework_codex/README.md) |
| Spider | MM7 | `mm7_m402` | [mm7_m402](mm7_m402/README.md), [mm7_m402_claude](mm7_m402_claude/README.md), [mm7_m402_reduce_claude](mm7_m402_reduce_claude/README.md) |
| AWyvern | MM7 | `mm7_m434` | [mm7_m434_claude](mm7_m434_claude/README.md), [mm7_m434_rework_codex](mm7_m434_rework_codex/README.md), [mm7_m434_texpass_claude](mm7_m434_texpass_claude/README.md) |
| Treant | MM7 | `mm7_m479` | [mm7_m479](mm7_m479/README.md), [mm7_m479_claude](mm7_m479_claude/README.md), [mm7_m479_lodrepair_claude](mm7_m479_lodrepair_claude/README.md), [mm7_m479_reduce_claude](mm7_m479_reduce_claude/README.md), [mm7_m479_texpass_claude](mm7_m479_texpass_claude/README.md) |
| zdog a, zdog b, zdog c | MM7 | `mm7_m509` | [mm7_m509](mm7_m509/README.md), [mm7_m509_claude](mm7_m509_claude/README.md) |
| Couatl (winged snake) | MM8 | `mm8_m408` | [mm8_m408](mm8_m408/README.md), [mm8_m408_claude](mm8_m408_claude/README.md), [mm8_m408_lodrepair_claude](mm8_m408_lodrepair_claude/README.md), [mm8_m408_reduce_claude](mm8_m408_reduce_claude/README.md), [mm8_m408_texpass_claude](mm8_m408_texpass_claude/README.md) |
| Wererat Rat Form Male | MM8 | `mm8_m452` | [mm8_m452](mm8_m452/README.md), [mm8_m452_claude](mm8_m452_claude/README.md), [mm8_m452_reduce_claude](mm8_m452_reduce_claude/README.md) |
| zUltra Dragon, Dragon, Wimpy Dragon | MM8 | `mm8_m492` | [mm8_m492_claude](mm8_m492_claude/README.md), [mm8_m492_reduce_claude](mm8_m492_reduce_claude/README.md) |
| Elemental Fire, Fire Elemental | MM8 | `mm8_m496` | [mm8_m496_claude](mm8_m496_claude/README.md), [mm8_m496_reduce_claude](mm8_m496_reduce_claude/README.md) |
| Water Elemental | MM8 | `mm8_m500` | [mm8_m500_attack_claude](mm8_m500_attack_claude/README.md), [mm8_m500_claude](mm8_m500_claude/README.md), [mm8_m500_reduce_claude](mm8_m500_reduce_claude/README.md) |
| Elemental Earth, Earth Elemental | MM8 | `mm8_m504` | [mm8_m504_claude](mm8_m504_claude/README.md) |
| Elemental Air, Air Elemental | MM8 | `mm8_m508` | [mm8_m508_claude](mm8_m508_claude/README.md), [mm8_m508_reduce_claude](mm8_m508_reduce_claude/README.md) |
| Thunder Lizard | MM8 | `mm8_m516` | [mm8_m516_claude](mm8_m516_claude/README.md), [mm8_m516_lodrepair_claude](mm8_m516_lodrepair_claude/README.md), [mm8_m516_reduce_claude](mm8_m516_reduce_claude/README.md), [mm8_m516_texpass_claude](mm8_m516_texpass_claude/README.md) |
| Elemental Light, Will ' O Wisp | MM8 | `mm8_m528` | [mm8_m528](mm8_m528/README.md), [mm8_m528_claude](mm8_m528_claude/README.md) |
| Efreeti | MM8 | `mm8_m536` | [mm8_m536_attacks_claude](mm8_m536_attacks_claude/README.md), [mm8_m536_claude](mm8_m536_claude/README.md), [mm8_m536_reduce_claude](mm8_m536_reduce_claude/README.md) |
| Unicorn | MM8 | `mm8_m544` | [mm8_m544_animfix_claude](mm8_m544_animfix_claude/README.md), [mm8_m544_claude](mm8_m544_claude/README.md), [mm8_m544_reduce_claude](mm8_m544_reduce_claude/README.md) |
| Crystal Dragon | MM8 | `mm8_m548` | [mm8_m548_codex](mm8_m548_codex/README.md), [mm8_m548_reduce_claude](mm8_m548_reduce_claude/README.md), [mm8_m548_texpass_claude](mm8_m548_texpass_claude/README.md) |
| Thunderbird | MM8 | `mm8_m552` | [mm8_m552](mm8_m552/README.md), [mm8_m552_claude](mm8_m552_claude/README.md), [mm8_m552_lodrepair_claude](mm8_m552_lodrepair_claude/README.md), [mm8_m552_reduce_claude](mm8_m552_reduce_claude/README.md), [mm8_m552_texpass_claude](mm8_m552_texpass_claude/README.md) |
| Wasp Warrior | MM8 | `mm8_m556` | [mm8_m556_claude](mm8_m556_claude/README.md), [mm8_m556_lodrepair_claude](mm8_m556_lodrepair_claude/README.md), [mm8_m556_reduce_claude](mm8_m556_reduce_claude/README.md), [mm8_m556_texpass_claude](mm8_m556_texpass_claude/README.md) |
| Wyvern | MM8 | `mm8_m560` | [mm8_m560](mm8_m560/README.md), [mm8_m560_claude](mm8_m560_claude/README.md), [mm8_m560_lodrepair_claude](mm8_m560_lodrepair_claude/README.md), [mm8_m560_reduce_claude](mm8_m560_reduce_claude/README.md), [mm8_m560_texpass_claude](mm8_m560_texpass_claude/README.md) |
| Gorgon | MM8 | `mm8_m564` | [mm8_m564_claude](mm8_m564_claude/README.md), [mm8_m564_lodrepair_claude](mm8_m564_lodrepair_claude/README.md), [mm8_m564_reduce_claude](mm8_m564_reduce_claude/README.md), [mm8_m564_texpass_claude](mm8_m564_texpass_claude/README.md) |
| Phoenix | MM8 | `mm8_m572` | [mm8_m572](mm8_m572/README.md), [mm8_m572_claude](mm8_m572_claude/README.md), [mm8_m572_lodrepair_claude](mm8_m572_lodrepair_claude/README.md), [mm8_m572_reduce_claude](mm8_m572_reduce_claude/README.md), [mm8_m572_texpass_claude](mm8_m572_texpass_claude/README.md) |
| Dragon Turtle | MM8 | `mm8_m580` | [mm8_m580](mm8_m580/README.md), [mm8_m580_claude](mm8_m580_claude/README.md), [mm8_m580_reduce_claude](mm8_m580_reduce_claude/README.md) |
| Malevolent Boulder | MM8 | `mm8_m588` | [mm8_m588](mm8_m588/README.md), [mm8_m588_claude](mm8_m588_claude/README.md), [mm8_m588_lodrepair_claude](mm8_m588_lodrepair_claude/README.md), [mm8_m588_reduce_claude](mm8_m588_reduce_claude/README.md), [mm8_m588_texpass_claude](mm8_m588_texpass_claude/README.md) |
| Crystal Walker | MM8 | `mm8_m596` | [mm8_m596_claude](mm8_m596_claude/README.md), [mm8_m596_v2_claude](mm8_m596_v2_claude/README.md) |
| Nightmare | MM8 | `mm8_m600` | [mm8_m600_attack_claude](mm8_m600_attack_claude/README.md), [mm8_m600_claude](mm8_m600_claude/README.md), [mm8_m600_reduce_claude](mm8_m600_reduce_claude/README.md) |
| Juggernaut | MM8 | `mm8_m608` | [mm8_m608_attack_claude](mm8_m608_attack_claude/README.md), [mm8_m608_codex](mm8_m608_codex/README.md), [mm8_m608_lodrepair_claude](mm8_m608_lodrepair_claude/README.md), [mm8_m608_reduce_claude](mm8_m608_reduce_claude/README.md), [mm8_m608_texpass_claude](mm8_m608_texpass_claude/README.md) |
| Bone Dragon | MM8 | `mm8_m616` | [mm8_m616](mm8_m616/README.md), [mm8_m616_claude](mm8_m616_claude/README.md), [mm8_m616_reduce_claude](mm8_m616_reduce_claude/README.md) |
| School of Fish (non-combatant) | MM8 | `mm8_m636` | [mm8_m636](mm8_m636/README.md), [mm8_m636_claude](mm8_m636_claude/README.md), [mm8_m636_reduce_claude](mm8_m636_reduce_claude/README.md) |
| Dire Wolf | MM8 | `mm8_wolf` | [mm8_wolf_reduce_claude](mm8_wolf_reduce_claude/README.md), [mm8_wolf_rework_codex](mm8_wolf_rework_codex/README.md), [mm8_wolf_texpass_claude](mm8_wolf_texpass_claude/README.md) |
