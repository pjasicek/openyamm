-- The Queen's Egg Sacs (D14; lane V-W): the Hive Queen's shield links. Hit below half, a sac splits and two Brood
-- Stalkers crawl out (once); its death bursts it.
return Behavior.define{
    version = 1,
    onHealthBelow = {
        [0.5] = function(self, s)
            self:perform{clip = "hatch", seconds = 2.4, fallback = "fidget"}
            self:summon(10082, 2, 200)
        end,
    },
    onDeath = function(self, s)
        self:effect("openyamm:fx/impact/acid", 3.0, 0.4)
    end,
}
