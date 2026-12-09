-- Koi serpents (Kore, lane W; baseline/combat/abilities.md "Koi serpent: keeps to its water", rows 12280-12282 and
-- Lastleaf's 12500-12502). The row's `YS` binds a swimmer to its water volume indoors (devdocs/INDOOR_OPEN_SKY.md
-- "Swimming"); outdoors, where water has no volumes, it flies low and this leash keeps it over its pool. Indoors the
-- leash is wider than the pool and changes nothing. The leash is not saved: set at the start and on every load.
local LEASH = 1024    -- map units from where the koi was placed (a deck's river pool; lane O may ask for another)

local function keepToWater(self)
    self:setLeash(LEASH)
end

return Behavior.define{
    version = 1,
    onStart = keepToWater,
    onLoad = keepToWater,
}
