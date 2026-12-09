# The Lantern on Kore: draft C (round 1, 2026-12-05)

**Approach.** I took Hesper's final script as the bar and wrote Kore to sound like the same companion on a different job. On Hesper she hated the enemy. Here the danger is her makers' own work, so her dryness turns inward: on a nursery that runs on paperwork, on machines that never learned to stop, and now and then on herself. Most lines stay plain. Every Directive and teaching line puts its fact first. The bosses, holotypes and finale get no jokes, or at most one dry clause. Reactions come only after the fact and she is as surprised as the party; the joke falls on the ship, the lamp or herself, and Lastleaf has the one dig at the party. I checked each row against its state (section 3 of the triggers file). The S0 lines name no ship, hull, deck, garden, Gardeners, Enroth or Kore. The return and leaving lines all hold from S0, so no `needs` is added. Nothing names an Almanac before S3, no line counts in an order, and no line names a number of seconds. Lengths are checked by script: every line of hers is 110 characters or fewer (longest 109), every `sprung` line 40 or fewer, every ship line 30 or fewer. The thirteen baseline lines that were too long are split and the three others cut to one clip. "My makers" appears three times, and two of the three allowed Hesper echoes are used. The extra pool variants (half as many again) sit right after their pool's last row: 236 rows in all.

