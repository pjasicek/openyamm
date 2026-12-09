# Kore's environment: hazards, wells and things to use

Lane W of the Kore baseline, 2026-12-04. Everything in Kore's maps that acts on the party and is not a monster:
what it does, with numbers, where it is, and how it is built. The numbers are in `environment.yml`; the tables below
"Rules for every factor" are written from it by `tools/build_docs.py`. Edit the YAML or
`tools/heads/environment_head.md`, never this file.

## How Kore's environment is built

Hesper is the model, and Hesper's hazards are almost all map Lua: a timer that ticks once a second, asks where the
party is, and calls `evt.DamagePlayer` (`assets_dev/worlds/hesper/events/common/hesper_common.lua`,
`hesper_crown.lua`). Only lava, drowning and falls are engine rules. Kore follows the same pattern, so nearly every
row below is data and Lua.

What was checked in the engine, and what it changes in the concept:

| The concept says | The engine | The baseline |
| --- | --- | --- |
| Honey "slows anyone who steps in it" | A shallow liquid's `wade_speed` slows the party on indoor faces only, and only the party | Honey slows in the Apiary (indoors). There is no honey outdoors |
| Honey taps leave the party "slowed while it lasts" | Scripts cannot change the party's speed and there is no slowed condition | The tap takes 20 Speed until rest instead |
| Sap taps make "spell points come back faster" | No such buff | The tap fills the party's spell points once a day |
| Dew basins "refill each morning that the lamp gives" | The calendar clock runs under the held sky (K-2) | Basins refill at the calendar's midnight and say how many hours are left |
| "A fire spell lights" the flour dust | A script cannot learn what kind of damage a spell did | Six spark lamps: breaking one with anything lights the dust |
| Leaks "throw the party" | `evt.Jump` and `evt.PushParty` exist | As the concept |
| Ice shelves, sensor posts and hung hives break outdoors | The engine's outdoor destructibles load on no ordinary map today (`breakables.md`); ruling K-15 puts that work before slice 2 | The decks' structures become outdoor destructibles; hung hives, seed pods, sensor posts and decanting banks stay monster rows. The Rind is an indoor map, so its ice shelves and icicles are ordinary destructibles |
| The Regard "shares Hesper's storm strike circles" | Hesper's strikes are a Lua loop with a world effect as the warning; there is no ground decal | The Regard is that loop with its own numbers |
| Wheels and the drum hurt | Movers deal no damage | The hurt is a zone poll beside the mover |
| The Lilymere and the Sluice | Deep outdoor water drowns (a tenth of max HP a second) | All of Kore's outdoor water is shallow |
| Water in dungeons | Indoor water volumes are swum and dived in, with 15 s of breath | Three places to dive, the Sunken Terraces first (`breakables.md`, K-13) |

