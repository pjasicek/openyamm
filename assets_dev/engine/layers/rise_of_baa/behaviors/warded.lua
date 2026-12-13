-- The first two attendants in the detail sustain the ward. Its dome only intercepts fire from outside.
-- The map sends "break" once both attendants fall, including when a save restores that state.
local function isHerald(self)
    return self:monsterId() == 14265
end

local function ward(self, s)
    if not s.broken then
        self:addWard{
            id = "baa", seconds = 120, radius = 400,
            visual = {color = {235, 58, 25}, intensity = 1.2, rim = 2.8, noise = 0.4},
        }
    end
end

return Behavior.define{
    onStart = function(self, s)
        self:setNoFlee(true)
        self:setLeash(1650)
        ward(self, s)
    end,

    onWardExpired = ward,

    onWardBlocked = function(self, s)
        if Behavior.cooldown(self, s, "hint", 10) then
            if isHerald(self) then
                self:say("Strike down the two priests or step inside the ward!")
            else
                self:say("The Disciple and Ritualist sustain the ward. Kill them or step inside!")
            end
        end
    end,

    onTrigger = function(self, s, message)
        if message == "break" and not s.broken then
            s.broken = true
            self:removeWard("baa")
            self:setSpeed(1.35)
            if isHerald(self) then
                self:say("The Herald’s ward shatters. His voice shakes the vault.")
                self:castNext{spell = "Shrapmetal", skill = 9, mastery = "master"}
            else
                self:say("The Inquisitor casts aside his broken ward and charges!")
            end
        end
    end,

    onHealthBelow = {
        [0.65] = function(self)
            if isHerald(self) then
                self:say("The Herald opens the first seal. Two fiends answer.")
                self:summon(14009, 2, 240)
            end
        end,
        [0.3] = function(self)
            if isHerald(self) then
                self:say("The last seal gives way. A horned demon tears through the veil.")
                self:summon(14022, 1, 200)
                self:castNext{spell = "Toxic Cloud", skill = 12, mastery = "master"}
            end
        end,
    },
}
