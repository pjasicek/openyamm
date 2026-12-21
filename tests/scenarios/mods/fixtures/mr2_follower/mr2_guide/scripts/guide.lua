-- Lina's topics: she follows the party when it has room, says whether she does, and goes home.
-- QBit 143131: she joined; 143132: she said she follows; 143133: she went home (the call found her).

RegisterGlobalEvent(61131, "Follow me", function()
    if evt.AddFollower(7131) then
        evt.SetQuestBit(143131)
        evt.StatusText("Lina follows you.")
    else
        evt.ClearQuestBit(143131)
        evt.StatusText("Lina finds no room in the party.")
    end
end)

RegisterGlobalEvent(61132, "Are you with us", function()
    if evt.HasFollower(7131) then
        evt.SetQuestBit(143132)
    else
        evt.ClearQuestBit(143132)
    end
end)

RegisterGlobalEvent(61133, "Go home", function()
    if evt.RemoveFollower(7131) then
        evt.SetQuestBit(143133)
    end
end)
