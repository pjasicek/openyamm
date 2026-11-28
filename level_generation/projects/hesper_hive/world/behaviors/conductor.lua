-- The Conductor (D10; lane V-W): immune while Ward Heart III stands (Ward III, QBit 120071), as the High Pyre with
-- Ward I; Hesper.wardBroken(3) drops it.
local WARD_III = 120071

local function syncWard(self, state)
    state.broken = self:qbit(WARD_III)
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
        if not state.broken and self:qbit(WARD_III) then
            syncWard(self, state)
        end
    end,
}
