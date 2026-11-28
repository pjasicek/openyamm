-- The Cinder Matriarch (D09; lane V-W): every 14 s while she fights she hops to another standing perch (map event
-- 64146, Hesper.matriarchHop), lands, glows for 1.5 s (the breath telegraph) and breathes (her Dragon Breath next);
-- then map event 64147 lets the map crumble the piece the party stands on. At 2/3 and 1/3 she screams (64145).
local EVERY = 14

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onThink = function(self, s)
        if not self:isHostile() or self:distanceToParty() > 5000 then
            return
        end
        if self:age() >= (s.next or 0) and not self:hasTimer("land") and not self:hasTimer("breath") then
            s.next = self:age() + EVERY
            self:runEvent(64146)
            self:startTimer("land", 4.0)
        end
    end,
    onTimer = {
        land = function(self, s)
            self:perform{clip = "land", seconds = 1.5, fallback = "fidget",
                         effect = "openyamm:fx/ember_impact", sound = "hh_matriarch_land"}
            -- Lane V-AU: the inhale under the 1.5 s glow runs into the flame (3 s).
            self:playSound("hh_matriarch_breath")
            self:startTimer("breath", 1.5)
        end,
        breath = function(self, s)
            self:castNext{spell = "Dragon Breath", skill = 24, mastery = "grandmaster"}
            self:runEvent(64147)
        end,
    },
    onHealthBelow = {
        [0.667] = function(self, s)
            self:runEvent(64145)
        end,
        [0.334] = function(self, s)
            self:runEvent(64145)
        end,
    },
}
