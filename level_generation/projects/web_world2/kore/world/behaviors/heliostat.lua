-- Heliostats (Kore, lane W, wave 3; baseline/combat/abilities.md "Heliostat"): the mirror dome. For 8 s in every 13 a
-- dome of 320 stops missiles and spell projectiles from outside; step inside or wait for it to open. The beam after its
-- two-second tell is the row's attack and clip. Its call on the Regard (more often while one stands near the party) is
-- the map's (kore_lastleaf.lua counts living Heliostats by row).
local EVERY, DOME, RADIUS = 13, 8, 320
local MIRROR = {255, 232, 168}      -- the dome's colour (0-255): sunlit glass

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onThink = function(self, s)
        if not self:isHostile() or self:distanceToParty() > 6000 then
            return
        end
        s.next = s.next or self:age() + self:random(0, 4)
        if self:age() >= s.next then
            s.next = self:age() + EVERY
            self:addWard{id = "mirror_dome", radius = RADIUS, seconds = DOME,
                         visual = {color = MIRROR, intensity = 0.8}}
        end
    end,
}
