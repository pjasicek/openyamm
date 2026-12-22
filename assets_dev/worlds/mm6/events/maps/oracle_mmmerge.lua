-- MMMerge map supplement: Oracle of Enroth screen.

-- The plate raises the Oracle's screen and lights it; stepping on it again must not lower the screen.
ReplaceMapEvent(2, nil, function()
    evt.SetDoorState(2, DoorAction.Close)
    for lightId = 48, 51 do
        evt.SetLight(lightId, 1)
    end
    SetValue(MapVar(7), 1)
end)
