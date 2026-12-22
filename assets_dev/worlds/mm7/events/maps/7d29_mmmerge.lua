-- MMMerge supplement: Castle Harmondale local quest state.

AppendMapEvent(376, function()
    MM7.RemoveGolemFollowerIfConstructed()
end)

RemoveMapEvent(377)
RegisterMapOnLoadEvent(377, "MMMerge Harmondale mercenary invasion state", function()
    MM7.HideCastleHarmondaleGoblinsIfRebuilt()
    MM7.UpdateCastleHarmondaleMercenariesOnLoad()
end)

RegisterMapOnLeaveEvent(65029, "MMMerge Harmondale mercenary completion", function()
    MM7.MarkCastleHarmondaleMercenariesKilledIfClear()
end)

RegisterRestFoodCostHook(65030, "MMMerge Castle Harmondale free rest", function(context)
    MM7.MakeCastleHarmondaleRestFreeIfRebuilt(context)
end)

-- The scroll bookcase needs no Scroll Shop membership. MapVar(4) counts the finds, at most three.
ReplaceMapEvent(196, "Bookcase", function()
    if IsAtLeast(MapVar(4), 3) then
        return
    end

    local find = PickRandomOption(196, 1, {"scroll", "scroll", "scroll", "spell", "dust", "none"})

    if find == "none" then
        return
    elseif find == "scroll" then
        evt.GiveItem(5, ItemType.Scroll_)
    elseif find == "spell" then
        -- Fire Bolt, Feather Fall, Sparks, Dispel Magic, Heal, or nothing.
        local scrollId = PickRandomOption(196, 6, {1203, 1214, 1216, 1281, 1269, 0})

        if scrollId ~= 0 then
            AddValue(InventoryItem(scrollId), scrollId)
        end
    end

    if find == "dust" or PickRandomOption(196, 16, {1, 1, 1, 1, 0, 0}) == 1 then
        AddValue(MapVar(4), 1)
    end
end, "Bookcase")
