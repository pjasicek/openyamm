-- The Hive Queen (D14, DECISIONS H-74, H-79; lane V-W). Phase 1: no shield (held down from the start). Phase 2 at
-- 70 %: her Ward shield rises, fed by the four Queen's Egg Sacs (the rows' shield link), and the map's vents wake
-- (map event 64143, Hesper.queenPhase(2)). Phase 3 at 35 %: enrage (faster), event 64144. Every 25 s she screams
-- two Crown Brood out of her roots. Her death is the finale (the map's queen_dies cinematic, Hesper.broodEnded()).
local BROOD = 10291
local EVERY = 25

local function sync(self, s)
    if not s.phase2 then
        self:suspendShield()
    end
    if s.enraged then
        self:setSpeed(1.4)
    end
end

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onStart = sync,
    onLoad = sync,
    onThink = function(self, s)
        if not self:isHostile() or self:distanceToParty() > 3500 then
            return
        end
        if not s.greeted then
            s.greeted = true
            s.next = self:age() + EVERY
            self:say("The Hive Queen turns all her eyes on you. The whole hive screams with her.")
            self:playSound("hh_queen_shriek")
        end
        if self:age() >= (s.next or 0) then
            s.next = self:age() + EVERY
            self:perform{clip = "scream", seconds = 2.6, fallback = "fidget", sound = "hh_queen_shriek"}
            -- From her mouth (11.95 m up and 1.23 m ahead on the 15 m model: V-C1's Socket_Mouth).
            self:effect("openyamm:fx/arcane_pulse", 2.5, 0.8, 123)
            self:summon(BROOD, 2, 420)
        end
    end,
    onHealthBelow = {
        [0.7] = function(self, s)
            s.phase2 = true
            self:perform{clip = "shield_raise", seconds = 2.4, fallback = "fidget"}
            self:restoreShield()
            self:playSound("hh_queen_shriek")
            self:runEvent(64143)
        end,
        [0.35] = function(self, s)
            -- No skin swap at run time: the Enrage clip, the haste and the sac's fast pulse carry phase 3 (V-C1).
            s.enraged = true
            self:perform{clip = "enrage", seconds = 3.0, fallback = "fidget"}
            self:setSpeed(1.4)
            self:playSound("hh_queen_shriek")
            self:runEvent(64144)
        end,
    },
}
