-- The watchful eye on Evenmorn Island: a message each time the party arrives, a count of the arrivals and a count per
-- cause of the arrival (new_game, travel, load: MOD_LUA_API.md's map_enter payload).
mod.on("map_enter", {}, function(payload)
    evt.StatusText(tr("The watchful eye opens over Evenmorn Island."))
    mod.set("evenmorn_arrivals", mod.get("evenmorn_arrivals", 0) + 1)
    local key = "arrivals_" .. tostring(payload.cause)
    mod.set(key, mod.get(key, 0) + 1)
end)

-- Start the watch once. Its regular interval is far longer than the wait in the scenario.
RegisterMapTimerEvent(62011, 3600, function()
    mod.set("ticks", mod.get("ticks", 0) + 1)
    evt.StopTimer(62011)
    local placed, actors = evt.SummonMonstersById{
        monster = 1, x = 8700, y = -3176, z = 32, count = 2, peaceful = true, loot = false
    }
    assert(placed == #actors)
    mod.set("watchers", placed)
end, "Island watch", "Post the watch")

RegisterMapOnLoadEvent(62012, "Watch bell", function()
    if mod.get("ticks", 0) == 0 then
        evt.StartTimer(62011, 1)
    end
end, "Ring the bell")
