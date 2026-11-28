-- Hornholt's brood hearts (DECISIONS H-80; lane V-W): while the party is within 2,500 a living heart hatches two
-- Crown Brood Stalkers every 30 s (at most eight from one heart); its death bursts it and snaps its spire (the kill
-- hook: Hesper.spireDown). Hatched brood are not Hornholt's defenders.
local REACH = 2500
local EVERY = 30
local MOST = 4

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onThink = function(self, s)
        if (s.hatched or 0) >= MOST or self:distanceToParty() > REACH then
            return
        end
        if self:age() >= (s.next or 0) then
            s.next = self:age() + EVERY
            s.hatched = (s.hatched or 0) + 1
            self:perform{clip = "hatch", seconds = 2.0, fallback = "fidget"}
            self:summon(10291, 2, 220)
        end
    end,
    onDeath = function(self, s)
        self:effect("openyamm:fx/impact/acid", 3.5, 0.4)
    end,
}
