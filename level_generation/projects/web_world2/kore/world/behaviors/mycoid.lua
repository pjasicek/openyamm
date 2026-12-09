-- Mycoids (Kore, lane W, wave 3; baseline/combat/abilities.md "Mycoid"): it bursts when it dies (the monster table's
-- `explode` special does the damage) and leaves a cloud (Hesper's bile_bloat.lua look). The Mould Carpet tier has no
-- script (monsters.yml).
return Behavior.define{
    version = 1,
    onDeath = function(self, s)
        self:effect("openyamm:fx/impact/toxic_cloud", 1.6, 0.3)
    end,
}
