-- Old Share (Kore, lane W; baseline/combat/bosses.md "Old Share"): a Tiller three times the size, in Lastleaf's Tiller
-- Yard. Its prow turns aside 85 % of what hits it from the front 60 degrees (self:setArmoredFront). A fuel cell blown
-- beside it (Kore.fuelCellBlast, the cell's destroyed event) burns it and sends "fuel_cell": its prow drops for 3 s,
-- full damage from the front. At half health two of the six parked Tillers start (the map's hook
-- `old_share_tillers`, which knows its groups). Its charge, turn rate and knock-back are the row's data. A charge that
-- misses (E-3 onChargeEnd: a wall, a ledge, its length) and ends within 300 of a whole fuel cell breaks it (event
-- old_share_charge, kore_scripts.lua Kore.oldShareCharged), and the cell's own event blows it.
local FRONT_DEGREES = 60
local FRONT_SHARE = 0.15
local STALL = 3
local TILLERS, CHARGE = 64234, 64246       -- directives.yml events old_share_tillers, old_share_charge

local function armour(self, s)
    if s.stalled then
        -- A save taken while its prow was down: it is up again after the load.
        s.stalled = false
    end
    self:setArmoredFront(FRONT_DEGREES, FRONT_SHARE)
end

return Behavior.define{
    version = 1,
    onStart = armour,
    onLoad = armour,
    onTimer = {
        prow_up = function(self, s)
            s.stalled = false
            self:setArmoredFront(FRONT_DEGREES, FRONT_SHARE)
        end,
    },
    onTrigger = function(self, s, message)
        if message == "fuel_cell" then
            s.stalled = true
            self:setArmoredFront()
            self:perform{clip = "hit", seconds = STALL, fallback = "hit"}
            self:startTimer("prow_up", STALL)
        end
    end,
    onChargeEnd = function(self, s, hit)
        if not hit then
            self:runEvent(CHARGE)
        end
    end,
    onHealthBelow = {
        [0.5] = function(self, s)
            self:runEvent(TILLERS)
        end,
    },
}
