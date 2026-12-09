-- The Comb Queen (Kore, lane W, wave 2; baseline/combat/bosses.md "The Comb Queen"): D05's boss calls the brood each
-- time she loses a third of her health. At two thirds and one third she asks the map Lua (event comb_brood,
-- kore_scripts.lua Kore.combBrood): every standing brood cell opens, two Brood Pollinators each and a Soldier for
-- every two cells. Her honey globs' burst and her rage are the row's `missile_blast` and `frenzy`.
local ASK = 64230                   -- directives.yml events comb_brood

local function ask(self)
    self:runEvent(ASK)
end

return Behavior.define{
    version = 1,
    onHealthBelow = {[0.667] = ask, [0.334] = ask},
}
