#include "game/content/ContentModHandIns.h"

#include "game/content/ContentModMapAdditions.h"
#include "game/content/ContentModTableCatalog.h"

#include <algorithm>
#include <charconv>
#include <sstream>

namespace OpenYAMM::Game
{
namespace
{
// The cells of a hand_ins row (ContentModTableCatalog: handInsModTable).
enum HandInColumn : size_t
{
    TopicColumn,
    RequiresColumn,
    ForbidsColumn,
    ConsumeItemColumn,
    ConsumeCountColumn,
    RewardItemColumn,
    RewardGoldColumn,
    RewardExperienceColumn,
    SetColumn,
    ClearColumn,
    TextColumn,
    NotReadyTextColumn,
    ShowColumn,
    RecruitColumn,
    HandInColumnCount,
};

static_assert(RecruitColumn == ContentModHandInRecruitColumn && HandInColumnCount == ContentModHandInColumnCount);

bool parseNumber(const std::string &text, int64_t &number)
{
    const char *pBegin = text.data();
    const char *pEnd = pBegin + text.size();
    return pBegin != pEnd && std::from_chars(pBegin, pEnd, number).ptr == pEnd;
}

bool parseNumbers(const std::string &text, std::vector<uint32_t> &numbers)
{
    std::istringstream stream(text);
    std::string word;

    while (stream >> word)
    {
        int64_t number = 0;

        if (!parseNumber(word, number) || number < 0)
        {
            return false;
        }

        numbers.push_back(static_cast<uint32_t>(number));
    }

    return true;
}

std::string luaNumbers(const std::vector<uint32_t> &numbers)
{
    std::string text = "{";

    for (size_t index = 0; index < numbers.size(); ++index)
    {
        text += (index == 0 ? "" : ", ") + std::to_string(numbers[index]);
    }

    return text + "}";
}

const char *showName(ContentModHandInShow show)
{
    switch (show)
    {
        case ContentModHandInShow::Always:
            return "always";
        case ContentModHandInShow::QuestState:
            return "quest_state";
        case ContentModHandInShow::Eligible:
            return "eligible";
    }

    return "always";
}

// A message of the mod's generated script, through _ModText (EventRuntime.cpp): the mod owns it, the context names the
// record and field its text comes from (ContentModFieldOrigin::textContext).
std::string modText(const std::string &mod, const std::string &context, const std::string &english)
{
    return "_ModText(" + contentModLuaString(mod) + ", " + contentModLuaString(context) + ", "
        + contentModLuaString(english) + ")";
}

// The quest marker metadata of a hand-in (devdocs/QUEST_MARKERS.md, ScriptedEventProgram::questHandIns), from the
// same record as its check and its visibility: the journal QBits it clears, the QBits it requires and forbids, and the
// item it takes. None for a hand-in that clears no QBit (taking a quest).
std::string questHandInLua(const std::string &topic, const ContentModHandIn &handIn)
{
    if (handIn.clearQBits.empty())
    {
        return {};
    }

    std::string entry = "{clears = " + luaNumbers(handIn.clearQBits);

    if (!handIn.requiresQBits.empty())
    {
        entry += ", qbits = " + luaNumbers(handIn.requiresQBits);
    }

    if (!handIn.forbidsQBits.empty())
    {
        entry += ", notQBits = " + luaNumbers(handIn.forbidsQBits);
    }

    // One item: hasItemAnywhere, the cursor included, as Party::planItemTake counts it; more: a count.
    if (handIn.consumeItem != 0 && handIn.consumeCount <= 1)
    {
        entry += ", items = {" + std::to_string(handIn.consumeItem) + "}";
    }
    else if (handIn.consumeItem != 0)
    {
        const std::string item = std::to_string(handIn.consumeItem);
        entry += ", itemCounts = {{" + item + ", " + item + ", " + std::to_string(handIn.consumeCount) + "}}";
    }

    return "    evt.meta.global.questHandIns = evt.meta.global.questHandIns or {}\n"
        "    evt.meta.global.questHandIns[" + topic + "] = {" + entry + "}}\n";
}
}

bool readContentModHandIns(
    const std::vector<ContentModRow> &rows,
    const ContentModTableProvenance &provenance,
    std::vector<ContentModHandIn> &handIns,
    std::string &errorMessage)
{
    handIns.clear();

    for (const ContentModRow &row : rows)
    {
        if (row.size() < HandInColumnCount)
        {
            errorMessage = "a hand_ins row has " + std::to_string(row.size()) + " cells instead of "
                + std::to_string(HandInColumnCount);
            return false;
        }

        ContentModHandIn handIn;
        int64_t topic = 0;
        int64_t consumeItem = 0;
        int64_t consumeCount = 0;
        int64_t rewardItem = 0;
        int64_t rewardGold = 0;
        int64_t rewardExperience = 0;
        int64_t recruit = 0;

        if (!parseNumber(row[TopicColumn], topic) || !parseNumber(row[ConsumeItemColumn], consumeItem)
            || !parseNumber(row[ConsumeCountColumn], consumeCount) || !parseNumber(row[RewardItemColumn], rewardItem)
            || !parseNumber(row[RewardGoldColumn], rewardGold)
            || !parseNumber(row[RewardExperienceColumn], rewardExperience) || !parseNumber(row[RecruitColumn], recruit)
            || recruit < 0
            || !parseNumbers(row[RequiresColumn], handIn.requiresQBits)
            || !parseNumbers(row[ForbidsColumn], handIn.forbidsQBits)
            || !parseNumbers(row[SetColumn], handIn.setQBits) || !parseNumbers(row[ClearColumn], handIn.clearQBits))
        {
            errorMessage = "hand-in " + row[TopicColumn] + " has a cell that is no number";
            return false;
        }

        handIn.topic = static_cast<uint32_t>(topic);
        handIn.consumeItem = static_cast<uint32_t>(consumeItem);
        handIn.consumeCount = static_cast<uint32_t>(consumeCount);
        handIn.rewardItem = static_cast<uint32_t>(rewardItem);
        handIn.rewardGold = static_cast<int32_t>(rewardGold);
        handIn.rewardExperience = static_cast<int32_t>(rewardExperience);
        handIn.recruit = static_cast<uint32_t>(recruit);
        handIn.text = row[TextColumn];
        handIn.notReadyText = row[NotReadyTextColumn];

        if (row[ShowColumn] == "quest_state")
        {
            handIn.show = ContentModHandInShow::QuestState;
        }
        else if (row[ShowColumn] == "eligible")
        {
            handIn.show = ContentModHandInShow::Eligible;
        }

        const std::string key = "engine:hand_in/" + std::to_string(handIn.topic);

        if (const ContentModRecordOrigin *pOrigin = provenance.findRecord(key))
        {
            handIn.mod = pOrigin->source.mod;
            handIn.source = pOrigin->source;
            // Each field a dependent mod patched is that mod's: its text in its catalogue, its item in its reach.
            handIn.textMod = provenance.fieldOwner(key, "text");
            handIn.notReadyTextMod = provenance.fieldOwner(key, "not_ready_text");
            handIn.consumeItemMod = provenance.fieldOwner(key, "consume_item");
            handIn.rewardItemMod = provenance.fieldOwner(key, "reward_item");
        }

        handIns.push_back(std::move(handIn));
    }

    return true;
}

std::string contentModTopicsLua(
    const std::vector<ContentModTopicLine> &topics,
    const std::vector<ContentModHandIn> &handIns)
{
    std::string text;

    for (const ContentModTopicLine &line : topics)
    {
        const std::string topic = std::to_string(line.topic);
        const auto handInIt = std::find_if(handIns.begin(), handIns.end(),
            [&line](const ContentModHandIn &handIn) { return handIn.topic == line.topic; });

        if (handInIt == handIns.end() && line.text.empty())
        {
            continue;
        }

        text += "\n-- content mod " + line.mod + ": topic " + topic + "\n"
            "if evt.global[" + topic + "] ~= nil then\n"
            "    error(" + contentModLuaString("content mod " + line.mod + ": the game's global script has event "
                + topic + " already; give the topic another number") + ")\n"
            "end\n";

        if (handInIt == handIns.end())
        {
            const std::string context = line.textId != 0 ? "npc_text:" + std::to_string(line.textId) + ".text"
                                                         : "npc_topic:" + topic + ".text";
            text += "RegisterGlobalEvent(" + topic + ", " + contentModLuaString(line.title) + ", function()\n"
                "    evt.SetMessage(" + modText(line.textMod.empty() ? line.mod : line.textMod, context, line.text)
                + ")\nend)\n";
            continue;
        }

        const ContentModHandIn &handIn = *handInIt;
        const std::string title = line.title;
        const std::string context = "hand_in:" + topic + ".";
        text += "do\n"
            "    -- the hand-in of " + handIn.source.text() + "\n"
            "    local handIn = {topic = " + topic + ", requires = " + luaNumbers(handIn.requiresQBits)
            + ", forbids = " + luaNumbers(handIn.forbidsQBits) + ",\n"
            "        consume = " + std::to_string(handIn.consumeItem) + ", count = "
            + std::to_string(handIn.consumeCount) + ", item = " + std::to_string(handIn.rewardItem) + ", gold = "
            + std::to_string(handIn.rewardGold) + ", experience = " + std::to_string(handIn.rewardExperience) + ",\n"
            "        set = " + luaNumbers(handIn.setQBits) + ", clear = " + luaNumbers(handIn.clearQBits)
            + (handIn.recruit != 0 ? ", recruit = " + std::to_string(handIn.recruit) : std::string()) + "}\n"
            "    RegisterGlobalEvent(" + topic + ", " + contentModLuaString(title) + ", function()\n"
            "        if evt._ContentHandIn(handIn) then\n"
            "            evt.SetMessage(" + modText(handIn.ownerOf(handIn.textMod), context + "text", handIn.text)
            + ")\n";

        if (!handIn.notReadyText.empty())
        {
            text += "        else\n"
                "            evt.SetMessage(" + modText(handIn.ownerOf(handIn.notReadyTextMod),
                    context + "not_ready_text", handIn.notReadyText)
                + ")\n";
        }

        text += "        end\n"
            "    end)\n";
        text += questHandInLua(topic, handIn);

        if (handIn.show != ContentModHandInShow::Always)
        {
            text += "    RegisterCanShowTopic(" + topic + ", function()\n"
                "        return evt._ContentHandInReady(handIn, \"" + showName(handIn.show) + "\")\n"
                "    end)\n";
        }

        text += "end\n";
    }

    return text;
}
}