| Clip | Key | Verdict | Line (exact words) | Delivery | Why |
| --- | --- | --- | --- | --- | --- |
| hh_lantern_wake | web.first_open | keep | Gate network online, what is left of it. Not every thread is dead. | Slow, distant; a pause after "online," and before "Not every". | K-3 wording: names no world and no count; about 4.5 s, inside the 6 s hold. |
| kr_lantern_arrival_new | voice.arrival_new | split | Lantern online. I am an Ancient seeker; your gate woke me. I will not pretend I was busy. | Polite, even; a beat before "I will not pretend"; flat ending. | Who she is, and a first dry note about herself. S0: names nothing of the ship. |
| kr_lantern_arrival_new_2 | voice.arrival_new | split | Here I set Directives: one task, one condition, paid the moment it is met. Ask me for them at any time. | Plain briefing voice, unhurried. | What a Directive is (must keep). Ends plain. S0-safe. |
| kr_lantern_arrival_known | voice.arrival_known | keep | Lantern online. This is not Hesper. Nothing here is on fire. I am not sure what to make of that. | Even; a beat before "I am not sure"; the last words quieter. | Remembers Hesper (needs 120000); unease, not a punchline. S0: nothing of the ship. |
| kr_lantern_no_flight | voice.no_flight | split | Before you try it: nothing of yours will fly here. Something keeps every foot on the ice. | Matter-of-fact; slight weight on "Something". | Fact first. Neither "ship" nor "deck" (S0, PLAN 10.17): "something", because she has not looked down yet. |
| kr_lantern_no_flight_2 | voice.no_flight | split | Cast Fly and you get Fleet Foot instead: fast legs. Less dignified, but it works indoors. | Practical; a small beat before "Less dignified". | Must keep: Fly comes out as Fleet Foot. "Works indoors" is true (progression 4.1) and useful on the Rind. Drops the rails, which she cannot know at S0. |
| kr_lantern_first_directive | voice.first_directive | keep | There is a glow north of this gate that is not a sunrise. Follow the heated track. | Quiet; dry on "not a sunrise"; the order plain. | Points at the glow without saying what it is; S0-safe. |
| kr_lantern_return_first | voice.return_first | rewrite | You came back. I had made no plans for the other case. | Flat; a beat after "came back"; the second sentence quieter. | Holds from S0 (no Kore, no garden). Care said as an understatement; not Hesper's "I did, somewhat". |
| kr_lantern_return_a | voice.return_a | rewrite | Back again. I kept watch while you were gone. Nothing happened, very slowly. | Dry, slow on "very slowly". | Holds from S0 on any map; no "something has grown", which needs the garden. |
| kr_lantern_return_b | voice.return_b | rewrite | Welcome back. I have been keeping your place. It was not in demand. | Courteous, then flat on "not in demand". | Holds from S0; the baseline's "spring down there" needed S3. |
| kr_lantern_return_c | voice.return_c | new | There you are. The gate and I had run out of things to say. | Light, unhurried; no smile on it. | Holds from S0: the gate is the one thing she knows at every state. |
| kr_lantern_return_fallow | voice.return_fallow | keep | Kore lies fallow. The nights are good for it. | Soft, slower; content. | S8 only (needs 121060); plain and right. |
| kr_lantern_return_fallow_b | voice.return_fallow_b | new | Back again. The lamp still comes up on time. I check, every morning. | Gentle; a beat before "I check". | S8: the lamp now has mornings (ruling 9). Care, no joke. |
| kr_lantern_leave | voice.leave | rewrite | Go and train. Nothing here spoils. Everything will still be waiting, the hostile parts included. | Plain; a beat before "the hostile parts". | Promises no trees (a party may have planted none) and names nothing above S0. |
| kr_lantern_leave_b | voice.leave_b | new | Go and rest. I will still be here, glowing at nothing in particular. | Warm under flat; slow on the last words. | Holds from S0 and for any party; her own small image of herself. |
| kr_lantern_leave_fallow | voice.leave_fallow | keep | Go. I will mind the garden. | Gentle, short. | Deliberate echo 1 of 3 ("I will mind the..."). S8 only. |
| hh_lantern_beacon_home | hesper.beacon_home | keep | This beacon answers the gate. Touch it and it sends you home, at no cost. Coming back is your spell. | Practical; dry on "your spell". | K-22 wording for Hesper; nothing of Kore. Kore's own beacon line is reworded so the two do not share a turn. |
| hh_lantern_way_home_2 | hesper.way_home_2 | new | The gate ring answers too. It opens the way home and asks nothing for it. | Plain, even. | For Hesper's gate ring on the Gate Mesa, first click (lane W to confirm the trigger). Nothing of Kore. |
| kr_lantern_enter_d01 | enter.d01 | rewrite | The Lock. A hatch this size was built for traffic. Nobody has come through it since the Silence. | Low, observational; ends plain. | S2. Drops "specimen" (she has not heard the ship yet) and says nothing of the ceiling. |
| kr_lantern_enter_d02 | enter.d02 | rewrite | Cold storage. Every drawer is labelled with a kind of creature, in my makers' hand. It is a long list. | Quiet; "my makers'" a shade lower; flat on the last sentence. | S1. Her thread starts here ("my makers" 1 of 3). No manifest content, no hint of what wakes. |
| kr_lantern_enter_d03_early | enter.d03 | new | The fins bleed the ship's warmth into the dark. Whatever keeps them has the coldest post on board. | Even; dry on "coldest post". | Before S3: no Almanac by name. S1 allows "ship". |
| kr_lantern_enter_d03 | enter.d03 | rewrite | The fins bleed the ship's warmth into the dark. Winter's Almanac is at the crown, under bare sky. | Even; plain on the objective. | S3 twin (needs 121003). Drops "So is the cold", which reused Hesper's D10 turn ("So is the lightning"). |
| kr_lantern_enter_d04 | enter.d04 | rewrite | The Glasshouse. Everything in it is grown under glass, so that nothing grows by accident. | Plain, slightly precise. | The baseline's "count the orchids" was a warning before the mantises. This adds the deck's rule: all of it was planted. |
| kr_lantern_enter_d05 | enter.d05 | keep | The Gardeners are smoking this hive today. We are not on either side. Neither side knows that. | Level; flat on the last sentence. | S3. Teaches the three-way without a tutorial. |
| kr_lantern_enter_d06 | enter.d06 | rewrite | We are inside the First Tree. Spring's Almanac is in the crown, nearer the lamp than anything else here. | Slower, a touch of wonder; ends plain. | Objective plus the crown's view (lamp at eye level). Drops "Everything between is alive", a hint before D06-1. |
| kr_lantern_enter_d08 | enter.d08 | keep | Seven silos of seed. Do not light anything in the dust loft unless you mean it. | Practical; dry on "unless you mean it". | S5. A hazard in plain sight, not an ambush; event.flour_lit calls back to it. |
| kr_lantern_enter_d09 | enter.d09 | rewrite | The cisterns under the paddies. Every drop of Lastleaf's water is held here, and let out by hand. | Even, plain. | The baseline's "keeping something wet" hinted at what is under the water (not yet). |
| kr_lantern_enter_d10 | enter.d10 | rewrite | The Rot. Whatever the ship decided not to keep comes here to be useful in another way. | Polite; the euphemism said straight. | The baseline's "Some of it disagreed" told the Cull pit before it moved. |
| kr_lantern_enter_d12 | enter.d12 | keep | We are inside the Combine. It has not run in a thousand years. Harvest's Almanac is in the cab. | Even; plain on the objective. | S5. Sets up event.engine_start without warning of it. |
| kr_lantern_enter_d13 | enter.d13 | rewrite | The far side of the sky. Both decks lie below, and the lamp up here flares on a cycle. Keep count. | Hushed at first, then practical. | No seconds (K-24). "Below" holds from the tower; the baseline's "under your feet" is only true on the gantries. |
| kr_lantern_enter_d14 | enter.d14 | rewrite | Midsummer: the calendar, the helm and the mind that tends them. It will prune you, and mean nothing by it. | Slow, hushed; no edge on the last clause. | Cut from 114 to 105. No joke: the last clause is the world's tagline said as weight. |
| kr_lantern_enter_d07 | enter.d07 | new | The Aviary. The nest at the top of the dome is still warm. Something up there has kept its fire lit. | Quiet, curious; ends plain. | S3, wave 5. Names the boss's presence (allowed), not the rebirth or the valve. |
| kr_lantern_enter_d11 | enter.d11 | new | The Byre. Brass stalls for cattle that were never meant to be milked. The first of them is in the pen. | Dry on "milked"; plain on the last sentence. | S5, wave 5. The holotype gets a plain mention; the bulls are gorgons. |
| kr_lantern_look_down | directive.look_down | keep | Signal II was never a moon. Moons do not carry their own gates. Do not look for the horizon. Look down. | The slowest of the Rind; a full stop before "Look down." | No joke (rule 3). The image of the world; lore only. |
| kr_lantern_look_down_next | directive.look_down.next | keep | There is a way in. The great dish, through the arch west of here, stands over it. | Plain, practical. | Where now, said once. |
| kr_lantern_hail | directive.hail | keep | The dish is hailing Enroth. This ship is on its way to your world, and it has not said why. | Even; "has not said why" quieter. | S2 knowledge exactly; ends plain. |
| kr_lantern_hail_next | directive.hail.next | split | The hatch under the dish is the Lock. It goes down, through the hull. | Plain. | Part 1 of 156 characters: where the main line goes. |
| kr_lantern_hail_next_2 | directive.hail.next | split | If you want the why first, the ship's manifest should be in the Cold Stacks, across the glass to the east. | Plain; "the why" light. | Part 2: the optional way. Names the manifest, not its content (S2). |
| kr_lantern_lock | directive.lock | keep | Firstleaf. It is spring here, and it has been for a thousand years. I have lit a beacon lamp on this terrace. | Slow, wonder under the even voice; plain on the beacon. | S3 begins here; first sight of Firstleaf. |
| kr_lantern_lock_next | directive.lock.next | split | The lamp over the far wall has not moved since the Silence. | Slow; weight on "since the Silence". | Part 1 of 119 characters. |
| kr_lantern_lock_next_2 | directive.lock.next | split | Three Almanacs turn its calendar. Spring's is in the great tree in the middle. | Plain, practical. | Part 2: names the Almanacs (S3) and points at the First Tree on its hill. |
| kr_lantern_manifest | directive.manifest | keep | Destination: Enroth. Bed status: cleared, assumed. Planting on arrival. | Read, not acted: each phrase separate, no colour. | Word for word (must keep; the ship cuts in). |
| kr_lantern_manifest_next | directive.manifest.next | split | It does not know the Destroyer failed. Nobody was left to tell it. | Low; a beat between the sentences. | Part 1 of 185 characters: the why. |
| kr_lantern_manifest_next_2 | directive.manifest.next | split | A nursery clears the bed before it plants. We have to set it fallow before it gets there. | Plain, firm. | Part 2. The manifest can be read at S1, before she knows the Almanacs or the sun-works, so it names neither. |
| kr_lantern_manifest_next_interrupted | directive.manifest.next_interrupted | new | As I was saying before the ship objected: it does not know the Destroyer failed. Nobody was left to tell it. | Composed; dry on "objected", then back to the weight. | Replaces part 1 after D02-3's fight; part 2 follows. The joke is on the ship, after the fact. |
| kr_lantern_winter_early | directive.winter | new | The Winter Warden is down, and I have what it kept: winter, written down. I will hold on to it. | Slow, curious; plain ending. | Before S3 (unless 121003): she holds an Almanac without the word or a count. |
| kr_lantern_winter | directive.winter | rewrite | Winter's Almanac. I have it. Somewhere ahead of us, a calendar has just lost its winter. | Even; a touch of wonder on the last clause. | S3 twin. No count. Drops "the shears on the hull have stopped", which nothing makes true. |
| kr_lantern_leaks | directive.leaks | keep | Last leak plugged. The hull is whole. The ship will not thank you. I will. | Report, then quieter on "I will." | S1; order-free ("last"). Care on real stakes. |
| kr_lantern_planted_first | directive.first_planting | keep | Planted. One day, then four fruit. I will tell you when it is ripe. There is a bed like this at every halt. | Plain, practical. | The rule, once. |
| kr_lantern_banks_first | directive.banks_first | rewrite | Last bank shut. Nothing more will be decanted on this deck. Whatever is out there now is all there will be. | Report; the last sentence slower, ends plain. | Drops Hesper's pod turn ("still your problem"). |
| kr_lantern_banks_last | directive.banks_last | keep | Last bank shut. This deck has stopped making things. I find it restful. | Flat; quietly pleased on "restful". | S5; order-free. |
| kr_lantern_glass | directive.glass | keep | The Pale Lady is dead. She was the first of her kind, and the pattern for every one since. | Quiet, respectful. | Holotype: respect, no joke. |
| kr_lantern_glass_next | directive.glass.next | keep | Her seed has a bed of its own, at the halt outside. The Apiary is across the valley, in the orchards. | Plain. | Where now. |
| kr_lantern_hive | directive.hive | rewrite | The Comb Queen is dead, the mother of every hive since. The Gardeners came to smoke her out. They are late. | Respectful first sentence; "They are late." flat. | Holotype named as one first; the dry edge is on the Gardeners, not on her. |
| kr_lantern_hive_next | directive.hive.next | keep | Her seed has its bed at the halt. The First Tree is next: the Spring Warden nests in its crown. | Plain. | Where now. |
| kr_lantern_spring | directive.spring | rewrite | Spring's Almanac. The petal storm is settling. This crown has not been quiet in a long time. | Slow, hushed; ends plain. | Respect, no joke. The baseline's "the shears on this deck have stopped" is untrue: sweeps run until fallow. |
| kr_lantern_spring_next | directive.spring.next | keep | The Season Lock in the east wall is opening. Autumn is on the other side. | Plain; a little lift on "Autumn". | S3: "autumn", not Lastleaf. |
| kr_lantern_lastleaf | directive.lastleaf | keep | Lastleaf. The same lamp, seen from behind. I have lit a beacon lamp at this halt. | Slow, then plain. | S5 begins here. |
| kr_lantern_lastleaf_next | directive.lastleaf.next | split | Harvest's Almanac is in the Combine: the machine at the end of the mown swath. | Plain. | Part 1 of 156 characters. |
| kr_lantern_lastleaf_next_2 | directive.lastleaf.next | split | The tower on this forecourt goes up to the lamp. It will not open without all three Almanacs. | Plain. | Part 2: the gate, in any order. |
| kr_lantern_terraces | directive.terraces | rewrite | The Seven-Crowned is dead: the first hydra. The copies all had fewer heads. Its seed has a bed at the halt. | Respectful; the middle sentence dry, not light. | Holotype named; "the last of these" was unclear. At most a dry edge. |
| kr_lantern_silos | directive.silos | keep | The Miller has stopped. The seed it was keeping is yours. | Plain. | Ends plain. |
| kr_lantern_rot | directive.rot | keep | Old Mould is dead, as far as that word applies. Do not breathe deeply on the way out. | Dry, unhurried. | S5. |
| kr_lantern_harvest | directive.harvest | keep | Harvest's Almanac. The Combine has stopped again, this time for good. | Even; slight weight on "for good". | No count of Almanacs. |
| kr_lantern_harvest_next | directive.harvest.next | keep | The Sun Rail tower stands in the Lock Forecourt, inside Lastleaf's gate. It opens to three Almanacs. | Plain. | Needs 121051. |
| kr_lantern_harvest_next_missing | directive.harvest.next_missing | split | The Sun Rail tower opens to three Almanacs. We still need Winter's, from the Rimeworks up on the hull. | Plain. | Part 1 of 136 characters (unless 121051). |
| kr_lantern_harvest_next_missing_2 | directive.harvest.next_missing | split | The beacon at the gate will take you up there. | Plain. | Part 2: the way back up. |
| kr_lantern_eye | directive.eye | keep | The Lamplighter is dead. The lamp is only a lamp now: it has stopped looking for you. | Slow, weighted; no edge. | No joke (rule 3). |
| kr_lantern_eye_next | directive.eye.next | keep | Midsummer is ahead: the calendar, and whatever keeps it. | Low, plain. | Weight. |
| kr_lantern_year | directive.year | split | Planting cancelled. The ship lies fallow, and your world will never know what nearly came. | The slowest line; a long pause after "fallow". | No joke. The feeling under the dryness: a world that never learns what did not arrive. |
| kr_lantern_year_2 | directive.year | split | I cannot move its lamp; the rail seized long ago. But I can turn it down. Go out and look. | Soft; a beat before "But"; the last four words gentle. | Part 2: the ending as built (ruling 9). No joke. |
| kr_lantern_thawed | directive.thawed | keep | The Thawed is dead. Something kept it alive in the ice. I can show you how to wear it. | Plain; curious on "Something". | True with or without Implants. |
| kr_lantern_white_hart | directive.white_hart | rewrite | The White Hart is dead. The herd will follow another. Its eye is a graft; it will settle in one of you. | Plain, a little cool. | Avoids repeating the Thawed's "I can show you how to wear it". True with or without Implants. |
| kr_lantern_sire | directive.sire | keep | The Sire is dead: the first gold dragon. The wood had grown into it. Wear what it left better than it did. | Quiet respect; plain on the last sentence. | Deliberate echo 2 of 3 ("better than it did"). |
| kr_lantern_old_share | directive.old_share | keep | Old Share has stopped. It ploughed the same yard for a thousand years. The yard is very well ploughed. | Deadpan, slow on "very well ploughed". | The set's one plain tautology about a machine. |
| kr_lantern_orchard | directive.orchard | keep | Fourteen trees, and you chose every one. The ship never let anything choose before. | Warm under even; ends quietly. | The count is the completion, not an order. |
| kr_lantern_catalogue | directive.catalogue | rewrite | One of each, all catalogued. I believe that makes you the first to read the whole collection. | Even, a little impressed. | Keeps the library image without a dig; Lastleaf's one dig is event.flour_lit. |
| kr_lantern_sunbird | directive.sunbird | keep | The Sunbird is out, and this time it stays out. Its seed has a bed at the Lakeside halt. | Even; small weight on "stays". | Wave 5. |
| kr_lantern_first_bull | directive.first_bull | rewrite | The First Bull is dead: the first gorgon. Its seed has a bed at the Russetwood halt. | Respectful, plain. | "The pillars did most of it" is false for a party that wins from behind. |
| kr_lantern_hatch_warden | kill.hatch_warden | keep | The Hatch Warden is down. The lift is yours. It is a long way to the bottom, and worth the ride. | Plain; a little warmth on "worth the ride". | S2; promises the view, not a surprise. |
| kr_lantern_archivist | kill.archivist | rewrite | The Archivist has stopped filing. In all that time, I doubt it misplaced a single drawer. | Plain, faintly admiring. | The baseline's "Leave the drawers shut" repeated tall_drawers in the same dungeon. |
| kr_lantern_first_griffin | kill.first_griffin | rewrite | That was the first griffin. Every griffin your world has ever known came from that one. | Quiet, respectful. | Holotype: respect. Drops the joke and a fourth "thousand years". |
| kr_lantern_islandback | kill.islandback | keep | The Islandback is still. The canister on its shell is yours. It did not need it. | Flat. | S3. |
| kr_lantern_husbandman | kill.husbandman | keep | The Husbandman has stopped tending. The helm is behind it. Let me. | Plain; "Let me." quiet. | No joke; the helm follows. |
| kr_lantern_break_first | voice.break_first | split | A leak: warm air is escaping there. See the plate on the ice shelf above it, with the blinking lamp? | Practical, pointing. | S0: no "hull". Fact first; the plate with the blinking lamp. |
| kr_lantern_break_first_2 | voice.break_first | split | Hit the shelf. It will fall in and plug the crack. | Plain instruction. | Must keep: hit the shelf. |
| kr_lantern_break_rule | voice.break_rule | split | That plate is a fault tag: whoever keeps this place hangs one on whatever it means to mend. | Plain, deliberate. | S0: "whoever keeps this place", not the Gardeners. Fact first. |
| kr_lantern_break_rule_2 | voice.break_rule | split | What wears one, breaks. Nothing else does. | Slow; two equal halves. | K-25 word for word in spirit; must keep. |
| kr_lantern_spell_wasted | voice.spell_wasted | keep | Spells slide off that one. It wants something solid: an arrow, a blade. | Plain. | Fact first. |
| kr_lantern_drop_after | voice.drop_after | rewrite | They were behind the lit frames in the ceiling all along. I will know a lit frame next time. So will you. | After the fight; level, then quieter on "So will you." | Cut from 114 to 104. The tell named after the fact; she was caught too. |
| kr_lantern_burst_after | voice.burst_after | keep | That panel wore a fault tag before it burst. Open the next one yourself, and you choose the moment. | Plain. | S1: the fault tag is known from break_rule. |
| kr_lantern_broke_first | voice.broke_first | keep | They were slow to understand what you had done. Use that. | Plain, approving. | No number (K-24). |
| kr_lantern_swim_first | voice.swim_first | keep | Deep water. You can swim it. Stay on top and it costs you nothing. | Plain. | Fact first. |
| kr_lantern_dive_first | voice.dive_first | split | There is something on the bottom. Down there your air is short, and the bar will count it for you. | Practical. | Part 1 of 157 characters: air and the bar. |
| kr_lantern_dive_first_2 | voice.dive_first | split | Bows are no use under water. Then again, nothing down there swims faster than you. | Plain; slight lift on "Then again". | Part 2: bows, and nothing outswims the party. |
| kr_lantern_valve_kill | voice.valve_kill | rewrite | The valve did that, not you, so it teaches you nothing. What they carried is still there to search. | Plain. | Keeps the rule; varies the wording against hazard_kill. |
| kr_lantern_hazard_kill | voice.hazard_kill | keep | The ship did that, not you. It teaches you nothing, but what it carried is still on it. | Plain. | S1. |
| kr_lantern_watched_kill | voice.watched_kill | rewrite | That kill was not yours, so it is no lesson to you. The body is still worth searching. | Plain. | Same rule, third wording, so the four do not sound like one form. |
| kr_lantern_other_side_kill | voice.other_side_kill | keep | Something else finished that. It is yours all the same. | Plain. | A boss: its Directive still completes. |
| kr_lantern_sweep_first | voice.sweep_first | split | That sweep prunes the stock as readily as it prunes you. Let the two of them meet. | Practical. | Fact first (rule 2); the tactic. |
| kr_lantern_sweep_first_2 | voice.sweep_first | split | It is not angry. It is tidy. | Flat; two equal sentences. | The concept's line, kept as the close. |
| kr_lantern_regard_first | voice.regard_first | keep | The lamp has found you. The bright circle burns: walk out of it. It cannot see under a roof or a windbreak. | Alert but even. | Sets S6; fact first. |
| kr_lantern_cradle_first | voice.cradle_first | split | A Cradle. Give it a seed and it will grow you a tree. | Plain. | Part 1: a seed grows a tree. |
| kr_lantern_cradle_first_2 | voice.cradle_first | split | The ship grows its stock in beds like this one. There should be seed in that canister. | Plain. | Part 2: the canister. |
| kr_lantern_planted | voice.planted | keep | Planted. One day, then four fruit. I will tell you when it is ripe. | Plain. | One day, four fruit. |
| kr_lantern_halt_first | voice.halt_first | keep | A halt. The handcar runs to any halt you have stood on. This one knows you now. | Plain. | Fact first. |
| kr_lantern_food_free | voice.food_free | rewrite | A rest out in the garden costs you no food. Everything here was planted to be eaten by something. | Fact plain, then dry. | Cut from 116 to 97, fact first. "The garden" holds on both decks without naming a second deck at S3. |
| kr_lantern_beacon_home | voice.beacon_home | rewrite | This lamp answers the gate. Touch it and it sends you home, at no cost. It will stay lit for you. | Practical; warmer on the last sentence. | Must keep: home at no cost. Ends unlike Hesper's beacon line. |
| kr_lantern_tall_drawers | voice.tall_drawers | keep | These drawers are sized for you. I would not open them. | Quiet; a beat before "I would not". | One line; nothing opens (K-6). |
| kr_lantern_night_first | voice.night_first | keep | Look up. I have turned the lamp down, and the panels have cleared. That is night. Nothing here has seen one. | Slow, wonder under the deadpan. | No joke. |
| kr_lantern_dawn_first | voice.dawn_first | keep | The lamp is coming up again, where it has always stood. Call it morning. It will be evening too, from now on. | Slow, gentle. | No joke. |
| kr_lantern_surprise_d02_1 | surprise.D02-1 | new | So that is what the index does. It does not find things. It sends for them. | After the fight; dry realisation. | S1. Surprised with the party; no lit frame (drop_after may not have been said). |
| kr_lantern_surprise_d04_2 | surprise.D04-2 | new | Overdue for weeding, it seems. The weeder was not particular about what counts as a weed. | After; flat, a beat before "was not particular". | Answers the ship's "This bed is overdue"; the joke is on the ship. |
| kr_lantern_surprise_d06_1 | surprise.D06-1 | new | The wall is looking at us. | Low, quick, plain. | Sprung, 26 characters. Explains nothing. |
| kr_lantern_surprise_d08_1 | surprise.D08-1 | new | Buried since the Silence, and it started on the second cough. Nothing my makers built ever learned to stop. | After; slow, rueful on the last sentence. | Her thread ("my makers" 2 of 3): the danger is her makers' work. |
| kr_lantern_surprise_d09_2 | surprise.D09-2 | new | A room that floods, stocks itself with serpents and keeps the drain at the far end. My makers drew that. | After; dry, then quiet. | After the wheel or the koi. "My makers" 3 of 3. |
| kr_lantern_surprise_f_2 | surprise.F-2 | new | They were in the hedge the whole time, trimming it from the inside. It explains the shape of the maze. | After; deadpan, slow on "the shape of the maze". | Surprised with the party; the joke is on the ship. |
| kr_lantern_surprise_d14 | surprise.D14 | new | The ship kept a spare of everything we have met. A nursery would. | After; low, flat; then silence. | One line after the first of D14-1 and D14-2, as asked. |
| kr_lantern_pool_drop_sprung_1 | pool.drop.sprung | new | From above. | Quick, plain. | Sprung; any drop, any map. |
| kr_lantern_pool_drop_sprung_2 | pool.drop.sprung | new | Up there. All of them. | Quick, low. | Sprung; no lit frame; fits slabs, baskets, caps and covers. |
| kr_lantern_pool_drop_sprung_3 | pool.drop.sprung | new | Not a ceiling. A shelf. | Flat, two beats. | Extra variant. Sprung, 23 characters. |
| kr_lantern_pool_drop_after_1 | pool.drop.after | new | I keep forgetting to look up. They keep reminding me. | Dry, at her own expense. | After; the joke is on herself. |
| kr_lantern_pool_drop_after_2 | pool.drop.after | new | Whoever stocked this place used every surface, the high ones first. | Even, observational. | After; the joke is on the ship. |
| kr_lantern_pool_drop_after_3 | pool.drop.after | new | That is the last of them. It is quiet up there again. | Plain, settling. | After; ends plain, so the pool breathes. |
| kr_lantern_pool_drop_after_4 | pool.drop.after | new | They waited up there a long while for that. I hope it was worth it to them. | Courteous, flat. | Extra variant. After. |
| kr_lantern_pool_drop_after_5 | pool.drop.after | new | Down they came, and down they stayed. | Plain, a little satisfied. | Extra variant. After. |
| kr_lantern_pool_burst_sprung_1 | pool.burst.sprung | new | That had someone behind it. | Quick, plain. | Sprung; fits a wall, a pane, wax or a silo. |
| kr_lantern_pool_burst_sprung_2 | pool.burst.sprung | new | It was hollow. It was not empty. | Flat, two beats. | Sprung, 32 characters. |
| kr_lantern_pool_burst_sprung_3 | pool.burst.sprung | new | Here they come, one at a time. | Quick, even. | Extra variant. Sprung; true to the burst (they file out). |
| kr_lantern_pool_burst_after_1 | pool.burst.after | new | They had stood in there for years. They came out as though they had somewhere to be. | Dry, unhurried. | After; fits any vault. |
| kr_lantern_pool_burst_after_2 | pool.burst.after | new | So that is where the extra ones are kept. | Flat realisation. | After; the joke is on the ship's storage. |
| kr_lantern_pool_burst_after_3 | pool.burst.after | new | All out. Whatever is behind the next wall, it is not them. | Plain; dry on the last clause. | Extra variant. After. |
| kr_lantern_pool_hatch_sprung_1 | pool.hatch.sprung | new | Under us. | Quick, low. | Sprung; holds at S0 (R-2). |
| kr_lantern_pool_hatch_sprung_2 | pool.hatch.sprung | new | Underfoot. | Quick. | Sprung; holds at S0. |
| kr_lantern_pool_hatch_sprung_3 | pool.hatch.sprung | new | There was room under there. | Flat. | Extra variant. Sprung; holds at S0. |
| kr_lantern_pool_hatch_after_1 | pool.hatch.after | new | Nothing was under there, I would have said. I would have been wrong. | Dry, at her own expense. | After; holds at S0. |
| kr_lantern_pool_hatch_after_2 | pool.hatch.after | new | That was everything under there, I think. The floor can go back to being a floor. | Plain; slow on the last words. | After; holds at S0. |
| kr_lantern_pool_hatch_after_3 | pool.hatch.after | new | They had been lying there, waiting for someone to stand in the right place. | Even, a little cool. | Extra variant. After; holds at S0. Lists no tell. |
| kr_lantern_pool_cells_sprung_1 | pool.cells.sprung | new | The gates are down. Here they come. | Quick, even. | Sprung; fits sluice grates and stall gates. |
| kr_lantern_pool_cells_sprung_2 | pool.cells.sprung | new | And now they are loose. | Flat. | Extra variant. Sprung. |
| kr_lantern_pool_cells_after_1 | pool.cells.after | new | Kept behind bars for ages, and not one of them had calmed down. | Dry. | After. |
| kr_lantern_pool_cells_after_2 | pool.cells.after | new | They had been watching us through the bars. Now I know what they were thinking. | Dry; a beat before "Now". | Extra variant. After. |
| kr_lantern_pool_thaw_sprung_1 | pool.thaw.sprung | new | Still alive in there. | Low, quick. | Sprung; holds at S0 (R-1). |
| kr_lantern_pool_thaw_sprung_2 | pool.thaw.sprung | new | Thawed, and in a hurry. | Quick, flat. | Extra variant. Sprung; holds at S0. |
| kr_lantern_pool_thaw_after_1 | pool.thaw.after | new | They kept very well. I had rather hoped they would not. | Dry; a beat before "I had". | After; holds at S0. |
| kr_lantern_pool_thaw_after_2 | pool.thaw.after | new | Whatever froze them did a careful job. I wish it had done a final one. | Even; dry on "final". | Extra variant. After; holds at S0. |
| kr_lantern_pool_reveal_sprung_1 | pool.reveal.sprung | new | Everything here is getting up. | Quick, low. | Sprung; fits compost, water and leaves. |
| kr_lantern_pool_reveal_sprung_2 | pool.reveal.sprung | new | It moved. All of it. | Two short beats. | Extra variant. Sprung. |
| kr_lantern_pool_reveal_after_1 | pool.reveal.after | new | Hidden in plain sight, and I looked straight at it. | Dry, at her own expense. | After. |
| kr_lantern_pool_reveal_after_2 | pool.reveal.after | new | I took that for scenery. This ship does not seem to keep any. | Dry; slow on the last clause. | Extra variant. After. |
| kr_lantern_pool_broke_after_1 | pool.broke.after | new | You let them out on your terms. They did not care for the terms. | Dry praise. | After broke_first; the party did something clever. |
| kr_lantern_pool_broke_after_2 | pool.broke.after | new | Opened early, and caught standing. That is how it should be done. | Plain approval. | After; ends plain. |
| kr_lantern_pool_broke_after_3 | pool.broke.after | new | You knocked first. They were not ready to receive visitors. | Courteous, flat. | After. |
| kr_lantern_pool_broke_after_4 | pool.broke.after | new | They never quite got started. I have no complaints. | Understated approval. | Extra variant. After. |
| kr_lantern_pool_broke_after_5 | pool.broke.after | new | That is the right way round: you surprise them. | Plain, approving. | Extra variant. After. |
| kr_lantern_event_threeway_first | event.threeway_first | new | Those machines prune whatever grows out of place, and the creatures fight back. Let them tire each other. | Even, observational; the advice plain. | S1 ("machines", not Gardeners). Teaches the tactic once, without a tutorial. |
| kr_lantern_pool_threeway_1 | pool.threeway | new | They have saved us some trouble. They did not mean to. | Flat. | Fits a kill in either direction. |
| kr_lantern_pool_threeway_2 | pool.threeway | new | Somebody else's fight. I am content to watch it. | Even. | Either direction; plain. |
| kr_lantern_pool_threeway_3 | pool.threeway | new | Both sides want us dead, and they keep getting distracted. | Dry. | Either direction. |
| kr_lantern_pool_threeway_4 | pool.threeway | new | There goes another. The ship is very bad at keeping the peace in its own garden. | Dry, unhurried. | Extra variant. S1 allows "ship"; "garden" names no place. |
| kr_lantern_pool_threeway_5 | pool.threeway | new | One fewer, and none of it our doing. I could get used to this. | Light, flat. | Extra variant. |
| kr_lantern_pool_sweep_1 | pool.sweep | new | Another sweep. Stand aside and let it do the stock first. | Plain advice. | After sweep_first; until fallow. |
| kr_lantern_pool_sweep_2 | pool.sweep | new | The shears are out again. They do not take requests. | Dry. | Until fallow. |
| kr_lantern_pool_sweep_3 | pool.sweep | new | Here comes the pruning. It has no favourites, which is the one fair thing about it. | Even; dry on "one fair thing". | Extra variant. Until fallow. |
| kr_lantern_event_decant_first | event.decant_first | new | That bank just decanted a batch. A moment ago they did not exist, and already they dislike us. | Even; dry on the last clause. | S3; after the fact. |
| kr_lantern_event_bank_first | event.bank_first | new | That bank is shut for good. Nothing more will come out of it. | Plain. | No halfway count; holds on either deck. |
| kr_lantern_event_post_first | event.post_first | new | The post is down, and its Tillers have parked. They will wait for instructions that are not coming. | Plain; the last clause quieter. | S5. A small echo of the Silence, no joke. |
| kr_lantern_event_leak_thrown | event.leak_thrown | new | That was a leak. They throw harder than they look. | Plain, a little rueful. | S0: no "hull". |
| kr_lantern_event_regard_hit | event.regard_hit | new | It caught you. Out of the circle; the lamp never stops looking. | Urgent but even. | S6, until 121061. |
| kr_lantern_pool_regard_dodged_1 | pool.regard_dodged | new | Missed. It does not seem to learn from that. | Flat. | S6; nobody in the circle. |
| kr_lantern_pool_regard_dodged_2 | pool.regard_dodged | new | A very bright patch of empty ground. Keep moving. | Deadpan, then plain. | S6. |
| kr_lantern_pool_regard_dodged_3 | pool.regard_dodged | new | Another miss. I would not mention it to the lamp; it might try harder. | Dry, low. | Extra variant. S6. The joke is on the lamp. |
| kr_lantern_event_flour_lit | event.flour_lit | new | I did say only if you meant it. I will assume you meant it. | Flat; a beat before "I will assume". | Calls back enter.d08. Lastleaf's one dig at the party's habits. |
| kr_lantern_event_spore | event.spore | new | Spores. The Rot's own stock breathes them happily. You will not. | Plain; "You will not." flat. | Teaches that the sacs hurt the party, not the fungus. |
| kr_lantern_event_mill_sweep | event.mill_sweep | new | The sweep has right of way in here. It always has. | Dry. | The Mill room's own row (boss room rule). |
| kr_lantern_event_drum | event.drum | new | The drum is turning again. It does not know grain from us. | Even. | D12 after the engine starts. |
| kr_lantern_event_flare | event.flare | new | That is the flare. Shade under a shutter, and cross between them in the dark. | Practical, quick. | No seconds. Says nothing of the Regard's aiming (S6 may not be set). |
| kr_lantern_event_coolant | event.coolant | new | That coolant is not water, whatever it looks like. Stay out of the channels. | Plain. | S1. |
| kr_lantern_event_honey_wade | event.honey_wade | new | Honey to the knee. It slows us and not the bees, which must be the point of it. | Dry. | True: honey slows the party only (environment.md). |
| kr_lantern_event_mist | event.mist | new | The mist is for the plants. The mantises have found another use for it. | Even, a little wary. | Says nothing of the baskets (D04-1). |
| kr_lantern_event_breath_out | event.breath_out | new | Up. Whatever is down there will keep. | Quick, firm; the second sentence dry. | After "You are drowning!"; short enough to land in time. |
| kr_lantern_event_honey_tap | event.honey_tap | new | Strong honey: harder blows and slower feet until you rest. I would not drink it before a long walk. | Practical; dry on the advice. | The tap's effect (+Might, +Endurance, -Speed until rest). |
| kr_lantern_event_sap_tap | event.sap_tap | new | Sap of the First Tree. Your magic is full again. The Tree will not miss a cupful. | Even. | Taps are in Heartwood and at the Tree's foot. |
| kr_lantern_event_dew_basin | event.dew_basin | new | Dew off the sky panels. It clears poison, sickness and weakness, once a day. | Plain. | Holds at every basin on both decks. |
| kr_lantern_event_windfall_drunk | event.windfall_drunk | new | That pile had fermented. I cannot drink, and for once I do not envy you. | Dry, at her own expense. | S5. |
| kr_lantern_event_smoker | event.smoker | new | Smoke. The bees forget why they were angry, for a little while. Use it. | Plain. | No seconds. |
| kr_lantern_event_handcar | event.handcar | new | We have arrived, and I did not have to push. I approve of this railway. | Light, flat. | S3. |
| kr_lantern_ripe_a | voice.ripe_a | new | Fruit is ready. It will wait for you; it has nothing better to do. | Plain, then dry. | Fits one tree or several; ripe_one or ripe_many follows as text. |
| kr_lantern_ripe_b | voice.ripe_b | new | Something of yours is ripe. I keep an eye on it for you. | Warm, plain. | Fits one or many. |
| kr_lantern_event_fruit_first | event.fruit_first | new | That will not wear off. It is the first thing here grown for your benefit. | Quiet, pleased. | S3. |
| kr_lantern_event_fruit_full | event.fruit_full | new | Ten of one kind is the limit. Past it the fruit is only fruit. | Plain; dry on the last clause. | The rule, fact first. |
| kr_lantern_event_tree_bare | event.tree_bare | new | It has given all it had. It will stand there now and do nothing, which it has earned. | Gentle. | The tree stays (cradles.md). |
| kr_lantern_event_type_planted | event.type_planted | new | The type seed is in its bed. The first of its kind grows again, and each of you may eat from it once. | Quiet respect. | Type bed rule: every member once. |
| kr_lantern_event_seed_first | event.seed_first | new | That one was carrying a seed. Keep it; something here will want to grow it. | Plain. | S1: no Cradle yet. |
| kr_lantern_event_griffin_tube | event.griffin_tube | new | The middle tube is cracking. By itself. | Quick, low. | Sprung, 39 characters. |
| kr_lantern_event_thawed_wakes | event.thawed_wakes | new | It is coming out of the wall. | Quick, plain. | Sprung, 29 characters. |
| kr_lantern_event_shelves | event.shelves | new | It is rearranging the room. | Flat. | Sprung, 27 characters; the boss room's own row. |
| kr_lantern_event_engine_start | event.engine_start | new | It runs. It actually runs. | Low; the second sentence slower. | Sprung, 26 characters. |
| kr_lantern_event_island | event.island | new | That is not an island. | Quick, flat. | Sprung, 22 characters. |
| kr_lantern_event_rebirth | event.rebirth | new | It rose again. Something in this dome must be meant to put fires out; it is a garden, after all. | Even; thinking aloud. | After the first rising, as lane C asks; never before. |
| kr_lantern_event_death_wake_1 | event.death_wake | new | You are back on your feet. I would rather not watch that again. | Quiet, plain. | Holds at S0. Cut if lane W cannot tell a death. |
| kr_lantern_event_death_wake_2 | event.death_wake | new | Awake again. Something here mended you. Best not to ask what. | Low, dry. | Holds at S0. |
| kr_lantern_event_manifest_skipped | event.manifest_skipped | new | This door carries the ship's orders: Enroth, planting on arrival. A nursery clears its bed before it plants. | Slow, plain; no colour. | Unless 121004: the short reason, read off the door, so she learns it here. Works whether the door opens or refuses. |
| kr_lantern_event_fallow_first | event.fallow_first | new | Summer. This deck has never had one, and it seems to know exactly what to do. | Wonder under the deadpan. | S8, Firstleaf. |
| kr_lantern_event_fallow_last | event.fallow_last | new | Snow, on the stubble. It does not settle yet. Give it a winter or two. | Soft. | S8, Lastleaf; true to the engine (no snow cover). |
| kr_lantern_event_gardeners_neutral | event.gardeners_neutral | new | It walked past us. We are not on its list any more. | Flat, faintly relieved. | S8. |
| kr_lantern_twin_known_1 | twin.known | new | There is a glow north of this gate. After Hesper I assumed fire; it is not fire. Follow the heated track. | Quiet; dry on "it is not fire". | Twin of voice.first_directive (needs 120000), S0. The first of the two twins allowed. |
| kr_lantern_twin_known_2 | twin.known | new | Last bank shut. Nothing more will be decanted on this deck. On Hesper we had to burn the pods. | Report; the last sentence quieter. | Twin of directive.banks_first: needs 120000 and fires with banks_first, so its state is S3, not the seeded S0. Remembers Hesper without reusing its turn. |
| kr_lantern_place_limb | place.limb | new | From here it makes a convincing moon. It is the ship's own air, frozen onto the hull. | Quiet, plain. | Needs 121001; canon (the frozen air). |
| kr_lantern_place_glass | place.glass | new | The valley is still under our feet. I have not got used to it. I do not intend to. | Soft. | Any later state. |
| kr_lantern_place_lift | place.lift | new | Frost above, moss below. We are going down into something warm. | Plain, a little hopeful. | S2. |
| kr_lantern_place_tree | place.tree | new | The First Tree. Everything on this deck was planted to be near it. | Plain. | S3. |
| kr_lantern_place_fall | place.fall | new | Snow, in spring. A panel is broken up there, and a little of the outside is getting in. | Plain. | S3. |
| kr_lantern_place_season_lock | place.season_lock | new | Between seasons. Spring behind us, autumn ahead, and the lamp over both. | Hushed. | S3: "autumn", not Lastleaf. |
| kr_lantern_place_swath | place.swath | new | One mown strip through all that grain, and the Combine at the end of it. It stopped mid-row. | Plain. | S5. |
| kr_lantern_place_midden | place.midden | new | The Midden. It smells, I am told. I have no way to check, and I am grateful. | Dry, at her own expense. | S5. |
| kr_ship_specimen | ship.D01-1 | rewrite | Specimen out of its bed. | Calm, clerical. | The baseline is 32 characters (limit 30). Also the standing line. |
| kr_ship_reader | ship.D02-3 | keep | Unscheduled reader. | Calm, clerical. | Lane C's line. |
| kr_ship_overdue | ship.D04-2 | keep | This bed is overdue. | Calm. | Lane C's line. |
| kr_ship_clearing | ship.D06-3 | keep | Clearing. | Calm. | Lane C's line. |
| kr_ship_start | ship.D12-3 | keep | Unscheduled start. | Calm. | Lane C's line. |
| kr_ship_d03_1 | ship.D03-1 | new | Web removal in progress. | Calm. | The Pruners rise into the weavers' webs. |
| kr_ship_d08_1 | ship.D08-1 | new | Tillage resumed. | Calm. | The buried Tiller starts. |
| kr_ship_d12_1 | ship.D12-1 | new | Harvest crew deployed. | Calm. | The hoppers open. |
| kr_ship_d13_1 | ship.D13-1 | new | Mirrors to station. | Calm. | Heliostats lowered. |
| kr_ship_d13_2 | ship.D13-2 | new | Glasses up for the flare. | Calm. | Burning Glasses lifted on a flare. |
| kr_ship_d14_3 | ship.D14-3 | new | Turning the soil. | Calm. | The Deep Tiller wakes. |
| kr_ship_f_2 | ship.F-2 | new | Hedge maintenance: resuming. | Calm. | The triggers file's sample, kept because it is right. |
| kr_ship_l_1 | ship.L-1 | new | Field bays open. Harrowing. | Calm. | The Harrow Tillers drive up. |
| kr_ship_sweep_a | ship.sweep_a | new | Pruning sweep: commencing. | Calm. | A sweep starts. |
| kr_ship_sweep_b | ship.sweep_b | new | Thinning the beds. | Calm. | A sweep starts. |
| kr_ship_decant | ship.decant | new | Batch decanted. | Calm. | A bank decants in sight. |
| kr_ship_season_lock | ship.season_lock | new | Season Lock open. | Calm. | The Lock opens. |
| kr_ship_lift | ship.lift | new | Descent to the beds. | Calm. | D01's lift starts. |
| kr_ship_flare | ship.flare | new | Lamp flare: scheduled. | Calm. | D13's first flare. |
| kr_ship_helm | ship.helm | new | Helm: awaiting instructions. | Calm. | The Lantern takes the helm; her "Planting cancelled" answers it. |

