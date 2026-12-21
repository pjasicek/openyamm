-- Bloodmoon Isle's own Lua, bound to bloodmoonisle.odm in mod.yml `scripts:` (it runs only on the isle, after the
-- map's script maps/bloodmoonisle.lua, in the mod's one environment).

-- Arriving. map_enter's `cause` (feature observers, revision 2) is "travel" for a landing by boat, by the signal
-- brazier's rowboat or out of the dungeon, "new_game" for a new game started on the isle and "load" for a save loaded
-- here. The filter picks landings only: each one is counted (a saved integer of the mod's own) and says its line, and
-- loading a save made on the isle says nothing again.
mod.on("map_enter", {cause = "travel"}, function(payload)
    local landings = mod.get("landings", 0)
    if landings == 0 then
        SetAutonote(mod.ref("autonotes", "pier_road"))
    end
    mod.set("landings", landings + 1)
    evt.StatusText("The keel grinds onto the shingle. The oarsman will not look up at the red moon.", 4)
end)
