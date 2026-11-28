-- The Forgemaster (D08, DECISIONS H-74; lane V-W): no shield. While he fights, every 4 s map event 64141 runs
-- Hesper.forgeHeal(): each living Capacitor Column heals him 1 % of his hit points along a green arc.
local EVERY = 4

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onThink = function(self, s)
        if not self:isHostile() or self:distanceToParty() > 4000 then
            return
        end
        if not s.greeted then
            s.greeted = true
            self:say("The Forgemaster: \"My columns sing. Every wound you give me, they mend.\" "
                .. "(Break the capacitor columns.)")
        end
        if self:age() >= (s.next or 0) then
            s.next = self:age() + EVERY
            self:runEvent(64141)
        end
    end,
}
