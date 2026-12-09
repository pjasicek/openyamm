# Kore: status

Kept by the orchestrator (`PLAN.md` section 9).

**PAUSED** 2026-12-05 21:51 at the user's request. Every running lane (E, W, P, C, O, D) was told to stop at a safe checkpoint:
no new step, heavy job, paid job or install; running installs and bakes may finish; queued jobs cancelled; each
lane writes where it stopped and how to resume in its state file. T and L were already idle. To resume: restart
each lane with the PLAN section 9 start prompt (its state file is the resume point); L also waits on the user's
ship-voice pick (A, B or C) from the page's Production section.

**Wave:** 1 (G0 closed 2026-12-05 evening: all fourteen proofs pass; page Version 7). Earlier: wave 0, foundations and proofs. Started 2026-12-05 11:30 by the orchestrator (session openyamm-37): all eight
lanes launched at once. Heavy jobs are limited to three at a time by `orchestrator/heavy_slot.sh` (PLAN rule 3), so
lane O starts writing its tools now and builds `kr_p1.odm` when lane P's pieces and lane E's binaries exist.

| Lane | State | Stand-ins in use | Open requests |
| --- | --- | --- | --- |
| E Engine and Map Studio | waves 0-2 items published (W-9 Studio and bake, W-6, W-7, E-3, M-2, S-1..S-13, E-1, E-4, E-5); batch 7 (per-actor timing, snow_look) in proof | hung rows outdoors as flyers | W: ground pick-up, spinner angle |
| W World data and scripts | wave 1 and 2 data done; route_slice1 passes, route_slice2 to the Season Lock; wave 3 scripts pass; stint 9: build.py staging, W-9 rows, wave 4 data | text-only lines; Regard effects borrowed; mill sweep harmless until W-6 | E: timing key, ground pick-up |
| T Look | 98 of 99 faces, skies, pages, certificate done; idle until Firstleaf's tour (then its G1 sheets, K-36 far-wall check) | 58 placeholder faces (waves 2-4), stock ground rows | W: root rebuild |
| P Models | wave 1 pieces all installed (incl. the Firstleaf miniature); stint 4: wave 2 (First Tree first) | First Tree crown box; 17 later icons on like-models; panes and hedges drawn not solid until W-9 | |
| C Creatures | wave 1 bodies all installed (116 of 174 rows own bodies); wave 2 copies in; Comb Queen, Islandback, Wardens in progress | 58 rows (wave 2 bosses, waves 3-5) | W: Warden timing entry |
| O Outdoor maps | wave 0 closed; Firstleaf r1 installed (walk 42/42, west checks pass); stint 5: r2 (terrace edge, monorail, view distance 4), slice-1 measure | built at view distance 3; panes and ice block drawn not solid; shells for the Tree, spires, Aviary, Lock wall; no rain before the ending | E: Studio view_distance cap |
| D Indoor maps | wave 1: Rind, D01, D02, D04 in later rounds (D02 passes all views); wave 2: D03, D05, D06 installed (two rounds each) | props as built blocks; canisters refill until data lands | O: D06 arrival; P: D06 props |
| L The Lantern and audio | script settled (217 clips); idle until the user hears the voice page; then batch 1 (~9,100) and pilots (~4,950) | | user: ship voice A/B/C |

**Spending** (from `SPENDING.md`, at the pause): Meshy 445 of 5,000 (C 215, P 230). ElevenLabs 868 of 90,000 (L 868).

**Handoff** (2026-12-07): `orchestrator/HANDOFF.md` has the resume procedure, each lane's resume point and stint
tasks, the orchestrator's held edits, and what waits on the user.