Numbers start from Hesper's and are scaled by where the hazard sits on Kore's curve: the Rind is Kore's first map
(Kreegfall's first half), Lastleaf is its Vharakesh. The last column of each table names the Hesper number used.
Lane C owns the monsters' side of every three-way effect and the MAW pass.

## Rules for every factor

- **Timer.** Lua timers tick once a real second at the fastest (30 game seconds, game/events/ScriptedEventTimer.cpp:17). A hazard polls the party's position with evt.GetPartyPosition: there are no zone-enter events and step events do not fire on floating decks.
- **Party near.** On the two decks every timer or trigger that asks where the party is goes through lane C's one helper, Kore.partyNear(point, radius) (ruling K-30), never through evt.GetPartyPosition directly. So the Regard, the halts' lighting, the canisters and the decks' ambushes fire for any player's party in co-op, and the co-op fix is made once, in the helper. Indoor maps use floor plates.
- **Telegraph.** Every hazard that can hit for more than 40 warns for at least 2 s with a sound and something seen (evt.SpawnWorldEffect, evt.Beam, evt.SetLight or mist).
- **Daily.** A daily well refills at midnight of the game clock (evt.CurrentGameMinutes() // 1440), as Hesper's fonts. Its dry text states the hours left, since Kore's sky does not show the time (K-2).
- **No stack.** An until-rest drink is refused while the member still has it (a per-member day mark, as Hesper.drinkFont).
- **Save.** What must outlive a map refill is a QBit, in lane S's numbers: plugged leaks 121401 to 121408, stopped lanes 121411 to 121416, shut banks 121151 to 121172, lit halts 121131 to 121144, the Regard ended 121061, the year turned 121060. The rest are map variables and come back with the map.
- **Monsters.** What a hazard does to monsters is lane C's (combat/abilities.md section 7). The Regard and a spore sac hit monsters at the party's roll; the flour blast at four times it; leaks, coolant, the Cold room, the flare, the sweep, the drum and the belts do nothing to them. A hazard's kill pays no experience and leaves the loot.
- **Falls.** The engine's rule: a fall of more than 512 costs distance x (max HP / 10) / 256, so 1,024 costs 40 % of max HP (game/party/Party.cpp:3470). Every deck, bough and gantry has a parapet and unseen walls; the Skylight's glass has no drop.

## Hazards

16 kinds, 69 placed.

| What | Where | Count | What it does | How it is built | State | Derived from |
| --- | --- | --- | --- | --- | --- | --- |
| Hull leaks | The arrival map kr_rind.blv, eight: one beside the heated track, two on the Skylight court's rim, one in the Antenna Field, two in the Drift, one at the Rimeworks' foot, one in the Spill's canyon | 8 | A crack vents warm air: every 6 s a blast 2 s long. A party within 320 is thrown 640 away and 250 up (no fall damage) and takes 20 to 40 Water. Snow falls back round it. Plug it for good by breaking the ice shelf that hangs over it. | 1 s Lua poll; evt.Jump for the throw (it works indoors: game/indoor/IndoorWorldRuntime.cpp:16699); a mist volume and a snow puff for the plume. The ice shelf is an indoor destructible now (150 hit points, breakables.yml R00) that hangs over its leak from the ridge, fin or mast beside it, its underside 512 over the crack; broken, it falls into the crack, and its `on_destroyed` sets the leak's QBit, 121401 to 121408. Eight plugged complete lane S's Seal the Hull. Lane C's Ice Shelf rows are no longer needed | map Lua + exists | Hesper's geysers (every 10 s, 2 s warning, 60 to 120 Fire within 288), at a third of the damage because the Rind is the first map |
| The Regard | Lastleaf only: the Gold Fields and the Fallow, until the Lamplighter dies (QBit 121061). Never under a windbreak row, a halt's canopy, the Combine, within 1,024 of a wall, or within four cells of a marked hunt's lair | 1 | Every 25 to 40 s a circle 512 in radius brightens where the party stands. Three seconds later the lamp sterilises it: 120 to 240 Light to members inside, half beyond 256. Monsters in the circle take the same roll (Heliostats are immune to Light). A party that keeps moving is never hit: it runs 2,304 in the warning. | Hesper's storm strike loop (hesper_crown.lua), with every 'is a party in the fields, in shade, in the circle' test made through Kore.partyNear(point, radius), so each party in co-op is regarded on its own: evt.SpawnWorldEffect for the circle, evt.Beam from the lamp's bearing, a rising tone, evt.DamagePlayer, an event missile for monsters. The shade is a list of discs in the map's Lua | map Lua | Hesper's lightning (every 20 to 45 s, 2 s warning, 150 to 300 Air within 320): larger and slower, a fifth weaker, and aimed at the party every time |
| Tiller lanes | Lastleaf: six lanes 3 cells wide across the Gold Fields, each with one sensor post (outdoor.yml p1 to p6) | 6 | Two Tillers to a lane cross in straight lines through anything. Break a lane's sensor post and its two Tillers park for good. | The Tiller's behaviour and damage are lane C's. The post is lane C's row Sensor Post 1 to 6 (200 health, body 50 x 360); its death sets the lane's QBit, 121411 to 121416 | lane C + prop (lane C row) | lane C |
| Coolant | D03: two channels in the Coolant gallery, a moat round the Pump hall's column | 3 | Standing in it costs 15 Water every 2 s. | Liquid faces (a water kind tinted cyan with a glow map) and a 2 s position poll | map Lua | Hesper's dungeon ichor (10 Fire every 2 s) and tar (12 Body) |
| The Cold room | D03, the optional room | 1 | 12 Water every 2 s while inside. A chest at the far wall, 1,536 away: there and back is 4 s at a run, two ticks. | 2 s position poll | map Lua | as coolant |
| Honey | D05: three channels in the Honey hall, a ring round the Royal cell | 4 | The party wades at half speed. No damage. | A world liquid: kind tar, amber, depth shallow, wade_speed 0.5 (game/tables/LiquidTable.cpp:190). It slows the party only, not monsters, and only on indoor faces | exists | the engine's own key |
| Spray mist | D04, the Palm house | 1 | Every 60 s the pipes hiss for 2 s, then mist stands to the knee for 20 s. It does no damage; lane C's mantises move and hide in it. | atmosphere.yml mist (one layer, thinning over 96) and evt.SetMist(1, 4) / evt.SetMist(0, 4) from a timer event. It scales all the map's mist together, so the Glasshouse has mist nowhere else | exists | devdocs/MIST.md |
| Flour dust | D08, the Dust loft | 1 | Flour hangs in the air. Six spark lamps hang from the roof. Break one and the room burns once: 80 to 160 Fire to every party member in the loft and four times that roll to every monster in it (lane C). Then the air is clear until the map refills. The party chooses when, or never. | The lamps are decoration destructibles with on_destroyed; the haze is a mist volume lifted by evt.SetMist(0); the monsters' share is lane C's event missile. The concept's trigger, any fire spell, cannot be read by a script: a lamp can be hit by any blow, arrow or spell | exists + map Lua | Hesper's meteor (250 to 500 Fire) at a third: it hits the whole party at once and the party sets it off |
| Spore sacs | D10: twelve in the Spore hall, four in the Second warm cellar | 16 | A sac bursts when hit: 30 to 60 Body within 384 to party and monsters, and Poisoned to members within 256. Sacs within 512 burst half a second later. The Rot's own stock and every Gardener are immune to Body (lane C): here a sac is a danger to the party, not a weapon. | Decoration destructibles; on_destroyed runs the burst and evt.DamageDestructible on the neighbours | exists + map Lua | Hesper's bloat burst (30 to 90 Body) |
| Mycelium veils | D10, the Mycelium veils: five rows of three | 15 | A veil 640 wide blocks the way and the view until it is cut (40 hit points). | Destructible panels, translucent | exists | devdocs/INDOOR_DESTRUCTIBLES.md |
| The lamp's flare | D13: the Rail gantries and the Lamp approach | 1 | A cycle of 20 s: 14 s dark, 3 s of rising glow, 3 s of flare. In the flare every member outside a shutter's shadow takes 40 Light a second. Seven shutters: five on the gantries 1,152 apart, two in the boss room. From shutter to shutter is 1.5 s at a run. It does nothing to monsters. It is the only flare in D13 (the Lamplighter has none of its own) and it stops for good when the Lamplighter dies (QBit 121061). | evt.SetLight ramps for the glow, a 1 s poll against the shadow boxes, evt.DamagePlayer | map Lua | three seconds in the open is 120: the Regard's lower number, which this lamp also throws |
| The threshing drum and the belts | D12, once the Harvest Warden starts the engine | 2 | Touching the turning drum costs 60 to 100 Physical a second and throws the party 256 back. A running belt carries the party 192 a second toward the drum. Before the engine starts both are still. | The drum is a spinning mover (Studio work W-6); movers deal no damage, so the hurt is a 1 s zone poll with evt.DamagePlayer and evt.PushParty. Belts: a scrolling texture and evt.PushParty | Studio work + map Lua | Hesper's lava (a tenth of max HP a second) is harsher; this is a fixed number so that it stays a nuisance at high level |
| The mill sweep | D08, the Mill room | 1 | A four-arm sweep turns once in 12 s. An arm that passes through a member costs 50 to 90 Physical and pushes it 384 along. It passes over the Miller. A brake lever in each of two opposite corner bays stalls it for 20 s; a lever resets in 45 s. | As the drum: a spinning mover with `bodies: push` that an event can stop and start (W-6), and a zone poll by the arm's angle | Studio work + map Lua | as the drum |
| Running out of breath | Wherever the party dives: the Thawed's pool on the arrival map, the Lily tank of D04, the cisterns of D09 (breakables.yml `water`) | 8 | With the eye under water the party has 15 s of breath. After that every member loses a sixth of its maximum hit points every 2 s. Breath is whole again at once in air. No dive Kore asks for is longer than 5 s. | The engine's water volumes (game/indoor/IndoorPartyRuntime.cpp:1026). Nothing to script | exists | the engine's own rule, first used in MM9's Verhoffin Ruins. The first pass's 'nobody swims' is withdrawn (K-13) |
| Rising water | D09, the Root siphon (ambush D09-2) | 1 | Water rises 448 in 12 s when the party is at the siphon's low point, with 3 s of warning. Both doors stay open and 576 of air stays under the ceiling. A wheel at the high end drains it. | A water volume whose surface follows a door mover: the engine has it, Studio's `water` cannot write it yet (ENGINE_WORK.md W-7) | Studio work | Verhoffin's trap rises 415 in 16 s |
| Being slowed outside honey | nowhere in this lane | 0 | The concept slowed the party at honey taps and in the Mister's spray. The engine has no way to slow the party except indoor wading. The tap takes Speed instead (below). If lane C wants the Mister to slow, that is engine work W-5. | - | engine work (only if lane C asks) | game/party/Party.cpp:4030: movement is rules x spell x talent, with no event share |

## Taps, basins and windfall

4 kinds, 25 placed.

| What | Where | Count | What it does | How it is built | State | Derived from |
| --- | --- | --- | --- | --- | --- | --- |
| Honey tap | D05 Wax works; Firstleaf: one at each of the Apiary's three spires; Lastleaf: the Byre's yard | 5 | The active member drinks: +30 Might, +30 Endurance and -20 Speed until rest. Once a game day for each member. | evt.AddStatUntilRest three times and a per-member day mark, as Hesper's Fury font. The marks are player bits 13091 to 13095, one a tap (lane S reserves 13091 to 13099) | map Lua | Hesper's Fury (+40 to three stats, -40 to two, until rest, daily for a member). The concept's 'slowed while it lasts' is the Speed loss |
| Sap tap | D06 Root gallery and Sap cistern; Firstleaf: the First Tree's foot beside Heartwood's door | 3 | Fills the whole party's spell points. Once a game day for each tap. | AddValue(CurrentSpellPoints) for each member and a day mark | map Lua | Hesper's Ember font (full HP and SP, party, daily), without the hit points. The concept's 'spell points come back faster' has no engine buff |
| Dew basin | Firstleaf: Arrival Terrace, Tree halt, Lakeside halt, the Parterre's middle. Lastleaf: Terraces halt | 5 | Cures Poisoned, Diseased and Weak for the whole party. Once a game day for each basin. | SubtractValue for each condition and a day mark | map Lua | Hesper's Ember font cures Weak. The concept refilled a basin 'each morning the lamp gives', which is once before the ending: changed to the calendar's midnight |
| Windfall | Lastleaf: twelve piles under the Russetwood's trees and in the Byre's orchard | 12 | A click feeds the active member: 50 hit points back. One pile in five is fermented and also makes the member Drunk. A pile is back at midnight. It is a heal, not food: a rest on either deck costs no food (lane S). | A decoration with two states (evt.SetSprite), AddValue(CurrentHealth), SetValue(Drunk) | map Lua | small on purpose: a flavour heal, a twentieth of a party's pool at this level |

## Other things to click, break and shoot down

15 kinds, 631 placed.

| What | Where | Count | What it does | How it is built | State |
| --- | --- | --- | --- | --- | --- |
| Monorail handcars | Seven halts on each deck (outdoor.yml) | 14 | A halt is lit for good when the party first comes within 768 of its platform (QBits 121131 to 121144). A click on its handcar lists the deck's other lit halts. Choosing one moves the party there at once and costs 10 game minutes. | A 1 s timer that asks Kore.partyNear(the platform's middle, 768) for the lighting; evt.AskChoiceWithAnswerSteps and evt.MoveToMap with no map name, as Xeen's mirrors (xeen_common.lua). Six other halts are one more than the box's five rows: lane S's S-3 | map Lua |
| Canisters | The arrival map: fourteen in the Drift, loot canisters 6 and 7 cased in ice (150 hit points; 6 holds the Clover seed), one more on the Limb overlook and one sunk in the Thawed's pool. Firstleaf: one in an ice block at the Fall, one on the Islandback's shell, and the seed canister beside the Terrace halt's Cradle | 19 | A canister opens when the party comes within 640. Eight in the Drift hold loot, six hold stock that has waited a thousand years. Loot canisters 2, 4, 6 and 8, counted from the west, each hold one of lane S's seeds. The Terrace's seed canister is a plain chest with an Ironwood nut and a Quickpod. | A decoration with a lid clip (evt.PlayDecorationClip); indoors a ring of floor plates with a `step` event, outdoors a 1 s timer that asks Kore.partyNear(the canister, 640); `show_actors` or a chest event | map Lua |
| Specimen tubes | D02: twelve in the Tube gallery, one in the Thaw bay | 13 | Break the glass (40 hit points): loot in six, the specimen in five, nothing in one. The Thaw bay's cracks by itself. | Decoration destructibles with on_destroyed | exists |
| Things to shoot down | Hung hives: eight in the Blossom Orchards, four over the dance floor of D05. Icicles: six in D01's Pressure hall, six on D03's Vane stair, six over the Thawed's pocket on the arrival map. Seed pods: eight in the Russetwood | 38 | Hive: four pollinators that attack whatever is nearest, and 20 to 40 Physical to anything within 256 under it. Icicle: 40 to 80 Physical within 192; on the Thawed and on a Hatch Warden turret it does more (lane C). Seed pod: a Sower's pod burst and one Snap Pod rooted under it for 45 s. They hang within bow shot and out of sword reach: hives 512 over the ground, pods 448, icicles 640. | Indoors (four hives, eighteen icicles, the arrival map's included): decoration destructibles, 60 and 40 hit points; the fall on monsters is an event missile. Outdoors (eight hives, eight pods): lane C's rows Hung Hive and Hung Seed Pod, which stay rows by ruling K-15. Lane C's outdoor Icicle row is no longer needed. A map refill brings them back | exists (indoors), prop (lane C row) (outdoors) |
| Valves, levers and wheels | D07 sprinkler valve; D08 two gate levers and two brake levers; D09 three cistern valves and four braziers; D12 the start lever; D13 four mirror hand wheels; D14 four pedestals and the two ring halls' case levers (lane C's exhibits) | 23 | Each is one click with one result, stated on the status bar. None has a wrong position. | Click events driving wiring.yml doors, lifts, movers and map variables | exists |
| Smokers | D05, the dance floor | 3 | Light one: the room's pollinators are not hostile for 30 s. Each smoker works again after 120 s. There is none in the Royal cell. | A click event and a timer; lane C's group bit (evt.SetMonGroupBit) | map Lua |
| What bosses hang on | D02 four index lamps (400), D03 four couplings (600), D04 four orchid banks (400), D05 six wall cells (500), D06 four cable anchors (500), D11 four pillars (600; the Bull's charge breaks one, and so can the party), D12 six starter coils (300), D14 six bloom nodes (900) | 38 | The room's rule, in lane C's bosses.md; the hit points are lane C's asks. Lane W gives each its place in dungeons.yml. A destructible takes every kind of damage alike and does not come back until the map refills. | Destructible platforms, panels and decorations, each with the fault tag. A monster cannot break one: the Bull's charge breaks a pillar through evt.DestroyDestructible in its script | exists + lane C |
| Old Mould's carpet spots | D10, the Glowcap cathedral: eight marked spots 1,024 apart | 8 | Places, not things. Lane C's Mould Carpet rows grow on them, burn and grow back. | Named points in the room for lane C's script (self:summonAt). The first pass listed eight destructible floor regions: withdrawn, because the carpet must regrow and resist blades | lane C |
| Dead Tiller hulks | Lastleaf, the Tiller Yard: eight in the bays round Old Share's floor | 8 | Solid, 512 by 768 and 448 tall. Cover from a charge; a charge that ends against one leaves Old Share stuck (lane C). | Decoration models with their own collision. Nothing breaks them | exists |
| The gate ring and the beacon lamps | The Rind: the gate ring on the Dock's pad. Firstleaf: a lamp beside the lift door. Lastleaf: a lamp beside the Lock halt | 3 | A click opens lane S's way-home box. A lamp is lit when the party first reaches its deck; the gate ring always works. Each is also a Web of Worlds arrival point (outdoor.yml `arrivals`). | Click events and lane S's choice box | lane S |
| Monster rows that stay rows | Both decks: six sensor posts, eight hung hives, eight hung seed pods and twenty-two decanting banks | 44 | Ruling K-15: these stay stationary monster rows with their own hit points; lane C keeps them out of MAW's map completion and safe from map-wide spells by row data. Posts and banks set a QBit and stay gone; hives and pods come back with the map. All carry the fault tag. | Lane C's rows and RegisterMonsterKilledHook | prop (lane C row) |
| The decks' breakable structures | Firstleaf 38 (hedge panels, glasshouse panes, a pier, an ice block, wax caps); Lastleaf 23 (silo walls, fence panels, crust plates, logs, fuel cells, a hatch) | 61 | Outdoor destructibles to the indoor contract: hit points, a title, an event when broken, saved with the map (ENGINE_WORK.md W-9, done before slice 2 by ruling K-15). No deck is released with a monster row standing in for one. | A `destructible` on the sketch's structure, once W-9 is in | engine work |
| Everything else that breaks | Every map: breakables.md | 339 | 339 things placed on seventeen maps, every one carrying the fault tag (K-25): short cuts, secrets, fight tools and ambush triggers. Nothing without a tag breaks. This file keeps only those with a rule of their own. | breakables.yml | exists |
| The tall drawers | D02 | 1 | A click answers 'Sealed.' at once (K-6). One line from the Lantern on entering. | A click event | exists |
| Cradles | One beside each of the fourteen halts (beds 1 to 14), and a type bed at five of them: the Glasshouse, Apiary and Lakeside halts on Firstleaf, the Terraces and Russetwood halts on Lastleaf (outdoor.yml) | 19 | Lane S's rules (systems/cradles.md). The Lakeside and Russetwood type beds stand sealed until the Aviary and the Byre are built (K-5). | lane S | lane S |

## Things that look like hazards and are not

| What | Where | What it does |
| --- | --- | --- |
| Scan bars | D01 Decon vestibule | Light and the ship's voice. No damage. |
| Leachate pools | Lastleaf, the Midden | Dark glossy pools. Nothing. |
| The Fall's snow | Firstleaf | A column of falling snow and frost grass. Nothing. |
| Petals and leaves | both decks | Weather to look at. Hesper's ash has no effect either. |
| River and lake | both decks | Shallow: the party wades at full speed. Nothing drowns outdoors, and nothing is dived in: outdoor maps take no water volumes. |
| The Rind's cold | the arrival map | None as a map-wide hazard. The danger off the track is lane C's Rime Walkers under the ice blisters (breakables.yml R-2). |

## The numbers side by side

| Hazard | Damage a hit | Warning | Area | Kind |
| --- | --- | --- | --- | --- |
| Hull leaks | 20 to 40 | 1 s | radius 320 | Water |
| The Regard | 120 to 240 | 3 s | radius 512 | Light |
| Coolant | 15 every 2 s | the hazard is in plain view | the place itself | Water |
| The Cold room | 12 every 2 s | the hazard is in plain view | the place itself | Water |
| Flour dust | 80 to 160 | the hazard is in plain view | the place itself | Fire |
| Spore sacs | 30 to 60 | the hazard is in plain view | radius 384 | Body |
| The lamp's flare | 40 a second | 3 s | the place itself | Light |
| The threshing drum and the belts | 60 to 100 a second | the hazard is in plain view | the place itself | Physical |
| The mill sweep | 50 to 90 | the hazard is in plain view | the place itself | Physical |
| Running out of breath | a sixth of max HP every 2 s | the hazard is in plain view | the place itself | Water |

