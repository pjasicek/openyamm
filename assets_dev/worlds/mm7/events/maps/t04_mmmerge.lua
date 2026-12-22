-- MMMerge map supplement: teleporters turn the party toward the way on.

ReplaceMapEvent(451, nil, function()
    evt.MoveToMap(2304, 1152, 1, 1024, 0, 0, 0, 0)
end)

ReplaceMapEvent(452, nil, function()
    evt.MoveToMap(512, 11200, 64, 512, 0, 0, 0, 0)
end)

ReplaceMapEvent(453, nil, function()
    evt.MoveToMap(512, 7680, -1488, 1536, 0, 0, 0, 0)
end)
