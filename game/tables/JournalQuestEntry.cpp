#include "game/tables/JournalQuestEntry.h"

#include <algorithm>
#include <cctype>
#include <charconv>
#include <locale>
#include <set>
#include <sstream>

namespace OpenYAMM::Game
{
namespace
{
std::string getCell(const std::vector<std::string> &row, size_t index)
{
    return index < row.size() ? row[index] : "";
}

// The optional columns after Author.
constexpr size_t TitleColumn = 7;
constexpr size_t GivenByColumn = 8;
constexpr size_t GivenInColumn = 9;
constexpr size_t TurnInToColumn = 10;
constexpr size_t TurnInMapColumn = 11;
constexpr size_t TurnInXColumn = 12;
constexpr size_t TurnInYColumn = 13;
constexpr size_t TurnInZColumn = 14;
constexpr size_t LinksColumn = 15;

std::string trimmedCell(const std::vector<std::string> &row, size_t index)
{
    const std::string text = getCell(row, index);
    const size_t first = text.find_first_not_of(" \r");
    return first == std::string::npos ? std::string() : text.substr(first, text.find_last_not_of(" \r") - first + 1);
}

std::string mapFileCell(const std::vector<std::string> &row, size_t index)
{
    std::string text = trimmedCell(row, index);
    std::transform(text.begin(), text.end(), text.begin(), [](unsigned char c) { return char(std::tolower(c)); });
    return text;
}

std::vector<std::string> splitText(const std::string &text, const std::string &separators)
{
    std::vector<std::string> parts;

    for (size_t begin = 0; begin < text.size();)
    {
        const size_t end = std::min(text.find_first_of(separators, begin), text.size());
        const std::vector<std::string> part = {text.substr(begin, end - begin)};

        if (const std::string value = trimmedCell(part, 0); !value.empty())
        {
            parts.push_back(value);
        }

        begin = end + 1;
    }

    return parts;
}

template <typename T>
bool parseNumber(const std::string &text, T &value)
{
    const std::from_chars_result result = std::from_chars(text.data(), text.data() + text.size(), value);
    return result.ec == std::errc() && result.ptr == text.data() + text.size();
}

bool parseNumbers(const std::vector<std::string> &words, std::vector<uint32_t> &values)
{
    for (const std::string &word : words)
    {
        uint32_t value = 0;

        if (!parseNumber(word, value))
        {
            return false;
        }

        values.push_back(value);
    }

    return true;
}

// Android's libc++ lacks floating-point from_chars. The classic locale keeps the decimal point a point.
bool parseCoordinate(const std::string &text, float &value)
{
    std::istringstream input(text);
    input.imbue(std::locale::classic());
    return text.find_first_not_of("0123456789.-") == std::string::npos && input >> value && input.eof();
}

bool parseNeed(const std::string &text, JournalQuestNeed &need)
{
    need.negated = text.starts_with('!');
    const std::string body = text.substr(need.negated ? 1 : 0);
    const size_t times = body.find('*');

    if (body.size() < 2)
    {
        return false;
    }

    if (body[0] == 'q')
    {
        return parseNumber(body.substr(1), need.qbitId) && need.qbitId != 0;
    }

    return body[0] == 'i'
        && parseNumber(body.substr(1, times == std::string::npos ? times : times - 1), need.itemId) && need.itemId != 0
        && (times == std::string::npos || (parseNumber(body.substr(times + 1), need.count) && need.count > 0));
}

bool parseLinks(const std::string &text, JournalQuestLinks &links)
{
    std::set<std::string> seen;

    for (const std::string &clause : splitText(text, ";"))
    {
        std::vector<std::string> words = splitText(clause, " ,");

        if (words.empty() || !seen.insert(words.front()).second)
        {
            return false;
        }

        const std::string kind = words.front();
        words.erase(words.begin());

        if (kind == "waits" || kind == "finished")
        {
            if (!words.empty())
            {
                return false;
            }

            (kind == "waits" ? links.waits : links.finished) = true;
            continue;
        }

        if (kind == "closed" && !words.empty() && words.front() == "by")
        {
            words.erase(words.begin());
        }
        else if (kind == "closed")
        {
            return false;
        }

        if (words.empty())
        {
            return false;
        }

        if (kind == "after")
        {
            if (words.size() != 1 || !parseNumber(words[0], links.after))
            {
                return false;
            }
        }
        else if (kind == "with" || kind == "either" || kind == "closed")
        {
            if (!parseNumbers(words, kind == "with" ? links.with : kind == "either" ? links.either : links.closedBy))
            {
                return false;
            }
        }
        else if (kind == "done" || kind == "pays")
        {
            for (const std::string &word : words)
            {
                uint32_t value = 0;

                if (!parseNumber(word.substr(1), value))
                {
                    return false;
                }

                if (kind == "done" && (word[0] == 'q' || word[0] == 'a'))
                {
                    (word[0] == 'q' ? links.doneQBits : links.doneAwards).push_back(value);
                }
                else if (kind == "pays" && (word[0] == 'g' || word[0] == 'x'))
                {
                    links.statesPay = true;
                    (word[0] == 'g' ? links.gold : links.experience) = value;
                }
                else
                {
                    return false;
                }
            }
        }
        else if (kind == "needs")
        {
            for (const std::string &word : words)
            {
                if (!parseNeed(word, links.needs.emplace_back()))
                {
                    return false;
                }
            }
        }
        else
        {
            return false;
        }
    }

    return true;
}

// The turn-in cells list a place for each of the people in the row's order. One map may hold several spots.
bool readTurnInPlaces(const std::vector<std::string> &row, std::vector<JournalQuestPlace> &places)
{
    const std::vector<std::string> maps = splitText(mapFileCell(row, TurnInMapColumn), ";");
    const std::vector<std::string> xs = splitText(getCell(row, TurnInXColumn), ";");
    const std::vector<std::string> ys = splitText(getCell(row, TurnInYColumn), ";");
    const std::vector<std::string> zs = splitText(getCell(row, TurnInZColumn), ";");

    // A spot needs its map and both coordinates; the height only tells the floors of an indoor map apart.
    if (xs.size() != ys.size() || (!zs.empty() && zs.size() != xs.size())
        || (!xs.empty() && (maps.empty() || (maps.size() != 1 && maps.size() != xs.size()))))
    {
        return false;
    }

    for (size_t index = 0; index < std::max(maps.size(), xs.size()); ++index)
    {
        JournalQuestPlace &place = places.emplace_back();
        place.mapFileName = maps[std::min(index, maps.size() - 1)];
        place.hasPosition = !xs.empty();

        if (place.hasPosition
            && (!parseCoordinate(xs[index], place.x) || !parseCoordinate(ys[index], place.y)
                || (!zs.empty() && !parseCoordinate(zs[index], place.z))))
        {
            return false;
        }
    }

    return true;
}
}

std::string readQuestPageColumns(const std::vector<std::string> &row, JournalQuestEntry &entry)
{
    entry.title = trimmedCell(row, TitleColumn);
    entry.givenBy = splitText(getCell(row, GivenByColumn), ";");
    entry.givenInMapFileName = mapFileCell(row, GivenInColumn);
    entry.turnInTo = splitText(getCell(row, TurnInToColumn), ";");

    if (!readTurnInPlaces(row, entry.turnInPlaces))
    {
        return "the turn-in place needs a map, and an X and a Y for each spot";
    }

    return parseLinks(getCell(row, LinksColumn), entry.links)
        ? std::string() : "the links cannot be read: " + getCell(row, LinksColumn);
}

std::string JournalQuestEntry::questTitle() const
{
    const size_t end = text.find('\n');
    return !title.empty() || end == std::string::npos ? title : trimmedCell({text.substr(0, end)}, 0);
}
}
