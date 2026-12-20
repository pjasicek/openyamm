-- The watchful eye's global script: it remembers the party's first kill and that the party left a map.
local firstBlood = mod.qbit("first_blood")

mod.on("monster_killed", {byParty = true}, function(payload)
    if payload.monster ~= nil and payload.monster > 0 then
        evt.SetQuestBit(firstBlood)
        mod.set("last_kill", payload.monster)
    end
end)

mod.on("map_leave", {}, function(payload)
    evt.SetQuestBit(mod.qbit("left_a_map"))
end)
