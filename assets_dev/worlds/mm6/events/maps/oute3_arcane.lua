-- Arcane guild overlay (level_generation/projects/arcane_guilds/maps/build_maps.py): the Initiate Guild of the Arcane's door
-- and sign in New Sorpigal. The map's own Lua is generated and stays untouched.

RegisterEvent(700, "Initiate Guild of the Arcane", function()
    evt.EnterHouse(1608)
end, "Initiate Guild of the Arcane")

RegisterEvent(701, "Initiate Guild of the Arcane", nil, "Initiate Guild of the Arcane")
