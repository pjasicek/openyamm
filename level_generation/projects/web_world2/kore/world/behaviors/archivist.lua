-- The Archivist (Kore, lane W; baseline/combat/bosses.md "The Archivist"): a filing machine fixed under the east end
-- of its ceiling rail in D02. Its canisters, Ice Bolt and anchoring are the row's data. Once a party is in its stack,
-- every 25 s (20 s below a third) a lit drawer bank thaws two frozen stock (kore_scripts.lua Kore.archivistThaw), and
-- at 66 % and 33 % of its health the shelf walls move (the map's hooks archivist_shelves_1 and _2).
local EVERY, EVERY_LOW = 25, 20
local WAKE_REACH = 3000
local THAW, SHELVES_1, SHELVES_2 = 64223, 64224, 64225    -- directives.yml events archivist_thaw, archivist_shelves_*

local function every(s)
    return s.low and EVERY_LOW or EVERY
end

return Behavior.define{
    version = 1,
    think_interval = 1.0,
    onThink = function(self, s)
        if not s.begun then
            if self:distanceToParty() <= WAKE_REACH then
                s.begun = true
                s.next = self:age() + every(s)
            end
            return
        end
        if self:age() >= (s.next or 0) then
            s.next = self:age() + every(s)
            self:runEvent(THAW)
        end
    end,
    onHealthBelow = {
        [0.66] = function(self, s)
            self:runEvent(SHELVES_1)
        end,
        [0.33] = function(self, s)
            s.low = true
            self:runEvent(SHELVES_2)
        end,
    },
}
