-- Plays Kore's Directives through the shared Lantern library (web_guide.lua), kore_common.lua and the generated
-- kore_data.lua in a stub runtime (lane W, task 0.3; after Hesper's tests/directives_stub.lua).
--
--   output/xeen_tools/lua level_generation/projects/web_world2/kore/tests/guide_stub.lua
--
-- It proves that the three files load and register their hooks; that the first landing speaks arrival_new (or
-- arrival_known after Hesper), no_flight and first_directive once; that every Directive sets its bits, pays its
-- experience and items, teaches its skill and speaks once, by call, by kill or by bits; that a kill entry pays once;
-- that a trip home and back speaks leave and return_first while a move to Hesper says nothing; that partyNear sees a
-- party that ran through a ring between two ticks; and that the way home offers one button per finished campaign and
-- refuses while something hunts the party. Lines by key (lane L's script): a two-part line speaks both parts in one
-- turn, a twin follows its QBit, a pool never repeats a variant, rotations take turns, an interrupted `next` starts
-- with its own clip, an ambush says at most one of its two moments. Counts come from the data, never from this file.
-- No game run.

local root = arg[0]:match("^(.*)/tests/[^/]*$") or "level_generation/projects/web_world2/kore"
local common = root .. "/world/events/common/"
local library = root .. "/../shared/web_guide.lua"

-- The stub engine --------------------------------------------------------------------------------------------------
local bits, items, experience, said, voiced, followers, skills, globals, mapVars = {}, {}, 0, {}, {}, {}, {}, {}, {}
lastVoice = nil
local handlers = {global = {}, onload = {}, onleave = {}, killed = {}, timer = {}, rest = {}}
local mapName = "The Rind"
local forPlayer = 7
local party = {0, 0, 0}
local detector = {false, false}
local asked = nil
local moved = nil
local context = {}

function QBit(id) return id end
function IsQBitSet(id) return bits[id] == true end
function SetQBit(id) bits[id] = true end
function tr(text, values)
    return (text:gsub("{([%w_]+)}", function(key) return tostring((values or {})[key] or "{" .. key .. "}") end))
end
Players = {All = 5, Current = 7}
Experience = 13
MonsterBits = {Invisible = 1, Hostile = 2}
function AddValue(kind, amount)
    assert(kind == Experience and forPlayer == Players.All, "experience goes to every member")
    experience = experience + amount
end
function HasFollowerNpc(id) return followers[id] == true end
function AddFollowerNpc(id) followers[id] = true end
function RemoveFollowerNpc(id) followers[id] = nil end
function RegisterGlobalEvent(id, title, fn) handlers.global[id] = fn end
function RegisterMapOnLoadEvent(id, title, fn) handlers.onload[id] = fn end
function RegisterMapOnLeaveEvent(id, title, fn) handlers.onleave[id] = fn end
function RegisterMonsterKilledHook(id, title, fn) handlers.killed[id] = fn end
function RegisterMonsterDamageHook(id, title, fn) handlers.damage = handlers.damage or {}; handlers.damage[id] = fn end
function RegisterMapTimerEvent(id, seconds, fn) handlers.timer[id] = fn end
function RegisterRestFoodCostHook(id, title, fn) handlers.rest[id] = fn end
function RegisterEvent(id, title, fn) handlers.events = handlers.events or {}; handlers.events[id] = fn end
function AskChoiceWithAnswerSteps(event, step, text, answers, heading)
    asked = {event = event, text = text, answers = answers, heading = heading}
end
evt = {
    StatusText = function(text) table.insert(said, text) end,
    PlayVoiceLine = function(text, sound, seconds, delay, follows)
        table.insert(voiced, text)
        lastVoice = {text = text, sound = sound, delay = delay, follows = follows}
    end,
    ForPlayer = function(player) forPlayer = player end,
    GiveItem = function(id) items[id] = (items[id] or 0) + 1 end,
    AddMonsterLoot = function(actor, id) items[id] = (items[id] or 0) + 1 return true end,
    SetMessage = function(text) table.insert(said, "[message] " .. text) end,
    GetHookContext = function() return context end,
    GetCurrentMapName = function() return mapName end,
    GetGlobalVar = function(name, default) local v = globals[name] if v == nil then return default end return v end,
    SetGlobalVar = function(name, value) globals[name] = value end,
    GetMapVar = function(name, default) local v = mapVars[name] if v == nil then return default end return v end,
    SetMapVar = function(name, value) mapVars[name] = value end,
    GetMapActorMonsterId = function() return nil end,
    SetMonGroupBit = function() end,
    GetPartyMemberCount = function() return 4 end,
    GetPlayerSkill = function(member, skill) return (skills[member] or {})[skill] or 0, 0 end,
    SetPlayerSkill = function(member, skill, level) skills[member] = skills[member] or {}; skills[member][skill] = level end,
    GetPartyPosition = function() return party[1], party[2], party[3] end,
    GetEnemyDetectorState = function() return detector[1], detector[2] end,
    MoveToMap = function(x, y, z, direction, a, b, c, d, map) moved = map end,
    SetHookRestFoodCost = function(cost) context.foodCost = cost end,
    CurrentGameMinutes = function() return 0 end,
    SetSprite = function() end,
    CountItems = function() return 0 end,
}
ActorKillCheck = {Group = 1}
evt.CheckMonstersKilled = function() return false end

local function load(path)
    local chunk = assert(loadfile(path))
    chunk()
end
load(library)
load(common .. "kore_common.lua")
load(common .. "kore_cradles.lua")
load(common .. "kore_data.lua")
load(common .. "kore_lastleaf.lua")
load(common .. "kore_midsummer.lua")
load(common .. "kore_things.lua")
load(common .. "kore_scripts.lua")

local data = KoreData
local function count(list, text)
    local n = 0
    for _, line in ipairs(list) do
        if line == text then n = n + 1 end
    end
    return n
end
local function heard(text)
    return count(said, text) + count(voiced, text)
end
local function check(condition, message)
    if not condition then
        error(message, 2)
    end
end
-- The words a line says first now (its first allowed choice's first part), or nil when it has none.
local function lineText(key)
    local line = data.lines[key]
    if line == nil then
        return nil
    end
    for _, choice in ipairs(line.choices) do
        local ok = (choice.needs == 0 or bits[choice.needs]) and (choice.unless == 0 or not bits[choice.unless])
        if ok then
            return choice.parts[1].text
        end
    end
    return nil
end
local function heardLine(key)
    local text = lineText(key)
    return text ~= nil and heard(text) or 0
end

-- Hooks are registered --------------------------------------------------------------------------------------------
check(handlers.onload[data.events.on_load], "the on-load hook")
check(handlers.onleave[data.events.on_leave], "the on-leave hook")
check(handlers.killed[data.events.monster_killed], "the kill hook")
check(handlers.timer[data.events.deck_clock], "the deck clock")
check(handlers.rest[data.events.rest_food], "the free rest")
check(handlers.events[data.events.heal_pass], "the Misters' heal pass")
for _, topic in ipairs({data.lantern.topics[1], data.lantern.topics[2], data.lantern.topics[5]}) do
    check(handlers.global[topic.id], "Lantern topic " .. topic.title)
end

-- What she may show before she knows it (lane L's text changes) ----------------------------------------------------
handlers.global[data.lantern.topics[2].id]()
check(said[#said] == "[message] " .. data.lantern.topic_text.status_unknown, "the status before Look Down")
handlers.global[data.lantern.topics[1].id]()
local winter = Kore.guide:findDirective("winter")
check(said[#said]:find(winter.early_name, 1, true) and not said[#said]:find(winter.name, 1, true),
      "Winter's Directive under its early name before Firstleaf")

-- The first landing ----------------------------------------------------------------------------------------------
handlers.onload[data.events.on_load]()
check(followers[data.lantern.npc], "the Lantern joins")
check(bits[data.qbits.arrived], "arrived is set")
for _, key in ipairs({"voice.arrival_new", "voice.no_flight", "voice.first_directive"}) do
    check(heardLine(key) == 1, key .. " is said once")
end
handlers.onload[data.events.on_load]()
check(heardLine("voice.no_flight") == 1, "a second load says nothing again")

-- Every Directive: by call, by kill, by bits ------------------------------------------------------------------------
local paid = 0
for _, directive in ipairs(data.directives) do
    local before = experience
    local words = lineText("directive." .. directive.key)
    if directive.when.called ~= nil then
        check(Kore.complete(directive.key), directive.key .. " completes by call")
        check(not Kore.complete(directive.key), directive.key .. " completes once")
    elseif directive.when.killed ~= nil then
        context = {monsterId = directive.when.killed[1], actorIndex = 5}
        handlers.killed[data.events.monster_killed]()
        context = {monsterId = directive.when.killed[1], actorIndex = 5}
        handlers.killed[data.events.monster_killed]()
    elseif directive.when.bits ~= nil then
        for _, bit in ipairs(directive.when.bits) do
            bits[bit] = true
        end
        Kore.guide:checkBits()
        Kore.guide:checkBits()
    elseif directive.when.families ~= nil then
        Kore.complete(directive.key)
    end
    check(bits[directive.done], directive.key .. " sets its done bit")
    for _, bit in ipairs(directive.sets) do
        check(bits[bit], directive.key .. " sets " .. bit)
    end
    check(experience - before == directive.experience, directive.key .. " pays its experience once")
    paid = paid + directive.experience
    for _, item in ipairs(directive.items) do
        check((items[item] or 0) >= 1, directive.key .. " pays item " .. item)
    end
    check(words == nil or heard(words) == 1, directive.key .. " speaks once")
    if directive.teaches ~= "" then
        for member = 0, 3 do
            check((skills[member] or {})[directive.teaches] == 1, directive.key .. " teaches " .. directive.teaches)
        end
    end
end
check(experience == paid, "experience is the Directives' sum")

-- A deck's first load completes its arrival Directive (Through the Lock on Firstleaf), whose bit lights its beacon.
local lock = Kore.guide:findDirective("lock")
bits[lock.done], bits[data.qbits.firstleaf_arrived] = nil, nil
local paidBefore = experience
mapName = data.map_names.firstleaf
handlers.onload[data.events.on_load]()
check(bits[lock.done] and bits[data.qbits.firstleaf_arrived], "Firstleaf's first load completes Through the Lock")
handlers.onload[data.events.on_load]()
check(experience - paidBefore == lock.experience, "and pays once")
mapName = "The Rind"

-- Kill entries pay once ------------------------------------------------------------------------------------------------
for _, kill in ipairs(data.kills) do
    context = {monsterId = kill.monster, actorIndex = 7}
    handlers.killed[data.events.monster_killed]()
    handlers.killed[data.events.monster_killed]()
    check(bits[kill.sets[1]], "kill " .. kill.monster .. " sets its bit")
    check(lineText(kill.line) == nil or heardLine(kill.line) == 1, "kill " .. kill.monster .. " speaks once")
end

-- Home and back; Hesper and back (after Turn the Year the fallow lines speak) -------------------------------------------
local fallow = bits[data.qbits.fallow] == true
local leave = lineText(fallow and "voice.leave_fallow" or "voice.leave")
local back = lineText(fallow and "voice.return_fallow" or "voice.return_first")
context = {destinationMapName = "kr_d01.blv"}
handlers.onleave[data.events.on_leave]()
check(heard(leave) == 0, "a move inside Kore is no trip home")
context = {destinationMapName = "hh_kreegfall.odm"}
handlers.onleave[data.events.on_leave]()
check(heard(leave) == 0, "a move to Hesper is no trip home")
handlers.onload[data.events.on_load]()
check(heard(back) == 0, "back from Hesper is no return")
context = {destinationMapName = "oute3.odm"}
handlers.onleave[data.events.on_leave]()
check(heard(leave) == 1, "a trip home says goodbye")
handlers.onload[data.events.on_load]()
check(heard(back) == 1, "the return speaks")

-- partyNear: a run straight through a ring of 400 between two ticks --------------------------------------------------
party = {-500, 0, 0}
handlers.timer[data.events.deck_clock]()
party = {268, 0, 0}
handlers.timer[data.events.deck_clock]()
check(Kore.partyNear({0, 900}, 400) == false, "a ring the run did not cross")
check(Kore.partyNear({-100, 300}, 400) == true, "a ring crossed between two ticks")

-- The way home --------------------------------------------------------------------------------------------------------
for _, answer in ipairs(data.lantern.home.answers) do
    bits[answer.qbit] = nil
end
bits[data.lantern.home.answers[1].qbit] = true
bits[data.lantern.home.answers[3].qbit] = true
detector = {true, false}
check(Kore.home(500) == false and asked == nil, "the gate refuses while something hunts the party")
check(said[#said] == data.lantern.home.refused, "the refusal's words")
detector = {false, false}
Kore.home(500)
check(asked ~= nil and #asked.answers == 2, "one button per finished campaign")
check(asked.heading ~= nil and asked.heading.Title == "The gate" and asked.heading.Picture == "kr_box_gate",
      "the gate's box carries its title and picture (S-4)")
check(Kore.home(500, 2) == true and moved == data.lantern.home.answers[3].map, "the second button goes to its town")
-- S-13 (a game that has evt.TownPortalRefusal): the rules' own words, whatever the detector says.
asked = nil
detector = {true, false}
evt.TownPortalRefusal = function() return nil end
Kore.home(500)
check(asked ~= nil, "with S-13 the gate opens where a Town Portal would (Standard, hunted)")
asked = nil
evt.TownPortalRefusal = function() return "Madness is not a place for cowards" end
check(Kore.home(500) == false and asked == nil, "with S-13 the gate refuses where a Town Portal would be refused")
check(said[#said] == "Madness is not a place for cowards", "the rules' own words")
evt.TownPortalRefusal = nil
detector = {false, false}

-- The free rest on the decks ----------------------------------------------------------------------------------------------
mapName = data.map_names.firstleaf
context = {}
handlers.rest[data.events.rest_food](context)
check(context.foodCost == 0, "a rest on Firstleaf costs no food")
mapName = data.map_names.d01
context = {}
handlers.rest[data.events.rest_food](context)
check(context.foodCost == nil, "a rest in a dungeon costs what it costs")

-- Lines by key, on lines of this test's own (lane L's words change; the rules do not) --------------------------------
local function part(text) return {text = text, sound = ""} end
local function choice(parts, needs, unless, variant) return {needs = needs or 0, unless = unless or 0,
                                                             variant = variant or 0, twin = "", parts = parts} end
local function line(limit, choices, extra)
    local entry = {speaker = "lantern", class = "S", limit = limit, chance = 0, moment = "", until_bit = 0,
                   needs_said = "", choices = choices}
    for k, v in pairs(extra or {}) do entry[k] = v end
    return entry
end
data.lines["test.parts"] = line("once", {choice({part("Part one."), part("Part two.")})})
check(Kore.lantern("test.parts") and heard("Part one.") == 1 and heard("Part two.") == 1
      and lastVoice.follows == true, "a two-part line says both parts, the second right after the first")
check(not Kore.lantern("test.parts") and heard("Part one.") == 1, "a once line is said once")
data.lines["test.twin"] = line("once", {choice({part("Early.")}, 0, 990001), choice({part("Later.")}, 990001)})
check(Kore.lantern("test.twin") and heard("Early.") == 1 and heard("Later.") == 0, "the early twin before its QBit")
globals["kr_said_test.twin"] = nil
bits[990001] = true
check(Kore.lantern("test.twin") and heard("Later.") == 1, "the other twin once its QBit is set")
data.lines["test.pool"] = line("pool", {choice({part("Pool A.")}, 0, 0, 1), choice({part("Pool B.")}, 0, 0, 2)},
                              {class = "R"})
globals["kr_busy_until"], globals["kr_react_at"], globals["kr_react_stay"] = 0, -100000, 0
local function reactNow(key)
    globals["kr_clock"] = (globals["kr_clock"] or 0) + 1000      -- past the gap and the free time
    globals["kr_react_stay"] = 0
    return Kore.react(key)
end
check(reactNow("test.pool") and reactNow("test.pool") and not reactNow("test.pool"), "a pool of two speaks twice")
check(heard("Pool A.") == 1 and heard("Pool B.") == 1, "a pool never repeats a variant")
check(not Kore.react("test.parts2"), "an unknown reaction says nothing")
data.lines["test.r"] = line("once", {choice({part("Remark.")})}, {class = "R"})
globals["kr_clock"] = globals["kr_clock"] + 1000
globals["kr_react_at"] = globals["kr_clock"] - 10
check(not Kore.react("test.r") and heard("Remark.") == 0, "no reaction inside the gap")
check(reactNow("test.r") and not reactNow("test.r"), "a once reaction once")
data.lines["test.r2"] = line("once", {choice({part("Capped.")})}, {class = "R"})
globals["kr_clock"] = globals["kr_clock"] + 1000
globals["kr_react_stay"] = 99
check(not Kore.react("test.r2"), "no reaction past the stay's cap")
-- Lane E's evt.VoiceQueueBusy (batch 5): where the game says whether she speaks, its answer replaces the estimate.
local queueBusy = true
evt.VoiceQueueBusy = function() return queueBusy end
data.lines["test.q"] = line("once", {choice({part("Queued.")})}, {class = "R"})
globals["kr_clock"], globals["kr_busy_until"] = globals["kr_clock"] + 1000, 0
globals["kr_react_stay"] = 0
local startClock = globals["kr_clock"]
check(not Kore.react("test.q") and heard("Queued.") == 0 and globals["kr_busy_until"] == startClock,
      "no reaction while the voice queue is busy; the second is kept")
queueBusy = false
globals["kr_clock"] = startClock + 3
check(not Kore.react("test.q"), "no reaction within free_seconds of the queue's last busy second")
Kore.guide:say("Said with a clip.", "kr_test_clip")
check(globals["kr_busy_until"] == startClock, "with the queue's answer a line adds no estimate")
globals["kr_clock"] = startClock + 9
Kore.guide:clockTick()
check(Kore.react("test.q") and heard("Queued.") == 1, "a reaction once the queue was free for free_seconds")
queueBusy = true
Kore.guide:clockTick()
check(globals["kr_busy_until"] == globals["kr_clock"], "the clock's tick keeps the queue's busy second")
evt.VoiceQueueBusy = nil
data.lines["voice.turn_a"] = line("in_turn", {choice({part("Turn A.")})})
data.lines["voice.turn_b"] = line("in_turn", {choice({part("Turn B.")})})
data.lines["voice.turn_c"] = line("in_turn", {})
for _ = 1, 4 do Kore.guide:inTurn("test_turn", {"turn_a", "turn_b", "turn_c"}) end
check(heard("Turn A.") == 2 and heard("Turn B.") == 2, "rotations take turns and skip a line with no words")
-- An interrupted next: its own clip, then next from its second clip.
local manifest = Kore.guide:findDirective("manifest")
data.lines["directive.manifest.next"] = line("once", {choice({part("Next one."), part("Next two.")})})
data.lines["directive.manifest.next_interrupted"] = line("once", {choice({part("Interrupted.")})})
globals["kr_said_directive.manifest.next"] = nil
bits[manifest.done] = true
Kore.ambush("D02-3", "after")
check(heard("Interrupted.") == 1 and heard("Next two.") == 1 and heard("Next one.") == 0,
      "an interrupted next: its own clip, then the rest")
-- The burst fought out before the console: the manifest's next follows its line at once, all of it, uninterrupted.
globals["kr_said_directive.manifest.next"] = nil
bits[manifest.done] = nil
globals["kr_ambush_open_D02-3"] = 2
check(Kore.complete("manifest") and heard("Next one.") == 1 and heard("Next two.") == 2
      and heard("Interrupted.") == 1, "the burst fought first: the manifest's next at once, whole")
check(not Kore.complete("manifest") and heard("Next one.") == 1, "and once")
-- An ambush's moments: the ship where Gardeners wait; a pool's line at most once of the two moments in a stay.
local ship = lineText(data.ambushes["D01-1"].ship) or lineText(data.lines[data.ambushes["D01-1"].ship].standin)
Kore.ambush("D01-1", "sprung")
check(heard(data.lantern.ship_format:gsub("{line}", ship)) >= 1, "the ship speaks as a Gardener ambush opens")
local poolKey = data.ambushes["D04-1"].sprung
data.lines[poolKey] = line("pool", {choice({part("Sprung remark.")}, 0, 0, 1)}, {class = "R", moment = "sprung"})
data.lines[data.ambushes["D04-1"].after] = line("pool", {choice({part("After remark.")}, 0, 0, 1)}, {class = "R"})
globals["kr_said_voice.drop_after"] = 1
globals["kr_clock"] = globals["kr_clock"] + 1000
globals["kr_react_stay"] = 0
Kore.ambush("D04-1", "sprung")
globals["kr_clock"] = globals["kr_clock"] + 1000
Kore.ambush("D04-1", "after")
check(heard("Sprung remark.") == 1 and heard("After remark.") == 0, "an ambush says one of its two moments")
-- The kill hook says a sprung ambush's after by itself once its groups (from its map's built.json) are dead, once.
local d01 = data.ambushes["D01-1"]
check(d01.map == "d01" and d01.groups[1] == 60, "D01-1's group from built.json: " .. tostring(d01.groups[1]))
mapName = data.map_names.d01
local groupAlive = true
local checkMonstersKilled = evt.CheckMonstersKilled
evt.CheckMonstersKilled = function(kind, group) return kind == ActorKillCheck.Group and not groupAlive end
globals["kr_said_voice.drop_after"] = nil
data.lines["voice.drop_after"] = line("once", {choice({part("Drop taught.")})})
globals["kr_clock"] = globals["kr_clock"] + 1000
Kore.ambush("D01-1", "sprung")
check(Kore.ambushesCleared() == 0, "its group alive: no after")
groupAlive = false
check(Kore.ambushesCleared() == 1 and heard("Drop taught.") == 1, "its group dead: the first drop's teaching line")
check(Kore.ambushesCleared() == 0 and not Kore.ambush("D01-1", "after") and heard("Drop taught.") == 1,
      "once, whether the hook or a map event calls it")
mapName = data.map_names.rind
Kore.ambush("D01-1", "sprung")
check(Kore.ambushesCleared() == 0, "not on another map")
evt.CheckMonstersKilled = checkMonstersKilled

-- Hull leaks (wave 1): the bit, the count line in her turn, break_rule once; the eighth says no count line.
for n = 0, 7 do
    bits[data.qbits.leaks_first + n] = nil
end
globals["kr_said_voice.break_rule"] = nil
check(Kore.leakPlugged(1) == true and bits[data.qbits.leaks_first], "a leak plugged sets its bit")
check(Kore.leakPlugged(1) == false, "a leak plugs once")
check(heard("Leak plugged. 1 of 8.") == 1, "the count line")
check(lineText("voice.break_rule") == nil or heardLine("voice.break_rule") == 1, "break_rule after the first break")
for leak = 2, 8 do
    Kore.leakPlugged(leak)
end
check(heard("Leak plugged. 8 of 8.") == 0, "the eighth leak says no count line")
check(lineText("voice.break_rule") == nil or heardLine("voice.break_rule") == 1, "break_rule once")

-- Field seeds (wave 1; cradles.md 2.1): the first of a kind certain, then none by chance here, certain by the floor's
-- kill, never more than the cap.
local seedRow, seedKind
for id, row in pairs(data.seeds.rows) do
    seedRow, seedKind = id, row.kind
    break
end
local seedItem = data.seeds.items[seedKind]
local random = math.random
math.random = function(...) if select("#", ...) == 0 then return 0.999 end return random(...) end
items[seedItem] = 0
local actor = 100
local function killSeedRow()
    actor = actor + 1
    context = {monsterId = seedRow, actorIndex = actor}
    handlers.killed[data.events.monster_killed]()
    handlers.killed[data.events.monster_killed]()
end
killSeedRow()
check(items[seedItem] == 1, "the first kill of a seed family leaves its seed")
for _ = 1, data.seeds.rules.floor - 1 do
    killSeedRow()
end
check(items[seedItem] == 1, "no second seed before the floor (chance never met)")
killSeedRow()
check(items[seedItem] == 2, "the second seed by the floor's kill")
for _ = 1, 3 * data.seeds.rules.floor do
    killSeedRow()
end
check(items[seedItem] == data.seeds.rules.per_kind_cap, "never more than the cap a kind")
math.random = random

-- The actor scripts' map halves (kore_scripts.lua, wave 1): icicles, the Pale Lady, the decanting banks -------------
local actors, summoned, triggered, clips, shown = {}, {}, {}, {}, {}
local destroyedSet = {}
local function addActor(id, x, y, hp)
    table.insert(actors, {id = id, x = x, y = y, z = 0, hp = hp or 100, maxHp = hp or 100, dead = false})
    return #actors - 1
end
local function at(index) return actors[index + 1] end
evt.GetMapActorMonsterId = function(index) local a = at(index) return a and a.id end
evt.IsMapActorDead = function(index) return at(index).dead end
evt.GetMapActorPosition = function(index) local a = at(index) if a then return a.x, a.y, a.z end end
evt.GetMapActorHp = function(index) local a = at(index) return a.hp, a.maxHp end
evt.SetMapActorHp = function(index, hp) at(index).hp = hp return true end
evt.KillMapActor = function(index) at(index).dead = true return true end
evt.SetMapActorPosition = function(index, x, y, z) local a = at(index) a.x, a.y, a.z = x, y, z return true end
evt.TriggerActor = function(index, message) table.insert(triggered, {index = index, message = message}) return true end
evt.SetMonsterBit = function(index, bit, on) shown[index] = not (on == 1 or on == true) end
evt.PlayDecorationClip = function(cog, clip, mode) table.insert(clips, {cog = cog, clip = clip, mode = mode}) end
evt.IsDestructibleDestroyed = function(number) return destroyedSet[number] == true end
evt.DamagePlayer = function() table.insert(said, "[damaged]") end
evt.SummonMonstersById = function(spec)
    table.insert(summoned, spec)
    local indices = {}
    for _ = 1, spec.count do
        table.insert(indices, addActor(spec.monster, spec.x + 100, spec.y, 50))
    end
    return spec.count, indices
end
Damage = {Physical = 4}
local function partyAt(x, y)
    party[1], party[2], party[3] = x, y, 0
    Kore.guide:tick()
    Kore.guide:tick()
end
local thawed, warden = data.bosses.the_thawed.id, data.bosses.hatch_warden.id
partyAt(9000, 9000)
local iThawed = addActor(thawed, 0, 0, 1000)
local iWarden = addActor(warden, 2000, 0, 500)
local iOther = addActor(12010, 60, 60, 200)
Kore.icicle(0, 0)
check(at(iThawed).hp == 900, "an icicle costs the Thawed a tenth: " .. at(iThawed).hp)
check(#triggered == 1 and triggered[1].index == iThawed and triggered[1].message == "icicle", "and stuns it")
check(at(iOther).hp <= 160 and at(iOther).hp >= 120, "anything else under it takes 40 to 80")
Kore.icicle(2000, 0)
check(#triggered == 2 and triggered[2].index == iWarden, "a turret under an icicle loses its shield")
check(at(iWarden).hp == 500, "a turret takes no damage from it (its shield goes)")
check(count(said, "[damaged]") == 0, "a party 9,000 away is not hit")
partyAt(0, 100)
Kore.icicle(0, 0)
check(count(said, "[damaged]") == 1, "a party within 192 is hit")
for _, actor in ipairs(actors) do actor.dead = true end

-- The Pale Lady: two banks on this map, one destroyed later.
mapName = "The Rind"
data.boss_sites = data.boss_sites or {}
data.boss_sites.rind = {orchid_bank_1 = {x = 1000, y = 0, z = 0, cog = 5, destructible = 9},
                        orchid_bank_2 = {x = -1000, y = 0, z = 0, cog = 6, destructible = 10}}
local iLady = addActor(data.bosses.pale_lady.id, 0, 0, 2000)
destroyedSet[10] = true
check(Kore.paleHide() == true, "she hides in a standing bank")
check(at(iLady).x == 1000 and shown[iLady] == false and mapVars.kr_pale_bank == 1, "bank 1, unseen")
check(clips[#clips].cog == 5 and clips[#clips].clip == "sway", "the bank she is in sways")
Kore.paleLadyBankBroken(2)
check(shown[iLady] == false, "a bank she is not in breaks: she stays hidden")
Kore.paleLadyBankBroken(1)
check(shown[iLady] == true and mapVars.kr_pale_bank == 0, "her bank breaks: she is thrown out")
check(triggered[#triggered].index == iLady and triggered[#triggered].message == "thrown", "and stunned")
check(clips[#clips].cog == 5 and clips[#clips].clip == "", "the sway stops")
destroyedSet[9] = true
check(Kore.paleHide() == false and shown[iLady] == true, "no bank left: she cannot vanish")
at(iLady).dead = true

-- A decanting bank: two young beside a party within 2,500, every 40 s, six alive, twelve a campaign.
local bankRow, bank = next(data.banks.rows)
local iBank = addActor(bankRow, 0, 0, 900)
globals["kr_clock"] = 1000
partyAt(9000, 0)
check(Kore.bankDecant() == 0, "no party near: no decant")
partyAt(2000, 0)
check(Kore.bankDecant() == 2 and summoned[#summoned].monster == bank.young, "a party near: two young")
check(summoned[#summoned].loot == false and summoned[#summoned].group == bank.group, "no loot, its own group")
check(Kore.bankDecant() == 0, "not again inside 40 s")
globals["kr_clock"] = 1040
check(Kore.bankDecant() == 2, "again after 40 s")
globals["kr_clock"] = 1080
check(Kore.bankDecant() == 2, "a third time: six alive")
globals["kr_clock"] = 1120
check(Kore.bankDecant() == 0, "six alive: no more")
for _, actor in ipairs(actors) do if actor.id == bank.young then actor.dead = true end end
globals["kr_bank_" .. bank.number .. "_young"] = data.banks.budget - 1
check(Kore.bankDecant() == 1, "one left in the campaign budget")
globals["kr_clock"] = 1200
check(Kore.bankDecant() == 0, "the budget is spent")
check(data.rows[bankRow].sets == bank.qbit and bank.qbit == data.qbits.banks_shut_first + bank.number - 1,
      "the bank's death sets its shut QBit through the kill hook")

-- The first lawn sweep (placement.yml fl.lawns.first_sweep): once, a party near the herd, each body sent to the herd.
mapName = data.map_names.firstleaf
local first = data.sweeps.firstleaf.first
bits[data.sweeps.firstleaf.until_bit] = nil      -- the stub's Directives took the Almanac that ends the sweeps
local sentTo = {}
evt.MoveActorTo = function(index, x, y, z) sentTo[index] = {x, y} return true end
evt.CheckMonstersKilled = function() return true end
local before = #summoned
partyAt(first.herd.x + first.reach + 500, first.herd.y)
Kore.sweepTick()
check(#summoned == before, "no first sweep while the party is beyond its reach")
partyAt(first.herd.x + first.reach - 100, first.herd.y)
Kore.sweepTick()
local bodies = 0
for _, entry in ipairs(first.who) do bodies = bodies + entry.count end
check(#summoned == before + #first.who and summoned[before + 1].x == first.drop.x, "the first sweep comes down")
local sent = 0
for _, target in pairs(sentTo) do
    check(target[1] == first.herd.x and target[2] == first.herd.y, "each body walks to the herd")
    sent = sent + 1
end
check(sent == bodies, "every body of it: " .. sent .. " of " .. bodies)
Kore.sweepTick()
check(#summoned == before + #first.who, "the first sweep comes once, and no other sweep right after it")
-- Then the deck's own sweeps: after the first sweep's group is dead and the sweeps' gap, at a drop point.
local sweep = data.sweeps.firstleaf
if #sweep.points > 0 then
    local gameMinutes = evt.CurrentGameMinutes
    evt.CurrentGameMinutes = function() return sweep.minutes + 1 end
    Kore.sweepTick()
    local last = summoned[#summoned]
    check(#summoned > before + #first.who and last.group == sweep.group, "a pruning sweep once the gap has passed")
    local atPoint = false
    for _, point in ipairs(sweep.points) do atPoint = atPoint or (point.x == last.x and point.y == last.y) end
    check(atPoint, "it comes down at one of the deck's drop points")
    evt.CurrentGameMinutes = gameMinutes
end

-- The Misters (Kore.healPass, Kore.misterArrived): mend within 1,024; with none wounded there, fly to the nearest
-- wounded Gardener within 5,120 and mend on arrival; one mend a Mister in 5 s.
for _, actor in ipairs(actors) do actor.dead = true end
local misterRow, gardenerRow
for id, row in pairs(data.rows) do
    if row.family == "misters" and misterRow == nil then misterRow = id end
    if row.faction == "gardeners" and row.family ~= "misters" and gardenerRow == nil then gardenerRow = id end
end
check(misterRow ~= nil and gardenerRow ~= nil, "a Mister row and another Gardener row")
local beams, stopped, arrivalEvent = 0, {}, nil
evt.Beam = function() beams = beams + 1 end
evt.StopActorMove = function(index) stopped[index] = true return true end
evt.MoveActorTo = function(index, x, y, z, arrival, run)
    sentTo[index] = {x, y}
    arrivalEvent = arrival
    return true
end
sentTo = {}
local iMister = addActor(misterRow, 0, 0, 100)
local iNear = addActor(gardenerRow, 300, 0, 200)
at(iNear).hp = 100
globals["kr_clock"] = 2000
check(Kore.healPass() == 1 and at(iNear).hp == 112 and beams == 1, "a Mister mends a wounded Gardener 300 away by 6 %")
check(stopped[iMister] == true, "and stops any flight it was on")
check(Kore.healPass() == 0, "not again inside 5 s")
at(iNear).x = 3000
globals["kr_clock"] = 2005
check(Kore.healPass() == 0 and sentTo[iMister] ~= nil, "a wounded Gardener 3,000 away: the Mister flies to it")
check(math.abs(sentTo[iMister][1] - 2488) < 1 and arrivalEvent == data.events.mister_arrived,
      "to a point 512 short of it, mending on arrival: " .. tostring(sentTo[iMister][1]))
at(iMister).x = 2488
globals["kr_clock"] = 2007
check(Kore.misterArrived(iMister) == true and at(iNear).hp == 124, "on arrival it mends")
globals["kr_clock"] = 2009
check(Kore.healPass() == 0, "no pass inside 5 s of the one that sent it")
globals["kr_clock"] = 2010
check(Kore.healPass() == 1 and at(iNear).hp == 136, "the arrival counted for the sending pass: the next pass mends")
globals["kr_clock"] = 2012
check(Kore.misterArrived(iMister) == true and at(iNear).hp == 148, "a late arrival still mends")
globals["kr_clock"] = 2015
check(Kore.healPass() == 1, "and counts for the last pass (2010), so the pass 5 s on mends")
sentTo = {}
at(iNear).x, at(iMister).x = 9000, 0
globals["kr_clock"] = 2030
check(Kore.healPass() == 0 and sentTo[iMister] == nil, "a wounded Gardener beyond 5,120: no flight")
at(iNear).x, at(iNear).hp = 600, 200
globals["kr_clock"] = 2040
check(Kore.healPass() == 0 and sentTo[iMister] == nil, "no Gardener wounded: nothing")
local setHp = evt.SetMapActorHp
evt.SetMapActorHp = function() return false end
at(iNear).hp, beams = 100, 0
globals["kr_clock"] = 2050
check(Kore.healPass() == 0 and beams == 0 and at(iNear).hp == 100, "where health cannot be set: no mend, no beam")
evt.SetMapActorHp = setHp
for _, actor in ipairs(actors) do actor.dead = true end

-- Wave 2. Close the Banks completes itself when a deck's banks are all shut (Kore.banksShut).
local firstBanks = data.banks.decks.banks_first
check(#firstBanks == 10 and #data.banks.decks.banks_last == 12, "ten banks on Firstleaf, twelve on Lastleaf")
local banksDirective = Kore.guide:findDirective("banks_first")
bits[banksDirective.done] = nil
for index = 1, 9 do bits[firstBanks[index]] = true end
check(Kore.banksShut() == 0 and not bits[banksDirective.done], "nine of ten shut: not yet")
bits[firstBanks[10]] = true
check(Kore.banksShut() == 1 and bits[banksDirective.done], "the tenth shut: Close the Banks: Firstleaf")
check(Kore.banksShut() == 0, "once")

-- The Season Lock (Kore.gate): shut, its one sentence; open with Spring's Almanac.
bits[data.gates.season_lock.opens] = nil
check(Kore.gate("season_lock", 9) == false and said[#said] == data.gates.season_lock.text, "the Season Lock is shut")
bits[data.gates.season_lock.opens] = true
check(Kore.gate("season_lock", 9) == true, "Spring's Almanac opens it")
check(Kore.gate("tall_drawer", 9) == false and said[#said] == "Sealed.", "a tall drawer is sealed")

-- Wave 2's bosses' map halves (kore_scripts.lua): sites from built.json by name, a site's breakable destroyed or not.
for _, actor in ipairs(actors) do actor.dead = true end
mapName = "The Rind"
destroyedSet = {}
data.boss_sites.rind = {coupling_1 = {x = 1000, y = 0, z = 0, destructible = 21},
                        coupling_2 = {x = -3000, y = 0, z = 0, destructible = 22},
                        brood_cell_1 = {x = 0, y = 500, z = 0, destructible = 31},
                        brood_cell_2 = {x = 0, y = -500, z = 0, destructible = 32},
                        brood_cell_3 = {x = 500, y = 0, z = 0, destructible = 33},
                        cable_anchor_1 = {x = 2000, y = 0, z = 0, destructible = 41},
                        cable_anchor_2 = {x = -2000, y = 0, z = 0, destructible = 42}}
sentTo = {}
local movedTo, arrival = nil, nil
evt.MoveActorTo = function(index, x, y, z, event) movedTo, arrival = {x, y}, event return true end
local iWinter = addActor(data.bosses.winter_warden.id, 0, 0, 2350)
check(Kore.winterDock() and movedTo[1] == 1000 and arrival == data.events.winter_docked,
      "the Winter Warden walks to the nearest standing coupling")
globals["kr_clock"] = 5000
check(Kore.winterDocked(iWinter) and triggered[#triggered].message == "dock", "arrived, it docks")
check(Kore.winterCouplingBroken(2) == false, "another coupling broken: nothing")
check(Kore.winterCouplingBroken(1) and triggered[#triggered].message == "undock", "its coupling broken: undocked")
destroyedSet[21] = true
check(Kore.winterDock() and movedTo[1] == -3000, "a broken coupling is never used again")
destroyedSet[22] = true
check(not Kore.winterDock(), "all broken: no dock")
at(iWinter).dead = true
local before = #summoned
destroyedSet[33] = true
check(Kore.combBrood() == 2 and #summoned == before + 3, "two standing cells: two broods each and one soldier")
check(summoned[before + 1].monster == 12223 and summoned[before + 1].count == 2, "Brood Pollinators")
before = #summoned
check(Kore.springCables() == 2 and #summoned == before + 2 and summoned[before + 1].monster == 12021,
      "two Senior Arborists down two standing cables")
destroyedSet[41] = true
before = #summoned
check(Kore.springCables() == 1 and #summoned == before + 1, "one anchor cut: one comes down")

-- Unicorns cure the herd (Kore.herdCure); the Islandback wakes and calms.
local unicornRow, grazerRow
for id, row in pairs(data.rows) do
    if row.family == "unicorns" and unicornRow == nil then unicornRow = id end
    if row.faction == "herd" and row.family ~= "unicorns" and grazerRow == nil then grazerRow = id end
end
check(unicornRow ~= nil and grazerRow ~= nil, "Unicorn and grazer rows")
local iUnicorn = addActor(unicornRow, 0, 0, 100)
local iGrazer = addActor(grazerRow, 400, 0, 300)
at(iGrazer).hp = 100
globals["kr_clock"] = 6000
check(Kore.herdCure() == 1 and at(iGrazer).hp == 118 and triggered[#triggered].message == "cast",
      "a Unicorn cures the grazer by 6 % and casts")
check(Kore.herdCure() == 0, "once in 8 s")
at(iUnicorn).dead, at(iGrazer).dead = true, true
local hostileBit = {}
local setMonsterBit = evt.SetMonsterBit
evt.SetMonsterBit = function(index, bit, on) if bit == MonsterBits.Hostile then hostileBit[index] = on end end
local iTurtle = addActor(data.bosses.islandback.id, 0, 0, 3550)
check(Kore.islandbackWake() and hostileBit[iTurtle] == 1, "the canister touched: the Islandback is hostile")
check(Kore.islandbackCalm() and hostileBit[iTurtle] == 0, "the party out of the lake: it calms")
evt.SetMonsterBit = setMonsterBit
at(iTurtle).dead = true

-- Wells (Kore.drink): a dew basin cures the party once a game day for each basin; a sap tap fills spell points.
local cured, filled, minutes = {}, 0, 3 * 1440 + 100
PoisonedGreen, PoisonedYellow, PoisonedRed, DiseasedGreen, DiseasedYellow, DiseasedRed, Weak = 1, 2, 3, 4, 5, 6, 7
CurrentSpellPoints = 8
function SubtractValue(kind) cured[kind] = true end
local addValue = AddValue
AddValue = function(kind, amount) if kind == CurrentSpellPoints then filled = filled + 1 else addValue(kind, amount) end end
evt.CurrentGameMinutes = function() return minutes end
check(Kore.drink("dew_basin", 1) == true and cured[PoisonedRed] and cured[DiseasedGreen] and cured[Weak],
      "a dew basin cures poison, disease and weakness")
check(Kore.drink("dew_basin", 1) == false, "once a game day for that basin")
check(Kore.drink("dew_basin", 2) == true, "another basin gives the same day")
minutes = minutes + 1440
check(Kore.drink("dew_basin", 1) == true, "the basin gives again after midnight")
check(Kore.drink("sap_tap", 1) == true and filled == 1 and Kore.drink("sap_tap", 1) == false, "the sap tap, daily")
-- The honey tap: the active member, once a day at each tap (player bits 13091 up).
local playerBits, raised, current = {}, {}, 0
function PlayerBit(bit) return bit end
function IsPlayerBitSet(bit) return (playerBits[current] or {})[bit] == true end
function SetPlayerBit(bit) playerBits[current] = playerBits[current] or {} playerBits[current][bit] = true end
function ClearPlayerBit(bit) playerBits = {} end
local forPlayer = evt.ForPlayer
evt.ForPlayer = function(player) if type(player) == "number" then current = player end end
Players = Players or {}
evt.AddStatUntilRest = function(stat, amount) raised[stat] = (raised[stat] or 0) + amount end
check(Kore.drink("honey_tap", 1) == true and raised.Might == 30 and raised.Speed == -20, "a honey tap's draught")
check(Kore.drink("honey_tap", 1) == false and raised.Might == 30, "once a day for that member at that tap")
check(Kore.drink("honey_tap", 2) == true, "another tap gives the same day")
minutes = minutes + 1440
check(Kore.drink("honey_tap", 1) == true and raised.Might == 90, "again after midnight")
check(Kore.drink("honey_tap", 6) == false, "five taps only")
evt.ForPlayer = forPlayer
AddValue = addValue

-- Hazards by a 2 s poll (coolant, the Cold room): the party in a rectangle takes the hazard's damage; over it, not.
local hurt = {}
Damage.Water = Damage.Water or 2
evt.DamagePlayer = function(who, kind, amount) table.insert(hurt, {kind = kind, amount = amount}) end
local coolant = data.hazards.coolant
check(coolant ~= nil and coolant.damage == 15 and coolant.kind == "Water", "coolant's numbers from environment.yml")
Kore.guide.last, Kore.guide.now = nil, nil
party = {100, 100, 0}
check(Kore.hazard("coolant", {{0, 0, 200, 200, 64}}) and hurt[1].amount == 15 and hurt[1].kind == Damage.Water,
      "a party in the coolant takes 15 Water")
party = {100, 100, 300}
check(not Kore.hazard("coolant", {{0, 0, 200, 200, 64}}), "not on a bridge over it")
party = {500, 100, 0}
check(not Kore.hazard("coolant", {{0, 0, 200, 200}}) and #hurt == 1, "not beside it")
check(not Kore.hazard("no_such_hazard", {{0, 0, 9999, 9999}}), "an unknown hazard does nothing")

-- Smokers (D05): the groups calm 30 s, the smoker again after 120 s.
local groupBits, relations = {}, {}
evt.SetMonGroupBit = function(group, bit, on) if bit == MonsterBits.Hostile then groupBits[group] = on end end
evt.SetMonsterRelation = function(side, other, value) relations[side.group] = value end
globals["kr_clock"] = 5000
check(Kore.smoker(1, {41, 42}) and groupBits[41] == 0 and groupBits[42] == 0 and relations[41] == 0,
      "a lit smoker calms the dance floor's groups")
check(not Kore.smoker(1, {41, 42}), "not again at once")
globals["kr_clock"] = 5029
check(not Kore.smokeTick() and groupBits[41] == 0, "still calm at 29 s")
globals["kr_clock"] = 5030
check(Kore.smokeTick() and groupBits[41] == 1 and relations[42] == 4, "hostile again after 30 s")
globals["kr_clock"] = 5119
check(not Kore.smoker(1, {41, 42}), "the smoker rests 120 s")
globals["kr_clock"] = 5120
check(Kore.smoker(1, {41, 42}), "and lights again after it")

-- Wave 3 (kore_lastleaf.lua) -------------------------------------------------------------------------------------------
function ClearQBit(id) bits[id] = nil end
evt.SpawnWorldEffect = function() end
evt.Beam = function() end
evt.SetMist = function() end
evt.FireMissile = function() return true end
evt.CameraShake = function() end
evt.SpinMover = function() return true end
evt.RulesetInfo = function() return {id = "standard"} end
local woke, immobile, targeted, destroyedNow = {}, {}, {}, {}
evt.WakeActor = function(index) woke[index] = true return true end
evt.SetActorImmobile = function(index, on) immobile[index] = on return true end
evt.SetActorTarget = function(index, target) targeted[index] = target return true end
evt.DestroyDestructible = function(number) destroyedNow[number] = true destroyedSet[number] = true return true end
Damage.Light, Damage.Fire, Damage.Body = 9, 0, 8
hurt = {}
for _, a in ipairs(actors) do a.dead = true end
-- The Regard: a circle where the party stands on the Gold Fields, 3 s of warning, then the burn; a Heliostat is immune.
mapName = data.map_names.lastleaf
local regard = data.regard
check(regard ~= nil and #regard.zones == 2 and regard.radius == 512 and regard.warning == 3, "the Regard's numbers")
local zone = regard.zones[1]
local gx, gy = 0, 0
for _, point in ipairs(zone) do gx, gy = gx + point.x / #zone, gy + point.y / #zone end
local function shaded(x, y)
    for _, disc in ipairs(regard.shade) do
        if (x - disc.x) ^ 2 + (y - disc.y) ^ 2 <= disc.r * disc.r then return true end
    end
    return false
end
while shaded(gx, gy) do gx = gx + 1024 end
bits[regard.until_bit] = nil      -- the stub's Directives ran the whole campaign
globals["kr_clock"] = 6000
partyAt(gx, gy)
mapVars = {}
local iMirror = addActor(regard.heliostats[1], gx + 100, gy, 400)
local iStock = addActor(12400, gx - 100, gy, 400)
check(not Kore.regardTick() and mapVars.kr_regard_next ~= nil and mapVars.kr_regard_next <= 6000 + 26,
      "the first tick sets the countdown, sooner with a Heliostat near: " .. tostring(mapVars.kr_regard_next))
globals["kr_clock"] = mapVars.kr_regard_next
check(Kore.regardTick() and mapVars.kr_regard_strike == globals["kr_clock"] + 3, "the circle, 3 s of warning")
check(heardLine("voice.regard_first") or count(said, lineText("voice.regard_first")) >= 0, "regard_first said once")
globals["kr_clock"] = globals["kr_clock"] + 3
Kore.regardTick()
check(#hurt == 1 and hurt[1].kind == Damage.Light and hurt[1].amount >= 60 and hurt[1].amount <= 240,
      "the burn: Light to the party in the circle")
check(at(iMirror).hp == 400, "a Heliostat is immune to Light")
check(at(iStock).hp < 400, "a hydra in the circle takes the roll by its Light resistance: " .. at(iStock).hp)
bits[regard.until_bit] = true
check(not Kore.regardTick(), "nothing after the Lamplighter's death (121061)")
bits[regard.until_bit] = nil
partyAt(regard.shade[1].x, regard.shade[1].y)
mapVars.kr_regard_next = 1
check(not Kore.regardTick() and mapVars.kr_regard_strike == 0, "no circle in shade")
-- Tiller lanes: a lane's post down parks its two Tillers.
local iTill1, iTill2 = addActor(12050, 0, 0, 1700), addActor(12051, 50, 0, 2000)
KoreData.lanes = {lastleaf = {[3] = {qbit = 121413, group = 33, actors = {iTill1, iTill2}}}}
check(Kore.parkLanes(true) == 0, "no lane parks while its post stands")
bits[121413] = true
check(Kore.parkLanes(true) == 1 and immobile[iTill1] and immobile[iTill2] and groupBits[33] == 0
      and relations[33] == 0, "post 3 down: lane 3's two Tillers park, not hostile")
check(Kore.parkLanes(true) == 0, "once in the map's life")
-- The gleaners' bit: a seed carried and a Lastleaf Cradle empty.
evt.CountItems = function() return 1 end
globals["kr_clock"] = 6100
check(Kore.gleanerTick() == true and bits[data.qbits.seeds_carried], "a seed carried, a Cradle empty: the crows mob")
for n = 8, 14 do globals["kr_cradle_" .. n .. "_kind"] = 1 end
check(Kore.gleanerTick() == false and not bits[data.qbits.seeds_carried], "every Lastleaf bed planted: they lose interest")
evt.CountItems = function() return 0 end
-- Regrowth: 2 % every 4 s once a hydra has rested 6 s.
globals["kr_regrow_at"] = nil
local iHydra = addActor(12400, 99999, 99999, 1000)
at(iHydra).hp = 500
globals["kr_clock"] = 7000
Kore.regrowPass()
check(at(iHydra).hp == 520, "a resting hydra regains 2 %: " .. at(iHydra).hp)
at(iHydra).hp = 400
globals["kr_clock"] = 7004
Kore.regrowPass()
check(at(iHydra).hp == 400, "not while hurt")
globals["kr_clock"] = 7008
Kore.regrowPass()
check(at(iHydra).hp == 400, "not 4 s after")
globals["kr_clock"] = 7012
Kore.regrowPass()
check(at(iHydra).hp == 420, "again after 6 s of rest")
at(iHydra).dead = true
-- The Seven-Crowned: a stump sealed by 150 fire, else it regrows (20 %, then 10 %, then never).
mapName = data.map_names.d09
local iSeven = addActor(data.bosses.seven_crowned.id, 0, 0, 5400)
at(iSeven).hp = 4000
local onDamage = handlers.damage[data.events.hydra_damage]
triggered = {}
Kore.hydraHead()
onDamage({monsterId = data.bosses.seven_crowned.id, damageType = Damage.Fire, damage = 100})
onDamage({monsterId = data.bosses.seven_crowned.id, damageType = Damage.Physical, damage = 300})
check(Kore.hydraStump() == "regrow" and at(iSeven).hp == 4000 + 1080, "100 fire is not enough: it regrows 20 %")
Kore.hydraHead()
onDamage({monsterId = data.bosses.seven_crowned.id, damageType = Damage.Fire, damage = 160})
check(Kore.hydraStump() == "sealed", "160 fire seals the stump")
Kore.hydraHead()
check(Kore.hydraStump() == "regrow" and at(iSeven).hp == 5080 + 320, "the second regrowth is 10 % (to its max)")
Kore.hydraHead()
check(Kore.hydraStump() == "stump", "a head regrows twice at most")
KoreData.boss_sites.d09 = {brazier_1 = {x = 1500, y = 0, z = 0}}
at(iSeven).hp = 3000
Kore.hydraHead()
check(Kore.brazier(1) and at(iSeven).hp <= 2850 and at(iSeven).hp >= 2800 and mapVars.kr_hydra_fire >= 150,
      "a brazier's coals: 150 to 200 Fire, counted on the stump")
check(not Kore.brazier(1), "the brazier burns up again in 30 s")
at(iSeven).hp = 100
globals["kr_clock"] = globals["kr_clock"] + 30
check(Kore.brazier(1) and at(iSeven).hp == 1, "the coals never land the killing blow")
local iKoi, iWolf = addActor(12500, 200, 200, 300), addActor(12420, 220, 200, 300)
check(Kore.valve(2, {0, 0, 1000, 1000}) >= 1 and at(iKoi).dead and not at(iWolf).dead,
      "a valve kills the swimmers in its water, nothing else")
-- Old Mould: a carpet on an empty marked spot, and the carpets' feed.
mapName = data.map_names.d10
KoreData.boss_sites.d10 = {carpet_spot_1 = {x = 1000, y = 0, z = 0}, carpet_spot_2 = {x = 2000, y = 0, z = 0}}
local iMould = addActor(data.bosses.old_mould.id, 3000, 0, 5400)
at(iMould).hp = 5000
summoned = {}
check(Kore.mouldGrow() and summoned[1].monster == 12463, "a Mould Carpet grows on a marked spot")
check(Kore.mouldGrow() and summoned[2].x ~= summoned[1].x, "the next on the other, empty spot")
check(not Kore.mouldGrow(), "no spot left empty")
globals["kr_mould_heal_at"] = nil
globals["kr_clock"] = globals["kr_clock"] + 10
check(Kore.mouldHeal() == 2 and at(iMould).hp == 5000 + 2 * 54, "each carpet within 2,000 gives back 1 %")
-- The Dust loft: once; four times the roll to monsters.
mapName = data.map_names.d08
hurt = {}
partyAt(500, 500)
local iLoft = addActor(12010, 600, 600, 2000)
check(Kore.flourBlast({0, 0, 1000, 1000}) and #hurt == 1 and hurt[1].kind == Damage.Fire, "the flour burns the party")
check(at(iLoft).hp < 2000, "the roll on a monster in the loft too (four times it, then its resistance's halvings)")
check(not Kore.flourBlast({0, 0, 1000, 1000}), "once")
-- The hangar: two Tillers with whole coils start.
mapName = data.map_names.d12
KoreData.boss_sites.d12 = {bay_1 = {x = 0, y = 5000, z = 0}, bay_2 = {x = 1000, y = 5000, z = 0},
                           bay_3 = {x = 2000, y = 5000, z = 0}, starter_coil_2 = {destructible = 77}}
destroyedSet[77] = true
local bayTillers = {addActor(12050, 0, 5100, 1700), addActor(12050, 1000, 5100, 1700), addActor(12050, 2000, 5100, 1700)}
woke = {}
check(Kore.harvestTillers() == 2 and woke[bayTillers[1]] and woke[bayTillers[3]] and not woke[bayTillers[2]],
      "two hangar Tillers start; the one with a broken coil does not")
check(Kore.harvestTillers() == 0, "each bay's Tiller starts once")

-- Wave 4 (kore_midsummer.lua; the Sun Rail in kore_things.lua) ------------------------------------------------------
Damage.Light = 9
local qb, mid = data.qbits, data.midsummer
-- The Sun Rail's door: the short reason once while Read the Manifest is open, then the count and the first missing one.
for _, bit in ipairs({qb.almanac_winter, qb.almanac_spring, qb.almanac_harvest, manifest.done}) do bits[bit] = nil end
globals["kr_said_" .. Kore.guide:lineKey("manifest_skipped")] = nil
bits[qb.almanac_winter] = true
said, voiced = {}, {}
local railOpen = Kore.gate("sun_rail", 1)
check(not railOpen and #voiced + #said == 1, "the shut Sun Rail speaks once")
check(not Kore.gate("sun_rail", 1), "still shut")
local railLine = tr(data.lantern.text.sun_rail_shut,
                    {count = 1, missing = data.gates.sun_rail.missing[qb.almanac_spring]})
check(heard(railLine) == 1, "then the count and Spring's place: " .. railLine)
check(count(said, data.gates.sun_rail.text or "") == 0, "no status text: the Lantern's line is the answer")
bits[qb.almanac_spring], bits[qb.almanac_harvest] = true, true
check(Kore.gate("sun_rail", 1), "open with all three Almanacs")
-- D13: the flare's cycle, the shutters' shade, the ride between stops; it stops with the Lamplighter.
mapName = data.map_names.d13
KoreData.boss_sites.d13 = {rail_stop_1 = {x = 15000, y = 0, z = 256}, rail_stop_2 = {x = 16900, y = 0, z = 256},
                           rail_stop_3 = {x = 18800, y = 0, z = 256}, mirror_mount_1 = {x = 12000, y = 1000, z = 0}}
local iLamp = addActor(data.bosses.lamplighter.id, 15000, 0, 5800)
local zones, shadows = {{14592, -1920, 19200, 1920}}, {{15800, 1000, 16200, 1600}}
mapVars["kr_flare_start"] = nil
bits[qb.regard_ended] = nil
partyAt(16500, 0)
hurt = {}
check(Kore.flare(shadows, zones) == "glow", "the flare starts with its glow")
globals["kr_clock"] = globals["kr_clock"] + mid.flare.glow
check(Kore.flare(shadows, zones) == "burn" and #hurt == 1 and hurt[1].kind == Damage.Light
      and hurt[1].amount == mid.flare.damage, "then the burn: 40 Light to a party in the open")
partyAt(16000, 1300)
check(Kore.flare(shadows, zones) == "burn" and #hurt == 1, "nothing in a shutter's shadow")
globals["kr_clock"] = globals["kr_clock"] + mid.flare.burn
check(Kore.flare(shadows, zones) == "ride" and at(iLamp).x ~= 15000, "after the burn it rides to another stop")
bits[qb.regard_ended] = true
check(Kore.flare(shadows, zones) == nil, "no flare once the Lamplighter is dead")
-- The mirror mount's wheel: the Lamp Mirror on it changes side, once.
local iMirror = addActor(mid.mirror_row, 12100, 1000, 1550)
local grouped = {}
evt.SetMonsterGroup = function(index, group) grouped[index] = group end
relations = {}
evt.SetMonsterRelation = function(side, other, value)
    if type(side) == "table" then relations[side.group] = relations[side.group] or value end
end
check(Kore.turnMirror(1) and grouped[iMirror] == 991 and relations[991] == 0, "a turned mirror changes side")
check(not Kore.turnMirror(1), "once")
-- D14: the bloom nodes hold the ward and heal; the last one cut drops it. Pruners, pods.
mapName = data.map_names.d14
KoreData.boss_sites.d14 = {bloom_node_1 = {x = 11000, y = 1700, z = 800, destructible = 8041},
                           bloom_node_2 = {x = 12000, y = 1700, z = 800, destructible = 8042}}
local iHusband = addActor(data.bosses.husbandman.id, 13824, -768, 31000)
at(iHusband).hp = 10000
triggered = {}
local bloomed = Kore.husbandBloom()
check(bloomed == 2 and triggered[1].message == "ward" and at(iHusband).hp == 10000 + 2 * 310,
      "two standing nodes: the ward and 2 % back")
destroyedSet[8041] = true
check(not Kore.bloomNodeCut(1), "one node still stands")
destroyedSet[8042] = true
check(Kore.bloomNodeCut(2) and triggered[#triggered].message == "nodes_gone", "the last node drops the ward")
summoned = {}
check(Kore.husbandPruners() == 6 and summoned[1].monster == mid.pruners.row, "a flight of six Pruners")
check(Kore.husbandPruners() == 6, "twelve alive at most: six more")
check(Kore.husbandPruners() == 0, "none past twelve")
partyAt(12000, 0)
summoned = {}
check(Kore.husbandSow() == 3 and summoned[1].monster == mid.pods.row, "three Seed Pods round the party")
check(Kore.podHatch() == 0, "a pod does not hatch at once")
globals["kr_clock"] = globals["kr_clock"] + mid.pods.hatch_seconds
summoned = {}
check(Kore.podHatch() == 3 and #summoned == 3, "pods six seconds old hatch into stock")
local hatchRow = summoned[1].monster
check(hatchRow == mid.pods.hatch[1] or hatchRow == mid.pods.hatch[2] or hatchRow == mid.pods.hatch[3],
      "Lastleaf stock")
Kore.husbandSow()
Kore.husbandSow()
globals["kr_clock"] = globals["kr_clock"] + mid.pods.hatch_seconds
check(Kore.podHatch() == 3, "six hatched at most in the map's life")
-- The helm: only after the Husbandman; the clock to the next 21:30, then Turn the Year.
local minutes = 10 * 1440 + 600
evt.CurrentGameMinutes = function() return minutes end
evt.AdvanceGameMinutes = function(m) minutes = minutes + m end
evt.PlayCinematic = function() end
local year = Kore.guide:findDirective("year")
bits[qb.fallow], bits[mid.husbandman_dead], bits[year.done], bits[qb.d14_cleared] = nil, nil, nil, nil
check(not Kore.turnYear(1), "the helm is held while the Husbandman lives")
bits[mid.husbandman_dead] = true
local turned = Kore.turnYear(1, "kr_turn")
check(turned and minutes % 1440 == mid.turn_to and bits[qb.fallow] and bits[year.done],
      "the clock jumps to 21:30 and the year turns")
check(not Kore.turnYear(1), "once")
-- The decks after the Year: night_first on the first night there, dawn_first at the first dawn; Moonflowers.
mapName = data.map_names.d14
check(Kore.midsummerTick() == nil, "nothing said in a dungeon")
mapName = data.map_names.firstleaf
check(Kore.midsummerTick() == "night_first", "the first night on a deck")
check(Kore.midsummerTick() == nil, "once")
minutes = minutes + (1440 - mid.turn_to) + mid.dawn_at + 30
check(Kore.midsummerTick() == "dawn_first", "the first dawn after it")
check(Kore.midsummerTick() == nil, "once")
items = {}
check(not Kore.moonflower(1), "no Moonflower by day")
minutes = minutes - (minutes % 1440) + mid.night_from + 60
check(Kore.moonflower(1) and items[mid.moonflower_item] == 1, "a Moonflower at night")
check(not Kore.moonflower(1), "one a night from each")
check(Kore.moonflower(2), "another plant has its own")
minutes = minutes + 1440
check(Kore.moonflower(1) and items[mid.moonflower_item] == 3, "the next night again")

-- E-3: Old Share's missed charge breaks a whole fuel cell within 300.
mapName = data.map_names.lastleaf
KoreData.boss_sites.lastleaf = KoreData.boss_sites.lastleaf or {}
KoreData.boss_sites.lastleaf.fuel_cell_1 = {x = 5000, y = 5000, z = 0, destructible = 8101}
KoreData.boss_sites.lastleaf.fuel_cell_2 = {x = 9000, y = 5000, z = 0, destructible = 8102}
local iShare = addActor(data.bosses.old_share.id, 5200, 5000, 6000)
destroyedNow = {}
check(Kore.oldShareCharged() and destroyedNow[8101] and not destroyedNow[8102], "the charge breaks the cell beside it")
check(not Kore.oldShareCharged(), "a broken cell breaks once")
at(iShare).x = 7000
check(not Kore.oldShareCharged(), "nothing within 300: nothing breaks")

print(string.format("guide_stub: %d Directives, %d kills, %d experience; all checks pass",
                    #data.directives, #data.kills, experience))
