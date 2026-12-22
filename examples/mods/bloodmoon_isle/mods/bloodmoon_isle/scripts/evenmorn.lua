-- Evenmorn Island, a map of the game (bound to out09.odm in mod.yml `scripts:`).

-- The game's altar, event 452: it gives +10 Accuracy and Speed once, then says "You Pray". mod.yml names it in
-- `replaces_events`, so this handler runs in its place, and mod.original() runs what the game had there. The nil title
-- keeps the game's title and hint.
local Altar = 452
local DestroyUndead = 79

mod.replaceEvent(Altar, nil, function(answer)
    local letter = mod.item("letter")

    -- Before the game's event: the altar does not answer a party that carries the abbot's letter.
    if HasItem(letter) and answer == nil then
        evt.AskQuestion(Altar, 1, 0, 2, "The altar is cold while you carry the abbot's letter. Burn it here (Yes/No)?",
            {"yes", "y", "ano"})
        return
    elseif answer == 1 then
        evt.StatusText("You keep the letter. The altar stays cold.", 4)
        return
    elseif answer == 2 then
        RemoveItem(letter)
    end

    -- The game's own prayer. False would mean that it asked the player something and is not over.
    if not mod.original() then
        return
    end

    -- After it: once, for a party that broke the pact.
    local answered = mod.qbit("altar_answered")
    if not evt.HasQuestBit(mod.qbit("pact_broken")) or evt.HasQuestBit(answered) then
        return
    end

    evt.SetQuestBit(answered)
    evt.ForPlayer(Players.All)
    AddValue(Experience, 1000)
    evt.FaceAnimation(FaceAnimation.ShakeHeadYes)
    evt.QuestCompleteFeedback()

    for _, slot in ipairs(PartyMembers()) do
        if evt.PartyMemberKnowsSpell(slot, DestroyUndead) then
            evt.StatusText("The altar knows the light you carry.", 4)
            break
        end
    end

    mod.ending("pact")
end)

-- The game's two wells stay as they are: this only adds a line after one has carried the party off.
for _, well in ipairs({205, 206}) do
    mod.on("event_completed", {map = "out09.odm", scope = "map", event = well}, function()
        mod.set("wells", mod.get("wells", 0) + 1)
        evt.StatusText("Something hums under the well. It is the note of the bell on the isle.", 4)
    end)
end
