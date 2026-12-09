-- Arcane guild overlay (level_generation/projects/arcane_guilds/maps/build_maps.py): the Adept Guild of the Arcane's door
-- and sign in Free Haven. The map's own Lua is generated and stays untouched.

RegisterEvent(700, "Adept Guild of the Arcane", function()
    evt.EnterHouse(1609)
end, "Adept Guild of the Arcane")

RegisterEvent(701, "Adept Guild of the Arcane", nil, "Adept Guild of the Arcane")
