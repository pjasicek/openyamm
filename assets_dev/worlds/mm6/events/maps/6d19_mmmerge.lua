-- MMMerge map supplement: Agar's Laboratory chest and cauldron.

-- Chest 0 is the empty one of event 18.
ReplaceMapEvent(20, "Chest", function()
    evt.OpenChest(2)
end, "Chest")
SetMapContextAction(20, { kind = "open_chest", source = "override", chestIds = {2} })
evt.meta.map.openedChestIds[20] = {2}

-- Only a cursed character survives the brew, and it works once for each character.
ReplaceMapEvent(35, "Cauldron", function()
    evt.ForPlayer(Players.Current)

    if not IsAtLeast(Cursed, 0) then
        SetValue(Dead, 0)
        return
    end

    if IsPlayerBitSet(PlayerBit(60)) then
        return
    end

    SetPlayerBit(PlayerBit(60))
    AddValue(BaseIntellect, 50)
    evt.StatusText("+50 Intellect permanent.")
end, "Cauldron")
