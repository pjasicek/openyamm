-- The Bile Bloats (D06, D07, the Hall; lane K10 from K7b's proposal): the sac bursts into a poison cloud on death.
-- The model bursts at 0.30 s of its Death clip; the cloud starts with dying. Within 384 units the party takes Body
-- damage through map events 64131-64134 (hesper_common.lua Hesper.bloatBurst).
local REACH = 384
local EVENTS = {[10110] = 64131, [10111] = 64132, [10112] = 64133, [10119] = 64134}

return Behavior.define{
    version = 1,
    onDeath = function(self, s)
        self:effect("openyamm:fx/impact/toxic_cloud", 3.0, 0.45)
        if self:distanceToParty() <= REACH then
            self:runEvent(EVENTS[self:monsterId()] or 64131)
        end
    end,
}
