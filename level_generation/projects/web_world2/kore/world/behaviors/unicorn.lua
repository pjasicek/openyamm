-- Unicorns (Kore, lane W, wave 2; baseline/combat/abilities.md "Unicorn: cures its herd"): every 8 s a Unicorn asks
-- the map Lua for the herd's cure (event herd_cure, kore_things.lua Kore.herdCure), which mends the most hurt grazer
-- within 1,024 of each living Unicorn by 6 % along a white beam, once an 8 s for all; the map sends "cast" back to
-- each Unicorn that mended, which plays its Cast clip. The charge is the family's `charge` modifier.
local EVERY = 8
local ASK = 64232                   -- directives.yml events herd_cure

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onThink = function(self, s)
        if self:age() >= (s.next or 0) then
            s.next = self:age() + EVERY
            self:runEvent(ASK)
        end
    end,
    onTrigger = function(self, s, message)
        if message == "cast" and not self:isPerforming() then
            self:perform{clip = "cast", seconds = 1.2, fallback = "attack_ranged"}
        end
    end,
}
