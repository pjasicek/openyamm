-- Egg clusters (D04 Spawning Pits, the Clutch Fields, the Hall's nursery; DECISIONS H-52; lane K10 from K7b's
-- proposal). Stationary and burnable. While the party is within 1,500 units a living cluster hatches every 12 s: it
-- plays its `hatch` clip and two Brood (10080) crawl out at 0.7 s, at most twice (four Brood, the Clutch Fields'
-- "hatch 4 each"). The maps' own kill checks drive their larger waves. Killing it bursts the sac.
local REACH = 1500
local EVERY = 12
local HATCHES = 2

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onThink = function(self, s)
        if (s.hatched or 0) >= HATCHES or self:hasTimer("hatch") or self:hasTimer("brood") then
            return
        end
        if self:distanceToParty() <= REACH and self:age() >= (s.next or 0) then
            self:startTimer("hatch", 0.01)
        end
    end,
    onTimer = {
        hatch = function(self, s)
            s.hatched = (s.hatched or 0) + 1
            s.next = self:age() + EVERY
            self:perform{clip = "hatch", seconds = 2.4, fallback = "fidget"}
            self:startTimer("brood", 0.7)
        end,
        brood = function(self, s)
            self:summon(10080, 2, 160)
        end,
    },
    onDeath = function(self, s)
        self:effect("openyamm:fx/impact/acid", 2.5, 0.4)
    end,
}
