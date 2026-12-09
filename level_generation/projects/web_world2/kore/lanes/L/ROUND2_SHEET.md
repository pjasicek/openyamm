# Round 2 sheet: every clip, its facts and the three drafts

Made by `tools/make_sheet.py` from `script.yml` and `draft_A/B/C.md`. Facts are script.yml's: class, limit, the earliest state the line can fire in, its QBits, the wave of its first map, what it must keep. "Baseline" is the words script.yml holds today (the baseline's, or lane W's interim words). Each draft's full row (with its reasons) and its set notes, text-only changes and least-sure lines are in the draft files.

## hh_lantern_wake
`web.first_open` (S; once; state -; wave 1; not yet: Any world's name, any count of worlds. At most 6.0 s. Recorded in hh_vo, booked under lane L)

- Baseline: Gate network online, what is left of it. Not every thread is dead.
- A (keep): Gate network online, what is left of it. Not every thread is dead.  _[Slow, distant; a pause after "online,".]_
- B (keep): Gate network online, what is left of it. Not every thread is dead.  _[Slow, distant; a pause after "online," and before "Not every".]_
- C (keep): Gate network online, what is left of it. Not every thread is dead.  _[Slow, distant; a pause after "online," and before "Not every".]_

## kr_lantern_arrival_new + kr_lantern_arrival_new_2
`voice.arrival_new` (S; once; state S0; unless 120000; wave 1; must keep: Who she is; what a Directive is)

- Baseline: Lantern online. I am an Ancient seeker; your gate woke me. I will set you Directives here: simple things, paid the moment they are done. Ask me for them at any time. / (empty)
- A (split): Lantern online. I am an Ancient seeker. Your gate woke me, and I do not yet know where it has brought us. / I set Directives: simple tasks, paid the moment they are done. Ask me at any time. I have nowhere else to be.  _[Even, unhurried; a beat before "and I do not".]_
- B (split): Lantern online. I am an Ancient seeker; the gate woke me as you came through. Where we are, I cannot yet say. / I will set you Directives here: simple things, paid the moment they are done. Ask me for them at any time.  _[Even, unhurried; a beat before "Where we are"; honest, not worried.]_
- C (split): Lantern online. I am an Ancient seeker; your gate woke me. I will not pretend I was busy. / Here I set Directives: one task, one condition, paid the moment it is met. Ask me for them at any time.  _[Polite, even; a beat before "I will not pretend"; flat ending.]_

## kr_lantern_arrival_known
`voice.arrival_known` (S; once; state S0; needs 120000; wave 1)

- Baseline: Lantern online. This is not Hesper. Nothing here is on fire. I am not sure what to make of that.
- A (keep): Lantern online. This is not Hesper. Nothing here is on fire. I am not sure what to make of that.  _[Polite and level; a beat before "I am not sure".]_
- B (rewrite): Lantern online. It is you. Nothing here is on fire, and after Hesper I am not sure what to make of that.  _["It is you" a shade warmer; the rest level and dry.]_
- C (keep): Lantern online. This is not Hesper. Nothing here is on fire. I am not sure what to make of that.  _[Even; a beat before "I am not sure"; the last words quieter.]_

## kr_lantern_no_flight + kr_lantern_no_flight_2
`voice.no_flight` (T; once; state S0; wave 1; must keep: Nothing flies; Fly comes out as Fleet Foot; not yet: S0: neither "ship" nor "deck" (PLAN.md 10.17: lane L rewords, lane W corrects the baseline))

- Baseline: One thing before you try it: nothing of yours flies here. Whatever holds this place holds everything down to the ground it stands on. Your flight will come out as Fleet Foot: fast legs. For the long hauls there are rails. / (empty)
- A (split): One thing before you try it: nothing of yours flies here. Something holds everything down to the ice. / Your Fly spell will come out as Fleet Foot instead: fast legs, and no wings.  _[Practical; "Something" slightly slower.]_
- B (rewrite): Nothing of yours will fly here; something holds us to the ice. Fly comes out as Fleet Foot: fast legs. / (cut)  _[Matter-of-fact; no smile.]_
- C (split): Before you try it: nothing of yours will fly here. Something keeps every foot on the ice. / Cast Fly and you get Fleet Foot instead: fast legs. Less dignified, but it works indoors.  _[Matter-of-fact; slight weight on "Something".]_

## kr_lantern_first_directive
`voice.first_directive` (S; once; state S0; wave 1; not yet: What the glow is)

- Baseline: There is a glow north of this gate that is not a sunrise. Follow the heated track.
- A (keep): There is a glow north of this gate that is not a sunrise. Follow the heated track.  _[Low, curious; a beat after "sunrise".]_
- B (keep): There is a glow north of this gate that is not a sunrise. Follow the heated track.  _[Plain; a small lift on "not a sunrise".]_
- C (keep): There is a glow north of this gate that is not a sunrise. Follow the heated track.  _[Quiet; dry on "not a sunrise"; the order plain.]_

## kr_lantern_return_first
`voice.return_first` (S; once; state S0; wave 1; not yet: Must hold from S0, or carry `needs` (the baseline's "gardening" needs S1))

- Baseline: Kore again. It kept gardening while you were away.
- A (rewrite): You came back. I had not been certain you would.  _[Quiet, plain; no smile.]_
- B (rewrite): You came back. In my experience, that is not usual.  _[Flat; the second sentence quieter.]_
- C (rewrite): You came back. I had made no plans for the other case.  _[Flat; a beat after "came back"; the second sentence quieter.]_

## kr_lantern_return_a
`voice.return_a` (S; in_turn; state S0; until 121060; wave 1; not yet: Must hold from S0)

- Baseline: You are back. Something has grown. Something always has.
- A (rewrite): You are back. I have been here the whole time, thinking mostly about ice.  _[Dry, slow on "mostly".]_
- B (rewrite): You are back. The ice kept your place.  _[Level, brief.]_
- C (rewrite): Back again. I kept watch while you were gone. Nothing happened, very slowly.  _[Dry, slow on "very slowly".]_

## kr_lantern_return_b
`voice.return_b` (S; in_turn; state S0; until 121060; wave 1; not yet: Must hold from S0, or carry `needs` (the baseline's "spring down there" needs S3))

- Baseline: Back under the ice. It is still spring down there. It is always still spring.
- A (rewrite): Through the gate again. Let us see what has moved since.  _[Brisk, curious.]_
- B (rewrite): Welcome back. I counted the stars while you were gone. There are still a great many.  _[Dry; a beat before "There are still".]_
- C (rewrite): Welcome back. I have been keeping your place. It was not in demand.  _[Courteous, then flat on "not in demand".]_

## kr_lantern_return_c
`voice.return_c` (S; in_turn; state S0; until 121060; wave 1; not yet: Must hold from S0)

- A (new): Here again. We were in the middle of something.  _[Matter-of-fact, companionable.]_
- B (new): Back, and all of you standing. I always check.  _[Brisk, then softer on "I always check".]_
- C (new): There you are. The gate and I had run out of things to say.  _[Light, unhurried; no smile on it.]_

## kr_lantern_return_fallow
`voice.return_fallow` (S; in_turn; state S8; needs 121060; wave 4)

- Baseline: Kore lies fallow. The nights are good for it.
- A (keep): Kore lies fallow. The nights are good for it.  _[Soft, slower.]_
- B (keep): Kore lies fallow. The nights are good for it.  _[Soft, pleased.]_
- C (keep): Kore lies fallow. The nights are good for it.  _[Soft, slower; content.]_

## kr_lantern_return_fallow_b
`voice.return_fallow_b` (S; in_turn; state S8; needs 121060; wave 4)

- A (new): You are back. The garden is asleep, and nobody is coming to wake it.  _[Gentle; a beat before "and nobody".]_
- B (new): You came back again. I am beginning to expect it.  _[Warm under the flatness.]_
- C (new): Back again. The lamp still comes up on time. I check, every morning.  _[Gentle; a beat before "I check".]_

## kr_lantern_leave
`voice.leave` (S; in_turn; state S0; until 121060; wave 1; not yet: Must hold for a party with no tree planted)

- Baseline: Go home and train. The trees will keep growing without you.
- A (rewrite): Go, then. It will all still be here when you come back, and so will I.  _[Plain, warm under it.]_
- B (rewrite): Go home and sleep in a bed. One of us should.  _[Plain; a beat before "One of us".]_
- C (rewrite): Go and train. Nothing here spoils. Everything will still be waiting, the hostile parts included.  _[Plain; a beat before "the hostile parts".]_

## kr_lantern_leave_b
`voice.leave_b` (S; in_turn; state S0; until 121060; wave 1; not yet: Must hold for a party with no tree planted)

- A (new): Off you go. Come back stronger, if you can.  _[Brisk, kind.]_
- B (new): Go and get stronger. I will be at the gate when you want me.  _[Plain, kind.]_
- C (new): Go and rest. I will still be here, glowing at nothing in particular.  _[Warm under flat; slow on the last words.]_

## kr_lantern_leave_fallow
`voice.leave_fallow` (S; in_turn; state S8; needs 121060; wave 4)

- Baseline: Go. I will mind the garden.
- A (keep): Go. I will mind the garden.  _[Gentle, short.]_
- B (keep): Go. I will mind the garden.  _[Gentle, short.]_
- C (keep): Go. I will mind the garden.  _[Gentle, short.]_

## hh_lantern_beacon_home
`hesper.beacon_home` (T; once; state -; wave 1; must keep: It sends the party home at no cost; not yet: Hesper: nothing of Kore)

- Baseline: This beacon answers the gate. Touch it and it sends you home, at no cost. Coming back is your spell.
- A (keep): This beacon answers the gate. Touch it and it sends you home, at no cost. Coming back is your spell.  _[Practical; a beat before "Coming back".]_
- B (keep): This beacon answers the gate. Touch it and it sends you home, at no cost. Coming back is your spell.  _[Practical; "your spell" dry.]_
- C (keep): This beacon answers the gate. Touch it and it sends you home, at no cost. Coming back is your spell.  _[Practical; dry on "your spell".]_

## hh_lantern_way_home_2
`hesper.way_home_2` (T; once; state -; wave 1; not yet: Hesper: nothing of Kore)

- A (new): The gate ring does the same: home, and nothing to pay. Hesper charges for everything else.  _[Practical, then dry on "charges".]_
- B (new): The gate ring will send you home from the mesa, at no cost. Coming back to the hive is your own idea.  _[Plain, then dry on "your own idea".]_
- C (new): The gate ring answers too. It opens the way home and asks nothing for it.  _[Plain, even.]_

## kr_lantern_enter_d01
`enter.d01` (S; once; state S2; wave 1; not yet: What the ship will call the party, unless she has heard it; nothing about the ceiling)

- Baseline: The Lock. It will scan you and call you a specimen. It is not wrong, from where it stands.
- A (rewrite): The Lock, and the only way down. Whatever guards it has had a long time to practise.  _[Even; dry on "practise".]_
- B (rewrite): The Lock. Every ship checks who comes aboard. I doubt we are on its list.  _[Low; "I doubt" deadpan.]_
- C (rewrite): The Lock. A hatch this size was built for traffic. Nobody has come through it since the Silence.  _[Low, observational; ends plain.]_

## kr_lantern_enter_d02
`enter.d02` (S; once; state S1; wave 1; not yet: The manifest's content)

- Baseline: The seed vault. The first of every kind is in here. Some of it is still in a temper.
- A (keep): The seed vault. The first of every kind is in here. Some of it is still in a temper.  _[Hushed, then flat.]_
- B (keep): The seed vault. The first of every kind is in here. Some of it is still in a temper.  _[Hushed, then dry.]_
- C (rewrite): Cold storage. Every drawer is labelled with a kind of creature, in my makers' hand. It is a long list.  _[Quiet; "my makers'" a shade lower; flat on the last sentence.]_

## kr_lantern_enter_d03_early
`enter.d03` (S; once; state S1; unless 121003; wave 2; not yet: Before S3: no Almanac by name (the baseline line, on the s3 twin, names it))

- A (new): The fins shed the ship's heat. Whatever tends them works at the top, where it is coldest.  _[Even, looking up.]_
- B (new): The fins shed the ship's heat. Something tends them from the crown. I would like to know what.  _[Even; curious at the end.]_
- C (new): The fins bleed the ship's warmth into the dark. Whatever keeps them has the coldest post on board.  _[Even; dry on "coldest post".]_

## kr_lantern_enter_d03
`enter.d03` (S; once; state S3; needs 121003; wave 2)

- Baseline: The fins shed the ship's heat. Winter's Almanac is at the crown. So is the cold.
- A (rewrite): The fins shed the ship's heat. Winter's Almanac is at the top, where it is coldest.  _[Even; plain ending.]_
- B (rewrite): The fins shed the ship's heat. Winter's Almanac is at the crown, with whatever keeps the winter.  _[Even; a touch slower on "keeps the winter".]_
- C (rewrite): The fins bleed the ship's warmth into the dark. Winter's Almanac is at the crown, under bare sky.  _[Even; plain on the objective.]_

## kr_lantern_enter_d04
`enter.d04` (S; once; state S3; wave 1; not yet: The Pale Lady as "first of her kind" (said at her death))

- Baseline: A propagation house. Count the orchids on the way in, and again on the way out.
- A (rewrite): A propagation house. Warm, wet and kept just so. Everything in here was grown on purpose.  _[Observational; slower on "on purpose".]_
- B (rewrite): The Glasshouse. Every pane polished and every bed weeded. Something here has standards.  _[Admiring, then a shade wary.]_
- C (rewrite): The Glasshouse. Everything in it is grown under glass, so that nothing grows by accident.  _[Plain, slightly precise.]_

## kr_lantern_enter_d05
`enter.d05` (S; once; state S3; wave 2)

- Baseline: The Gardeners are smoking this hive today. We are not on either side. Neither side knows that.
- A (keep): The Gardeners are smoking this hive today. We are not on either side. Neither side knows that.  _[Level; a beat before "Neither".]_
- B (keep): The Gardeners are smoking this hive today. We are not on either side. Neither side knows that.  _[Light; "Neither side knows that" flat.]_
- C (keep): The Gardeners are smoking this hive today. We are not on either side. Neither side knows that.  _[Level; flat on the last sentence.]_

## kr_lantern_enter_d06
`enter.d06` (S; once; state S3; wave 2)

- Baseline: We are inside the First Tree. Spring's Almanac is at the top. Everything between is alive.
- A (rewrite): The First Tree, from the inside. Spring's Almanac is in the crown. It is a long climb.  _[Quiet awe, then plain.]_
- B (keep): We are inside the First Tree. Spring's Almanac is at the top. Everything between is alive.  _[Quiet awe.]_
- C (rewrite): We are inside the First Tree. Spring's Almanac is in the crown, nearer the lamp than anything else here.  _[Slower, a touch of wonder; ends plain.]_

## kr_lantern_enter_d08
`enter.d08` (S; once; state S5; wave 3; not yet: What is under the seed)

- Baseline: Seven silos of seed. Do not light anything in the dust loft unless you mean it.
- A (keep): Seven silos of seed. Do not light anything in the dust loft unless you mean it.  _[Practical; dry on "unless you mean it".]_
- B (keep): Seven silos of seed. Do not light anything in the dust loft unless you mean it.  _[Practical; dry on "unless you mean it".]_
- C (keep): Seven silos of seed. Do not light anything in the dust loft unless you mean it.  _[Practical; dry on "unless you mean it".]_

## kr_lantern_enter_d09
`enter.d09` (S; once; state S5; wave 3; not yet: What is under the water)

- Baseline: The cisterns under the paddies. Each valve drains a hall. Each hall has been keeping something wet.
- A (rewrite): The cisterns under the paddies. Each valve drains a hall. The water has been still a very long time.  _[Low, unhurried.]_
- B (keep): The cisterns under the paddies. Each valve drains a hall. Each hall has been keeping something wet.  _[Even; slow on "keeping something wet".]_
- C (rewrite): The cisterns under the paddies. Every drop of Lastleaf's water is held here, and let out by hand.  _[Even, plain.]_

## kr_lantern_enter_d10
`enter.d10` (S; once; state S5; wave 3)

- Baseline: Everything the ship rejected was composted here. Some of it disagreed.
- A (rewrite): Everything the ship rejected was composted here. I have some sympathy for it.  _[Flat; the last sentence quieter.]_
- B (keep): Everything the ship rejected was composted here. Some of it disagreed.  _[Flat.]_
- C (rewrite): The Rot. Whatever the ship decided not to keep comes here to be useful in another way.  _[Polite; the euphemism said straight.]_

## kr_lantern_enter_d12
`enter.d12` (S; once; state S5; wave 3)

- Baseline: We are inside the Combine. It has not run in a thousand years. Harvest's Almanac is in the cab.
- A (rewrite): The Combine. It last ran before the Silence. Harvest's Almanac is up in the driver's cab.  _[Even, plain.]_
- B (rewrite): We are inside the Combine. It has stood idle since its last harvest. Harvest's Almanac is in the cab.  _[Even, plain.]_
- C (keep): We are inside the Combine. It has not run in a thousand years. Harvest's Almanac is in the cab.  _[Even; plain on the objective.]_

## kr_lantern_enter_d13
`enter.d13` (S; once; state S5; wave 4; not yet: No seconds (the flare cycle))

- Baseline: The far side of the sky. Both decks are under your feet. The lamp flares on a cycle: count it.
- A (keep): The far side of the sky. Both decks are under your feet. The lamp flares on a cycle: count it.  _[Slow on the first sentence, then practical.]_
- B (keep): The far side of the sky. Both decks are under your feet. The lamp flares on a cycle: count it.  _[Wonder, then practical.]_
- C (rewrite): The far side of the sky. Both decks lie below, and the lamp up here flares on a cycle. Keep count.  _[Hushed at first, then practical.]_

## kr_lantern_enter_d14
`enter.d14` (S; once; state S7; wave 4; not yet: No joke)

- Baseline: Midsummer. The calendar, the helm, and the mind that tends them. It will try to prune you. It means nothing by it.
- A (rewrite): Midsummer: the calendar, the helm, and the mind that tends them. This is where the planting is ordered.  _[Slow, grave; no lift at the end.]_
- B (rewrite): Midsummer. The mind that tends this ship is here. It will try to prune you, as it has pruned everything.  _[Slow, hushed; no irony in the voice.]_
- C (rewrite): Midsummer: the calendar, the helm and the mind that tends them. It will prune you, and mean nothing by it.  _[Slow, hushed; no edge on the last clause.]_

## kr_lantern_enter_d07
`enter.d07` (S; once; state S3; wave 5)

- A (new): An aviary. The ship lets these fly and keeps you on your feet. It has favourites, it seems.  _[Dry; a beat before "It has favourites".]_
- B (new): The Aviary. The glass is scorched all the way up. Whatever nests in this dome is careless with fire.  _[Observational; the last clause understated.]_
- C (new): The Aviary. The nest at the top of the dome is still warm. Something up there has kept its fire lit.  _[Quiet, curious; ends plain.]_

## kr_lantern_enter_d11
`enter.d11` (S; once; state S5; wave 5)

- A (new): A byre. The brass gate is bent outward, which is the wrong way for a gate to give.  _[Observational, quietly ominous.]_
- B (new): The Byre. The gate is bent outward. The pens were built strong, and something in here tested them.  _[Low, even.]_
- C (new): The Byre. Brass stalls for cattle that were never meant to be milked. The first of them is in the pen.  _[Dry on "milked"; plain on the last sentence.]_

## kr_lantern_look_down
`directive.look_down` (S; once; state S1; wave 1; not yet: Weight. The image of the world. No joke)

- Baseline: Signal II was never a moon. Moons do not carry their own gates. Do not look for the horizon. Look down.
- A (keep): Signal II was never a moon. Moons do not carry their own gates. Do not look for the horizon. Look down.  _[The slowest of the Rind; full stops as pauses.]_
- B (keep): Signal II was never a moon. Moons do not carry their own gates. Do not look for the horizon. Look down.  _[Slow, weighted; "Look down." alone.]_
- C (keep): Signal II was never a moon. Moons do not carry their own gates. Do not look for the horizon. Look down.  _[The slowest of the Rind; a full stop before "Look down."]_

## kr_lantern_look_down_next
`directive.look_down.next` (S; once; state S1; wave 1)

- Baseline: There is a way in. The great dish, through the arch west of here, stands over it.
- A (keep): There is a way in. The great dish, through the arch west of here, stands over it.  _[Plain, practical.]_
- B (keep): There is a way in. The great dish, through the arch west of here, stands over it.  _[Practical.]_
- C (keep): There is a way in. The great dish, through the arch west of here, stands over it.  _[Plain, practical.]_

## kr_lantern_hail
`directive.hail` (S; once; state S2; wave 1)

- Baseline: The dish is hailing Enroth. This ship is on its way to your world, and it has not said why.
- A (keep): The dish is hailing Enroth. This ship is on its way to your world, and it has not said why.  _[Even; weight on "your world".]_
- B (rewrite): The dish is hailing Enroth. This ship is on its way to your world, and it is calling ahead.  _[Grave; "calling ahead" flat.]_
- C (keep): The dish is hailing Enroth. This ship is on its way to your world, and it has not said why.  _[Even; "has not said why" quieter.]_

## kr_lantern_hail_next + kr_lantern_hail_next_2
`directive.hail.next` (S; once; state S2; wave 1; not yet: `next` is 156 characters today)

- Baseline: The hatch under the dish is the Lock. It goes down. The ship's manifest will be in the Cold Stacks, across the glass to the east, if you want the why first. / (empty)
- A (split): The hatch under the dish is the Lock. It goes down. / If you want the why first, the ship's manifest should be in the Cold Stacks, east across the glass.  _[Practical.]_
- B (split): The hatch under the dish is the Lock. It goes down, into the ship. / If you want the why first, the manifest will be in the Cold Stacks, east across the glass.  _[Practical.]_
- C (split): The hatch under the dish is the Lock. It goes down, through the hull. / If you want the why first, the ship's manifest should be in the Cold Stacks, across the glass to the east.  _[Plain.]_

## kr_lantern_lock
`directive.lock` (S; once; state S3; wave 1; not yet: First sight of Firstleaf)

- Baseline: Firstleaf. It is spring here, and it has been for a thousand years. I have lit a beacon lamp on this terrace.
- A (keep): Firstleaf. It is spring here, and it has been for a thousand years. I have lit a beacon lamp on this terrace.  _[Slow, wonder held down; then plain.]_
- B (keep): Firstleaf. It is spring here, and it has been for a thousand years. I have lit a beacon lamp on this terrace.  _[Wonder, slow.]_
- C (keep): Firstleaf. It is spring here, and it has been for a thousand years. I have lit a beacon lamp on this terrace.  _[Slow, wonder under the even voice; plain on the beacon.]_

## kr_lantern_lock_next + kr_lantern_lock_next_2
`directive.lock.next` (S; once; state S3; wave 1; not yet: Names the Almanacs (S3 starts here))

- Baseline: The lamp over the far wall has not moved since the Silence. Three Almanacs turn its calendar. Spring's is in that tree. / (empty)
- A (split): The lamp over the far wall has not moved since the Silence. / Three Almanacs turn its calendar. Spring's is in that tree.  _[Quiet.]_
- B (rewrite): The lamp has not moved since the Silence. Three Almanacs turn its calendar. Spring's is in that tree. / (cut)  _[Even; a beat after "Silence".]_
- C (split): The lamp over the far wall has not moved since the Silence. / Three Almanacs turn its calendar. Spring's is in the great tree in the middle.  _[Slow; weight on "since the Silence".]_

## kr_lantern_manifest
`directive.manifest` (S; once; state S4; wave 1; must keep: The reading stays word for word (the ship cuts in))

- Baseline: Destination: Enroth. Bed status: cleared, assumed. Planting on arrival.
- A (keep): Destination: Enroth. Bed status: cleared, assumed. Planting on arrival.  _[Read aloud, flat as a label; no comment in the voice.]_
- B (keep): Destination: Enroth. Bed status: cleared, assumed. Planting on arrival.  _[Reading voice, flat, no colour.]_
- C (keep): Destination: Enroth. Bed status: cleared, assumed. Planting on arrival.  _[Read, not acted: each phrase separate, no colour.]_

## kr_lantern_manifest_next + kr_lantern_manifest_next_2
`directive.manifest.next` (S; once; state S4; wave 1)

- Baseline: It does not know the Destroyer failed. Nobody was left to tell it. A nursery clears the bed before it plants. We turn its calendar before it arrives: three Almanacs, then the sun-works. / (empty)
- A (split): It does not know the Destroyer failed. Nobody was left to tell it. A nursery clears the bed before it plants. / So we turn its calendar before it arrives: three Almanacs, then the sun-works. My makers were thorough.  _[Slow; a beat before "A nursery".]_
- B (split): It does not know the Destroyer failed. Nobody was left to tell it. / A nursery clears the bed before it plants. The bed is your world. We stop it before it arrives.  _[Low, slow.]_
- C (split): It does not know the Destroyer failed. Nobody was left to tell it. / A nursery clears the bed before it plants. We have to set it fallow before it gets there.  _[Low; a beat between the sentences.]_

## kr_lantern_manifest_next_interrupted
`directive.manifest.next_interrupted` (S; once; state S4; wave 1; not yet: When ambush D02-3 interrupted: this twin owns the interruption, then next part 2 follows)

- A (new): As I was saying. Nobody told it the Destroyer failed. A nursery clears the bed before it plants.  _[Composed; "As I was saying" unbothered.]_
- B (new): As I was saying. It does not know the Destroyer failed. Nobody was left to tell it.  _[Dry on "As I was saying", then the weight returns.]_
- C (new): As I was saying before the ship objected: it does not know the Destroyer failed. Nobody was left to tell it.  _[Composed; dry on "objected", then back to the weight.]_

## kr_lantern_winter_early
`directive.winter` (S; once; state S1; unless 121003; wave 2; not yet: Before S3: no Almanac by name, no count of Almanacs)

- A (new): It kept something of the ship's: a season, written down. I have it. Up here, the shears have gone quiet.  _[Curious, then plain.]_
- B (new): The Winter Warden is down. It kept something of the ship's, and I have it. I do not know yet what it is for.  _[Even; curious.]_
- C (new): The Winter Warden is down, and I have what it kept: winter, written down. I will hold on to it.  _[Slow, curious; plain ending.]_

## kr_lantern_winter
`directive.winter` (S; once; state S3; needs 121003; wave 2; not yet: No count of Almanacs)

- Baseline: Winter's Almanac. I have it. The shears on the hull have stopped.
- A (rewrite): Winter's Almanac. I have it. Up on the hull, the shears have gone quiet.  _[Satisfied, understated.]_
- B (keep): Winter's Almanac. I have it. The shears on the hull have stopped.  _[Satisfied, understated.]_
- C (rewrite): Winter's Almanac. I have it. Somewhere ahead of us, a calendar has just lost its winter.  _[Even; a touch of wonder on the last clause.]_

## kr_lantern_leaks
`directive.leaks` (S; once; state S1; wave 1)

- Baseline: Last leak plugged. The hull is whole. The ship will not thank you. I will.
- A (keep): Last leak plugged. The hull is whole. The ship will not thank you. I will.  _[Report; "I will." small and sincere.]_
- B (keep): Last leak plugged. The hull is whole. The ship will not thank you. I will.  _[Plain; "I will." warm.]_
- C (keep): Last leak plugged. The hull is whole. The ship will not thank you. I will.  _[Report, then quieter on "I will."]_

## kr_lantern_planted_first
`directive.first_planting` (S; once; state S3; wave 1)

- Baseline: Planted. One day, then four fruit. I will tell you when it is ripe. There is a bed like this at every halt.
- A (keep): Planted. One day, then four fruit. I will tell you when it is ripe. There is a bed like this at every halt.  _[Practical.]_
- B (keep): Planted. One day, then four fruit. I will tell you when it is ripe. There is a bed like this at every halt.  _[Practical.]_
- C (keep): Planted. One day, then four fruit. I will tell you when it is ripe. There is a bed like this at every halt.  _[Plain, practical.]_

## kr_lantern_banks_first
`directive.banks_first` (S; once; state S3; wave 2; not yet: Today repeats Hesper's pod line ("still your problem"): rewrite)

- Baseline: Last bank shut. Nothing new will be decanted on this deck. What is already out is still your problem.
- A (rewrite): That was the last bank on this deck. It will have to make do with the stock it has.  _[Report, then dry on "make do".]_
- B (rewrite): Last bank shut. Nothing new will be decanted here. The ship will have to garden with what it has.  _[Report, then dry.]_
- C (rewrite): Last bank shut. Nothing more will be decanted on this deck. Whatever is out there now is all there will be.  _[Report; the last sentence slower, ends plain.]_

## kr_lantern_banks_last
`directive.banks_last` (S; once; state S5; wave 3)

- Baseline: Last bank shut. This deck has stopped making things. I find it restful.
- A (keep): Last bank shut. This deck has stopped making things. I find it restful.  _[Flat; "restful" slower.]_
- B (keep): Last bank shut. This deck has stopped making things. I find it restful.  _[Flat; "restful" quietly.]_
- C (keep): Last bank shut. This deck has stopped making things. I find it restful.  _[Flat; quietly pleased on "restful".]_

## kr_lantern_glass
`directive.glass` (S; once; state S3; wave 1; not yet: Holotype: respect, at most a dry edge)

- Baseline: The Pale Lady is dead. She was the first of her kind, and the pattern for every one since.
- A (keep): The Pale Lady is dead. She was the first of her kind, and the pattern for every one since.  _[Respectful, slow.]_
- B (keep): The Pale Lady is dead. She was the first of her kind, and the pattern for every one since.  _[Quiet, respectful.]_
- C (keep): The Pale Lady is dead. She was the first of her kind, and the pattern for every one since.  _[Quiet, respectful.]_

## kr_lantern_glass_next
`directive.glass.next` (S; once; state S3; wave 1)

- Baseline: Her seed has a bed of its own, at the halt outside. The Apiary is across the valley, in the orchards.
- A (keep): Her seed has a bed of its own, at the halt outside. The Apiary is across the valley, in the orchards.  _[Practical.]_
- B (keep): Her seed has a bed of its own, at the halt outside. The Apiary is across the valley, in the orchards.  _[Practical.]_
- C (keep): Her seed has a bed of its own, at the halt outside. The Apiary is across the valley, in the orchards.  _[Plain.]_

## kr_lantern_hive
`directive.hive` (S; once; state S3; wave 2; not yet: Holotype: respect, at most a dry edge)

- Baseline: The Comb Queen is dead. The Gardeners came to smoke her out. You have saved them the trouble.
- A (rewrite): The Comb Queen is dead. Every hive on this ship was hers first. The Gardeners can put their smokers away.  _[Respect on the middle sentence; the last dry.]_
- B (keep): The Comb Queen is dead. The Gardeners came to smoke her out. You have saved them the trouble.  _[Even; dry on "the trouble".]_
- C (rewrite): The Comb Queen is dead, the mother of every hive since. The Gardeners came to smoke her out. They are late.  _[Respectful first sentence; "They are late." flat.]_

## kr_lantern_hive_next
`directive.hive.next` (S; once; state S3; wave 2)

- Baseline: Her seed has its bed at the halt. The First Tree is next: the Spring Warden nests in its crown.
- A (keep): Her seed has its bed at the halt. The First Tree is next: the Spring Warden nests in its crown.  _[Practical.]_
- B (keep): Her seed has its bed at the halt. The First Tree is next: the Spring Warden nests in its crown.  _[Practical.]_
- C (keep): Her seed has its bed at the halt. The First Tree is next: the Spring Warden nests in its crown.  _[Plain.]_

## kr_lantern_spring
`directive.spring` (S; once; state S3; wave 2; not yet: Holotype: respect, at most a dry edge)

- Baseline: Spring's Almanac. Listen: the shears on this deck have stopped.
- A (rewrite): Spring's Almanac. She kept it to the last. Nothing on this deck is cutting now.  _[Quiet respect; plain ending.]_
- B (keep): Spring's Almanac. Listen: the shears on this deck have stopped.  _[Hushed on "Listen".]_
- C (rewrite): Spring's Almanac. The petal storm is settling. This crown has not been quiet in a long time.  _[Slow, hushed; ends plain.]_

## kr_lantern_spring_next
`directive.spring.next` (S; once; state S3; wave 2)

- Baseline: The Season Lock in the east wall is opening. Autumn is on the other side.
- A (keep): The Season Lock in the east wall is opening. Autumn is on the other side.  _[Plain, a little anticipation.]_
- B (keep): The Season Lock in the east wall is opening. Autumn is on the other side.  _[Wonder.]_
- C (keep): The Season Lock in the east wall is opening. Autumn is on the other side.  _[Plain; a little lift on "Autumn".]_

## kr_lantern_lastleaf
`directive.lastleaf` (S; once; state S5; wave 3)

- Baseline: Lastleaf. The same lamp, seen from behind. I have lit a beacon lamp at this halt.
- A (keep): Lastleaf. The same lamp, seen from behind. I have lit a beacon lamp at this halt.  _[Slow on the second sentence.]_
- B (keep): Lastleaf. The same lamp, seen from behind. I have lit a beacon lamp at this halt.  _[Wonder; slow on "from behind".]_
- C (keep): Lastleaf. The same lamp, seen from behind. I have lit a beacon lamp at this halt.  _[Slow, then plain.]_

## kr_lantern_lastleaf_next + kr_lantern_lastleaf_next_2
`directive.lastleaf.next` (S; once; state S5; wave 3)

- Baseline: Harvest's Almanac is in the Combine, the machine at the end of the mown swath. The tower on this forecourt goes up to the lamp. It wants all three Almanacs. / (empty)
- A (split): Harvest's Almanac is in the Combine, the machine at the end of the mown swath. / The tower on this forecourt goes up to the lamp. It wants all three Almanacs.  _[Practical.]_
- B (split): Harvest's Almanac is in the Combine, the machine at the end of the mown swath. / The tower beside the gate climbs to the lamp. It will not open without all three Almanacs.  _[Practical.]_
- C (split): Harvest's Almanac is in the Combine: the machine at the end of the mown swath. / The tower on this forecourt goes up to the lamp. It will not open without all three Almanacs.  _[Plain.]_

## kr_lantern_terraces
`directive.terraces` (S; once; state S5; wave 3)

- Baseline: The Seven-Crowned is dead: the first hydra, and now the last of these. Its seed has a bed at the halt.
- A (keep): The Seven-Crowned is dead: the first hydra, and now the last of these. Its seed has a bed at the halt.  _[Respectful, even.]_
- B (keep): The Seven-Crowned is dead: the first hydra, and now the last of these. Its seed has a bed at the halt.  _[Quiet; respect.]_
- C (rewrite): The Seven-Crowned is dead: the first hydra. The copies all had fewer heads. Its seed has a bed at the halt.  _[Respectful; the middle sentence dry, not light.]_

## kr_lantern_silos
`directive.silos` (S; once; state S5; wave 3)

- Baseline: The Miller has stopped. The seed it was keeping is yours.
- A (rewrite): The Miller is in pieces. The seed it was keeping is yours.  _[Plain report.]_
- B (keep): The Miller has stopped. The seed it was keeping is yours.  _[Flat.]_
- C (keep): The Miller has stopped. The seed it was keeping is yours.  _[Plain.]_

## kr_lantern_rot
`directive.rot` (S; once; state S5; wave 3)

- Baseline: Old Mould is dead, as far as that word applies. Do not breathe deeply on the way out.
- A (keep): Old Mould is dead, as far as that word applies. Do not breathe deeply on the way out.  _[Flat; the advice drier.]_
- B (keep): Old Mould is dead, as far as that word applies. Do not breathe deeply on the way out.  _[Dry; the advice flatter still.]_
- C (keep): Old Mould is dead, as far as that word applies. Do not breathe deeply on the way out.  _[Dry, unhurried.]_

## kr_lantern_harvest
`directive.harvest` (S; once; state S5; wave 3)

- Baseline: Harvest's Almanac. The Combine has stopped again, this time for good.
- A (keep): Harvest's Almanac. The Combine has stopped again, this time for good.  _[Even.]_
- B (keep): Harvest's Almanac. The Combine has stopped again, this time for good.  _[Even.]_
- C (keep): Harvest's Almanac. The Combine has stopped again, this time for good.  _[Even; slight weight on "for good".]_

## kr_lantern_harvest_next
`directive.harvest.next` (S; once; state S5; needs 121051; wave 3)

- Baseline: The Sun Rail tower stands in the Lock Forecourt, inside Lastleaf's gate. It opens to three Almanacs.
- A (keep): The Sun Rail tower stands in the Lock Forecourt, inside Lastleaf's gate. It opens to three Almanacs.  _[Practical.]_
- B (rewrite): That makes all three. The Sun Rail tower is in the Lock Forecourt, inside Lastleaf's gate. It will open now.  _[Brighter; the last sentence plain.]_
- C (keep): The Sun Rail tower stands in the Lock Forecourt, inside Lastleaf's gate. It opens to three Almanacs.  _[Plain.]_

## kr_lantern_harvest_next_missing + kr_lantern_harvest_next_missing_2
`directive.harvest.next_missing` (S; once; state S5; unless 121051; wave 3)

- Baseline: The Sun Rail tower opens to three Almanacs. We still need Winter's: the Rimeworks, up on the hull. The beacon at the gate will take you. / (empty)
- A (split): The Sun Rail tower opens to three Almanacs. We are one short. / Winter's is in the Rimeworks, up on the hull. The beacon at the gate will take you there.  _[Practical; "one short" plain.]_
- B (split): The Sun Rail tower, inside Lastleaf's gate, opens to three Almanacs. We still lack Winter's. / It is in the Rimeworks, up on the hull. The beacon at the gate will take you there.  _[Practical.]_
- C (split): The Sun Rail tower opens to three Almanacs. We still need Winter's, from the Rimeworks up on the hull. / The beacon at the gate will take you up there.  _[Plain.]_

## kr_lantern_eye
`directive.eye` (S; once; state S7; wave 4; not yet: Weight)

- Baseline: The Lamplighter is dead. The lamp is only a lamp now: it has stopped looking for you.
- A (keep): The Lamplighter is dead. The lamp is only a lamp now: it has stopped looking for you.  _[Slow, relieved, no humour.]_
- B (keep): The Lamplighter is dead. The lamp is only a lamp now: it has stopped looking for you.  _[Slow, weighted.]_
- C (keep): The Lamplighter is dead. The lamp is only a lamp now: it has stopped looking for you.  _[Slow, weighted; no edge.]_

## kr_lantern_eye_next
`directive.eye.next` (S; once; state S7; wave 4; not yet: Weight)

- Baseline: Midsummer is ahead: the calendar, and whatever keeps it.
- A (keep): Midsummer is ahead: the calendar, and whatever keeps it.  _[Low.]_
- B (keep): Midsummer is ahead: the calendar, and whatever keeps it.  _[Low.]_
- C (keep): Midsummer is ahead: the calendar, and whatever keeps it.  _[Low, plain.]_

## kr_lantern_year + kr_lantern_year_2
`directive.year` (S; once; state S8; wave 4; not yet: The finale. The slowest line. No joke)

- Baseline: Planting cancelled. The ship lies fallow. I cannot move its lamp: the rail seized long ago. I can turn it down. Go out and look. / (empty)
- A (split): Planting cancelled. The ship lies fallow. Nobody was left to tell it, so I have. / I cannot move its lamp; the rail seized long ago. I can turn it down. Go out and look.  _[The slowest line; a long pause after "fallow"; the last clause soft.]_
- B (split): Planting cancelled. The ship lies fallow, and your world will never know what did not arrive. / I cannot move its lamp; the rail seized long ago. But I can turn it down. Go out and look.  _[The slowest line; a long pause after "fallow".]_
- C (split): Planting cancelled. The ship lies fallow, and your world will never know what nearly came. / I cannot move its lamp; the rail seized long ago. But I can turn it down. Go out and look.  _[The slowest line; a long pause after "fallow".]_

## kr_lantern_thawed
`directive.thawed` (S; once; state S1; wave 1; not yet: True whether or not the party already has Implants)

- Baseline: The Thawed is dead. Something kept it alive in the ice. I can show you how to wear it.
- A (rewrite): The Thawed is dead. A graft kept it alive in the ice. It is yours; I will show whoever needs showing.  _[Even; kind on the last clause.]_
- B (rewrite): The Thawed is dead. A graft kept it alive in the ice all this time. Take it; let it keep you instead.  _[Even; a small warmth at the end.]_
- C (keep): The Thawed is dead. Something kept it alive in the ice. I can show you how to wear it.  _[Plain; curious on "Something".]_

## kr_lantern_white_hart
`directive.white_hart` (S; once; state S3; wave 2; not yet: True whether or not the party already has Implants)

- Baseline: The White Hart is dead. The herd will find another. Its eye is a graft: I can show you how to wear it.
- A (rewrite): The White Hart is dead. The herd will find another. Its eye is a graft; one of you should wear it.  _[Even, plain.]_
- B (rewrite): The White Hart is dead. The herd will choose another. Its eye was a graft, and the graft is yours.  _[Quiet.]_
- C (rewrite): The White Hart is dead. The herd will follow another. Its eye is a graft; it will settle in one of you.  _[Plain, a little cool.]_

## kr_lantern_sire
`directive.sire` (S; once; state S5; wave 3; not yet: True whether or not the party already has Implants)

- Baseline: The Sire is dead: the first gold dragon. The wood had grown into it. Wear what it left better than it did.
- A (rewrite): The Sire is dead: the first gold dragon, asleep so long the wood had begun to keep it. Its graft is yours.  _[Respectful; slower on "asleep so long".]_
- B (keep): The Sire is dead: the first gold dragon. The wood had grown into it. Wear what it left better than it did.  _[Respectful; the last clause gentle.]_
- C (keep): The Sire is dead: the first gold dragon. The wood had grown into it. Wear what it left better than it did.  _[Quiet respect; plain on the last sentence.]_

## kr_lantern_old_share
`directive.old_share` (S; once; state S5; wave 3)

- Baseline: Old Share has stopped. It ploughed the same yard for a thousand years. The yard is very well ploughed.
- A (keep): Old Share has stopped. It ploughed the same yard for a thousand years. The yard is very well ploughed.  _[Deadpan; a beat before "The yard".]_
- B (keep): Old Share has stopped. It ploughed the same yard for a thousand years. The yard is very well ploughed.  _[Deadpan; slow on "very well ploughed".]_
- C (keep): Old Share has stopped. It ploughed the same yard for a thousand years. The yard is very well ploughed.  _[Deadpan, slow on "very well ploughed".]_

## kr_lantern_orchard
`directive.orchard` (S; once; state S5; wave 3)

- Baseline: Fourteen trees, and you chose every one. The ship never let anything choose before.
- A (keep): Fourteen trees, and you chose every one. The ship never let anything choose before.  _[Warm under dry.]_
- B (keep): Fourteen trees, and you chose every one. The ship never let anything choose before.  _[Warm, slow.]_
- C (keep): Fourteen trees, and you chose every one. The ship never let anything choose before.  _[Warm under even; ends quietly.]_

## kr_lantern_catalogue
`directive.catalogue` (S; once; state S5; wave 3)

- Baseline: One of each. You have read the whole library, in your own way.
- A (keep): One of each. You have read the whole library, in your own way.  _[Dry; "in your own way" flat.]_
- B (rewrite): One of every kind the ship grows. Nobody has seen the whole catalogue since my makers wrote it.  _[Quiet, almost proud.]_
- C (rewrite): One of each, all catalogued. I believe that makes you the first to read the whole collection.  _[Even, a little impressed.]_

## kr_lantern_sunbird
`directive.sunbird` (S; once; state S3; wave 5)

- Baseline: The Sunbird is out, and this time it stays out. Its seed has a bed at the Lakeside halt.
- A (keep): The Sunbird is out, and this time it stays out. Its seed has a bed at the Lakeside halt.  _[Even; dry edge only.]_
- B (keep): The Sunbird is out, and this time it stays out. Its seed has a bed at the Lakeside halt.  _[Even; dry on "stays out".]_
- C (keep): The Sunbird is out, and this time it stays out. Its seed has a bed at the Lakeside halt.  _[Even; small weight on "stays".]_

## kr_lantern_first_bull
`directive.first_bull` (S; once; state S5; wave 5)

- Baseline: The First Bull is dead. The pillars did most of it. Its seed has a bed at the Russetwood halt.
- A (rewrite): The First Bull is dead, the first of the gorgons. Its seed has a bed at the Russetwood halt.  _[Respectful, plain.]_
- B (rewrite): The First Bull is dead: the first gorgon. It never stepped aside. Its seed has a bed at the Russetwood halt.  _[Respectful.]_
- C (rewrite): The First Bull is dead: the first gorgon. Its seed has a bed at the Russetwood halt.  _[Respectful, plain.]_

## kr_lantern_hatch_warden
`kill.hatch_warden` (S; once; state S2; wave 1)

- Baseline: The Hatch Warden is down. The lift is yours. It is a long way to the bottom, and worth the ride.
- A (keep): The Hatch Warden is down. The lift is yours. It is a long way to the bottom, and worth the ride.  _[Practical, warmer at the end.]_
- B (keep): The Hatch Warden is down. The lift is yours. It is a long way to the bottom, and worth the ride.  _[Practical, a little promising.]_
- C (keep): The Hatch Warden is down. The lift is yours. It is a long way to the bottom, and worth the ride.  _[Plain; a little warmth on "worth the ride".]_

## kr_lantern_archivist
`kill.archivist` (S; once; state S1; wave 1)

- Baseline: The Archivist has stopped filing. Everything it filed is still here. Leave the drawers shut.
- A (rewrite): The Archivist has stopped filing. Everything it kept is still here, in perfect order.  _[Even, plain.]_
- B (rewrite): The Archivist has stopped filing. Everything it kept is still here, and none of it is ours to open.  _[Quiet, firm.]_
- C (rewrite): The Archivist has stopped filing. In all that time, I doubt it misplaced a single drawer.  _[Plain, faintly admiring.]_

## kr_lantern_first_griffin
`kill.first_griffin` (S; once; state S1; wave 1)

- Baseline: That was the first griffin. It waited a thousand years in that tube to be angry at someone.
- A (keep): That was the first griffin. It waited a thousand years in that tube to be angry at someone.  _[Respectful; dry on "angry at someone".]_
- B (keep): That was the first griffin. It waited a thousand years in that tube to be angry at someone.  _[Even; dry, not mocking.]_
- C (rewrite): That was the first griffin. Every griffin your world has ever known came from that one.  _[Quiet, respectful.]_

## kr_lantern_islandback
`kill.islandback` (S; once; state S3; wave 2)

- Baseline: The Islandback is still. The canister on its shell is yours. It did not need it.
- A (keep): The Islandback is still. The canister on its shell is yours. It did not need it.  _[Flat.]_
- B (keep): The Islandback is still. The canister on its shell is yours. It did not need it.  _[Flat.]_
- C (keep): The Islandback is still. The canister on its shell is yours. It did not need it.  _[Flat.]_

## kr_lantern_husbandman
`kill.husbandman` (S; once; state S7; wave 4; not yet: Plain: the helm follows. No joke)

- Baseline: The Husbandman has stopped tending. The helm is behind it. Let me.
- A (keep): The Husbandman has stopped tending. The helm is behind it. Let me.  _[Plain; "Let me." quiet and certain.]_
- B (keep): The Husbandman has stopped tending. The helm is behind it. Let me.  _[Plain; "Let me." quiet.]_
- C (keep): The Husbandman has stopped tending. The helm is behind it. Let me.  _[Plain; "Let me." quiet.]_

## kr_lantern_break_first + kr_lantern_break_first_2
`voice.break_first` (T; once; state S0; wave 1; must keep: The plate with the blinking lamp; hit the shelf; not yet: S0: not "hull", not "the Gardeners")

- Baseline: A leak: the hull is losing its air there. See the plate on the ice shelf over it, with the blinking lamp? Hit the shelf, and it will fall in and plug the hole. / (empty)
- A (rewrite): A leak: warm air escaping. The ice shelf over it wears a plate with a blinking lamp. Hit the shelf. / (cut)  _[Practical; fact first.]_
- B (split): A leak: warm air from under the ice. See the plate on the ice shelf above it, with the blinking lamp? / Hit the shelf, and it will fall in and plug the hole.  _[Pointing voice, plain.]_
- C (split): A leak: warm air is escaping there. See the plate on the ice shelf above it, with the blinking lamp? / Hit the shelf. It will fall in and plug the crack.  _[Practical, pointing.]_

## kr_lantern_break_rule + kr_lantern_break_rule_2
`voice.break_rule` (T; once; state S0; wave 1; must keep: What wears a fault tag breaks; nothing else does (K-25); not yet: S0: not "hull", not "the Gardeners")

- Baseline: Remember that plate. It is a fault tag: the Gardeners hang one on whatever they mean to mend. What wears one, breaks. Nothing else does. / (empty)
- A (split): Remember that plate. It is a fault tag: what wears one, breaks. Nothing else does. / Whatever keeps this place hangs them on what it means to mend. It has fallen somewhat behind.  _[Clear, each sentence its own.]_
- B (rewrite): That plate is a fault tag: a mark on whatever needs mending. What wears one breaks. Nothing else does. / (cut)  _[Fact voice; even.]_
- C (split): That plate is a fault tag: whoever keeps this place hangs one on whatever it means to mend. / What wears one, breaks. Nothing else does.  _[Plain, deliberate.]_

## kr_lantern_spell_wasted
`voice.spell_wasted` (T; once; state S3; wave 2; must keep: It wants a blow or an arrow)

- Baseline: Spells slide off that one. It wants something solid: an arrow, a blade.
- A (keep): Spells slide off that one. It wants something solid: an arrow, a blade.  _[Practical.]_
- B (keep): Spells slide off that one. It wants something solid: an arrow, a blade.  _[Practical.]_
- C (keep): Spells slide off that one. It wants something solid: an arrow, a blade.  _[Plain.]_

## kr_lantern_drop_after
`voice.drop_after` (T; once; state S2; wave 1; must keep: The lit frame, named after the fact)

- Baseline: They were behind the lit frames in the ceiling the whole time. I will know a lit frame the next time. So will you.
- A (rewrite): They were behind the lit frames in the ceiling. I will know a lit frame next time. So will you.  _[Even; she was caught too.]_
- B (rewrite): They were behind the lit frames in the ceiling. I was watching the floor, as you were. Lit frames, then.  _[Rueful; a beat before "Lit frames, then."]_
- C (rewrite): They were behind the lit frames in the ceiling all along. I will know a lit frame next time. So will you.  _[After the fight; level, then quieter on "So will you."]_

## kr_lantern_burst_after
`voice.burst_after` (T; once; state S1; wave 1; must keep: The panel wore a tag; it can be opened first)

- Baseline: That panel wore a fault tag before it burst. Open the next one yourself, and you choose the moment.
- A (keep): That panel wore a fault tag before it burst. Open the next one yourself, and you choose the moment.  _[Practical.]_
- B (keep): That panel wore a fault tag before it burst. Open the next one yourself, and you choose the moment.  _[Plain teaching.]_
- C (keep): That panel wore a fault tag before it burst. Open the next one yourself, and you choose the moment.  _[Plain.]_

## kr_lantern_broke_first
`voice.broke_first` (T; once; state S1; wave 1; must keep: They were slow to react. No number)

- Baseline: They were slow to understand what you had done. Use that.
- A (keep): They were slow to understand what you had done. Use that.  _[Approving, brief.]_
- B (keep): They were slow to understand what you had done. Use that.  _[Approving, brief.]_
- C (keep): They were slow to understand what you had done. Use that.  _[Plain, approving.]_

## kr_lantern_swim_first
`voice.swim_first` (T; once; state S5; wave 3; must keep: The surface costs nothing)

- Baseline: Deep water. You can swim it. Stay on top and it costs you nothing.
- A (keep): Deep water. You can swim it. Stay on top and it costs you nothing.  _[Practical.]_
- B (keep): Deep water. You can swim it. Stay on top and it costs you nothing.  _[Plain.]_
- C (keep): Deep water. You can swim it. Stay on top and it costs you nothing.  _[Plain.]_

## kr_lantern_dive_first + kr_lantern_dive_first_2
`voice.dive_first` (T; once; state S1; wave 1; must keep: Air is short, the bar counts it, bows do not fire, nothing there outswims the party)

- Baseline: There is something on the bottom. Your air is short, and the bar will count it for you. Bows are no use down there. Nothing down there swims faster than you. / (empty)
- A (split): There is something on the bottom. Your air is short down there, and the bar will count it for you. / Bows are no use under water. Nothing down there swims faster than you.  _[Practical.]_
- B (split): Something is on the bottom. Your air is short down there, and the bar will count it for you. / Bows are no use under water. Nothing down there swims faster than you.  _[Plain.]_
- C (split): There is something on the bottom. Down there your air is short, and the bar will count it for you. / Bows are no use under water. Then again, nothing down there swims faster than you.  _[Practical.]_

## kr_lantern_valve_kill
`voice.valve_kill` (T; once; state S5; wave 3; must keep: No experience; the body can be searched)

- Baseline: The valve did that, not you. It teaches you nothing. They are still there to search.
- A (keep): The valve did that, not you. It teaches you nothing. They are still there to search.  _[Plain.]_
- B (rewrite): The valve did that, not you, so there is no lesson in it. The bodies are still there to search.  _[Plain.]_
- C (rewrite): The valve did that, not you, so it teaches you nothing. What they carried is still there to search.  _[Plain.]_

## kr_lantern_hazard_kill
`voice.hazard_kill` (T; once; state S1; wave 1; must keep: No experience; the body can be searched)

- Baseline: The ship did that, not you. It teaches you nothing, but what it carried is still on it.
- A (rewrite): That was the ship's doing, not yours, so there is no lesson in it. It can still be searched.  _[Plain.]_
- B (keep): The ship did that, not you. It teaches you nothing, but what it carried is still on it.  _[Plain.]_
- C (keep): The ship did that, not you. It teaches you nothing, but what it carried is still on it.  _[Plain.]_

## kr_lantern_watched_kill
`voice.watched_kill` (T; once; state S1; wave 1; must keep: No experience; the body can be searched)

- Baseline: That one was not yours. It teaches you nothing, but what it carried is still on it.
- A (rewrite): That kill was not yours, so it teaches you nothing. Search it all the same.  _[Plain.]_
- B (rewrite): That one was not yours, so you learn nothing from it. What it carried is still there to take.  _[Plain.]_
- C (rewrite): That kill was not yours, so it is no lesson to you. The body is still worth searching.  _[Plain.]_

## kr_lantern_other_side_kill
`voice.other_side_kill` (T; once; state S1; wave 1; must keep: No experience; the body can be searched (a boss: its Directive still completes))

- Baseline: Something else finished that. It is yours all the same.
- A (rewrite): Something else finished it. The kill still counts, though it teaches you nothing. Its body is yours.  _[Plain.]_
- B (rewrite): Something else finished it. It still counts, and its loot is yours, but you learn nothing from it.  _[Plain.]_
- C (keep): Something else finished that. It is yours all the same.  _[Plain.]_

## kr_lantern_sweep_first + kr_lantern_sweep_first_2
`voice.sweep_first` (T; once; state S3; wave 1; must keep: It prunes stock as readily as the party)

- Baseline: It is not angry. It is tidy. It prunes the stock as readily as you: the two will fight each other, if you let them. / (empty)
- A (split): It is not angry. It is tidy, and it prunes the stock as readily as it prunes you. / Let the two find each other, and stand well back.  _[Calm; a beat after "angry".]_
- B (rewrite): It is not angry. It is tidy. It will prune the stock as readily as it prunes you. / (cut)  _[Calm; a beat after "It is tidy."]_
- C (split): That sweep prunes the stock as readily as it prunes you. Let the two of them meet. / It is not angry. It is tidy.  _[Practical.]_

## kr_lantern_regard_first
`voice.regard_first` (T; once; state S5; wave 3; must keep: Walk out of it; a roof or a windbreak hides the party)

- Baseline: The lamp has found you. The bright circle burns: walk out of it. It cannot see under a roof or a windbreak.
- A (keep): The lamp has found you. The bright circle burns: walk out of it. It cannot see under a roof or a windbreak.  _[Urgent but level.]_
- B (keep): The lamp has found you. The bright circle burns: walk out of it. It cannot see under a roof or a windbreak.  _[Urgent but level.]_
- C (keep): The lamp has found you. The bright circle burns: walk out of it. It cannot see under a roof or a windbreak.  _[Alert but even.]_

## kr_lantern_cradle_first + kr_lantern_cradle_first_2
`voice.cradle_first` (T; once; state S3; wave 1; must keep: A seed grows a tree; the canister)

- Baseline: A Cradle. The ship grows its stock in beds like this. It will grow something for you, if you give it a seed. Try the canister. / (empty)
- A (split): A Cradle. The ship grows its stock in beds like this one. / Give it a seed and it will grow you a tree. There is seed in the canister.  _[Plain.]_
- B (split): A Cradle. The ship grows its stock in beds like this. / Give it a seed, and it will grow you a tree instead. Try the canister.  _[Plain, a little grave.]_
- C (split): A Cradle. Give it a seed and it will grow you a tree. / The ship grows its stock in beds like this one. There should be seed in that canister.  _[Plain.]_

## kr_lantern_planted
`voice.planted` (T; once; state S3; wave 1; must keep: One day, four fruit)

- Baseline: Planted. One day, then four fruit. I will tell you when it is ripe.
- A (rewrite): Another bed sown. One day, then four fruit. I will let you know.  _[Brisk.]_
- B (rewrite): Planted. One day, then four fruit. The ship has never had volunteers before.  _[Practical, then dry.]_
- C (keep): Planted. One day, then four fruit. I will tell you when it is ripe.  _[Plain.]_

## kr_lantern_halt_first
`voice.halt_first` (T; once; state S3; wave 1; must keep: The handcar runs to any halt stood on)

- Baseline: A halt. The handcar runs to any halt you have stood on. This one knows you now.
- A (keep): A halt. The handcar runs to any halt you have stood on. This one knows you now.  _[Practical.]_
- B (keep): A halt. The handcar runs to any halt you have stood on. This one knows you now.  _[Plain; warm on the last words.]_
- C (keep): A halt. The handcar runs to any halt you have stood on. This one knows you now.  _[Plain.]_

## kr_lantern_food_free
`voice.food_free` (T; once; state S3; wave 1; must keep: A rest on the decks costs no food)

- Baseline: You will not go hungry on the decks. Everything here was planted to be eaten by something. A rest costs you no food.
- A (rewrite): A rest on the decks costs you no food. Everything here was planted to be eaten by something.  _[Fact, then dry.]_
- B (rewrite): A rest on the decks costs you no food. Everything here was planted to be eaten by something.  _[Fact, then dry.]_
- C (rewrite): A rest out in the garden costs you no food. Everything here was planted to be eaten by something.  _[Fact plain, then dry.]_

## kr_lantern_beacon_home
`voice.beacon_home` (T; once; state S3; wave 1; must keep: It sends the party home at no cost)

- Baseline: This lamp answers the gate. Touch it and it sends you home, at no cost. Coming back is your spell.
- A (rewrite): This lamp will take you home whenever you touch it, free of charge. It does not do return journeys.  _[Practical, then flat.]_
- B (rewrite): Touch this lamp and it sends you home at no cost, as the gate does. I will keep it lit.  _[Plain, kind.]_
- C (rewrite): This lamp answers the gate. Touch it and it sends you home, at no cost. It will stay lit for you.  _[Practical; warmer on the last sentence.]_

## kr_lantern_tall_drawers
`voice.tall_drawers` (T; once; state S1; wave 1; must keep: One line; nothing opens (K-6))

- Baseline: These drawers are sized for you. I would not open them.
- A (keep): These drawers are sized for you. I would not open them.  _[Low, flat.]_
- B (keep): These drawers are sized for you. I would not open them.  _[Flat, slow.]_
- C (keep): These drawers are sized for you. I would not open them.  _[Quiet; a beat before "I would not".]_

## kr_lantern_night_first
`voice.night_first` (T; once; state S8; wave 4; not yet: Weight; wonder under the deadpan)

- Baseline: Look up. I have turned the lamp down, and the panels have cleared. That is night. Nothing here has seen one.
- A (rewrite): The lamp is down and the panels have cleared. That is night. Nothing in this garden has ever seen one.  _[Hushed, slow; wonder under it.]_
- B (rewrite): That is night. I turned the lamp down, and the panels have cleared. Nothing on this ship has seen one before.  _[Slow, hushed; wonder.]_
- C (keep): Look up. I have turned the lamp down, and the panels have cleared. That is night. Nothing here has seen one.  _[Slow, wonder under the deadpan.]_

## kr_lantern_dawn_first
`voice.dawn_first` (T; once; state S8; wave 4; not yet: Weight; wonder under the deadpan)

- Baseline: The lamp is coming up again, where it has always stood. Call it morning. It will be evening too, from now on.
- A (keep): The lamp is coming up again, where it has always stood. Call it morning. It will be evening too, from now on.  _[Soft; a beat before "It will be evening".]_
- B (keep): The lamp is coming up again, where it has always stood. Call it morning. It will be evening too, from now on.  _[Slow; soft at the end.]_
- C (keep): The lamp is coming up again, where it has always stood. Call it morning. It will be evening too, from now on.  _[Slow, gentle.]_

## kr_lantern_surprise_d02_1
`surprise.D02-1` (S; once; moment after (110 characters); state S1; wave 1)

- A (new): We asked the index what it was keeping. It is a very literal index.  _[Flat; a beat before "It is".]_
- B (new): That console was an index, and we made a request. The ship fills its orders promptly.  _[Rueful; dry on "promptly".]_
- C (new): So that is what the index does. It does not find things. It sends for them.  _[After the fight; dry realisation.]_

## kr_lantern_surprise_d04_2
`surprise.D04-2` (S; once; moment after (110 characters); state S3; wave 1)

- A (new): The bed was overdue, it said. We happened to be standing in it.  _[Dry, unhurried.]_
- B (new): It was overdue, and it caught up on its weeding. I could not tell which of us it had down as weeds.  _[Flat; a beat before "I could not tell".]_
- C (new): Overdue for weeding, it seems. The weeder was not particular about what counts as a weed.  _[After; flat, a beat before "was not particular".]_

## kr_lantern_surprise_d06_1
`surprise.D06-1` (S; once; moment sprung (40 characters); state S3; wave 2; not yet: Sprung: at most 40 characters (the treant never leaves its cell))

- A (new): The tree has a lodger.  _[Quick, flat.]_
- B (new): That knot is not a knot.  _[Flat, quick.]_
- C (new): The wall is looking at us.  _[Low, quick, plain.]_

## kr_lantern_surprise_d08_1
`surprise.D08-1` (S; once; moment after (110 characters); state S5; wave 3)

- A (new): It lay under that seed all this time and started anyway. My makers built to last. I admire it less now.  _[Even; the last sentence lower.]_
- B (new): A thousand years under the seed, and it started at the second try. I almost admire it.  _[Dry; "almost" slow.]_
- C (new): Buried since the Silence, and it started on the second cough. Nothing my makers built ever learned to stop.  _[After; slow, rueful on the last sentence.]_

## kr_lantern_surprise_d09_2
`surprise.D09-2` (S; once; moment after (110 characters); state S5; wave 3; not yet: After the wheel is turned or the koi are dead)

- A (new): It stopped short of the ceiling. I am choosing to take that as a courtesy.  _[Dry; "courtesy" level.]_
- B (new): That room was designed to flood and let serpents in. My makers designed it. I am keeping a list.  _[Level; "I am keeping a list" flat.]_
- C (new): A room that floods, stocks itself with serpents and keeps the drain at the far end. My makers drew that.  _[After; dry, then quiet.]_

## kr_lantern_surprise_f_2
`surprise.F-2` (S; once; moment after (110 characters); state S3; wave 2)

- A (new): A pruning crew that never finished the maze. They took us for the next hedge.  _[Observational, then flat.]_
- B (new): So that was the snipping. I had taken it for weather.  _[Rueful, light.]_
- C (new): They were in the hedge the whole time, trimming it from the inside. It explains the shape of the maze.  _[After; deadpan, slow on "the shape of the maze".]_

## kr_lantern_surprise_d14
`surprise.D14` (S; once; moment after (110 characters); state S7; wave 4; not yet: One line after the first of D14-1 and D14-2: the ship kept a spare of everything. Then silence)

- A (new): It kept a spare of everything. A good nursery would. I had hoped this one was a bad nursery.  _[Level, tired; a beat before "I had hoped".]_
- B (new): It kept a spare of everything. A nursery never throws a pattern away.  _[Low, plain.]_
- C (new): The ship kept a spare of everything we have met. A nursery would.  _[After; low, flat; then silence.]_

## pool.drop.sprung: 2 clips (kr_lantern_pool_drop_sprung_1 to _2)
`pool.drop.sprung` (R; pool; moment sprung (40 characters); state S3; wave 1; not yet: No lit frame unless drop_after was said. Names no place and no story fact)

- (A1, B2) Down they come.  _15 characters_
- (A2) Above us. They were above us.  _29 characters_
- (A3) Mind your heads.  _16 characters_
- (B1) The roof had passengers.  _24 characters_
- (B3) Look up. Late, but look up.  _27 characters_
- (C1) From above.  _11 characters_
- (C2) Up there. All of them.  _22 characters_
- (C3) Not a ceiling. A shelf.  _23 characters_

## pool.drop.after: 3 clips (kr_lantern_pool_drop_after_1 to _3)
`pool.drop.after` (R; pool; moment after (110 characters); state S3; wave 1; not yet: No lit frame unless drop_after was said. Names no place and no story fact)

- (A1) I begin to think the ceilings on this ship are mostly doors.  _60 characters_
- (A2) I have started looking up more often. It has not helped yet.  _60 characters_
- (A3) The ship keeps a great deal over our heads. I would like to see the inventory.  _78 characters_
- (A4) Down and dead. I prefer my company to arrive by the door.  _57 characters_
- (A5) Nothing left up there, I hope.  _30 characters_
- (B1) I have stopped trusting ceilings. I recommend it.  _49 characters_
- (B2) The ship keeps its stock the way a larder keeps hams: hung from the ceiling.  _76 characters_
- (B3) That was all of them, I think. I will keep watching the roof anyway.  _68 characters_
- (B4) The roof is quiet again. It was quiet before, too.  _50 characters_
- (B5) Whatever was up there is down here now, and finished.  _53 characters_
- (C1) I keep forgetting to look up. They keep reminding me.  _53 characters_
- (C2) Whoever stocked this place used every surface, the high ones first.  _67 characters_
- (C3) That is the last of them. It is quiet up there again.  _53 characters_
- (C4) They waited up there a long while for that. I hope it was worth it to them.  _75 characters_
- (C5) Down they came, and down they stayed.  _37 characters_

## pool.burst.sprung: 2 clips (kr_lantern_pool_burst_sprung_1 to _2)
`pool.burst.sprung` (R; pool; moment sprung (40 characters); state S1; wave 1; not yet: Fits a wall, a pane, wax and a silo alike)

- (A1) Not as solid as it looked.  _26 characters_
- (A2) That was a door after all.  _26 characters_
- (A3) There was room behind that.  _27 characters_
- (B1) That was hollow.  _16 characters_
- (B2) Not a wall, then.  _17 characters_
- (B3) That was full.  _14 characters_
- (C1) That had someone behind it.  _27 characters_
- (C2) It was hollow. It was not empty.  _32 characters_
- (C3) Here they come, one at a time.  _30 characters_

## pool.burst.after: 2 clips (kr_lantern_pool_burst_after_1 to _2)
`pool.burst.after` (R; pool; moment after (110 characters); state S1; wave 1; not yet: Fits a wall, a pane, wax and a silo alike)

- (A1) Everything here that looks solid is merely shut.  _48 characters_
- (A2) Quiet again, and the room is a little larger.  _45 characters_
- (A3) I will look more closely at the next wall. From further off.  _60 characters_
- (B1) The ship wastes no space, not even inside its walls.  _52 characters_
- (B2) I will treat the next wall with more suspicion. It seems a poor way to treat a wall.  _84 characters_
- (B3) A wall here is only a wall until something needs a way out.  _59 characters_
- (C1) They had stood in there for years. They came out as though they had somewhere to be.  _84 characters_
- (C2) So that is where the extra ones are kept.  _41 characters_
- (C3) All out. Whatever is behind the next wall, it is not them.  _58 characters_

## pool.hatch.sprung: 2 clips (kr_lantern_pool_hatch_sprung_1 to _2)
`pool.hatch.sprung` (R; pool; moment sprung (40 characters); state S0; wave 1; not yet: R-2 can fire at S0: two of the four hold there)

- (A1) Something under us is awake.  _28 characters_
- (A2) Underfoot. Noted.  _17 characters_
- (A3) From below, then.  _17 characters_
- (B1) The floor had other plans.  _26 characters_
- (B2) Up through the floor.  _21 characters_
- (B3) Underfoot. Of course.  _21 characters_
- (C1) Under us.  _9 characters_
- (C2) Underfoot.  _10 characters_
- (C3) There was room under there.  _27 characters_

## pool.hatch.after: 2 clips (kr_lantern_pool_hatch_after_1 to _2)
`pool.hatch.after` (R; pool; moment after (110 characters); state S0; wave 1; not yet: R-2 can fire at S0: two of the four hold there)

- (A1) Nothing here stays buried. I had thought that was a figure of speech.  _69 characters_
- (A2) The ground is ground again. For now.  _36 characters_
- (A3) I will watch the ground as well, from now on.  _45 characters_
- (B1) Nothing here stays buried. I am adding that to what I know about this place.  _76 characters_
- (B2) Whatever was under there had lain still a very long time, and came up in a hurry.  _81 characters_
- (B3) It is done. Whatever else is down there can stay down there.  _60 characters_
- (C1) Nothing was under there, I would have said. I would have been wrong.  _68 characters_
- (C2) That was everything under there, I think. The floor can go back to being a floor.  _81 characters_
- (C3) They had been lying there, waiting for someone to stand in the right place.  _75 characters_

## pool.cells.sprung: 1 clips (kr_lantern_pool_cells_sprung_1 to _1)
`pool.cells.sprung` (R; pool; moment sprung (40 characters); state S5; wave 3)

- (A1, B1) The bars are down.  _18 characters_
- (A2) And the gates are open.  _23 characters_
- (B2) They were waiting for that.  _27 characters_
- (C1) The gates are down. Here they come.  _35 characters_
- (C2) And now they are loose.  _23 characters_

## pool.cells.after: 1 clips (kr_lantern_pool_cells_after_1 to _1)
`pool.cells.after` (R; pool; moment after (110 characters); state S5; wave 3)

- (A1) I would like a word with whoever holds the keys here.  _53 characters_
- (A2) Empty cells now. That is how I prefer them.  _43 characters_
- (B1) Every cell opens in the end. I had hoped this one would wait for someone else.  _78 characters_
- (B2) Empty now, and it can stay that way.  _36 characters_
- (C1) Kept behind bars for ages, and not one of them had calmed down.  _63 characters_
- (C2) They had been watching us through the bars. Now I know what they were thinking.  _79 characters_

## pool.thaw.sprung: 1 clips (kr_lantern_pool_thaw_sprung_1 to _1)
`pool.thaw.sprung` (R; pool; moment sprung (40 characters); state S0; wave 1; not yet: R-1 can fire at S0)

- (A1) Awake, and in a hurry.  _22 characters_
- (A2) Thawed, and not grateful.  _25 characters_
- (B1) Up, and walking.  _16 characters_
- (B2) Awake, and not pleased.  _23 characters_
- (C1) Still alive in there.  _21 characters_
- (C2) Thawed, and in a hurry.  _23 characters_

## pool.thaw.after: 1 clips (kr_lantern_pool_thaw_after_1 to _1)
`pool.thaw.after` (R; pool; moment after (110 characters); state S0; wave 1; not yet: R-1 can fire at S0)

- (A1) Kept on ice all that time, and its first thought was us.  _56 characters_
- (A2) Some things keep better frozen. That was one of them.  _53 characters_
- (B1) Whatever froze them did a careful job. They came out well rested.  _65 characters_
- (B2) Ice keeps things. I had forgotten it keeps them alive.  _54 characters_
- (C1) They kept very well. I had rather hoped they would not.  _55 characters_
- (C2) Whatever froze them did a careful job. I wish it had done a final one.  _70 characters_

## pool.reveal.sprung: 1 clips (kr_lantern_pool_reveal_sprung_1 to _1)
`pool.reveal.sprung` (R; pool; moment sprung (40 characters); state S3; wave 2; not yet: Fits compost, water and leaves)

- (A1) Not scenery, then.  _18 characters_
- (A2) It was waiting for us.  _22 characters_
- (B1) It moved.  _9 characters_
- (B2) Everything here is something.  _29 characters_
- (C1) Everything here is getting up.  _30 characters_
- (C2) It moved. All of it.  _20 characters_

## pool.reveal.after: 1 clips (kr_lantern_pool_reveal_after_1 to _1)
`pool.reveal.after` (R; pool; moment after (110 characters); state S3; wave 2; not yet: Fits compost, water and leaves)

- (A1) The rest of it is only scenery. I think.  _40 characters_
- (A2) Quiet now. Nothing else in the view is moving.  _46 characters_
- (B1) Nothing here is only scenery. I keep having to learn that.  _58 characters_
- (B2) Leave anything lying still in a garden, and something moves in.  _63 characters_
- (C1) Hidden in plain sight, and I looked straight at it.  _51 characters_
- (C2) I took that for scenery. This ship does not seem to keep any.  _61 characters_

## pool.broke.after: 3 clips (kr_lantern_pool_broke_after_1 to _3)
`pool.broke.after` (R; pool; moment after (110 characters); state S1; needs_said voice.broke_first; wave 1; not yet: Praise, dry. The party did something clever)

- (A1) You knocked first. They had not planned for that.  _49 characters_
- (A2) Caught them before they were ready. Good.  _41 characters_
- (A3) Neatly done. They were still waiting for their moment, and you took it.  _71 characters_
- (A4) That is the proper order of things: you first, then them.  _57 characters_
- (A5) The ship had that planned, and you arrived ahead of the plan.  _61 characters_
- (B1) You opened it before it opened itself. I approve.  _49 characters_
- (B2) They were still getting up when you arrived. Arriving early is a good habit.  _76 characters_
- (B3) You are learning the ship's handwriting. It will not like that.  _63 characters_
- (B4) I do like it when the surprise goes the other way.  _50 characters_
- (B5) Caught in their own doorway, before they could stretch.  _55 characters_
- (C1) You let them out on your terms. They did not care for the terms.  _64 characters_
- (C2) Opened early, and caught standing. That is how it should be done.  _65 characters_
- (C3) You knocked first. They were not ready to receive visitors.  _59 characters_
- (C4) They never quite got started. I have no complaints.  _51 characters_
- (C5) That is the right way round: you surprise them.  _47 characters_

## kr_lantern_event_threeway_first
`event.threeway_first` (R; once; state S1; wave 1)

- A (new): They are busy with each other. I suggest we arrive late.  _[Low, dry; a beat before "I suggest".]_
- B (new): The ship's tenders and its stock are fighting. Let them finish before we introduce ourselves.  _[Calm; mock courtesy on "introduce ourselves".]_
- C (new): Those machines prune whatever grows out of place, and the creatures fight back. Let them tire each other.  _[Even, observational; the advice plain.]_

## pool.threeway: 3 clips (kr_lantern_pool_threeway_1 to _3)
`pool.threeway` (R; pool; state S1; wave 1)

- (A1) One fewer, and not by us. I will allow it.  _42 characters_
- (A2) Somebody else's quarrel. I am content to watch.  _47 characters_
- (A3) That one died of local politics.  _32 characters_
- (A4) The ship is thinning its own stock. Very considerate of it.  _59 characters_
- (A5) Let them carry on. We are in no hurry.  _38 characters_
- (B1) That one will not trouble us. Somebody else got there first.  _60 characters_
- (B2) One fewer, and not by us. I will not complain.  _46 characters_
- (B3) Neither side is winning, which suits us.  _40 characters_
- (B4) They do our work for us and never ask for a share.  _50 characters_
- (B5) The garden is thinning itself out. I will not interfere.  _56 characters_
- (C1) They have saved us some trouble. They did not mean to.  _54 characters_
- (C2) Somebody else's fight. I am content to watch it.  _48 characters_
- (C3) Both sides want us dead, and they keep getting distracted.  _58 characters_
- (C4) There goes another. The ship is very bad at keeping the peace in its own garden.  _80 characters_
- (C5) One fewer, and none of it our doing. I could get used to this.  _62 characters_

## pool.sweep: 2 clips (kr_lantern_pool_sweep_1 to _2)
`pool.sweep` (R; pool; state S3; until 121060; needs_said voice.sweep_first; wave 1)

- (A1) The pruning crews are out again. They are nothing if not regular.  _65 characters_
- (A2) Another sweep. Let it reach the stock before it reaches us.  _59 characters_
- (A3) Tidying again. This garden has never once been tidy enough.  _59 characters_
- (B1) Here come the shears again.  _27 characters_
- (B2) Pruning again. With luck it will start on the stock.  _52 characters_
- (B3) The deck is never quite tidy enough for them.  _45 characters_
- (C1) Another sweep. Stand aside and let it do the stock first.  _57 characters_
- (C2) The shears are out again. They do not take requests.  _52 characters_
- (C3) Here comes the pruning. It has no favourites, which is the one fair thing about it.  _83 characters_

## kr_lantern_event_decant_first
`event.decant_first` (R; once; state S3; wave 1)

- A (new): The bank has decanted. New stock, still damp, and already looking at us.  _[Observational; slower on "looking at us".]_
- B (new): So that is what a bank does. It pours out young the way a tap pours water.  _[Flat.]_
- C (new): That bank just decanted a batch. A moment ago they did not exist, and already they dislike us.  _[Even; dry on the last clause.]_

## kr_lantern_event_bank_first
`event.bank_first` (R; once; state S3; wave 1; not yet: No halfway line (cut 3 of 3 on Hesper))

- A (new): Shut, and it stays shut. Whatever it was about to make can stay unmade.  _[Satisfied, even.]_
- B (new): That bank is shut, and it stays shut. This corner of the deck just got quieter.  _[Plain.]_
- C (new): That bank is shut for good. Nothing more will come out of it.  _[Plain.]_

## kr_lantern_event_post_first
`event.post_first` (R; once; state S5; wave 3)

- A (new): The post is down and its Tillers have parked. No orders, so they wait. I know how that is.  _[Even; the last sentence quiet, not sad.]_
- B (new): The post is down, and its two Tillers have parked. Without it, they have no idea where the field is.  _[Dry.]_
- C (new): The post is down, and its Tillers have parked. They will wait for instructions that are not coming.  _[Plain; the last clause quieter.]_

## kr_lantern_event_leak_thrown
`event.leak_thrown` (R; once; state S0; wave 1)

- A (new): That crack breathes out hard enough to move all of us. I would walk round the next one.  _[Practical, a little ruffled.]_
- B (new): You flew after all. I would not make a habit of that method.  _[Dry; a beat after "after all".]_
- C (new): That was a leak. They throw harder than they look.  _[Plain, a little rueful.]_

## kr_lantern_event_regard_hit
`event.regard_hit` (R; once; state S6; until 121061; wave 3)

- A (new): That was the lamp. It burns where you stand; keep moving.  _[Urgent, level.]_
- B (new): It sterilises the field. It does not ask what is standing in it.  _[Cold, level.]_
- C (new): It caught you. Out of the circle; the lamp never stops looking.  _[Urgent but even.]_

## pool.regard_dodged: 2 clips (kr_lantern_pool_regard_dodged_1 to _2)
`pool.regard_dodged` (R; pool; state S6; until 121061; wave 3)

- (A1) Missed. I would not tell it.  _28 characters_
- (A2) Well aimed, at nothing at all.  _30 characters_
- (A3) A patch of empty field, sterilised. It will never trouble anyone again.  _71 characters_
- (B1) Missed. It will try again; it has nothing else to do.  _53 characters_
- (B2) That circle of field is very clean now. I am glad you were not in it.  _69 characters_
- (B3) It burned an empty circle. The lamp has never been good with things that move.  _78 characters_
- (C1) Missed. It does not seem to learn from that.  _44 characters_
- (C2) A very bright patch of empty ground. Keep moving.  _49 characters_
- (C3) Another miss. I would not mention it to the lamp; it might try harder.  _70 characters_

## kr_lantern_event_flour_lit
`event.flour_lit` (R; once; state S5; wave 3)

- A (new): The ship stored its flour in the air. That was never going to end well.  _[Dry; the second sentence weary.]_
- B (new): I will assume you meant that.  _[Deadpan, slow.]_
- C (new): I did say only if you meant it. I will assume you meant it.  _[Flat; a beat before "I will assume".]_

## kr_lantern_event_spore
`event.spore` (R; once; state S5; wave 3)

- A (new): One sac, and then its neighbours. They are a sociable growth.  _[Dry.]_
- B (new): The spores do not trouble anything that grows here. Only us.  _[Plain.]_
- C (new): Spores. The Rot's own stock breathes them happily. You will not.  _[Plain; "You will not." flat.]_

## kr_lantern_event_mill_sweep
`event.mill_sweep` (R; once; state S5; wave 3)

- A (new): The sweep keeps turning, whoever is in the way. Mind the arms.  _[Practical.]_
- B (new): The sweep does not stop for us. The levers in the corner bays might stop it for a while.  _[Practical.]_
- C (new): The sweep has right of way in here. It always has.  _[Dry.]_

## kr_lantern_event_drum
`event.drum` (R; once; state S5; wave 3)

- A (new): The Combine is threshing again. It does not check what it threshes.  _[Flat.]_
- B (new): The drum threshes whatever it is given. Nobody told it to be particular.  _[Flat.]_
- C (new): The drum is turning again. It does not know grain from us.  _[Even.]_

## kr_lantern_event_flare
`event.flare` (R; once; state S5; wave 4)

- A (new): So that is what the shutters are for.  _[Realising; plain.]_
- B (new): The flare is the lamp itself, this close. Keep to the shutters' shade when it comes.  _[Practical.]_
- C (new): That is the flare. Shade under a shutter, and cross between them in the dark.  _[Practical, quick.]_

## kr_lantern_event_coolant
`event.coolant` (R; once; state S1; wave 2)

- A (new): Coolant: colder than the ice it cools. Stay on the bridges.  _[Practical.]_
- B (new): Coolant. It carries the ship's heat away, and it is not fussy about whose.  _[Dry.]_
- C (new): That coolant is not water, whatever it looks like. Stay out of the channels.  _[Plain.]_

## kr_lantern_event_honey_wade
`event.honey_wade` (R; once; state S3; wave 2)

- A (new): Honey. It holds the feet; we will be slow until we are through.  _[Plain.]_
- B (new): Honey to the knee. It slows us, not them. The hive was built for its own.  _[Plain.]_
- C (new): Honey to the knee. It slows us and not the bees, which must be the point of it.  _[Dry.]_

## kr_lantern_event_mist
`event.mist` (R; once; state S3; wave 1)

- A (new): Mist to the knee, and something moving through it. I would keep my eyes low.  _[Low, careful.]_
- B (new): Mist, on a timer. The mantises seem to know the schedule better than we do.  _[Dry.]_
- C (new): The mist is for the plants. The mantises have found another use for it.  _[Even, a little wary.]_

## kr_lantern_event_breath_out
`event.breath_out` (R; once; state S1; wave 1; not yet: After the engine's "You are drowning!")

- A (new): Up. The air is all up there.  _[Quick, dry, a beat after "Up".]_
- B (new): Up. Air first. Whatever is down there will still be down there when you can breathe.  _[Firm, then kinder.]_
- C (new): Up. Whatever is down there will keep.  _[Quick, firm; the second sentence dry.]_

## kr_lantern_event_honey_tap
`event.honey_tap` (R; once; state S3; wave 2)

- A (new): Stronger and slower. The bees seem to manage on it.  _[Dry.]_
- B (new): Strong and slow until you rest. The bees have built a whole way of life on it.  _[Dry.]_
- C (new): Strong honey: harder blows and slower feet until you rest. I would not drink it before a long walk.  _[Practical; dry on the advice.]_

## kr_lantern_event_sap_tap
`event.sap_tap` (R; once; state S3; wave 2)

- A (new): The tree's sap. It has filled your spells to the brim.  _[Plain.]_
- B (new): The tree's sap. Your spells are full again. It gives once a day, and gives freely.  _[Plain.]_
- C (new): Sap of the First Tree. Your magic is full again. The Tree will not miss a cupful.  _[Even.]_

## kr_lantern_event_dew_basin
`event.dew_basin` (R; once; state S3; wave 1)

- A (new): Dew from a morning that never ends. It cures what ails you, once a day.  _[Gentle.]_
- B (new): The dew cures what ails you. It was put here for the stock, but it does not check.  _[Dry.]_
- C (new): Dew off the sky panels. It clears poison, sickness and weakness, once a day.  _[Plain.]_

## kr_lantern_event_windfall_drunk
`event.windfall_drunk` (R; once; state S5; wave 3)

- A (new): One of you has found the fermented windfall. Autumn has its compensations.  _[Dry, indulgent.]_
- B (new): That windfall lay too long. It is the only thing on this ship I have seen go off.  _[Dry.]_
- C (new): That pile had fermented. I cannot drink, and for once I do not envy you.  _[Dry, at her own expense.]_

## kr_lantern_event_smoker
`event.smoker` (R; once; state S3; wave 2)

- A (new): The swarm has calmed. Briefly. Bees do not stay fooled.  _[Even; "Briefly." alone.]_
- B (new): The smoke calms them, for a while. I would use the while.  _[Practical.]_
- C (new): Smoke. The bees forget why they were angry, for a little while. Use it.  _[Plain.]_

## kr_lantern_event_handcar
`event.handcar` (R; once; state S3; wave 1)

- A (new): The handcar. It is not flying, but it is not walking either.  _[Light, dry.]_
- B (new): That is the first ride it has given in a very long time. It did not seem to mind.  _[Warm.]_
- C (new): We have arrived, and I did not have to push. I approve of this railway.  _[Light, flat.]_

## kr_lantern_ripe_a
`voice.ripe_a` (S; in_turn; state S3; wave 1; not yet: The unvoiced ripe_one or ripe_many follows as text, with the place or the count)

- A (new): Ripe fruit, waiting for you.  _[Plain, short.]_
- B (new): Ripe fruit, waiting for you.  _[Plain, brief.]_
- C (new): Fruit is ready. It will wait for you; it has nothing better to do.  _[Plain, then dry.]_

## kr_lantern_ripe_b
`voice.ripe_b` (S; in_turn; state S3; wave 1; not yet: The unvoiced ripe_one or ripe_many follows as text, with the place or the count)

- A (new): Something you planted is ready. It will keep until you come for it.  _[Plain.]_
- B (new): Something you planted is ready.  _[Plain, brief.]_
- C (new): Something of yours is ripe. I keep an eye on it for you.  _[Warm, plain.]_

## kr_lantern_event_fruit_first
`event.fruit_first` (R; once; state S3; wave 1)

- A (new): The first fruit. What it gives stays with you for good.  _[Plain, a little pleased.]_
- B (new): One fruit, and something in you is stronger for good. That is the garden at its best.  _[Warm.]_
- C (new): That will not wear off. It is the first thing here grown for your benefit.  _[Quiet, pleased.]_

## kr_lantern_event_fruit_full
`event.fruit_full` (R; once; state S3; wave 1)

- A (new): That is all of that fruit one body can use. The rest is for the others.  _[Plain.]_
- B (new): That is all one body can take of that kind. Share the rest.  _[Practical.]_
- C (new): Ten of one kind is the limit. Past it the fruit is only fruit.  _[Plain; dry on the last clause.]_

## kr_lantern_event_tree_bare
`event.tree_bare` (R; once; state S3; wave 1)

- A (new): That tree has given everything it had. It stays, and it is still yours.  _[Gentle.]_
- B (new): Bare, and staying. It is yours, and it will stand here after we have gone.  _[Warm, slow.]_
- C (new): It has given all it had. It will stand there now and do nothing, which it has earned.  _[Gentle.]_

## kr_lantern_event_type_planted
`event.type_planted` (R; once; state S3; wave 1)

- A (new): A type seed, back in its own bed. The first of a kind, giving a little back.  _[Quiet respect.]_
- B (new): The type seed is back in its own bed, under its own name. Whatever grows there grew here first.  _[Respectful.]_
- C (new): The type seed is in its bed. The first of its kind grows again, and each of you may eat from it once.  _[Quiet respect.]_

## kr_lantern_event_seed_first
`event.seed_first` (R; once; state S1; wave 1)

- A (new): A seed. The creatures here carry them. Keep it; I suspect it wants planting.  _[Curious.]_
- B (new): A seed. Keep it; something on this ship will want it planted.  _[Plain.]_
- C (new): That one was carrying a seed. Keep it; something here will want to grow it.  _[Plain.]_

## kr_lantern_event_griffin_tube
`event.griffin_tube` (R; once; moment sprung (40 characters); state S1; wave 1)

- A (new): That tube was not empty.  _[Quick, low.]_
- B (new): That tube is opening by itself.  _[Quick, tense.]_
- C (new): The middle tube is cracking. By itself.  _[Quick, low.]_

## kr_lantern_event_thawed_wakes
`event.thawed_wakes` (R; once; moment sprung (40 characters); state S1; wave 1)

- A (new): It is coming out of the wall.  _[Quick.]_
- B (new): Something in the ice is awake.  _[Hushed, quick.]_
- C (new): It is coming out of the wall.  _[Quick, plain.]_

## kr_lantern_event_shelves
`event.shelves` (R; once; moment sprung (40 characters); state S1; wave 1)

- A (new): The room is rearranging itself.  _[Quick, level.]_
- B (new): It is rearranging the furniture.  _[Dry, quick.]_
- C (new): It is rearranging the room.  _[Flat.]_

## kr_lantern_event_engine_start
`event.engine_start` (R; once; moment sprung (40 characters); state S5; wave 3)

- A (new): It still runs.  _[Flat, a little awed.]_
- B (new): Harvest time, apparently.  _[Flat.]_
- C (new): It runs. It actually runs.  _[Low; the second sentence slower.]_

## kr_lantern_event_island
`event.island` (R; once; moment sprung (40 characters); state S3; wave 2)

- A (new): The island is getting up.  _[Flat.]_
- B (new): That island has legs.  _[Flat.]_
- C (new): That is not an island.  _[Quick, flat.]_

## kr_lantern_event_rebirth
`event.rebirth` (R; once; state S3; wave 5)

- A (new): It rose from its own ash. Something in this dome must be meant for putting fires out.  _[Practical, urgent under it.]_
- B (new): It rose again. Something in this dome must be meant to put fires out.  _[Thoughtful.]_
- C (new): It rose again. Something in this dome must be meant to put fires out; it is a garden, after all.  _[Even; thinking aloud.]_

## kr_lantern_event_death_wake_1
`event.death_wake` (R; in_turn; state S0; wave 1; not yet: Needs lane W to say whether the on-load hook can tell a death; cut if not)

- A (new): Awake again. We will try that part differently.  _[Kind, level.]_
- B (new): You are awake. Good. I did not enjoy the wait.  _[Relieved, held down.]_
- C (new): You are back on your feet. I would rather not watch that again.  _[Quiet, plain.]_

## kr_lantern_event_death_wake_2
`event.death_wake` (R; in_turn; state S0; wave 1; not yet: Needs lane W to say whether the on-load hook can tell a death; cut if not)

- A (new): Up you get. I kept your place.  _[Warm, brief.]_
- B (new): Back on your feet. Let us try that part again, differently.  _[Level.]_
- C (new): Awake again. Something here mended you. Best not to ask what.  _[Low, dry.]_

## kr_lantern_manifest_skipped
`voice.manifest_skipped` (S; once; state S5; unless 121004; wave 3; not yet: The Sun Rail door's short reason (progression.md 2); lane W adds the key (PLAN.md 10.17))

- Baseline: This ship is bound for Enroth, to plant it, and it thinks the bed is cleared. We turn its calendar before it arrives.
- A (new): This door carries the ship's orders, in my makers' hand: replant your world, and clear it first.  _[Slow, cold; no joke.]_
- B (new): This door carries the ship's orders: plant Enroth on arrival, and clear the bed first. That is why we climb.  _[Low, plain.]_
- C (new): This door carries the ship's orders: Enroth, planting on arrival. A nursery clears its bed before it plants.  _[Slow, plain; no colour.]_

## kr_lantern_event_fallow_first
`event.fallow_first` (S; once; state S8; wave 4; not yet: Summer on the other deck)

- A (new): Summer, for the first time. No more petals; the deck has finally moved on.  _[Soft, pleased.]_
- B (new): Summer, at last. Spring had been waiting a very long time to hand it over.  _[Warm, slow.]_
- C (new): Summer. This deck has never had one, and it seems to know exactly what to do.  _[Wonder under the deadpan.]_

## kr_lantern_event_fallow_last
`event.fallow_last` (S; once; state S8; wave 4; not yet: Snow that does not settle)

- A (new): Snow on the stubble. It does not settle yet. Give it a year; it has those now.  _[Gentle; a beat before "it has those now".]_
- B (new): Snow on Lastleaf. It will not settle; the ground is still warm from all that afternoon.  _[Wonder.]_
- C (new): Snow, on the stubble. It does not settle yet. Give it a winter or two.  _[Soft.]_

## kr_lantern_event_gardeners_neutral
`event.gardeners_neutral` (R; once; state S8; wave 4)

- A (new): It walked past us. The year has turned, and we are no longer on its list.  _[Quiet, relieved.]_
- B (new): It walked straight past us. We are not weeds any more. I could get used to that.  _[Warm under the dryness.]_
- C (new): It walked past us. We are not on its list any more.  _[Flat, faintly relieved.]_

## twin.known: 2 clips (kr_lantern_twin_known_1 to _2)
`twin.known` (S; once; state S0; needs 120000; wave 1; not yet: At most two rows besides arrival_known get a twin that mentions Hesper; the writers choose which)

- (A1) [directive.lock] Firstleaf. Spring for a thousand years. After Hesper, green takes getting used to. I have lit a beacon lamp.
- (A2) [event.threeway_first] On Hesper, everything wanted us. Here they want each other first. I find that a relief.
- (B1) [directive.leaks] Last leak plugged. The hull is whole. I never once got to say that about anything on Hesper.
- (B2) [event.gardeners_neutral] It walked straight past us. On Hesper, nothing ever did us that kindness.
- (C1) [voice.first_directive] There is a glow north of this gate. After Hesper I assumed fire; it is not fire. Follow the heated track.
- (C2) [directive.banks_first] Last bank shut. Nothing more will be decanted on this deck. On Hesper we had to burn the pods.

## kr_lantern_place_limb
`place.limb` (R; once; state S1; needs 121001; wave 1)

- A (new): The hull curves away into stars. From here you would never guess there was spring under your feet.  _[Quiet wonder.]_
- B (new): The ice simply ends here, and the stars go on beneath it. I have never seen my makers' work from outside.  _[Slow, quiet.]_
- C (new): From here it makes a convincing moon. It is the ship's own air, frozen onto the hull.  _[Quiet, plain.]_

## kr_lantern_place_glass
`place.glass` (R; once; state S1; wave 1; not yet: The Skylight's glass on a later visit)

- A (new): The valley is still down there. I keep checking.  _[Soft.]_
- B (new): I still look down every time we cross. I expect I always will.  _[Soft.]_
- C (new): The valley is still under our feet. I have not got used to it. I do not intend to.  _[Soft.]_

## kr_lantern_place_lift
`place.lift` (R; once; state S2; wave 1)

- A (new): Down we go. Frost above, moss below. Somewhere in between, the ship changes its mind.  _[Light, unhurried.]_
- B (new): The frost is turning to moss. Somewhere below us, it is warm.  _[Quiet wonder.]_
- C (new): Frost above, moss below. We are going down into something warm.  _[Plain, a little hopeful.]_

## kr_lantern_place_tree
`place.tree` (R; once; state S3; wave 2)

- A (new): The First Tree. I have seen smaller hills.  _[Deadpan.]_
- B (new): The First Tree. Everything else on this deck was planted in its shade.  _[Respectful.]_
- C (new): The First Tree. Everything on this deck was planted to be near it.  _[Plain.]_

## kr_lantern_place_fall
`place.fall` (R; once; state S3; wave 1)

- A (new): Snow, on a spring deck. There is a broken panel up there. Even the ship lets something slip.  _[Observational.]_
- B (new): Snow, through a broken sky panel. This deck's only winter.  _[Quiet; a beat before "This deck's".]_
- C (new): Snow, in spring. A panel is broken up there, and a little of the outside is getting in.  _[Plain.]_

## kr_lantern_place_season_lock
`place.season_lock` (R; once; state S3; wave 2)

- A (new): Spring on one side, autumn on the other. We are about to skip summer.  _[Light.]_
- B (new): Between spring and autumn. The ship kept them a wall apart, and never let either through.  _[Quiet.]_
- C (new): Between seasons. Spring behind us, autumn ahead, and the lamp over both.  _[Hushed.]_

## kr_lantern_place_swath
`place.swath` (R; once; state S5; wave 3)

- A (new): One mown path, straight as a rule, and not a stalk cut either side of it.  _[Observational, plain.]_
- B (new): It mowed one row and stopped, and has stood here since. I know something about that.  _[Quiet; the last sentence lower.]_
- C (new): One mown strip through all that grain, and the Combine at the end of it. It stopped mid-row.  _[Plain.]_

## kr_lantern_place_midden
`place.midden` (R; once; state S5; wave 3)

- A (new): The Midden, where the ship puts what it has finished with. It has finished with a great deal.  _[Dry.]_
- B (new): The smell is the ship's own. Even a garden this tidy has a back corner.  _[Dry.]_
- C (new): The Midden. It smells, I am told. I have no way to check, and I am grateful.  _[Dry, at her own expense.]_

## kr_ship_specimen
`ship.D01-1` (ship; each_open; the ship, 30 characters; state S2; wave 1)

- Baseline: This specimen is out of its bed.
- A (rewrite): Specimen out of its bed.  _[Calm, administrative.]_
- B (rewrite): Specimen out of its bed.  _[Calm public notice.]_
- C (rewrite): Specimen out of its bed.  _[Calm, clerical.]_

## kr_ship_reader
`ship.D02-3` (ship; each_open; the ship, 30 characters; state S1; wave 1)

- Baseline: Unscheduled reader.
- A (keep): Unscheduled reader.  _[Calm.]_
- B (keep): Unscheduled reader.  _[Calm public notice.]_
- C (keep): Unscheduled reader.  _[Calm, clerical.]_

## kr_ship_overdue
`ship.D04-2` (ship; each_open; the ship, 30 characters; state S3; wave 1)

- Baseline: This bed is overdue.
- A (keep): This bed is overdue.  _[Calm.]_
- B (keep): This bed is overdue.  _[Calm public notice.]_
- C (keep): This bed is overdue.  _[Calm.]_

## kr_ship_clearing
`ship.D06-3` (ship; each_open; the ship, 30 characters; state S3; wave 2)

- Baseline: Clearing.
- A (keep): Clearing.  _[Calm.]_
- B (keep): Clearing.  _[Calm public notice.]_
- C (keep): Clearing.  _[Calm.]_

## kr_ship_start
`ship.D12-3` (ship; each_open; the ship, 30 characters; state S5; wave 3)

- Baseline: Unscheduled start.
- A (keep): Unscheduled start.  _[Calm.]_
- B (keep): Unscheduled start.  _[Calm public notice.]_
- C (keep): Unscheduled start.  _[Calm.]_

## kr_ship_d03_1
`ship.D03-1` (ship; each_open; the ship, 30 characters; state S1; wave 2)

- A (new): De-icing crew to the gallery.  _[Calm.]_
- B (new): Pest control in progress.  _[Calm public notice.]_
- C (new): Web removal in progress.  _[Calm.]_

## kr_ship_d08_1
`ship.D08-1` (ship; each_open; the ship, 30 characters; state S5; wave 3)

- A (new): Seed drift lowered. Resuming.  _[Calm.]_
- B (new): Drift lowered. Resuming work.  _[Calm public notice.]_
- C (new): Tillage resumed.  _[Calm.]_

## kr_ship_d12_1
`ship.D12-1` (ship; each_open; the ship, 30 characters; state S5; wave 3)

- A (new): Hopper crew to the belts.  _[Calm.]_
- B (new): Belt crew deployed.  _[Calm public notice.]_
- C (new): Harvest crew deployed.  _[Calm.]_

## kr_ship_d13_1
`ship.D13-1` (ship; each_open; the ship, 30 characters; state S5; wave 4)

- A (new): Hatch open. Lowering mirrors.  _[Calm.]_
- B (new): Panel open. Lowering mirrors.  _[Calm public notice.]_
- C (new): Mirrors to station.  _[Calm.]_

## kr_ship_d13_2
`ship.D13-2` (ship; each_open; the ship, 30 characters; state S5; wave 4)

- A (new): Raising the burning glass.  _[Calm.]_
- B (new): Focusing.  _[Calm public notice.]_
- C (new): Glasses up for the flare.  _[Calm.]_

## kr_ship_d14_3
`ship.D14-3` (ship; each_open; the ship, 30 characters; state S7; wave 4)

- A (new): Harvest ring: tilling.  _[Calm.]_
- B (new): Ground preparation.  _[Calm public notice.]_
- C (new): Turning the soil.  _[Calm.]_

## kr_ship_f_2
`ship.F-2` (ship; each_open; the ship, 30 characters; state S3; wave 2)

- A (new): Second ring: trimming.  _[Calm.]_
- B (new): This hedge is overgrown.  _[Calm public notice.]_
- C (new): Hedge maintenance: resuming.  _[Calm.]_

## kr_ship_l_1
`ship.L-1` (ship; each_open; the ship, 30 characters; state S5; wave 3)

- A (new): Field bays open. Harrowing.  _[Calm.]_
- B (new): Autumn tillage.  _[Calm public notice.]_
- C (new): Field bays open. Harrowing.  _[Calm.]_

## kr_ship_sweep_a
`ship.sweep_a` (R; once_a_stay; the ship, 30 characters; state S3; wave 1)

- A (new): Pruning round begins.  _[Calm.]_
- B (new): Pruning round commencing.  _[Calm public notice.]_
- C (new): Pruning sweep: commencing.  _[Calm.]_

## kr_ship_sweep_b
`ship.sweep_b` (R; once_a_stay; the ship, 30 characters; state S3; wave 1)

- A (new): Beds under review.  _[Calm.]_
- B (new): Scheduled pruning.  _[Calm public notice.]_
- C (new): Thinning the beds.  _[Calm.]_

## kr_ship_decant
`ship.decant` (R; once; the ship, 30 characters; state S3; wave 1)

- A (new): Decanting. Young to the beds.  _[Calm.]_
- B (new): Decanting new stock.  _[Calm public notice.]_
- C (new): Batch decanted.  _[Calm.]_

## kr_ship_season_lock
`ship.season_lock` (R; once; the ship, 30 characters; state S3; wave 2)

- A (new): Season Lock open.  _[Calm.]_
- B (new): Season Lock opening.  _[Calm public notice.]_
- C (new): Season Lock open.  _[Calm.]_

## kr_ship_lift
`ship.lift` (R; once; the ship, 30 characters; state S2; wave 1)

- A (new): Lift to the beds.  _[Calm.]_
- B (new): Lift descending to Firstleaf.  _[Calm public notice.]_
- C (new): Descent to the beds.  _[Calm.]_

## kr_ship_flare
`ship.flare` (R; once; the ship, 30 characters; state S5; wave 4)

- A (new): Flare. Shade the seedlings.  _[Calm.]_
- B (new): Flare cycle begins.  _[Calm public notice.]_
- C (new): Lamp flare: scheduled.  _[Calm.]_

## kr_ship_helm
`ship.helm` (R; once; the ship, 30 characters; state S7; wave 4)

- A (new): Unscheduled gardener.  _[Calm, unchanged.]_
- B (new): Helm accepted. New tender.  _[Calm public notice.]_
- C (new): Helm: awaiting instructions.  _[Calm.]_

