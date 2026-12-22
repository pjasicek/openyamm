-- MMMerge map supplement: two exits to Mount Nighon turn the party away from the mountain, not into it.

ReplaceMapEvent(502, "Leave Thunderfist Mountain", function()
    evt.MoveToMap(-14395, 3771, 3201, 0, 0, 0, 0, 8, "out10.odm") -- Mount Nighon
end, "Leave Thunderfist Mountain")

ReplaceMapEvent(503, "Leave Thunderfist Mountain", function()
    evt.MoveToMap(6138, 3063, 2406, 1024, 0, 0, 0, 8, "out10.odm") -- Mount Nighon
end, "Leave Thunderfist Mountain")
