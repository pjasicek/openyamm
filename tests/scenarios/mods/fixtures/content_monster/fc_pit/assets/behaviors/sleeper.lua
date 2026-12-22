return Behavior.define{
    onStart = function(self, s)
        self:setInvulnerable(false)
        self:runEvent(7)
    end,
}
