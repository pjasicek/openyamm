-- MMMerge map supplement: Castle Gryphonheart portraits stay taken after the map refills.

RegisterMapOnLoadEvent(65033, "Restore Castle Gryphonheart portraits", function()
    if IsQBitSet(QBit(776)) then -- Took Roland Painting
        evt.SetTexture(15, "chb1")
    end

    if IsQBitSet(QBit(777)) then -- Took Archi Painting
        evt.SetTexture(16, "chb1")
    end
end)
