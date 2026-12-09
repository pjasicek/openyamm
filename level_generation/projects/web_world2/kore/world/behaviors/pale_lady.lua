-- The Pale Lady (Kore, lane W; baseline/combat/bosses.md "The Pale Lady"): the first orchid mantis, in D04's Stove
-- house. She hides in one of four orchid banks, unseen and untouchable; the bank she is in sways for 3 s (the tell),
-- then she shows and lunges (the row's `charge`), fights for about 12 s and is gone into another bank in a burst of
-- petals. A broken bank throws her out, stunned for 4 s; with no bank left she cannot vanish. Below a third she is
-- 30 % faster. The map Lua's half (kore_scripts.lua Kore.paleHide, Kore.paleStrike) moves, hides and shows her: a
-- behaviour's own leave() would land after the map's answer in the same step.
local FIGHT = 12
local SWAY = 3
local STUN = 4
local WAKE_REACH = 2000                     -- she takes the room when a party is this near (the octagon is 3,840 across)
local HIDE, STRIKE = 64221, 64222           -- directives.yml events pale_hide, pale_strike
local PETALS = "openyamm:fx/healing_bloom"  -- stand-in for a burst of petals

local function haste(self, s)
    if s.fast then
        self:setSpeed(1.3)
    end
end

local function hide(self, s)
    s.hidden = true
    self:effect(PETALS, 1.5, 0.5)
    self:runEvent(HIDE)
    self:startTimer("strike", SWAY)
end

return Behavior.define{
    version = 1,
    think_interval = 0.5,
    onStart = haste,
    onLoad = function(self, s)
        haste(self, s)
        -- A save taken while she hid: show her at once rather than trust a timer across the load.
        if s.hidden then
            s.hidden = false
            s.fight_until = self:age() + FIGHT
            self:runEvent(STRIKE)
        end
    end,
    onThink = function(self, s)
        if not s.begun then
            if self:distanceToParty() <= WAKE_REACH then
                s.begun = true
                hide(self, s)
            end
            return
        end
        if not s.hidden and self:age() >= (s.fight_until or 0) and not self:isPerforming() then
            hide(self, s)
        end
    end,
    onTimer = {
        strike = function(self, s)
            s.hidden = false
            s.fight_until = self:age() + FIGHT
            self:runEvent(STRIKE)
        end,
    },
    onTrigger = function(self, s, message)
        if message == "thrown" then
            self:stopTimer("strike")
            s.hidden = false
            s.fight_until = self:age() + STUN + FIGHT
            self:perform{clip = "hit", seconds = STUN, fallback = "hit"}
        end
    end,
    onHealthBelow = {
        [0.334] = function(self, s)
            s.fast = true
            haste(self, s)
        end,
    },
}