## Text-only lines

Only those I would change. The Cradle boxes stay as they are.

| Where | Now | New | Why |
| --- | --- | --- | --- |
| `lantern.home.text` (the way-home box) | The gate is open the way you came. Leave Kore? Your trees will keep growing. | The gate is open the way you came. Go home? What you leave here will keep. | The gate ring works from S0, so the box names Kore before Look Down. It also promises trees to a party that has planted none (the fault the brief found in `voice.leave`). |
| Topic 51002 title | Ship status | Status | The followers panel shows the title from S0, before the party has seen a ship. |
| `topic_text.status_tending` before 121001 | Kore: tending. Course set for Enroth. ... | New `status_unnamed`: Unknown. Ice, a gate, and a glow to the north. | At S0 the live text names Kore and Enroth. Lane W shows this text until 121001. A matching `Course unknown.` until 121002 would keep Enroth back until the Hail. |
| Directive `leaks`: name and text | Seal the Hull: plug all eight leaks on the Rind by breaking the ice shelf over each. | Seal the Leaks: plug all eight leaks on the Rind by breaking the ice shelf over each. | The Directive opens with the first leak, at S0, where "hull" is not yet allowed. Her completion line says "hull" at S1, which is fine. |
| Hint for `catalogue` | Every kind of stock on the three maps counts once. Ask me which are missing. | Every kind of stock the ship grows counts once, wherever you meet it. Ask me which are missing. | "Maps" is game talk, and kills in the dungeons count too (`families: all`). |
| Ship `standing` (follows `kr_ship_specimen`) | This specimen is out of its bed. | Specimen out of its bed. | The ship's limit is 30 characters; the baseline is 32. |

