-- Wren, Sister Vela's acolyte in her hut (tables/npcs.yml 7003), follows the party when asked: a global script
-- (mod.yml `scripts:`), because a topic of the mod's npc_topics range is a global event, run on whichever map the
-- party talks to him. evt.AddFollower and evt.HasFollower are the feature followers 1 (`lua_api` in mod.yml).

local Wren = 7003
local ComeWithUs = 61006

-- The topic shows while he does not follow.
RegisterCanShowTopic(ComeWithUs, function()
    return not evt.HasFollower(Wren)
end)

-- He joins when the party has room for another follower (four at most), else he says there is none.
RegisterGlobalEvent(ComeWithUs, "Come with us", function()
    if evt.AddFollower(Wren) then
        evt.StatusText("Wren shoulders his pack and follows you.", 4)
    else
        evt.StatusText("Wren looks at your company: there is no room for him.", 4)
    end
end)
