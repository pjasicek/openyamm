-- The Harvest Warden (Kore, lane W, wave 3; baseline/combat/bosses.md "The Harvest Warden"): D12's boss. When the fight
-- starts it runs the Combine's engine (event harvest_engine, kore_lastleaf.lua Kore.threshStart: the drum turns, the
-- belts run, the floor shakes). At two thirds and one third two Tillers in the hangar start and drive in, only those
-- whose starter coil is whole (event harvest_tillers, Kore.harvestTillers). The reel sweep and the over-speed rage are
-- the row's `detonate` and `frenzy`.
local TILLERS, ENGINE = 64241, 64242            -- directives.yml events harvest_tillers, harvest_engine

local function call(self)
    self:runEvent(TILLERS)
end

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onThink = function(self, s)
        if not s.engine and self:isHostile() and self:distanceToParty() <= 3000 then
            s.engine = true
            self:runEvent(ENGINE)
        end
    end,
    onHealthBelow = {[0.667] = call, [0.334] = call},
}
