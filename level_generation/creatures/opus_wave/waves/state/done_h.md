# Lead H: finished 2026-12-28

All five finished, final packages in `<model>_opus/ready/` with INSTALL.md. **Nothing installed, nothing committed.** Viewer: `opus_wave/viewer/index.html?set=leadh`. Panel: three reviewers per round, three rounds over for the last four; the last repairs (below) were made after it and checked by the lead.

- `mm8_ratman` ratman: accepted by the user. LOD0-3 11,730 / 3,436 / 1,349 / 899. Panel's last round: clean / 0-1 / 0-1, its point repaired. Open: fur at the sword arm's root up to 1.3 cm in the chest in the blow; whiskers gone from LOD2. Picture: `mm8_ratman_opus/review/claude/compare_body.png`
- `mm8_m604` ether knight: attack and new head accepted by the user. LOD0-3 11,992 / 3,439 / 1,350 / 881. Panel 3: clean, 0/2, clean (before the new head; that one was judged by two Astra sessions' advice, the lead and the user). Open: chin up to 5 mm in the collar in 7 frames of Death, front strip a little in the thigh in the walk, ranks hard to tell apart in a dark tomb at 20 m. Picture: `mm8_m604_opus/review/face/final_game.png`
- `mm7_m254` golem: accepted by the user, with gold G3. LOD0-3 11,966 / 3,399 / 1,400 / 779. Panel 3: its two points repaired. Open: faint patch edge on the right shoulder, a few skin-coloured pixels at the right hip at LOD2/3. Picture: `mm7_m254_opus/review/colour/trial2.jpg`
- `mm8_m612` gog (also MM7): accepted by the lead; the user has not judged the final skin (dark patches taken out after their word). LOD0-3 11,820 / 3,200 / 1,299 / 719. Panel 3 was before the new skin and face. Open: right tusk 1.7 cm in the shoulder at the limit of the head turn in the blow, thin tail breaks into pixels far away, muscles read softer than on the installed one. Picture: `mm8_m612_opus/review/splotches/trial.jpg`
- `mm8_m520` cyclops (also Xeen Giant A): accepted by the user. LOD0-3 11,990 / 3,599 / 1,389 / 880. Panel 3: 0/1, clean, clean, the point repaired. Open: upper arms turn fast in the lift, tight knee crease, wrist cords fade far away, slope under the rock untested. Picture: `mm8_m520_opus/review/claude/compare_body.png`

For the install: `game/outdoor/HeadlessOutdoorDiagnostics.cpp` needs new values and names for ether knight, cyclops, golem and gog (in each INSTALL.md); then a build and the regression cases, which have not been run with the new models.
Waiting for the user: install, commit.
