#include "game/mods/ModRegistry.h"

#include "engine/Utf8Text.h"
#include "game/content/ContentModManifest.h"
#include "game/events/ModLuaApi.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <charconv>
#include <set>
#include <stdexcept>
#include <string_view>

namespace OpenYAMM::Game
{
namespace
{
// Caps on the index's contents, well above what the registry's CI lets through (listing.schema.json).
constexpr size_t ModLimit = 4096;
constexpr size_t ReleaseLimit = 256;
constexpr size_t GalleryLimit = 16;
constexpr size_t AddsLimit = 32;
constexpr size_t TagLimit = 32;
constexpr size_t UrlLimit = 2048;
constexpr size_t NameLimit = 120;
constexpr size_t LineLimit = 400;
constexpr size_t DescriptionLimit = 12000;
constexpr size_t CommentLimit = 1500;
constexpr size_t CommentsPerMod = 20;
// Nesting deeper than any of the registry's documents is refused before the parser sees it.
constexpr int NestingLimit = 12;

constexpr std::array<std::string_view, 5> ReleaseStorageHosts = {
    "github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com", "gitlab.com",
    "codeberg.org"};

class IndexError : public std::runtime_error
{
public:
    using std::runtime_error::runtime_error;
};

// JSON nested at most limit deep: arrays and objects outside strings.
bool nestingWithin(const std::string &text, int limit)
{
    int depth = 0;
    bool inString = false;
    bool escaped = false;

    for (const char character : text)
    {
        if (inString)
        {
            if (escaped)
            {
                escaped = false;
            }
            else if (character == '\\')
            {
                escaped = true;
            }
            else if (character == '"')
            {
                inString = false;
            }

            continue;
        }

        if (character == '"')
        {
            inString = true;
        }
        else if (character == '[' || character == '{')
        {
            if (++depth > limit)
            {
                return false;
            }
        }
        else if (character == ']' || character == '}')
        {
            --depth;
        }
    }

    return true;
}

// The text without control characters (line breaks kept where asked, tabs as spaces), at most limit characters; a
// longer text ends in an ellipsis.
std::string cleanText(const std::string &text, size_t limit, bool keepLineBreaks)
{
    std::string clean;
    size_t count = 0;

    for (const uint32_t point : Engine::Utf8::codePoints(text))
    {
        uint32_t kept = point;

        if (point == '\t' || (point == '\n' && !keepLineBreaks))
        {
            kept = ' ';
        }
        else if ((point < 0x20 && point != '\n') || (point >= 0x7f && point < 0xa0) || point == 0x2028
                 || point == 0x2029 || (point >= 0x202a && point <= 0x202e) || (point >= 0x2066 && point <= 0x2069))
        {
            // Controls and direction overrides draw nothing honest.
            continue;
        }

        if (count == limit)
        {
            Engine::Utf8::popBack(clean);
            Engine::Utf8::append(clean, 0x2026);
            break;
        }

        Engine::Utf8::append(clean, kept);
        ++count;
    }

    return clean;
}

YAML::Node member(const YAML::Node &node, const char *pKey)
{
    const YAML::Node value = node[pKey];

    if (!value)
    {
        throw IndexError(std::string("missing ") + pKey);
    }

    return value;
}

std::string textOf(const YAML::Node &node, const char *pKey, size_t limit, bool keepLineBreaks = false)
{
    const YAML::Node value = member(node, pKey);

    if (!value.IsScalar())
    {
        throw IndexError(std::string(pKey) + " is not a text");
    }

    return cleanText(value.Scalar(), limit, keepLineBreaks);
}

// A text that may be null.
std::string optionalTextOf(const YAML::Node &node, const char *pKey, size_t limit)
{
    const YAML::Node value = node[pKey];
    return value && value.IsScalar() ? cleanText(value.Scalar(), limit, false) : std::string();
}

uint64_t countOf(const YAML::Node &node, const char *pKey)
{
    const YAML::Node value = member(node, pKey);
    uint64_t number = 0;
    const std::string &text = value.IsScalar() ? value.Scalar() : std::string();
    const std::from_chars_result parsed = std::from_chars(text.data(), text.data() + text.size(), number);

    if (text.empty() || parsed.ec != std::errc() || parsed.ptr != text.data() + text.size())
    {
        throw IndexError(std::string(pKey) + " is not a count");
    }

    return number;
}

bool flagOf(const YAML::Node &node, const char *pKey)
{
    const YAML::Node value = member(node, pKey);

    if (!value.IsScalar() || (value.Scalar() != "true" && value.Scalar() != "false"))
    {
        throw IndexError(std::string(pKey) + " is not true or false");
    }

    return value.Scalar() == "true";
}

YAML::Node listOf(const YAML::Node &node, const char *pKey, size_t limit)
{
    const YAML::Node value = member(node, pKey);

    if (!value.IsSequence() || value.size() > limit)
    {
        throw IndexError(std::string(pKey) + " is not a list of at most " + std::to_string(limit));
    }

    return value;
}

std::vector<std::string> textsOf(const YAML::Node &node, const char *pKey, size_t count, size_t limit)
{
    std::vector<std::string> texts;

    for (const YAML::Node &item : listOf(node, pKey, count))
    {
        if (!item.IsScalar())
        {
            throw IndexError(std::string(pKey) + " holds something other than texts");
        }

        texts.push_back(cleanText(item.Scalar(), limit, false));
    }

    return texts;
}

std::string urlOf(const YAML::Node &node, const char *pKey)
{
    const YAML::Node value = member(node, pKey);

    if (!value.IsScalar() || !parseHttpsUrl(value.Scalar()))
    {
        throw IndexError(std::string(pKey) + " is not an https address");
    }

    return value.Scalar();
}

// An address on the registry's own site.
std::string siteUrlOf(const YAML::Node &node, const char *pKey, const std::string &site)
{
    std::string url = urlOf(node, pKey);

    if (!url.starts_with(site))
    {
        throw IndexError(std::string(pKey) + " " + url + " is not on " + site);
    }

    return url;
}

ModRegistryPicture pictureOf(const YAML::Node &node, const std::string &site, bool caption)
{
    if (!node.IsMap())
    {
        throw IndexError("a picture is not an object");
    }

    ModRegistryPicture picture;
    picture.url = siteUrlOf(node, "url", site);
    picture.thumb = siteUrlOf(node, "thumb", site);
    picture.width = int(std::min<uint64_t>(countOf(node, "width"), uint64_t(ModRegistryImageSideLimit) * 4));
    picture.height = int(std::min<uint64_t>(countOf(node, "height"), uint64_t(ModRegistryImageSideLimit) * 4));
    picture.caption = caption ? textOf(node, "caption", LineLimit) : std::string();
    return picture;
}

bool isLowerHex(const std::string &text, size_t length)
{
    return text.size() == length
        && std::all_of(text.begin(), text.end(),
            [](char character)
            { return (character >= '0' && character <= '9') || (character >= 'a' && character <= 'f'); });
}

bool isValidId(const std::string &id)
{
    return !id.empty() && id.size() <= ContentModIdMaxLength && id[0] >= 'a' && id[0] <= 'z'
        && std::all_of(id.begin(), id.end(),
            [](char character)
            {
                return (character >= 'a' && character <= 'z') || (character >= '0' && character <= '9')
                    || character == '_';
            });
}

ModRegistryRelease releaseOf(const YAML::Node &node)
{
    if (!node.IsMap())
    {
        throw IndexError("a release is not an object");
    }

    ModRegistryRelease release;
    release.version = textOf(node, "version", 40);

    if (!parseContentModVersion(release.version))
    {
        throw IndexError("release " + release.version + " has no version number");
    }

    const std::string api = textOf(node, "api", 16);
    const std::optional<ContentModVersion> apiVersion = parseContentModVersion(api);

    if (!apiVersion || std::count(api.begin(), api.end(), '.') != 1)
    {
        throw IndexError("release " + release.version + " has api " + api + ", not <major>.<minor>");
    }

    release.apiMajor = apiVersion->major;
    release.apiMinor = apiVersion->minor;
    release.worlds = textsOf(node, "worlds", 16, 32);

    for (const YAML::Node &requirement : listOf(node, "requires", 32))
    {
        if (!requirement.IsMap())
        {
            throw IndexError("a requirement is not an object");
        }

        ModRegistryRequirement entry{textOf(requirement, "mod", 64), textOf(requirement, "version", 40), {}};
        const std::optional<ContentModVersion> least = parseContentModVersion(entry.version);

        if (!least)
        {
            throw IndexError("release " + release.version + " requires " + entry.mod + " at version " + entry.version
                + ", which is no version number");
        }

        // The optional upper bound (mod.yml requires' `below`): the first version that no longer fits.
        if (requirement["below"] && !requirement["below"].IsNull())
        {
            entry.below = textOf(requirement, "below", 40);
            const std::optional<ContentModVersion> below = parseContentModVersion(entry.below);

            if (!below || *below <= *least)
            {
                throw IndexError("release " + release.version + " requires " + entry.mod + " below " + entry.below
                    + ", which is no version above " + entry.version);
            }
        }

        release.requirements.push_back(std::move(entry));
    }

    release.size = countOf(node, "size");
    release.sha256 = textOf(node, "sha256", 64);

    if (!isLowerHex(release.sha256, 64) || release.size == 0)
    {
        throw IndexError("release " + release.version + " has no size or SHA-256");
    }

    for (const YAML::Node &url : listOf(node, "urls", 8))
    {
        if (!url.IsScalar() || !parseHttpsUrl(url.Scalar()))
        {
            throw IndexError("release " + release.version + " has an address that is not https");
        }

        release.urls.push_back(url.Scalar());
    }

    if (release.urls.empty())
    {
        throw IndexError("release " + release.version + " has no address");
    }

    release.published = optionalTextOf(node, "published", 40);

    // mod.yml's `lua_api` as the registry carries it: null (or absent, from an older index) when the release declares
    // none, else {version: "<major>.<minor>", features: {<name>: <revision>}}.
    if (const YAML::Node luaApi = node["lua_api"]; luaApi && !luaApi.IsNull())
    {
        const std::string text = luaApi.IsMap() ? textOf(luaApi, "version", 16) : std::string();
        const std::optional<ContentModVersion> luaVersion = parseContentModVersion(text);

        if (!luaVersion || std::count(text.begin(), text.end(), '.') != 1)
        {
            throw IndexError("release " + release.version + " has lua_api version " + text + ", not <major>.<minor>");
        }

        release.luaApi.declared = true;
        release.luaApi.major = luaVersion->major;
        release.luaApi.minor = luaVersion->minor;
        const YAML::Node features = luaApi["features"];

        if (features && !features.IsNull() && !features.IsMap())
        {
            throw IndexError("release " + release.version + " has lua_api features that are no object");
        }

        for (const auto &feature : features && features.IsMap() ? features : YAML::Node(YAML::NodeType::Map))
        {
            ContentModLuaFeature required;
            required.name = feature.first.IsScalar() ? feature.first.Scalar() : std::string();
            const uint64_t revision = isValidId(required.name) ? countOf(features, required.name.c_str()) : 0;

            if (revision == 0 || revision > UINT32_MAX || release.luaApi.features.size() >= 32)
            {
                throw IndexError("release " + release.version + " has a lua_api feature that is not <name>: "
                    "<revision from 1>");
            }

            required.revision = uint32_t(revision);
            release.luaApi.features.push_back(std::move(required));
        }
    }

    return release;
}

ModRegistryMod modOf(const YAML::Node &node, const std::string &site)
{
    if (!node.IsMap())
    {
        throw IndexError("a mod is not an object");
    }

    ModRegistryMod mod;
    mod.id = textOf(node, "id", 64);

    if (!isValidId(mod.id))
    {
        throw IndexError("mod id " + mod.id + " is not valid");
    }

    try
    {
        mod.name = textOf(node, "name", NameLimit);
        mod.author = textOf(node, "author", NameLimit);
        mod.summary = textOf(node, "summary", LineLimit);
        mod.example = flagOf(node, "example");
        mod.description = textOf(node, "description", DescriptionLimit, true);
        mod.adds = textsOf(node, "adds", AddsLimit, LineLimit);
        mod.tags = textsOf(node, "tags", TagLimit, 32);
        const YAML::Node links = member(node, "links");

        if (!links.IsMap())
        {
            throw IndexError("links is not an object");
        }

        for (const auto &link : links)
        {
            if (link.second.IsScalar() && parseHttpsUrl(link.second.Scalar()))
            {
                mod.links[cleanText(link.first.Scalar(), 32, false)] = link.second.Scalar();
            }
        }

        mod.preview = pictureOf(member(node, "preview"), site, false);

        for (const YAML::Node &picture : listOf(node, "gallery", GalleryLimit))
        {
            mod.gallery.push_back(pictureOf(picture, site, true));
        }

        mod.page = siteUrlOf(node, "page", site);
        mod.likes = countOf(node, "likes");
        mod.downloads = countOf(node, "downloads");
        mod.updated = optionalTextOf(node, "updated", 40);

        for (const YAML::Node &release : listOf(node, "releases", ReleaseLimit))
        {
            mod.releases.push_back(releaseOf(release));
        }

        if (mod.releases.empty())
        {
            throw IndexError("no release");
        }
    }
    catch (const IndexError &error)
    {
        throw IndexError("mod " + mod.id + ": " + error.what());
    }

    return mod;
}

std::array<uint8_t, 32> hexKey(const std::string &hex)
{
    std::array<uint8_t, 32> key = {};

    for (size_t index = 0; index < key.size(); ++index)
    {
        std::from_chars(hex.data() + index * 2, hex.data() + index * 2 + 2, key[index], 16);
    }

    return key;
}

// Newest first by version, then by the text when a version does not read.
bool newerRelease(const ModRegistryRelease *pLeft, const ModRegistryRelease *pRight)
{
    const std::optional<ContentModVersion> left = parseContentModVersion(pLeft->version);
    const std::optional<ContentModVersion> right = parseContentModVersion(pRight->version);
    return left && right ? *left > *right : pLeft->version > pRight->version;
}

// The newest date a mod shows: its last update, else its newest release's.
std::string newestDate(const ModRegistryMod &mod)
{
    std::string date = mod.updated;

    for (const ModRegistryRelease &release : mod.releases)
    {
        date = std::max(date, release.published);
    }

    return date;
}
}

const ModRegistryMod *ModRegistryIndex::find(const std::string &id) const
{
    const auto found =
        std::find_if(mods.begin(), mods.end(), [&id](const ModRegistryMod &mod) { return mod.id == id; });
    return found != mods.end() ? &*found : nullptr;
}

std::optional<ModRegistryIndex> parseModRegistryIndex(
    const std::string &jsonText,
    const std::string &siteUrl,
    std::string &errorMessage)
{
    if (jsonText.size() > ModRegistryIndexLimit || !nestingWithin(jsonText, NestingLimit))
    {
        errorMessage = "index.json is larger or deeper than the game reads";
        return std::nullopt;
    }

    try
    {
        const YAML::Node root = YAML::Load(jsonText);

        if (!root.IsMap())
        {
            throw IndexError("not an object");
        }

        if (countOf(root, "format") != ModRegistryIndexFormat)
        {
            throw IndexError("format " + member(root, "format").Scalar() + " is not one this game reads");
        }

        ModRegistryIndex index;
        index.site = urlOf(root, "site");

        if (index.site != siteUrl)
        {
            throw IndexError("it is the index of " + index.site + ", not of " + siteUrl);
        }

        index.name = textOf(root, "name", NameLimit);
        index.generated = textOf(root, "generated", 40);
        const YAML::Node info = member(root, "info");

        if (!info.IsMap())
        {
            throw IndexError("info is not an object");
        }

        index.privacy = textOf(info, "privacy", LineLimit);
        index.submit = urlOf(info, "submit");
        index.commentsUrl = siteUrlOf(info, "comments", index.site);

        std::set<std::string> ids;

        for (const YAML::Node &mod : listOf(root, "mods", ModLimit))
        {
            index.mods.push_back(modOf(mod, index.site));

            if (!ids.insert(index.mods.back().id).second)
            {
                throw IndexError("mod " + index.mods.back().id + " is listed twice");
            }
        }

        errorMessage.clear();
        return index;
    }
    catch (const std::exception &exception)
    {
        errorMessage = std::string("index.json: ") + exception.what();
        return std::nullopt;
    }
}

std::optional<ModRegistryComments> parseModRegistryComments(const std::string &jsonText, std::string &errorMessage)
{
    if (jsonText.size() > ModRegistryCommentsLimit || !nestingWithin(jsonText, NestingLimit))
    {
        errorMessage = "comments.json is larger or deeper than the game reads";
        return std::nullopt;
    }

    try
    {
        const YAML::Node root = YAML::Load(jsonText);

        if (!root.IsMap() || countOf(root, "format") != 1)
        {
            throw IndexError("not comments.json format 1");
        }

        const YAML::Node mods = member(root, "mods");

        if (!mods.IsMap() || mods.size() > ModLimit)
        {
            throw IndexError("mods is not an object");
        }

        ModRegistryComments comments;

        for (const auto &entry : mods)
        {
            const std::string id = entry.first.Scalar();

            if (!isValidId(id) || !entry.second.IsMap())
            {
                continue;
            }

            ModRegistryModComments modComments;
            modComments.count = entry.second["count"] ? countOf(entry.second, "count") : 0;
            const YAML::Node list = entry.second["comments"];

            if (list && list.IsSequence())
            {
                // The file lists them oldest first; the newest few are kept.
                const size_t first = list.size() > CommentsPerMod ? list.size() - CommentsPerMod : 0;

                for (size_t index = first; index < list.size(); ++index)
                {
                    const YAML::Node &comment = list[index];

                    if (comment.IsMap())
                    {
                        modComments.latest.push_back({textOf(comment, "author", 40), textOf(comment, "date", 40),
                            textOf(comment, "text", CommentLimit, true)});
                    }
                }
            }

            modComments.count = std::max<uint64_t>(modComments.count, modComments.latest.size());
            comments[id] = std::move(modComments);
        }

        errorMessage.clear();
        return comments;
    }
    catch (const std::exception &exception)
    {
        errorMessage = std::string("comments.json: ") + exception.what();
        return std::nullopt;
    }
}

const std::vector<Engine::ManifestPublicKey> &modRegistryPublicKeys()
{
    // Must match keys/mod_registry_ed25519.pub of https://github.com/pjasicek/openyamm-mods (checked by the unit
    // tests against the local clone when it is there).
    static const std::vector<Engine::ManifestPublicKey> keys = {
        {ModRegistryKeySlot, hexKey("76035bcd0b584a3b725d64eb1adc207acfe2bdbec15332167a5dff3a34e3babb")},
    };
    return keys;
}

std::optional<Engine::ManifestPublicKey> modRegistryTestKey(const std::string &hex)
{
    if (!isLowerHex(hex, 64))
    {
        return std::nullopt;
    }

    return Engine::ManifestPublicKey{ModRegistryKeySlot, hexKey(hex)};
}

bool verifyModRegistrySignature(
    const std::string &indexBytes,
    const std::string &signatureJson,
    const std::vector<Engine::ManifestPublicKey> &keys,
    std::string &errorMessage)
{
    if (signatureJson.size() > ModRegistrySignatureLimit)
    {
        errorMessage = "index.json.sig is too large";
        return false;
    }

    std::vector<Engine::ManifestPublicKey> registryKeys;

    for (const Engine::ManifestPublicKey &key : keys)
    {
        if (key.slot == ModRegistryKeySlot)
        {
            registryKeys.push_back(key);
        }
    }

    std::string error;
    const std::optional<int> slot = Engine::verifyManifestSignature(indexBytes, signatureJson, registryKeys, error);

    if (slot != ModRegistryKeySlot)
    {
        errorMessage = "index.json.sig: " + (error.empty() ? std::string("not the registry's key") : error);
        return false;
    }

    errorMessage.clear();
    return true;
}

std::optional<HttpsUrl> parseHttpsUrl(const std::string &url)
{
    constexpr std::string_view Scheme = "https://";

    if (!url.starts_with(Scheme) || url.size() > UrlLimit)
    {
        return std::nullopt;
    }

    for (const char character : url)
    {
        const unsigned char byte = static_cast<unsigned char>(character);

        if (byte <= 0x20 || byte >= 0x7f || character == '\\' || character == '"' || character == '<'
            || character == '>' || character == '`' || character == '{' || character == '}' || character == '|'
            || character == '^')
        {
            return std::nullopt;
        }
    }

    const size_t hostEnd = url.find_first_of("/?#", Scheme.size());
    HttpsUrl parsed;
    parsed.host = url.substr(Scheme.size(), hostEnd == std::string::npos ? std::string::npos : hostEnd - Scheme.size());

    if (parsed.host.empty() || parsed.host.size() > 253 || parsed.host.front() == '.' || parsed.host.back() == '.'
        || parsed.host.front() == '-' || parsed.host.find("..") != std::string::npos
        || !std::all_of(parsed.host.begin(), parsed.host.end(),
            [](char character)
            {
                return (character >= 'a' && character <= 'z') || (character >= '0' && character <= '9')
                    || character == '.' || character == '-';
            }))
    {
        return std::nullopt;
    }

    parsed.path = hostEnd == std::string::npos ? std::string("/") : url.substr(hostEnd);

    if (parsed.path.front() != '/')
    {
        parsed.path = "/" + parsed.path;
    }

    return parsed;
}

std::optional<std::string> resolveModRegistryRedirect(const std::string &from, const std::string &location)
{
    if (location.starts_with("https://"))
    {
        return parseHttpsUrl(location) ? std::optional<std::string>(location) : std::nullopt;
    }

    const std::optional<HttpsUrl> origin = parseHttpsUrl(from);

    if (!origin || !location.starts_with('/') || location.starts_with("//"))
    {
        return std::nullopt;
    }

    const std::string resolved = "https://" + origin->host + location;
    return parseHttpsUrl(resolved) ? std::optional<std::string>(resolved) : std::nullopt;
}

bool isAllowedModDownloadHost(const std::string &host, const ModRegistryRelease &release, const std::string &siteUrl)
{
    if (std::find(ReleaseStorageHosts.begin(), ReleaseStorageHosts.end(), host) != ReleaseStorageHosts.end())
    {
        return true;
    }

    const std::optional<HttpsUrl> site = parseHttpsUrl(siteUrl);

    if (site && site->host == host)
    {
        return true;
    }

    return std::any_of(release.urls.begin(), release.urls.end(),
        [&host](const std::string &url)
        {
            const std::optional<HttpsUrl> parsed = parseHttpsUrl(url);
            return parsed && parsed->host == host;
        });
}

ModRegistryFit classifyModRegistryRelease(
    const ModRegistryRelease &release,
    uint32_t gameApiMajor,
    uint32_t gameApiMinor,
    const std::function<bool(const std::string &worldId)> &worldMounted,
    const ModLuaApi *pLuaApi)
{
    if (release.apiMajor > gameApiMajor || (release.apiMajor == gameApiMajor && release.apiMinor > gameApiMinor))
    {
        return ModRegistryFit::NeedsNewerGame;
    }

    if (release.apiMajor < gameApiMajor)
    {
        return ModRegistryFit::OlderMajor;
    }

    // Activation's own predicate, so that Browse never offers a release the next start would refuse.
    ContentModManifest scripts;
    scripts.luaApi = release.luaApi;
    const ModLuaApi &luaApi = pLuaApi != nullptr ? *pLuaApi : modLuaApi();

    if (contentModLuaApiProblem(scripts, luaApi))
    {
        const std::optional<ContentModVersion> game = parseContentModVersion(luaApi.version);
        return game && release.luaApi.major < game->major ? ModRegistryFit::OlderMajor
                                                          : ModRegistryFit::NeedsNewerGame;
    }

    for (const std::string &world : release.worlds)
    {
        if (!worldMounted(world))
        {
            return ModRegistryFit::MissingWorld;
        }
    }

    return release.apiMinor == gameApiMinor ? ModRegistryFit::Compatible : ModRegistryFit::UntestedNewer;
}

bool isInstallableModRegistryFit(ModRegistryFit fit)
{
    return fit == ModRegistryFit::Compatible || fit == ModRegistryFit::UntestedNewer;
}

const ModRegistryRelease *newestInstallableModRegistryRelease(
    const ModRegistryMod &mod,
    uint32_t gameApiMajor,
    uint32_t gameApiMinor,
    const std::function<bool(const std::string &worldId)> &worldMounted)
{
    const ModRegistryRelease *pNewest = nullptr;

    for (const ModRegistryRelease &release : mod.releases)
    {
        if (isInstallableModRegistryFit(classifyModRegistryRelease(release, gameApiMajor, gameApiMinor, worldMounted))
            && (pNewest == nullptr || newerRelease(&release, pNewest)))
        {
            pNewest = &release;
        }
    }

    return pNewest;
}

std::vector<size_t> sortModRegistryMods(const std::vector<ModRegistryMod> &mods, ModRegistrySort sort)
{
    std::vector<size_t> order(mods.size());

    for (size_t index = 0; index < order.size(); ++index)
    {
        order[index] = index;
    }

    std::vector<std::string> names;
    std::vector<std::string> dates;

    for (const ModRegistryMod &mod : mods)
    {
        names.push_back(Engine::Utf8::lower(mod.name));
        dates.push_back(newestDate(mod));
    }

    std::stable_sort(order.begin(), order.end(),
        [&](size_t leftIndex, size_t rightIndex)
        {
            const ModRegistryMod &left = mods[leftIndex];
            const ModRegistryMod &right = mods[rightIndex];

            if (left.example != right.example)
            {
                return right.example;
            }

            switch (sort)
            {
            case ModRegistrySort::Likes:
                if (left.likes != right.likes)
                {
                    return left.likes > right.likes;
                }
                break;
            case ModRegistrySort::Downloads:
                if (left.downloads != right.downloads)
                {
                    return left.downloads > right.downloads;
                }
                break;
            case ModRegistrySort::Newest:
                if (dates[leftIndex] != dates[rightIndex])
                {
                    return dates[leftIndex] > dates[rightIndex];
                }
                break;
            case ModRegistrySort::Name:
                break;
            }

            if (names[leftIndex] != names[rightIndex])
            {
                return names[leftIndex] < names[rightIndex];
            }

            return left.id < right.id;
        });

    return order;
}

std::optional<ContentModRequirement> contentModRequirementOf(const ModRegistryRequirement &requirement)
{
    const std::optional<ContentModVersion> least = parseContentModVersion(requirement.version);
    const std::optional<ContentModVersion> below =
        requirement.below.empty() ? std::nullopt : parseContentModVersion(requirement.below);

    if (!least || (!requirement.below.empty() && !below))
    {
        return std::nullopt;
    }

    ContentModRequirement result;
    result.id = requirement.mod;
    result.minimumVersion = *least;
    result.belowVersion = below;
    return result;
}

ModRegistryInstallPreview previewModRegistryInstall(
    const std::string &modId,
    const ModRegistryRelease &release,
    const std::map<std::string, ContentModVersion> &installedVersions,
    const std::map<std::string, std::vector<ContentModRequirement>> &installedRequirements)
{
    ModRegistryInstallPreview preview;
    ContentModManifest manifest;
    manifest.id = modId;

    for (const ModRegistryRequirement &requirement : release.requirements)
    {
        if (const std::optional<ContentModRequirement> parsed = contentModRequirementOf(requirement))
        {
            manifest.requirements.push_back(*parsed);
        }
    }

    // The preview says the whole range: a refusal for a missing or too old mod leaves the upper bound out.
    const auto withBelow = [](ContentModRefusal &problem, const ContentModRequirement &requirement)
    {
        const bool hasBelow = std::any_of(problem.args.begin(), problem.args.end(),
            [](const std::pair<std::string, std::string> &argument) { return argument.first == "below"; });

        if (requirement.belowVersion && !hasBelow)
        {
            problem.args.emplace_back("below", requirement.belowVersion->text());
        }
    };

    for (const ContentModRequirement &requirement : manifest.requirements)
    {
        ContentModManifest single;
        single.id = modId;
        single.requirements = {requirement};

        for (ContentModRefusal &problem : contentModRequirementProblems(single, installedVersions))
        {
            withBelow(problem, requirement);
            preview.missing.push_back(std::move(problem));
        }
    }

    const std::optional<ContentModVersion> version = parseContentModVersion(release.version);

    if (!version)
    {
        return preview;
    }

    for (const auto &[id, requirements] : installedRequirements)
    {
        for (const ContentModRequirement &requirement : requirements)
        {
            if (id == modId || requirement.id != modId)
            {
                continue;
            }

            if (std::optional<ContentModRefusal> problem = contentModRequirementVersionProblem(requirement, *version))
            {
                problem->id = id;
                withBelow(*problem, requirement);
                preview.dependents.push_back(std::move(*problem));
            }
        }
    }

    return preview;
}
}