Unchanged and right as they are: the greeting, the topics' texts off Kore, `grafts_none`, `grafts`, `status_fallow`, `signal_unseen`, `signal_seen`, the other 26 hints, `ripe_one`, `ripe_many` (they now follow `voice.ripe_a` or `ripe_b`, which name no place or count), `leak_plugged` and `sun_rail_shut`.

## Set notes

**Joke shapes** (G = in the game, then by stage; C&G = the comings and goings, which play anywhere). No shape is used more than twice in a stage or a pool, or more than four times in the game:

| Shape | Lines | G |
| --- | --- | --- |
| Her machine limits | leave_b (C&G); handcar (Firstleaf); windfall_drunk, place.midden (Lastleaf) | 4 |
| Her own oversight | drop_after (Rind); pool.drop.after_1, pool.hatch.after_1, pool.reveal.after_1 | 4 |
| Short deadpan tag | enter.d02 (Rind); enter.d05, hive (Firstleaf); event.spore (Lastleaf) | 4 |
| Understatement of hardship | enter.d03_early (Rind); sap_tap (Firstleaf); enter.d11 (Lastleaf); leave (C&G) | 4 |
| The ship's paperwork and lists | manifest_next_interrupted (Rind); surprise.D04-2 (Firstleaf); gardeners_neutral (sun-works); pool.threeway_4 | 4 |
| Indifferent machine | ripe_a (Firstleaf); mill_sweep, drum (Lastleaf); pool.sweep_2 | 4 |
| Dry advice, "I would not" | tall_drawers (Rind); honey_tap (Firstleaf); enter.d08 (Lastleaf); pool.regard_dodged_3 | 4 |
| Tautology | fruit_full (Firstleaf); old_share (Lastleaf); pool.hatch.after_2 | 3 |
| Deadpan description of the alarming | shelves (Rind); pool.hatch.sprung_3, pool.regard_dodged_2 | 3 |
| The misreading, corrected | first_directive, or twin.known_1 for a Hesper party (Rind); island (Firstleaf); pool.drop.sprung_3 | 3 |
| The ship's purpose, reframed | surprise.D02-1 (Rind); surprise.F-2, event.mist (Firstleaf) | 3 |
| Deduction ("a nursery would") | honey_wade, rebirth (Firstleaf); surprise.D14 (sun-works) | 3 |
| Her makers' design | surprise.D08-1, surprise.D09-2 (Lastleaf) | 2 |
| Courtesy irony | pool.drop.after_4, pool.broke.after_3 | 2 |
| The ship's storage | pool.drop.after_2, pool.burst.after_2 | 2 |
| Faint praise | no_flight_2 (Rind); pool.broke.after_4 | 2 |
| Unease | arrival_known, twin.known_1 (Rind) | 2 |
| Modesty, idleness | arrival_new (Rind); return_c (C&G) | 2 |
| Paradox | return_a (C&G); pool.burst.sprung_2 | 2 |
| Once each | leaks (the ship against her), banks_last (her preference), flour_lit (the stage's one dig, a callback), decant_first, enter.d10 (euphemism), rot (qualifier), breath_out, terraces, islandback, sunbird, sweep_first_2, halt_first, return_b, tree_bare, and one in each other pool slot (thaw.after_1 and _2, cells.after_1 and _2, burst.after_1 and _3, reveal.after_2, broke.after_1 and _5, threeway_1, _3 and _5, sweep_3, regard_dodged_1) | 1 |

**Digs at the party's habits:** one, `event.flour_lit` (Lastleaf). The Rind, Firstleaf and the sun-works have none, and `catalogue` was reworded so that it is not a second.

**No joke at all:** look_down, the manifest's reading, eye, eye_next, year (both parts), husbandman, night_first, dawn_first, enter.d14. The holotypes (glass, hive, terraces, first_bull, first_griffin, sire, sunbird) keep respect, with at most one dry clause (hive's "They are late.", terraces' "fewer heads", sunbird's "stays out").

