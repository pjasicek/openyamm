-- The Islandback (Kore, lane W, wave 2; baseline/combat/bosses.md "The Islandback"): a turtle the size of a hill in
-- the Lilymere with a canister on its shell. Passive until the canister is touched (the map's click calls
-- kore_scripts.lua Kore.islandbackWake, which makes it hostile). It never leaves the water: a leash holds it to the
-- lake, and once the party has been out of the lake a minute it asks the map Lua to calm it (event islandback_calm,
-- Kore.islandbackCalm). Its bite, jet and wake are the row's attacks and `detonate`.
local LAKE = 6080                   -- outdoor.yml: the Lilymere's radius from its middle
local LEASH = 4096                  -- it keeps to the water round its place
local CALM_AFTER = 60
local ASK = 64233                   -- directives.yml events islandback_calm

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onStart = function(self, s)
        self:setLeash(LEASH)
    end,
    onLoad = function(self, s)
        self:setLeash(LEASH)
    end,
    onThink = function(self, s)
        if not self:isHostile() then
            s.away = nil
            return
        end
        if self:distanceToParty() <= LAKE then
            s.away = nil
            return
        end
        s.away = s.away or self:age()
        if self:age() - s.away >= CALM_AFTER then
            s.away = nil
            self:runEvent(ASK)
        end
    end,
}
