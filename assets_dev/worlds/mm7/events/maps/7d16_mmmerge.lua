-- MMMerge map supplement: The Wine Cellar exit carries the cellar's name.

ReplaceMapEvent(501, "Leave the Wine Cellar", function()
    SetQBit(QBit(619)) -- Slayed the vampire
    evt.MoveToMap(8216, -10619, 289, 0, 0, 0, 0, 1, "7out13.odm") -- Tatalia
end, "Leave the Wine Cellar")
