-- Global.lua embeds the old wording. Read the scenario's table for these topics, as the Seer already does
-- for his hints in Global_mm6_mmmerge.lua. Leave quest hand-ins and their rewards to the original handlers.
do
    local function rumor(topic, title, text)
        ReplaceGlobalEvent(topic, title, function()
            evt.SetMessage(evt.NPCText(text))
        end)
    end

    rumor(657, "The Stranger", 812)
    rumor(659, "The Crystal", 814)
    rumor(661, "Pirate Raids", 816)
    rumor(663, "Empire of the Endless Ocean", 818)
    rumor(664, "Ogres and Bandits", 819)
    rumor(666, "Smugglers", 821)
    rumor(668, "Cyclopes of Ironsand", 823)

    local function councilVote(topic, award, text)
        local original = evt.global[topic]
        ReplaceGlobalEvent(topic, nil, function()
            evt.ForPlayer(Players.All)
            if HasAward(Award(award)) then
                evt.SetMessage(evt.NPCText(text))
            else
                original()
            end
        end)
    end

    councilVote(1688, 59, 1815)
    councilVote(1689, 61, 1817)
    councilVote(1690, 60, 1819)
    councilVote(1691, 62, 1821)
    councilVote(1692, 58, 1823)

    local silvertongue = evt.global[1693]
    ReplaceGlobalEvent(1693, nil, function()
        evt.ForPlayer(Players.All)
        if HasItem(2122) or not HasAward(Award(57)) then
            silvertongue()
        else
            evt.SetMessage(evt.NPCText(1825))
            evt.SetNPCTopic(789, 0, 1414) -- Ask Wilbur Humphrey about the refusal.
        end
    end)

    local crystal = evt.global[1629]
    ReplaceGlobalEvent(1629, nil, function()
        if IsQBitSet(QBit(1045)) then
            crystal()
        else
            evt.SetMessage(evt.NPCText(2025))
        end
    end)

    local egg = evt.global[1669]
    ReplaceGlobalEvent(1669, nil, function()
        evt.ForPlayer(Players.All)
        if HasItem(2100) then
            egg()
        else
            evt.SetMessage(evt.NPCText(2073))
        end
    end)
end
