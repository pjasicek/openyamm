# Decider 4 of 5: systems and balance (2026-12-04)

Q2: A · confidence high
Why: One stalled lamp is a single cause for both decks, and a fixed-sun preset per map is what Hesper already ships. C lets one lamp run for one deck only.
Condition: Rules that read the hour (Sunray's 05–21 check, MAW's Vampire night buff) use the deck's held hour, while the calendar keeps running for rest, buffs and Cradles.

Q3: A · confidence medium
Why: The brief sets Kore's difficulty "like Hesper" for campaign-finished parties, and its difficulty table mirrors Hesper map for map. B means retuning against stage-II implants, Embers and refilled casks, behind fourteen dungeons.
Condition: Kore's maps get bolster rows (Hesper's are LowerToEqual) and MAW bands, so a party arriving after Hesper is still met.

Q4: C · confidence medium
Why: Sockets are exclusive, so new rows add choice rather than stacked power, and the loader already merges implant rows from every world. But only Hesper's Archive lectern teaches the skill, so with Q3-A a main-line graft is dead loot.
Condition: Existing effect names only, MAW columns filled, placed in the thin sockets (optic and neural hold one implant each).

Q5: C · confidence medium
Why: Tune the mandatory power curve first; the two small dungeons then add a known bonus (two type seeds, two relics, 300k XP) to a measured baseline.
Condition: Type-seed totals, the Catalogue and any dungeon counter stay completable at twelve until both exist.

Q6: A · confidence low
Why: Mostly outside my lens: a hint adds no state, while C must hold for every playable race, liches and dragons included.
Condition: The drawers stay sealed (no loot, no spawn), although the same dungeon teaches breaking specimen tubes.

Q7: B · confidence medium
Why: Flight is already containable (x/y clamp to the map bounds at any height; `movement.flight_ceiling` per scene, default 4000; Hesper sets neither and keeps Fly). But Kore's outdoor threats are ground rules (Tillers, the Regard, herds, the hedge maze, handcars as the purge reward) that a flying Standard party skips, and `fleetFoot: true` in world.yml is MM9's shipped rule, converting a carried Fly on arrival.
Condition: That flag unchanged; never C, which needs a per-map switch the engine lacks.

Q8: A plus B's map markers for planted and ripe Cradles, no panel, fruit never an item · confidence medium
Why: `evt.AskChoiceWithAnswerSteps` exists and events run once on the co-op host, so eating at the tree is atomic with the Cradle's QBit: no fruit item to duplicate, sell, lose to a refill or carry between worlds. The ten-per-kind cap fits PlayerBits (saved, co-op merged), whereas potion limits know only none, once and best-step.
Condition: A growing tree states the time left when clicked, since under Q2-A nothing else shows days passing.

Flags
- Decanting banks decant without end and maps refill (Hesper: 672 days): unlimited XP, seeds and implant kill credit (stage II at 250 kills). Give banks a decant budget and make raw-seed and honey buffs replace, not stack.
- Three-way fights: rule what happens when Gardeners or the Regard kill a marked boss or holotype. Hesper pays relics from a kill hook and credits implants only for party kills.
- Cradle state must live in QBits or saved globals re-applied on load (a refill wipes map variables, H-93). In co-op, "whole party" type fruit reaches only the acting player, and characters carry fruit gains between hosts' worlds.
