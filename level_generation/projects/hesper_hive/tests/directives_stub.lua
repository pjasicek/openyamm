-- Plays the slice's Directives through hesper_common.lua and the generated hesper_data.lua in a stub runtime (lane W).
--
--   output/xeen_tools/lua level_generation/projects/hesper_hive/tests/directives_stub.lua
--
-- (The Lua 5.4 that tools/xeen/quest_stub.py compiles from the engine's own Lua sources.) It proves that the two files
-- load, register their hooks, and that each Directive sets its bits, pays its experience and items and speaks once,
-- in the order a party meets them. It is no game run: kills and map triggers are calls of the registered hooks.

local root = arg[0]:match("^(.*)/tests/[^/]*$") or "level_generation/projects/hesper_hive"
local common = root .. "/world/events/common/"

-- The stub engine --------------------------------------------------------------------------------------------------
local bits, items, experience, said, followers, sounds = {}, {}, 0, {}, {}, {}
local handlers = {global = {}, onload = {}, onleave = {}, killed = {}}
local mapName = "Kreegfall"   -- lane K9: the pods' and Beachhead's map (HesperData.pods.map_name)
local groupAlive, groupDead = {}, {}
local hidden = {}
local forPlayer = 7

function QBit(id) return id end
function IsQBitSet(id) return bits[id] == true end
function SetQBit(id) bits[id] = true end
function tr(text, values)
    return (text:gsub("{([%w_]+)}", values or {}))
end
Players = {Member0 = 0, Member1 = 1, Member2 = 2, Member3 = 3, Member4 = 4, All = 5, Current = 7}
Experience = 13
ActorKillCheck = {Any = 0, Group = 1}
MonsterBits = {Invisible = 1}
function AddValue(kind, amount)
    assert(kind == Experience, "only experience is paid")
    assert(forPlayer == Players.All, "experience goes to every member")
    experience = experience + amount
end
function HasFollowerNpc(id) return followers[id] == true end
function AddFollowerNpc(id) followers[id] = true end
function RemoveFollowerNpc(id) followers[id] = nil end
function RegisterGlobalEvent(id, title, fn) handlers.global[id] = fn end
function RegisterMapOnLoadEvent(id, title, fn) handlers.onload[id] = fn end
function RegisterMapOnLeaveEvent(id, title, fn) handlers.onleave[id] = fn end
function RegisterMonsterKilledHook(id, title, fn) handlers.killed[id] = fn end
function RegisterMapTimerEvent(id, seconds, fn) handlers.timer = fn end
function RegisterEvent(id, title, fn) handlers.global[id] = fn end
local context = {}
evt = {
    StatusText = function(text) table.insert(said, text) end,
    PlaySoundName = function(name) table.insert(sounds, name) end,
    ForPlayer = function(player) forPlayer = player end,
    GiveItem = function(id) items[id] = (items[id] or 0) + 1 end,
    SetMessage = function(text) table.insert(said, "[message] " .. text) end,
    GetHookContext = function() return context end,
    GetCurrentMapName = function() return mapName end,
    SetMonGroupBit = function(group, bit, value)
        assert(bit == MonsterBits.Invisible and value == 1)
        hidden[group] = true
    end,
    -- Lane K10's meteor clock reads and writes named map variables on load (no strikes in this stub).
    GetMapVar = function(name, default) return (mapVars or {})[name] or default end,
    -- Lane VO's arrival lines keep saved globals (hh_vo_*); the voice queue takes the spoken lines (Kore lane W).
    GetGlobalVar = function(name, default) return (globalVars or {})[name] or default end,
    SetGlobalVar = function(name, value) globalVars = globalVars or {}; globalVars[name] = value end,
    PlayVoiceLine = function(text) table.insert(said, text) end,
    SetMapVar = function(name, value) mapVars = mapVars or {}; mapVars[name] = value end,
    RandomBetween = function(low) return low end,
    GetPartyPosition = function() return 0, 0, 0 end,
    -- Hesper.keepDead walks the map's actors on load; the stub map has none.
    GetMapActorMonsterId = function() return nil end,
    CheckMonstersKilled = function(kind, group, count)
        local dead, alive = groupDead[group] or 0, groupAlive[group] or 0
        if count > 0 then return dead >= count end
        return alive == 0
    end,
}

-- The shared Lantern library (Kore lane W, K-22), installed as world_common.lua and loaded before hesper_common.lua.
dofile(root .. "/../web_world2/shared/web_guide.lua")
dofile(common .. "hesper_common.lua")
dofile(common .. "hesper_data.lua")

-- Helpers ----------------------------------------------------------------------------------------------------------
local failures = 0
local function check(condition, message)
    if not condition then
        failures = failures + 1
        print("FAIL: " .. message)
    end
end
local function kill(monsterId)
    context = {monsterId = monsterId}
    for _, fn in pairs(handlers.killed) do fn(context) end
end
local function lastSaid() return said[#said] or "" end
local D = HesperData
local function done(key)
    for _, d in ipairs(D.directives) do if d.key == key then return IsQBitSet(d.done) end end
    error("no directive " .. key)
end

-- The route --------------------------------------------------------------------------------------------------------
check(next(handlers.onload) ~= nil and next(handlers.killed) ~= nil, "hooks registered")
check(handlers.global[50001] and handlers.global[50002] and handlers.global[50003], "Lantern topics registered")

for _, fn in pairs(handlers.onload) do fn() end
check(IsQBitSet(D.qbits.arrived), "arrival sets the arrived bit")
check(followers[D.lantern.npc], "the Lantern joins")
for _, fn in pairs(handlers.onload) do fn() end
check(#said == 1, "the arrival line is said once")
check(#sounds == 1 and sounds[1] == "hh_lantern_arrival", "the arrival voice is played once")

-- Beachhead: a kill on the mesa while a mesa Kreegan lives does nothing; the last one completes it.
groupAlive[1], groupDead[1] = 1, 1
kill(10010)
check(not done("beachhead"), "Beachhead waits for the last mesa Kreegan")
groupAlive[1], groupDead[1] = 0, 2
kill(10010)
check(done("beachhead") and IsQBitSet(D.qbits.gate_beacon), "Beachhead and the gate beacon")
check(experience == 50000, "Beachhead pays 50k: " .. experience)

-- Pods (Kreegfall's twelve, lane K9): each counts once, the twelfth purges the map.
check(#D.pods.monsters == 12 and #D.pods.qbits == 12, "twelve pods")
for index = 1, 11 do kill(D.pods.monsters[index]) end
kill(D.pods.monsters[3])
check(Hesper.podsDestroyed() == 11 and not done("pods"), "eleven pods, counted once each")
check(lastSaid() == "Pod destroyed. 11 of 12.", "pod line: " .. lastSaid())
handlers.global[50002]()
check(lastSaid():find("91%% purged"), "live Kreegfall purge percentage")
check(Hesper.podDestroyed(11) and not Hesper.podDestroyed(12), "individual pods retain their identity")
groupAlive[21], groupDead[22] = 1, 1
for _, fn in pairs(handlers.onload) do fn() end
check(hidden[21] and not hidden[22], "a layout reset hides revived burned pods and preserves their dead husks")
kill(D.pods.monsters[12])
check(done("pods") and IsQBitSet(D.qbits.cinder_purged) and Hesper.podsBurned(), "Burn the Pods: Kreegfall")

-- Raze Ashgate: the map's Lua completes it once (tents burned, defenders dead).
check(Hesper.complete("raze") and not Hesper.complete("raze"), "Raze Ashgate completes once")

mapName = "hh_d01.blv"
kill(10039)
check(done("crucible") and IsQBitSet(D.qbits.d01_cleared), "Douse the Crucible")
check(items[11001] == 4, "four Crucible Embers")

mapName = "hh_d02.blv"
kill(10028)
check(done("kennels") and items[11101] == 1, "Empty the Kennels and the Collar")

mapName = "hh_d03.blv"
kill(10059)
check(items[867] == 1 and IsQBitSet(D.qbits.d03_cleared), "the Custodian's rifle")
kill(10059)
check(items[867] == 1, "a second Custodian death pays nothing")
check(Hesper.armouryReached() and not Hesper.armouryReached(), "armoury completes once")
check(done("derelict") and items[866] == 1, "Strip the Derelict and the Blaster")

mapName = "hh_d05.blv"
check(Hesper.wardBroken(1), "First Ward")
kill(10049)
check(items[11102] == 1 and not IsQBitSet(D.qbits.d05_cleared), "the Pyre Crown (H-57: not the Hall's clear)")
kill(10148)
check(IsQBitSet(D.qbits.d05_cleared), "the Sin-Harvester clears the Hall (H-57)")

-- Lane HF: the Brood Court's Brood Mother (the same row) completes nothing; only the Spawning Pits' one does.
kill(10089)
check(not done("clutch") and (items[11401] or 0) == 0, "D05's Brood Mother leaves Crack the Clutch open")
mapName = "Spawning Pits"   -- the clutch Directive's when.map_name (evt.GetCurrentMapName gives display names)
kill(10089)
check(done("clutch") and items[11401] == 1, "Crack the Clutch and the Chitin Graft")
kill(10089)
check(items[11401] == 1, "a second D04 Brood Mother pays nothing")
mapName = "hh_d06.blv"
kill(10129)
check(done("gullet"), "Cut out the Gullet")
mapName = "hh_d07.blv"
Hesper.wardBroken(2)
check(done("ward2"), "Second Ward")
kill(10149)
check(done("tyrant"), "The Ossuary Tyrant")

mapName = "Kreegfall"
kill(10029)
check(done("ashjaw") and items[11103] == 1, "Marked: Ashjaw")

local expected = 0
for _, d in ipairs(D.directives) do expected = expected + d.experience end
check(experience == expected, "experience " .. experience .. " expected " .. expected)

handlers.global[50001]()
check(lastSaid():find("Every Directive on this world is complete", 1, true), "Directives topic: " .. lastSaid())
handlers.global[50002]()
check(lastSaid():find("Kreegfall: purged", 1, true), "Planet status topic: " .. lastSaid())
for _, fn in pairs(handlers.onleave) do fn() end
check(not followers[D.lantern.npc], "the Lantern stays on Hesper")
for _, fn in pairs(handlers.onload) do fn() end
check(followers[D.lantern.npc], "the Lantern rejoins on a return visit")
local voices = 1
for _, d in ipairs(D.directives) do if d.sound ~= "" then voices = voices + 1 end end
for _, k in ipairs(D.kills) do if k.sound ~= "" then voices = voices + 1 end end
check(#sounds == voices, "arrival plus every directive and relic voice once: " .. #sounds .. " of " .. voices)

for _, line in ipairs(said) do print("  said: " .. line:gsub("\n", " | ")) end
if failures > 0 then
    print(failures .. " failure(s)")
    os.exit(1)
end
print("directives_stub: all checks passed")
