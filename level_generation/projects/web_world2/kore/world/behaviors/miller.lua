-- The Miller (Kore, lane W, wave 3; baseline/combat/bosses.md "The Miller"): D08's boss. While the mill sweep turns its
-- shield (a third of its health, KoreField, back after 5 s) holds. A brake lever's click (kore_lastleaf.lua
-- Kore.millBrake) stalls the sweep 20 s and says "brake": the shield drops and cannot refill for those 20 s, and the
-- Miller is 30 % slower. The slam is the row's `detonate`. A load during a stall starts afresh (the stall is the map's).
local STALL, SLOW = 20, 0.7

local function unbrake(self, s)
    s.braked = false
    self:setSpeed(1.0)
end

return Behavior.define{
    version = 1,
    onLoad = function(self, s)
        if s.braked then
            unbrake(self, s)
        end
    end,
    onTrigger = function(self, s, message)
        if message == "brake" then
            s.braked = true
            self:suspendShield(STALL)
            self:setSpeed(SLOW)
            self:startTimer("unbrake", STALL)
        end
    end,
    onTimer = {
        unbrake = unbrake,
    },
}
