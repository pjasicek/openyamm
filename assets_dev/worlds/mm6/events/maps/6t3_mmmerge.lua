-- MMMerge map supplement: Temple of the Sun rescue follower state.

ReplaceMapEvent(30, nil, function()
    if IsQBitSet(QBit(1030)) then -- 6 T3, given when you rescue prisoner.
        return
    end

    SetQBit(QBit(1030)) -- 6 T3, given when you rescue prisoner.
    SetQBit(QBit(1705)) -- Replacement for NPCs 155 ver. 6
    AddFollowerNpc(940)
    evt.SpeakNPC(940)
end)

-- The spear has its own map variable: MapVar(2) counts the two levers that open door 16.
ReplaceMapEvent(55, nil, function()
    if IsAtLeast(MapVar(3), 1) then
        return
    end

    SetValue(MapVar(3), 1)
    evt.GiveItem(5, 26) -- a spear
end)
