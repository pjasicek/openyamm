-- Old Mould (Kore, lane W, wave 3; baseline/combat/bosses.md "Old Mould"): D10's rooted colony. While it fights, a
-- Mould Carpet grows on an empty marked spot every 20 s, six alive at most (event mould_grow), and every 4 s each living
-- carpet within 2,000 gives it back 1 % along a beam (event mould_heal; kore_lastleaf.lua). At two thirds it calls four
-- Mycoids, at one third four Puffcaps. Its burst at death is the row's `explode`.
local GROW, HEAL = 20, 4
local GROW_EVENT, HEAL_EVENT = 64236, 64237     -- directives.yml events mould_grow, mould_heal
local MYCOID, PUFFCAP = 12460, 12461            -- KR Mycoid A, KR Mycoid B (NAMES.md)

local function fighting(self)
    return self:isHostile() and self:distanceToParty() <= 6000
end

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onThink = function(self, s)
        if not fighting(self) then
            return
        end
        local now = self:age()
        s.grow = s.grow or now + GROW
        if now >= s.grow then
            s.grow = now + GROW
            self:runEvent(GROW_EVENT)
        end
        if now >= (s.heal or 0) then
            s.heal = now + HEAL
            self:runEvent(HEAL_EVENT)
        end
    end,
    onHealthBelow = {
        [0.667] = function(self, s)
            self:summon(MYCOID, 4, 768)
        end,
        [0.334] = function(self, s)
            self:summon(PUFFCAP, 4, 768)
        end,
    },
}
