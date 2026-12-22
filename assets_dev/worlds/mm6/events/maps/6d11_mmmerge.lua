-- MMMerge map supplement: glass shard chest.

-- After a refill the chest is empty (11); chest 8 belongs to another event.
ReplaceMapEvent(50, "Chest", function()
    if IsQBitSet(QBit(1026)) and not IsAtLeast(MapVar(2), 1) then -- 2 D11, given for glass shard for staff of terrax
        evt.OpenChest(11)
        return
    end

    SetValue(MapVar(2), 1)
    SetQBit(QBit(1026)) -- 2 D11, given for glass shard for staff of terrax quest
    SetQBit(QBit(1210)) -- Quest item bits for seer
    evt.OpenChest(9)
end, "Chest")
SetMapContextAction(50, { kind = "open_chest", source = "override", chestIds = {9, 11} })
evt.meta.map.openedChestIds[50] = {9, 11}
