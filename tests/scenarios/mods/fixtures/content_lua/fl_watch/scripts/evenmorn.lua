-- The watchful eye on Evenmorn Island: a message each time the party arrives, a count of the arrivals and a count per
-- cause of the arrival (new_game, travel, load: MOD_LUA_API.md's map_enter payload).
mod.on("map_enter", {}, function(payload)
    evt.StatusText(tr("The watchful eye opens over Evenmorn Island."))
    mod.set("evenmorn_arrivals", mod.get("evenmorn_arrivals", 0) + 1)
    local key = "arrivals_" .. tostring(payload.cause)
    mod.set(key, mod.get(key, 0) + 1)
end)