**Story lines that end plain** (well over a third): web.first_open, enter.d01, d03 (both), d06, d07, d09, d12, d13, d14; look_down and next; hail and both parts of next; lock and both parts of next; the manifest, all three of its follow-ups and next_interrupted's second half; winter (both); planted_first; banks_first; glass and next; hive_next; spring and next; lastleaf and both parts of next; silos; harvest, next and both parts of next_missing; eye and next; year (both); thawed, white_hart, sire, first_bull, first_griffin, hatch_warden, archivist, husbandman; surprise.D06-1; manifest_skipped; return_fallow and _b; ripe_b; twin.known_2.

**Echoes of Hesper:** two of the three allowed: leave_fallow ("I will mind the garden") and sire ("better than it did"). "Still your problem" is gone from banks_first. Kore's beacon line ends differently from Hesper's, and enter.d03 no longer reuses "So is the lightning".

**"My makers": 3** (enter.d02, surprise.D08-1, surprise.D09-2). Two more are free, and none is needed.

**Repeated words to watch:**

- "thousand years": lock, enter.d12, old_share (3). first_griffin and archivist dropped theirs.
- "the Silence": enter.d01, lock_next, surprise.D08-1. All are far apart, and each is the plain fact.
- "has stopped": silos, old_share, archivist, husbandman, harvest ("stopped again"), banks_last, eye. All are baseline keeps about machines and too many for one set. If the voters want fewer, silos is the easiest to change ("The Miller is down. The seed it was keeping is yours.").
- "Something" at the start of a sentence: no_flight, thawed, other_side_kill, ripe_b, rebirth, death_wake_2. This is her habit of not naming what she cannot see; it should not grow.
- "I would...": tall_drawers, honey_tap, regard_dodged_3, death_wake_1.
- "Its seed has a bed at the ... halt": glass_next, hive_next, terraces, sunbird, first_bull. A deliberate formula: it teaches where type seeds go.
- "Last bank shut": banks_first, banks_last, twin.known_2. twin.known_2 replaces banks_first, and the two decks are far apart.
- "all along" (drop_after) and "the whole time" (surprise.F-2): one each.
- "waiting" (leave, pool.hatch.after_3): two. The pools were reworded to avoid more.

