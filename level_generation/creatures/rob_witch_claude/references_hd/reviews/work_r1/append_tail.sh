#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
printf '\nVerdict: PASS WITH NOTES\nHard faults: none\n' >> $C/rob_witch_claude/references_hd/reviews/r1.md
printf '\nVerdict: FAIL (04_right horns only)\nHard faults: horn mismatch across views (04 horns about 45-60 px taller and more upright)\n' >> $C/rob_succubus_claude/references_hd/reviews/r1.md
printf '\nVerdict: PASS WITH NOTES (body and head)\nHard faults: none\n' >> $C/rob_archdevil_claude/references_hd/reviews/r1.md
printf '\nVerdict: FAIL (02_back only; scythe PASS WITH NOTES)\nHard faults: part mismatch across views (02 greaves wrap the calves; 00/03/04 and Maestro front-only)\n' >> $C/rob_executioner_claude/references_hd/reviews/r1.md
