-- A Seed Pod (Kore, lane W, wave 4; baseline/combat/bosses.md "The Husbandman", Sow): lobbed round the party by the
-- Husbandman. The map hatches it at 6 s into Lastleaf stock (kore_midsummer.lua Kore.podHatch, on the deck clock)
-- unless it is broken first; here only its tell, the last 1.5 s before it opens.
local HATCH_AT, TELL = 6, 1.5

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onThink = function(self, s)
        if not s.told and self:age() >= HATCH_AT - TELL then
            s.told = true
            self:perform{clip = "hatch", seconds = TELL, fallback = "fidget"}
        end
    end,
}
