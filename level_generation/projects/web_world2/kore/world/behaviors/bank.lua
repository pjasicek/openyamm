-- Decanting banks (Kore, lane W; baseline/combat/abilities.md section 3 "Decanting bank: decants young"): a bank asks
-- the map Lua every 5 s (kore_scripts.lua Kore.bankDecant), which decants once 40 s of the deck clock have passed since
-- its last, asks Kore.partyNear (K-30) whether a party is within 2,500 and keeps the six alive and the campaign budget
-- of twelve in saved globals, which a refill keeps and this script's own state would not. The map's clock is the one
-- pacer: asking every 40 s by this script's own age raced it and lost a whole period round a save and a load. Its
-- death sets its shut QBit through the kill hook. When the map decants its young it says "decant": lane C's Decant
-- clip (2.5 s, the six lids open and close).
local EVERY = 5
local DECANT = 64226      -- directives.yml events bank_decant
local DECANT_SECONDS = 2.5

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onThink = function(self, s)
        if self:age() >= (s.next or 0) then
            s.next = self:age() + EVERY
            self:runEvent(DECANT)
        end
    end,
    onTrigger = function(self, s, message)
        if message == "decant" and not self:isPerforming() then
            self:perform{clip = "decant", seconds = DECANT_SECONDS, fallback = "fidget"}
        end
    end,
}
