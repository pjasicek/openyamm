-- The Ward Heart in the Hall of Sins protects the High Pyre until the party shatters it.
local function syncWard(self, state)
    state.broken = self:qbit(120005)
    self:setInvulnerable(not state.broken)
    if state.broken then
        self:suspendShield()
    end
end

return Behavior.define{
    version = 1,
    think_interval = 0.1,
    onStart = syncWard,
    onLoad = syncWard,
    onThink = function(self, state)
        if not state.broken and self:qbit(120005) then
            syncWard(self, state)
        end
    end,
}
