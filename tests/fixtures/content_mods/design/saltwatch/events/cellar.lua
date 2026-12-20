mod.on("monster_killed", {map = "saltwatch_cellar", actor = "warden"}, function(event)
    evt.SetQuestBit("warden_defeated")
end)

mod.condition("ready", function()
    return mod.eligible("warden_bounty")
end)

mod.action("collect", function()
    local ok, reason = mod.complete("warden_bounty")
    if not ok and reason == "inventory_full" then
        evt.StatusText("Make room in your pack for the ring.")
    end
end)
