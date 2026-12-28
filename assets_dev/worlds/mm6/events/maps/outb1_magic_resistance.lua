-- Magic resistance is Mind, Body and Spirit here (MM6.AddMagicResistance in mm6_common.lua, #231).

evt.meta.map.learnedEffect[103].effect = "+10 Mind, Body and Spirit resistance permanent"

ReplaceMapEvent(103, "Drink from Fountain", function()
    if not IsPlayerBitSet(PlayerBit(68)) then
        SetPlayerBit(PlayerBit(68))
        MM6.AddMagicResistance(10)
        SetValue(Eradicated, 0)
        evt.StatusText("+10 Mind, Body and Spirit resistance permanent")
        SetAutonote(436) -- The fountain north of the Dragon Tower in the town of Kriegspire.
        return
    end

    SetValue(Eradicated, 0)
end, "Drink from Fountain")
