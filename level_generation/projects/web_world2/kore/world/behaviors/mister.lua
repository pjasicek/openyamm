-- Misters (Kore, lane W; baseline/combat/abilities.md "Mister: mends machines"): every 5 s a Mister asks the map Lua
-- for the heal pass (event 64220, directives.yml events.heal_pass: kore_things.lua Kore.healPass), which mends the
-- most damaged Gardener within 1,024 of each living Mister by 6 % of its health along a beam, once a 5 s for all.
local EVERY = 5

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onThink = function(self, s)
        if self:age() >= (s.next or 0) then
            s.next = self:age() + EVERY
            self:runEvent(64220)
        end
    end,
}
