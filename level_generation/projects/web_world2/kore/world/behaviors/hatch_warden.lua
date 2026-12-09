-- The Hatch Warden (Kore, lane W; baseline/combat/bosses.md "The Hatch Warden"): two turrets on one ceiling rail.
-- The shields' link, the overclock and the stall are the row's data (shield link, frenzy on_shield_break); this script
-- adds the icicle: a broken icicle's event (lane D's map Lua, or Kore.icicle) sends "icicle" to a turret within 192
-- through evt.TriggerActor, and its shield is empty for 6 s.
local SHIELD_DOWN = 6

return Behavior.define{
    version = 1,
    onTrigger = function(self, s, message)
        if message == "icicle" then
            self:suspendShield(SHIELD_DOWN)
        end
    end,
}