**Rows the brief asked about:** `voice.no_flight`, `break_first` and `break_rule` hold at S0. `enter.d03` and `directive.winter` each have an early twin with no Almanac. `voice.return_first` and `return_b` hold from S0, so no `needs` is needed. `voice.leave` promises no trees. `directive.banks_first` is rewritten. All sixteen over-long lines are handled: thirteen split, and enter.d14, drop_after and food_free cut to one clip. `event.manifest_skipped`: she reads the reason off the tower's door, so she does not need S4 to say it. The line holds whether the door opens or refuses. The two `twin.known` rows go to `voice.first_directive` (S0) and `directive.banks_first` (S3). The second Hesper way-home clip is written for Hesper's gate ring, pending lane W's naming of its trigger.

## Least sure

| Clip | Draft | Alternative |
| --- | --- | --- |
| kr_lantern_manifest_next_2 | A nursery clears the bed before it plants. We have to set it fallow before it gets there. | A nursery clears the bed before it plants. We turn its calendar before it arrives: three Almanacs, then the sun-works. (Use this if the voters rule that the manifest itself teaches the Almanacs, even when it is read at S1.) |
| kr_lantern_event_manifest_skipped | This door carries the ship's orders: Enroth, planting on arrival. A nursery clears its bed before it plants. | The ship is bound for Enroth, to plant. A nursery clears its bed first. That is what we are here to stop. (Use this if lane W puts no reading on the door.) |
| kr_lantern_leave_b | Go and rest. I will still be here, glowing at nothing in particular. | Go home and sleep. It is the one thing I cannot do for you. |
| kr_lantern_enter_d11 | The Byre. Brass stalls for cattle that were never meant to be milked. The first of them is in the pen. | The Byre. Every bull in these stalls is a copy. The first of them is in the pen. |
| kr_lantern_surprise_d14 | The ship kept a spare of everything we have met. A nursery would. | A spare of everything. The ship never planned to lose. |
