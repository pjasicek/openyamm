#include "game/gameplay/QuestScriptIndex.h"

#include <algorithm>
#include <cctype>
#include <charconv>
#include <map>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
bool wordCharacter(char c)
{
    return std::isalnum(static_cast<unsigned char>(c)) != 0 || c == '_';
}

std::string_view trimmed(std::string_view text)
{
    const size_t first = text.find_first_not_of(" \t\r");
    return first == std::string_view::npos ? std::string_view()
                                           : text.substr(first, text.find_last_not_of(" \t\r") - first + 1);
}

// The number that follows `head` at each of its places in the line.
template <typename Visit>
void eachNumberAfter(std::string_view line, std::string_view head, const Visit &visit)
{
    for (size_t at = line.find(head); at != std::string_view::npos; at = line.find(head, at + head.size()))
    {
        uint32_t value = 0;
        const char *pBegin = line.data() + at + head.size();

        if (std::from_chars(pBegin, line.data() + line.size(), value).ec == std::errc())
        {
            visit(value);
        }
    }
}

bool startsWithWord(std::string_view line, std::string_view word)
{
    return line.starts_with(word) && (line.size() == word.size() || !wordCharacter(line[word.size()]));
}

// How many blocks the line opens and closes, outside its strings and comment.
std::pair<int, int> blockWords(std::string_view line)
{
    int opens = 0;
    int closes = 0;

    for (size_t at = 0; at < line.size();)
    {
        if (line[at] == '"')
        {
            for (++at; at < line.size() && line[at] != '"'; ++at)
            {
                at += line[at] == '\\' ? 1 : 0;
            }

            ++at;
        }
        else if (line.substr(at).starts_with("--"))
        {
            break;
        }
        else if (wordCharacter(line[at]))
        {
            size_t end = at;

            while (end < line.size() && wordCharacter(line[end]))
            {
                ++end;
            }

            const std::string_view word = line.substr(at, end - at);
            opens += word == "if" || word == "for" || word == "while" || word == "function" ? 1 : 0;
            closes += word == "end" ? 1 : 0;
            at = end;
        }
        else
        {
            ++at;
        }
    }

    return {opens, closes};
}

using Path = std::vector<uint32_t>;

bool onTheWay(const Path &outer, const Path &inner)
{
    return outer.size() <= inner.size() && std::equal(outer.begin(), outer.end(), inner.begin());
}

// The blocks each line stands in, one number per block: what stands in a prefix of a line's blocks runs with it.
std::vector<Path> blockPaths(const std::vector<std::string_view> &body)
{
    std::vector<Path> paths;
    Path path;
    uint32_t count = 0;

    for (const std::string_view line : body)
    {
        auto [opens, closes] = blockWords(line);
        const std::string_view code = trimmed(line);

        if (startsWithWord(code, "else") || startsWithWord(code, "elseif"))
        {
            if (!path.empty())
            {
                path.back() = ++count;
            }

            opens = startsWithWord(code, "elseif") ? 0 : opens;
        }
        else if (closes > opens)
        {
            path.resize(path.size() - std::min(path.size(), size_t(closes - opens)));
        }

        paths.push_back(path);

        for (int open = closes; open < opens; ++open)
        {
            path.push_back(++count);
        }
    }

    return paths;
}

// Appends the string literal that starts at `at` (its opening quote) and returns the place after its closing one.
size_t readLiteral(std::string_view line, size_t at, std::string &text)
{
    for (++at; at < line.size() && line[at] != '"'; ++at)
    {
        if (line[at] != '\\' || at + 1 >= line.size())
        {
            text += line[at];
            continue;
        }

        ++at;
        text += line[at] == 'n' ? '\n' : line[at];
    }

    return std::min(at + 1, line.size());
}

// A line that says something: a literal message, joined with `..` over any number of lines, or a text of
// npc_topic_text.txt.
bool readSpeech(const std::vector<std::string_view> &body, size_t number, QuestScriptIndex::Giving &giving)
{
    std::string_view line = body[number];

    for (const std::string_view head : {"evt.SetMessage(\"", "evt.SetMessage(tr(\""})
    {
        const size_t literal = line.find(head);

        if (literal == std::string_view::npos)
        {
            continue;
        }

        std::string_view rest = line.substr(readLiteral(line, literal + head.size() - 1, giving.speech));

        while (true)
        {
            rest = trimmed(rest);

            if (rest.empty() && number + 1 < body.size())
            {
                rest = trimmed(body[++number]);
            }

            if (!rest.starts_with(".."))
            {
                return !giving.speech.empty();
            }

            rest = trimmed(rest.substr(2));

            if (rest.empty() && number + 1 < body.size())
            {
                rest = trimmed(body[++number]);
            }

            if (!rest.starts_with('"'))
            {
                return !giving.speech.empty();
            }

            rest = rest.substr(readLiteral(rest, 0, giving.speech));
        }
    }

    if (line.find("Message(") != std::string_view::npos || line.find("CheckPromotionSide(") != std::string_view::npos)
    {
        const auto add = [&giving](uint32_t textId)
            { giving.speechTextId = giving.speechTextId != 0 ? giving.speechTextId : textId; };
        eachNumberAfter(line, "Game.NPCText[", add);
        // World of Xeen's topics: the text's id, then its English.
        eachNumberAfter(line, "NPCText(", add);
    }

    return giving.speechTextId != 0;
}

