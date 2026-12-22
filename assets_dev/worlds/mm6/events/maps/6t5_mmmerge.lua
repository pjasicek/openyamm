-- MMMerge map supplement: altars of Might and Luck.

local PrayerText = "You kneel at the altar for a moment of silent prayer."

-- usedVar: the altar was used. readyVar: the altar before it was used. points: its share of the altars' sum in
-- MapVar(8). MapVar(9): an altar was used out of order.
local function prayAtAltar(usedVar, readyVar, points, stat)
    local angered = IsAtLeast(MapVar(9), 1)

    if not angered and IsAtLeast(MapVar(usedVar), 1) then
        evt.StatusText(PrayerText)
        return
    end

    SetValue(MapVar(usedVar), 1)
    AddValue(MapVar(8), points)

    if angered or not IsAtLeast(MapVar(readyVar), 1) then
        evt.DamagePlayer(Players.All, const.Damage.Physical, 10)
        SetValue(MapVar(9), 1)
        evt.StatusText("Ouch!")
        return
    end

    for _, player in ipairs(PartyMembers()) do
        evt.ForPlayer(player)
        AddValue(stat, 5)
    end

    evt.StatusText(PrayerText)
end

ReplaceMapEvent(16, "Altar of Might", function()
    prayAtAltar(5, 2, 3, BaseMight)
end, "Altar of Might")

ReplaceMapEvent(21, "Altar of Luck", function()
    prayAtAltar(4, 6, 6, BaseLuck)
end, "Altar of Luck")
