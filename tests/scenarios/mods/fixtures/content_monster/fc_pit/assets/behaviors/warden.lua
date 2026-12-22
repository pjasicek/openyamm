-- Does nothing until the map wakes it, so that the fixture's other scenario plays as before.
return Behavior.define{
    onTrigger = function(self, s, message)
        assert(message == "wake")
        s.woken = (s.woken or 0) + 1
        self:setInvulnerable(true)
        self:addWard{id = "shell", radius = 300, visual = false}

        if s.woken == 1 then
            assert(self:summon(20102, 2, 200))
            assert(not pcall(self.runEvent, self, 501))
            self:runEvent(4)
        else
            self:runEvent(5)
        end
    end,
}
