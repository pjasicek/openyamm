-- A second SetMapMetadata on the map, beside maps/fc_pit.lua's (tests/ModLuaApiTests.cpp reads what such a pair gives).
SetMapMetadata({openedChestIds = {[21] = {1}},
    contextActions = {[21] = {kind = "enter_house", source = "opcode", houseId = 2191}}})
