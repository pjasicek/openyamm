-- MMMerge map supplement: Paradise Valley desert fountain.

-- RegisterEvent, not ReplaceMapEvent, which would drop the event's weekly refill timer.
RegisterEvent(100, "Drink from Fountain", function()
    SetAutonote(440) -- 100 Hit points and spell points from fountain in the desert in Paradise Valley.

    if not IsAtLeast(MapVar(2), 1) then
        evt.StatusText("Refreshing!")
        return
    end

    SubtractValue(MapVar(2), 1)
    AddValue(CurrentSpellPoints, 100)
    AddValue(CurrentHealth, 100)
    evt.StatusText("+100 Power temporary.")
end, "Drink from Fountain")
