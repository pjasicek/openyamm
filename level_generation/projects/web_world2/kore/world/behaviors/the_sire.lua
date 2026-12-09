-- The Sire (Kore, lane W, wave 3; baseline/combat/bosses.md "The Sire"): the gold dragon in the Russetwood's hollow,
-- asleep until hit or a party comes within 600 (lane O places it dormant; kore_lastleaf.lua wakes it by distance). Its
-- breath is always told: the row's Dragon Breath never comes by chance (setSpell chance 0); every 12 s while it fights
-- it rears and glows for 1.5 s, then breathes (as Hesper's cinder_matriarch.lua). A trunk between it and the party
-- stops the breath. Bite, fire bolt, tail sweep and rage are the row's attacks, `detonate` and `frenzy`.
local EVERY, TELL = 12, 1.5
local BREATH = {spell = "Dragon Breath", skill = 26, mastery = "grandmaster"}

local function noChanceBreath(self)
    self:setSpell{spell = BREATH.spell, skill = BREATH.skill, mastery = BREATH.mastery, chance = 0}
end

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onStart = noChanceBreath,
    onLoad = noChanceBreath,
    onThink = function(self, s)
        if not self:isHostile() or self:distanceToParty() > 4000 or self:hasTimer("breath") then
            return
        end
        s.next = s.next or self:age() + EVERY / 2
        if self:age() >= s.next then
            s.next = self:age() + EVERY
            self:perform{clip = "cast", seconds = TELL, fallback = "fidget", effect = "openyamm:fx/ember_impact"}
            self:startTimer("breath", TELL)
        end
    end,
    onTimer = {
        breath = function(self, s)
            self:castNext{spell = BREATH.spell, skill = BREATH.skill, mastery = BREATH.mastery}
        end,
    },
}
