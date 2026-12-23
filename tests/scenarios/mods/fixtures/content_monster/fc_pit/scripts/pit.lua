-- tests/scenarios/mods/content_boss.yml: what Lua API 1.2 added, and maps by their file name in every observer.
local Ransom = 61191

local function count(name)
    mod.set(name, mod.get(name, 0) + 1)
end

RegisterCanShowTopic(Ransom, function()
    return true, tr("Pay the ransom ({gold} gold)", {gold = evt.QuestGold(400)})
end)

RegisterGlobalEvent(Ransom, "Pay the ransom", function()
    mod.set("price", evt.QuestGold(400))
end)

RegisterCanShowTopic(61192, function()
    return true
end)

RegisterGlobalEvent(61192, "Ask about the pit", function() end)

mod.on("map_enter", {map = "fc_pit.blv"}, function(e)
    assert(e.map == evt.GetCurrentMapName())
    count("entered")
end)

mod.on("map_leave", {map = "fc_pit.blv"}, function()
    count("left")
end)

mod.on("monster_killed", {map = "FC_Pit.blv", monster = 20101}, function()
    count("killed")
end)

mod.on("dialogue_topic", {map = "out09.odm", topic = Ransom}, function()
    count("asked")
end)

-- A Pit Flame yields at a tenth of its health.
local yielding = {map = "fc_pit.blv", targetMonster = 20102}

mod.modify("damage", yielding, function(hit)
    local least = hit.maxHp // 10
    if hit.hpBefore - hit.amount < least then return math.max(0, hit.hpBefore - least) end
end)

mod.on("damage_applied", yielding, function(hit)
    if hit.hpAfter == hit.maxHp // 10 then mod.set("yielded", 1) end
end)
