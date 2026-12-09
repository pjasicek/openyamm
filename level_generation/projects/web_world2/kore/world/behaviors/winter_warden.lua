-- The Winter Warden (Kore, lane W, wave 2; baseline/combat/bosses.md "The Winter Warden"): D03's boss docks at a
-- coolant coupling to make its shield whole. Its shield (KoreField, regen_delay_seconds 600) never comes back by
-- itself; at 75 %, 50 % and 25 % of its health it asks the map Lua (event winter_dock, kore_scripts.lua
-- Kore.winterDock), which sends it to the nearest standing coupling; on arrival the map says "dock" and it docks for
-- 5 s, then the shield is whole. A coupling broken while it docks says "undock": stunned 4 s, no shield. The rage
-- below a third is the row's `frenzy`.
local DOCK, STUN = 5, 4
local ASK = 64228                   -- directives.yml events winter_dock

local function ask(self)
    self:runEvent(ASK)
end

return Behavior.define{
    version = 1,
    onHealthBelow = {[0.75] = ask, [0.5] = ask, [0.25] = ask},
    onTrigger = function(self, s, message)
        if message == "dock" then
            s.docking = true
            self:perform{clip = "dock", seconds = DOCK, fallback = "fidget"}
            self:startTimer("docked", DOCK)
        elseif message == "undock" and s.docking then
            s.docking = false
            self:stopTimer("docked")
            self:perform{clip = "hit", seconds = STUN, fallback = "hit"}
        end
    end,
    onTimer = {
        docked = function(self, s)
            if s.docking then
                s.docking = false
                self:restoreShield()
            end
        end,
    },
}
