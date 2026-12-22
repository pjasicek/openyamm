-- Abbot Corvin, on top of the game's monster AI: the AI still walks, picks targets and strikes. This script adds what
-- makes him the abbot. What another part of the mod must do is an event of scripts/revenant.lua (self:runEvent), because
-- a behaviour has no evt and no mod. `s` is saved with the map.
local CallGuards = 5103
local BackToAltar = 5104

return Behavior.define{
    -- The bell in the well tolls (scripts/revenant.lua, evt.TriggerActor).
    onTrigger = function(self, s, message)
        if message == "toll" then
            s.tolled = true
            self:playSound("bloodmoon_isle_ghoul_howl")
        end
    end,

    onHealthBelow = {
        -- Half dead: a ward that stops missiles for eight seconds, and ghouls come when he calls.
        [0.5] = function(self, s)
            self:say("Abbot Corvin calls on the red moon!")
            self:addWard{id = "moon", radius = 260, seconds = 8, visual = {color = {255, 40, 50}}}
            self:runEvent(CallGuards)
            self:startTimer("stand", 8)
        end,
        -- Nearly dead: he is back at his altar and fights faster.
        [0.2] = function(self, s)
            self:runEvent(BackToAltar)
            self:setSpeed(1.3)
        end,
    },

    onTimer = {
        -- The ward is gone. Until he falls, blows from the front do half.
        stand = function(self, s)
            self:setArmoredFront(60, 0.5)
        end,
    },
}
