-- Peacock hydras and Culls (Kore, lane W, wave 3; baseline/combat/abilities.md "regrows"): 2 % of its health every 4 s
-- while it has not been hurt for 6 s. The script asks every 4 s while it is hurt and has rested 6 s (event
-- regrow_pass); the map Lua heals every such row that it has not seen hurt since its last pass (kore_lastleaf.lua
-- Kore.regrowPass: a behaviour's event carries no actor, so the map keeps its own record).
local EVERY, REST = 4, 6
local ASK = 64235                   -- directives.yml events regrow_pass

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onDamaged = function(self, s, amount)
        s.hurt = self:age()
    end,
    onThink = function(self, s)
        if self:hpFraction() >= 1 or self:age() - (s.hurt or -100) < REST then
            return
        end
        if self:age() >= (s.next or 0) then
            s.next = self:age() + EVERY
            self:runEvent(ASK)
        end
    end,
}
