-- MMMerge map supplement: Free Haven sewer rescue follower state.

ReplaceMapEvent(8, nil, function()
    if IsQBitSet(QBit(1194)) -- Captured the Prince of Thieves.
        or not IsQBitSet(QBit(1122)) then -- Capture the Prince of Thieves and bring him to Lord Stone.
        return
    end

    SetQBit(QBit(1701)) -- Replacement for NPCs 17 ver. 6
    SetQBit(QBit(1194)) -- Captured the Prince of Thieves.
    AddFollowerNpc(802)
    evt.SpeakNPC(802)
end)

-- The house of this exit is the one at the far end of Free Haven (OY-1253).
ReplaceMapEvent(25, "Exit", function()
    evt.MoveToMap(3770, 7549, 256, 1024, 0, 0, 0, 6, "outc2.odm") -- Free Haven
end, "Exit")
