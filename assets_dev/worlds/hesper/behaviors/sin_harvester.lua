-- The Sin-Harvester, the Hall of Sins' last boss (D05, DECISIONS H-56; lane K10). Four Ancient cradles graft him at
-- two thirds and one third of his health: this script tells the map (map events 64121 and 64122, registered by
-- hesper_common.lua: Hesper.harvesterGraft attaches the graft model and lets D05's cradles release their adds).
-- His entry line says the cradles can be broken. The first graft blinks him away, the second hastes him.
local ENTRY = "The Sin-Harvester: \"Every sin you carry is ripe. My cradles will sew them into me.\" "
    .. "(The cold-blue cradles can be broken.)"

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onLoad = function(self, s)
        if s.hasted then
            self:setSpeed(1.3)
        end
    end,
    onThink = function(self, s)
        if not s.greeted and self:isHostile() and self:distanceToParty() < 1600 then
            s.greeted = true
            self:say(ENTRY)
        end
    end,
    onHealthBelow = {
        [0.667] = function(self, s)
            self:blink()
            self:runEvent(64121)
        end,
        [0.334] = function(self, s)
            s.hasted = true
            self:setSpeed(1.3)
            self:runEvent(64122)
        end,
    },
}
