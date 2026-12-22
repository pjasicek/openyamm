-- MMMerge map supplement: Dragoons' Keep artifact chest.

-- MapVar(5) set means that the chest still holds Zoltan's artifact (chest 10, not 11). Once Zoltan has it, a
-- refilled map must not offer it again.
ReplaceMapEvent(42, nil, function()
    if HasAward(Award(89)) then -- Found Zoltan's Artifact
        SetValue(MapVar(5), 0)
    elseif IsQBitSet(QBit(1028)) then -- 4 D10, given when you retreive artifact from chest
        SetValue(MapVar(5), 1)
    end
end)
AppendMapOnLoadEvent(42) -- ReplaceMapEvent drops the event from the on-load list.
