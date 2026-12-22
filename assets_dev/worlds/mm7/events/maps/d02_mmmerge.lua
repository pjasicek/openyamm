-- MMMerge map supplement: magic dust chest.

-- After a refill the chest opens without the dust (chest 0); the generated event did nothing.
ReplaceMapEvent(176, "Chest", function()
    if IsQBitSet(QBit(673)) and not IsAtLeast(MapVar(2), 1) then -- Got magic dust out of chest
        evt.OpenChest(0)
        return
    end

    SetValue(MapVar(2), 1)
    SetQBit(QBit(673)) -- Got magic dust out of chest
    evt.OpenChest(1)
end, "Chest")
