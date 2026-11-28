-- The Ward Heart in the Ossuary (D07) protects the Ossuary Tyrant until the party breaks it (Ward II, QBit 120070;
-- lane K10, as high_pyre.lua does for Ward I).
local WARD_II = 120070

local function syncWard(self, state)
    state.broken = self:qbit(WARD_II)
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
        if not state.broken and self:qbit(WARD_II) then
            syncWard(self, state)
        end
    end,
}
