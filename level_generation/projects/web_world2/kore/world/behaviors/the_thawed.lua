-- The Thawed (Kore, lane W; baseline/combat/bosses.md "The Thawed"): a koi serpent hung in the ice of the Rind's last
-- room. Its pool, its dive every 14 s (blink), the tail slam (detonate) and its graft are the row's data; it waits
-- hidden until the pocket's step event springs its group. This script adds the icicle: Kore.icicle (the map Lua of a
-- broken icicle) takes a tenth of its health and sends "icicle", and it is stunned for 4 s. It keeps the koi's leash
-- to its pool as koi.lua does (1,024 from where it first stood).
local STUN = 4
local LEASH = 1024

local function leash(self, s)
    self:setLeash(LEASH)
end

return Behavior.define{
    version = 1,
    onStart = leash,
    onLoad = leash,
    onTrigger = function(self, s, message)
        if message == "icicle" then
            self:perform{clip = "hit", seconds = STUN, fallback = "hit"}
        end
    end,
}
