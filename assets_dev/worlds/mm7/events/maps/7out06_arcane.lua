-- Arcane guild overlay (level_generation/projects/arcane_guilds/maps/build_maps.py): the Master Guild of the Arcane's door
-- and sign in the Bracada Desert. The map's own Lua is generated and stays untouched.

RegisterEvent(700, "Master Guild of the Arcane", function()
    evt.EnterHouse(1611)
end, "Master Guild of the Arcane")

RegisterEvent(701, "Master Guild of the Arcane", nil, "Master Guild of the Arcane")