// The bits a line's `head` calls name, and those of a promotion's `qbits = {1, 2}` when it sets them.
std::vector<uint32_t> bitsOf(std::string_view line, std::string_view head, bool listed)
{
    std::vector<uint32_t> bits;
    const auto add = [&bits](uint32_t bit) { bits.push_back(bit); };
    eachNumberAfter(line, head, add);
    eachNumberAfter(line, std::string(head) + "QBit(", add);
    const size_t list = listed ? line.find("qbits = {") : std::string_view::npos;

    if (list != std::string_view::npos)
    {
        const std::string_view numbers = line.substr(list, line.find('}', list) - list);
        eachNumberAfter(numbers, "{", add);
        eachNumberAfter(numbers, ", ", add);
    }

    return bits;
}
}

void QuestScriptIndex::readEvent(uint32_t eventId, const std::vector<std::string_view> &body)
{
    const std::vector<Path> paths = blockPaths(body);
    uint32_t promotionGold = 0;
    uint32_t promotionExperience = 0;

    // A promotion of the overlays states its pay as data.
    for (const std::string_view line : body)
    {
        eachNumberAfter(line, " gold = ", [&](uint32_t value) { promotionGold = std::max(promotionGold, value); });
        eachNumberAfter(line, "promotedExperience = ",
            [&](uint32_t value) { promotionExperience = std::max(promotionExperience, value); });
    }

    for (size_t at = 0; at < body.size(); ++at)
    {
        for (const uint32_t bit : bitsOf(body[at], "SetQBit(", true))
        {
            Giving giving;
            giving.eventId = eventId;
            bool said = false;

            for (size_t line = at + 1; line-- > 0 && !said;)
            {
                said = onTheWay(paths[line], paths[at]) && readSpeech(body, line, giving);
            }

            for (size_t line = at; line < body.size() && !said; ++line)
            {
                said = onTheWay(paths[line], paths[at]) && readSpeech(body, line, giving);
            }

            addGiving(bit, std::move(giving));
        }

        for (const uint32_t bit : bitsOf(body[at], "ClearQBit(", false))
        {
            // From the last return on the way to the next one.
            const auto leaves = [&](size_t line)
            {
                return startsWithWord(trimmed(body[line]), "return") && onTheWay(paths[line], paths[at]);
            };
            size_t begin = at;
            size_t end = at;

            while (begin > 0 && !leaves(begin))
            {
                --begin;
            }

            while (end < body.size() && !leaves(end))
            {
                ++end;
            }

            Taking taking;
            taking.eventId = eventId;

            for (size_t line = begin; line < end; ++line)
            {
                if (!onTheWay(paths[line], paths[at]))
                {
                    continue;
                }

                const auto addGold = [&taking](uint32_t value) { taking.gold += value; };
                eachNumberAfter(body[line], "AddValue(Gold, ", addGold);
                eachNumberAfter(body[line], "AddValue(BankGold, ", addGold);
                eachNumberAfter(body[line], "AddValue(Experience, ",
                    [&taking](uint32_t value) { taking.experience = std::max(taking.experience, value); });
            }

            taking.gold = std::max(taking.gold, promotionGold);
            taking.experience = std::max(taking.experience, promotionExperience);
            addTaking(bit, taking);
        }
    }
}

void QuestScriptIndex::addGiving(uint32_t qbitId, Giving giving)
{
    std::vector<Giving> &list = m_giving[qbitId];

    if (std::none_of(list.begin(), list.end(),
            [&giving](const Giving &other) { return other.eventId == giving.eventId; }))
    {
        list.push_back(std::move(giving));
    }
}

void QuestScriptIndex::addTaking(uint32_t qbitId, const Taking &taking)
{
    std::vector<Taking> &list = m_taking[qbitId];
    const auto known = std::find_if(list.begin(), list.end(),
        [&taking](const Taking &other) { return other.eventId == taking.eventId; });

    if (known == list.end())
    {
        list.push_back(taking);
    }
    // One way through the event, never the gold of one and the experience of another.
    else if (std::pair(taking.experience, taking.gold) > std::pair(known->experience, known->gold))
    {
        *known = taking;
    }
}

void QuestScriptIndex::read(std::string_view lua)
{
    m_giving.clear();
    m_taking.clear();
    std::map<uint32_t, std::vector<std::string_view>> events;
    std::vector<std::string_view> *pBody = nullptr;

    for (size_t begin = 0; begin < lua.size();)
    {
        const size_t end = std::min(lua.find('\n', begin), lua.size());
        const std::string_view line = lua.substr(begin, end - begin);
        begin = end + 1;

        // Every registration and named function starts at a line's beginning.
        if (!line.empty() && std::isalpha(static_cast<unsigned char>(line[0])) != 0 && !startsWithWord(line, "end"))
        {
            pBody = nullptr;

            for (const std::string_view head : {"RegisterGlobalEvent(", "ReplaceGlobalEvent("})
            {
                uint32_t eventId = 0;

                if (line.starts_with(head)
                    && std::from_chars(line.data() + head.size(), line.data() + line.size(), eventId).ec
                        == std::errc())
                {
                    pBody = &events[eventId];
                    pBody->clear();
                }
            }
        }

        if (pBody != nullptr)
        {
            pBody->push_back(line);
        }
    }

    for (const auto &[eventId, body] : events)
    {
        if (std::any_of(body.begin(), body.end(),
                [](std::string_view line) { return line.find("QBit(") != std::string_view::npos
                    || line.find("qbits = {") != std::string_view::npos; }))
        {
            readEvent(eventId, body);
        }
    }
}

const std::vector<QuestScriptIndex::Giving> &QuestScriptIndex::giving(uint32_t qbitId) const
{
    static const std::vector<Giving> None;
    const auto found = m_giving.find(qbitId);
    return found != m_giving.end() ? found->second : None;
}

const std::vector<QuestScriptIndex::Taking> &QuestScriptIndex::taking(uint32_t qbitId) const
{
    static const std::vector<Taking> None;
    const auto found = m_taking.find(qbitId);
    return found != m_taking.end() ? found->second : None;
}
}
