-- The Hierarch (D13, DECISIONS H-74; lane V-W): his Ward-grade shield draws on the four Throne Conduits spread over
-- the ship (the rows' shield link, radius 6000). The fight is a duel: while he fights he calls a Noble every 20 s
-- while fewer than four Nobles stand near him, and at a third of his health he falters (map event 64142,
-- Hesper.hierarchFalter: the map's own Hesper.onHierarchFalter).
local NOBLES = {[10180] = true, [10181] = true, [10182] = true}
local CAP = 4
local EVERY = 20

local function noblesNear(self)
    local count = 0
    for _, target in ipairs(self:targets(3000)) do
        if target.kind == "actor" and NOBLES[target.monster] then
            count = count + 1
        end
    end
    return count
end

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onThink = function(self, s)
        if not self:isHostile() or self:distanceToParty() > 3000 then
            return
        end
        if not s.greeted then
            s.greeted = true
            s.next = self:age() + EVERY
            self:say("The Hierarch: \"You broke my wards and burned my city. Kneel, and I will make it quick.\"")
        end
        if self:age() >= (s.next or 0) then
            s.next = self:age() + EVERY
            if noblesNear(self) < CAP then
                self:summon(10181, 1, 300)
            end
        end
    end,
    onHealthBelow = {
        [0.334] = function(self, s)
            self:runEvent(64142)
        end,
    },
}
