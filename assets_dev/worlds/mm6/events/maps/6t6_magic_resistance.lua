-- Magic resistance is Mind, Body and Spirit here (MM6.AddMagicResistance in mm6_common.lua, #231).

ReplaceMapEvent(46, "Shrine of Earth", function()
    if IsQBitSet(QBit(1345)) then return end

    if IsQBitSet(QBit(1339)) and IsQBitSet(QBit(1340)) and IsQBitSet(QBit(1341)) then
        evt.StatusText("+10 Mind, Body and Spirit resistance permanent")
        MM6.AddMagicResistance(10)
        SetQBit(QBit(1345))
        return
    end

    evt.StatusText("You're not worthy!")
end, "Shrine of Earth")
