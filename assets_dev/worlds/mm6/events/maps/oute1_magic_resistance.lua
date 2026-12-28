-- Magic resistance is Mind, Body and Spirit here (MM6.AddMagicResistance in mm6_common.lua, #231).

evt.meta.map.learnedEffect[101].effect = "+20 Mind, Body and Spirit resistance temporary"

ReplaceMapEvent(101, "Drink from Fountain.", function()
    if MM6.RaiseTemporaryMagicResistance(20) then
        evt.StatusText("+20 Mind, Body and Spirit resistance temporary")
        SetAutonote(406) -- The southeast fountain in the Eel Infested Waters.
        return
    end

    evt.StatusText("Refreshing")
end, "Drink from Fountain.")
