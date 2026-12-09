-- The Spring Warden (Kore, lane W, wave 2; baseline/combat/bosses.md "The Spring Warden"): D06's boss fights in a
-- petal storm. Every 30 s a petal vortex for 12 s: a dome of 640 that stops missiles from outside while she throws
-- Blades out of it. At 75 %, 50 % and 25 % she asks the map Lua (event spring_cables, kore_scripts.lua
-- Kore.springCables): two Senior Arborists come down the standing cables. Her lunge is the row's `charge`.
local EVERY, VORTEX, RADIUS = 30, 12, 640
local BLOSSOM = {255, 184, 214}     -- the vortex's dome colour (0-255)
local ASK = 64231                   -- directives.yml events spring_cables

local function ask(self)
    self:runEvent(ASK)
end

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onThink = function(self, s)
        if not self:isHostile() or self:distanceToParty() > 6000 then
            return
        end
        s.next = s.next or self:age() + EVERY
        if self:age() >= s.next then
            s.next = self:age() + EVERY
            self:addWard{id = "petal_vortex", radius = RADIUS, seconds = VORTEX,
                         visual = {color = BLOSSOM, intensity = 0.7}}
            self:setSpell{spell = "Blades"}
            self:startTimer("vortex_end", VORTEX)
        end
    end,
    onTimer = {
        vortex_end = function(self, s)
            self:clearSpell()
        end,
    },
    onHealthBelow = {[0.75] = ask, [0.5] = ask, [0.25] = ask},
}
