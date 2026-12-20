#include "game/content/ContentModListing.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <regex>
#include <sstream>
#include <string_view>

namespace OpenYAMM::Game
{
namespace
{
constexpr std::array<std::string_view, 19> ListingTags = {"quest", "story", "map", "dungeon", "outdoor", "town",
    "travel", "monsters", "npcs", "items", "spells", "classes", "balance", "difficulty", "models", "textures", "audio",
    "translation", "fix"};

// Characters as the schema counts them: code points, not bytes.
size_t characterCount(const std::string &text)
{
    return size_t(std::count_if(text.begin(), text.end(),
        [](char character) { return (static_cast<unsigned char>(character) & 0xc0u) != 0x80u; }));
}

bool hasLineBreakOrTab(const std::string &text)
{
    return text.find_first_of("\n\r\t") != std::string::npos;
}

// A plain line of `minimum` to `maximum` characters; the reason otherwise.
std::string lineProblem(const std::string &what, const std::string &text, size_t minimum, size_t maximum)
{
    const size_t count = characterCount(text);

    if (count < minimum || count > maximum)
    {
        return what + " has " + std::to_string(count) + " characters; it needs " + std::to_string(minimum) + " to "
            + std::to_string(maximum);
    }

    if (hasLineBreakOrTab(text))
    {
        return what + " must be one line without tabs";
    }

    return {};
}

bool isImagePath(const std::string &path)
{
    static const std::regex Pattern("^listing/[a-z0-9][a-z0-9_-]{0,63}\\.png$");
    return std::regex_match(path, Pattern);
}

bool isHttpsUrl(const std::string &url)
{
    return url.size() <= 300 && url.rfind("https://", 0) == 0 && url.size() > 8
        && url.find_first_of(" \t\r\n\"'<>") == std::string::npos;
}

std::optional<std::string> scalarText(const YAML::Node &node)
{
    if (!node.IsScalar())
    {
        return std::nullopt;
    }

    return node.Scalar();
}
}

std::optional<ContentModListing> parseContentModListing(const std::string &yamlText, std::string &errorMessage)
{
    errorMessage.clear();
    const auto fail = [&errorMessage](const std::string &reason) -> std::optional<ContentModListing>
    {
        errorMessage = "listing.yml: " + reason;
        return std::nullopt;
    };
    YAML::Node root;

    try
    {
        root = YAML::Load(yamlText);
    }
    catch (const std::exception &exception)
    {
        return fail(exception.what());
    }

    if (!root.IsMap())
    {
        return fail("needs summary, description, tags and preview");
    }

    // A key this game does not know is left out, so that a listing written for a newer game still shows; the
    // registry's CI checks the listing against the schema itself.
    ContentModListing listing;

    if (const YAML::Node example = root["example"])
    {
        if (!example.IsScalar() || (example.Scalar() != "true" && example.Scalar() != "false"))
        {
            return fail("example must be true or false");
        }

        listing.example = example.Scalar() == "true";
    }

    const std::optional<std::string> summary = root["summary"] ? scalarText(root["summary"]) : std::nullopt;
    const std::optional<std::string> description =
        root["description"] ? scalarText(root["description"]) : std::nullopt;
    const std::optional<std::string> preview = root["preview"] ? scalarText(root["preview"]) : std::nullopt;

    if (!summary || !description || !preview || !root["tags"])
    {
        return fail("needs summary, description, tags and preview");
    }

    if (const std::string problem = lineProblem("summary", *summary, 10, 120); !problem.empty())
    {
        return fail(problem);
    }

    if (const size_t count = characterCount(*description); count < 20 || count > 3000)
    {
        return fail("description has " + std::to_string(count) + " characters; it needs 20 to 3000");
    }

    if (!isImagePath(*preview))
    {
        return fail("preview '" + *preview + "' is no listing/<name>.png");
    }

    listing.summary = *summary;
    listing.description = *description;
    listing.preview = *preview;

    if (const YAML::Node adds = root["adds"])
    {
        if (!adds.IsSequence() || adds.size() > 12)
        {
            return fail("adds must be a list of at most 12 lines");
        }

        for (const YAML::Node &line : adds)
        {
            const std::optional<std::string> text = scalarText(line);

            if (!text)
            {
                return fail("adds must be a list of lines");
            }

            if (const std::string problem = lineProblem("a line of adds", *text, 3, 100); !problem.empty())
            {
                return fail(problem);
            }

            listing.adds.push_back(*text);
        }
    }

    const YAML::Node tags = root["tags"];

    if (!tags.IsSequence() || tags.size() < 1 || tags.size() > 6)
    {
        return fail("tags must list one to six tags");
    }

    for (const YAML::Node &tagNode : tags)
    {
        const std::optional<std::string> tag = scalarText(tagNode);

        if (!tag || std::find(ListingTags.begin(), ListingTags.end(), *tag) == ListingTags.end())
        {
            return fail("'" + tag.value_or("?") + "' is no listing tag");
        }

        if (std::find(listing.tags.begin(), listing.tags.end(), *tag) != listing.tags.end())
        {
            return fail("tag '" + *tag + "' is listed twice");
        }

        listing.tags.push_back(*tag);
    }

    if (const YAML::Node gallery = root["gallery"])
    {
        if (!gallery.IsSequence() || gallery.size() > 8)
        {
            return fail("gallery must be a list of at most 8 pictures");
        }

        for (const YAML::Node &pictureNode : gallery)
        {
            if (!pictureNode.IsMap() || pictureNode.size() != 2 || !pictureNode["image"] || !pictureNode["caption"])
            {
                return fail("each gallery picture needs exactly image and caption");
            }

            const std::optional<std::string> image = scalarText(pictureNode["image"]);
            const std::optional<std::string> caption = scalarText(pictureNode["caption"]);

            if (!image || !isImagePath(*image))
            {
                return fail("gallery image '" + image.value_or("?") + "' is no listing/<name>.png");
            }

            if (!caption)
            {
                return fail("gallery caption must be text");
            }

            if (const std::string problem = lineProblem("a gallery caption", *caption, 1, 100); !problem.empty())
            {
                return fail(problem);
            }

            listing.gallery.push_back({*image, *caption});
        }
    }

    if (const YAML::Node links = root["links"])
    {
        if (!links.IsMap())
        {
            return fail("links must hold source, homepage or issues");
        }

        for (const auto &entry : links)
        {
            const std::string key = entry.first.IsScalar() ? entry.first.Scalar() : std::string();
            const std::optional<std::string> url = scalarText(entry.second);
            std::string *pTarget = key == "source" ? &listing.sourceUrl
                : key == "homepage" ? &listing.homepageUrl
                : key == "issues" ? &listing.issuesUrl : nullptr;

            if (pTarget == nullptr)
            {
                continue;
            }

            if (!url || !isHttpsUrl(*url))
            {
                return fail("link " + key + " must be an https:// address of at most 300 characters");
            }

            *pTarget = *url;
        }
    }

    return listing;
}

std::vector<std::string> contentModListingParagraphs(const std::string &description)
{
    std::vector<std::string> paragraphs;
    std::istringstream stream(description);
    std::string line;
    std::string paragraph;

    const auto flush = [&]()
    {
        if (!paragraph.empty())
        {
            paragraphs.push_back(paragraph);
            paragraph.clear();
        }
    };

    while (std::getline(stream, line))
    {
        const size_t first = line.find_first_not_of(" \t\r");

        if (first == std::string::npos)
        {
            flush();
            continue;
        }

        const size_t last = line.find_last_not_of(" \t\r");
        paragraph += (paragraph.empty() ? "" : " ") + line.substr(first, last - first + 1);
    }

    flush();
    return paragraphs;
}
}
