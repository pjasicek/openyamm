-- The Lamplighter (Kore, lane W, wave 4; baseline/combat/bosses.md "The Lamplighter"): D13's boss on the rail beam. The
-- lamp's flare and its rides between the rail's stops are the map's (kore_midsummer.lua Kore.flare: after each flare
-- it rides to another stop). Here only its tell: every 10 s while it fights it raises its staff for 2 s, then casts its
-- Light Bolt. Its sunbeam (attack2), the ward the Lamp Mirrors feed and the rage below a third are the row's.
local EVERY, TELL = 10, 2.0
local BOLT = {spell = "Light Bolt", skill = 30, mastery = "grandmaster"}

local function noChanceBolt(self)
    self:setSpell{spell = BOLT.spell, skill = BOLT.skill, mastery = BOLT.mastery, chance = 0}
end

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onStart = noChanceBolt,
    onLoad = noChanceBolt,
    onThink = function(self, s)
        if not self:isHostile() or self:distanceToParty() > 5000 or self:hasTimer("bolt") then
            return
        end
        s.next = s.next or self:age() + EVERY / 2
        if self:age() >= s.next then
            s.next = self:age() + EVERY
            self:perform{clip = "cast", seconds = TELL, fallback = "fidget", effect = "openyamm:fx/arcane_pulse"}
            self:startTimer("bolt", TELL)
        end
    end,
    onTimer = {
        bolt = function(self, s)
            self:castNext{spell = BOLT.spell, skill = BOLT.skill, mastery = BOLT.mastery}
        end,
    },
}
