-- Magic resistance is Mind, Body and Spirit here (MM6.AddMagicResistance in mm6_common.lua, #231).

ReplaceMapEvent(33, "Bones", function()
    if not IsAtLeast(MapVar(12), 1) then
        AddValue(MapVar(12), 1)
        MM6.AddMagicResistance(5)
        evt.StatusText("The bones feel weird (+5 Mind, Body and Spirit resistance permanent)")
        return
    end
    evt.StatusText("No effect")
end, "Bones")
