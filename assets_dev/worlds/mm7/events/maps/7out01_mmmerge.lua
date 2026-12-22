-- MMMerge supplement: Emerald Island taverns do not offer Arcomage.

RegisterHouseTopicFilter(65001, "MMMerge Emerald Island tavern topics", function(context)
    MM7.FilterTavernTopicsWithoutArcomage(context)
end)

-- The western well also writes its autonote. RegisterEvent, not ReplaceMapEvent, which would drop the event's
-- monthly refill timer.
RegisterEvent(114, "Drink from the Well", function()
    if IsAtLeast(BaseLuck, 15) or not IsAtLeast(MapVar(4), 1) then
        evt.StatusText("Refreshing!")
        return
    end

    SubtractValue(MapVar(4), 1)
    AddValue(BaseLuck, 2)
    SetAutonote(261) -- 2 points of permanent Luck from the well on the western edge of Emerald Island.
    evt.StatusText("+2 Luck permanent")
end, "Drink from the Well")
