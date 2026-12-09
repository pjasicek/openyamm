-- Arcane guild overlay (level_generation/projects/arcane_guilds/maps/build_maps.py): the The Arcane Guild's door
-- and sign in Ravenshore. The map's own Lua is generated and stays untouched.

RegisterEvent(700, "The Arcane Guild", function()
    evt.EnterHouse(1612)
end, "The Arcane Guild")

RegisterEvent(701, "The Arcane Guild", nil, "The Arcane Guild")
