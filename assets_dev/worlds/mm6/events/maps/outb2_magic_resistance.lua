-- Magic resistance is Mind, Body and Spirit here (MM6.AddMagicResistance in mm6_common.lua, #231).

evt.meta.map.learnedEffect[101].effect = "+5 Mind, Body and Spirit resistance permanent"
evt.meta.map.learnedEffect[103].effect = "+30 Mind, Body and Spirit resistance temporary"

ReplaceMapEvent(101, "Drink from Well.", function()
    if not IsPlayerBitSet(PlayerBit(65)) then
        SetPlayerBit(PlayerBit(65))
        MM6.AddMagicResistance(5)
        SetValue(DiseasedRed, 0)
        evt.StatusText("+5 Mind, Body and Spirit resistance permanent")
        SetAutonote(430) -- The well in the southeast of Blackshire.
        return
    end

    SetValue(DiseasedRed, 0)
end, "Drink from Well.")

ReplaceMapEvent(103, "Drink from Fountain", function()
    if MM6.RaiseTemporaryMagicResistance(30) then
        SetValue(Stoned, 0)
        evt.StatusText("+30 Mind, Body and Spirit resistance temporary")
        SetAutonote(432) -- The fountain in the south side of Blackshire.
        return
    end

    SetValue(Stoned, 0)
end, "Drink from Fountain")
