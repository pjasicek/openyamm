#pragma once

#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// listing.yml: how a content mod presents itself on the Mods screen and in the mod registry
// (openyamm-studio/schema/listing.schema.json, devdocs/plans/MOD_REGISTRY.md section 1). It lies beside mod.yml, its
// images in the mod's listing/ folder. Name, version, author and worlds stay in mod.yml.
inline constexpr const char *ContentModListingFileName = "listing.yml";

struct ContentModListingPicture
{
    // A path inside the mod's folder: listing/<name>.png.
    std::string image;
    std::string caption;
};

struct ContentModListing
{
    // One line for the mod's card.
    std::string summary;
    // Paragraphs separated by blank lines.
    std::string description;
    std::vector<std::string> adds;
    std::vector<std::string> tags;
    std::string preview;
    std::vector<ContentModListingPicture> gallery;
    std::string sourceUrl;
    std::string homepageUrl;
    std::string issuesUrl;
    // `example: true`: an example mod for modders (the Mods page marks it), not a full adventure.
    bool example = false;
};

// Reads a listing as the schema has it: the required keys, the lengths (in characters), the tags from the fixed list,
// image paths under listing/ and HTTPS links. Keys (and links) this game does not know are left out, so a listing
// written for a newer game still shows. Nullopt with the reason ("listing.yml: ...") when it breaks a rule.
std::optional<ContentModListing> parseContentModListing(const std::string &yamlText, std::string &errorMessage);

// The description's paragraphs: the text between blank lines, each paragraph's lines joined by spaces.
std::vector<std::string> contentModListingParagraphs(const std::string &description);
}
