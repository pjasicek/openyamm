-- MAW content of this map (devdocs/maw/MAPS_CONTENT.md): loaded after the world's events, for MAW games only.

-- The stat shrine prays in any month, while The Seer's Pilgrimage has not been paid out (MAPS_CONTENT.md §3.1).
-- MMerge made MM6's magic resistance fire, which the Shrine of Fire already gives: as the standard ruleset's shrine
-- (MM6.Shrines.Magic), this one raises Mind, Body and Spirit (issue #63).
ReplaceMapEvent(261, "Shrine of Magic", function()
    if not IsQBitSet(QBit(1230)) then -- NPC
        SetQBit(QBit(1230)) -- NPC
        if not IsQBitSet(QBit(1242)) then -- NPC
            SetQBit(QBit(1242)) -- NPC
            evt.ForPlayer(Players.All)
            AddValue(MindResistance, 10)
            AddValue(BodyResistance, 10)
            AddValue(SpiritResistance, 10)
            evt.StatusText("+10 Mind, Body and Spirit resistance permanent")
            return
        end
        evt.ForPlayer(Players.All)
        AddValue(MindResistance, 3)
        AddValue(BodyResistance, 3)
        AddValue(SpiritResistance, 3)
        evt.StatusText("+3 Mind, Body and Spirit resistance permanent")
        return
    end
    evt.StatusText("You pray at the shrine.")
end, "Shrine of Magic")
