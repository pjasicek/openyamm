-- The ferryman's topics: each moves the party to another map from the conversation.

-- The map name 4th: no form of evt.MoveToMap takes it there, so the call is a mod Lua error and the party stays.
RegisterGlobalEvent(61111, "Wrong ferry", function()
    evt.MoveToMap(0, 0, 0, "7out02.odm")
end)

-- The short form: the map name 5th and last; 0, 0, 0 is the map's start.
RegisterGlobalEvent(61112, "Ferry to Harmondale", function()
    evt.MoveToMap(0, 0, 0, 0, "7out02.odm")
end)

-- The legacy tuple: the map name 9th.
RegisterGlobalEvent(61113, "Ferry to Evenmorn", function()
    evt.MoveToMap(15616, 6390, 193, 1536, 0, 0, 0, 0, "out09.odm")
end)
