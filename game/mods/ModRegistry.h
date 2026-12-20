#pragma once

#include "engine/update/ReleaseManifest.h"
#include "game/content/ContentModSelection.h"

#include <cstdint>
#include <functional>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// The mod registry as the Mods screen's Browse tab reads it (devdocs/plans/MOD_REGISTRY.md): a signed index.json
// (format 1, the registry repository's schema/index.schema.json) with its index.json.sig, and an unsigned
// comments.json beside it. Everything here is pure: parsing, the signature, the URL rules, compatibility and sorting.
// ModRegistryClient.h fetches, caches and installs.
inline constexpr const char *ModRegistrySiteUrl = "https://mods.jasicek.net/";
// The registry's key slot among the updater's signature keys (slots 1 and 2 sign releases).
inline constexpr int ModRegistryKeySlot = 3;
inline constexpr uint32_t ModRegistryIndexFormat = 1;
// What the browser downloads at most, in bytes; a mod's ZIP is held to its signed size.
inline constexpr uint64_t ModRegistryIndexLimit = 4u * 1024u * 1024u;
inline constexpr uint64_t ModRegistrySignatureLimit = 4u * 1024u;
inline constexpr uint64_t ModRegistryCommentsLimit = 4u * 1024u * 1024u;
inline constexpr uint64_t ModRegistryImageLimit = 4u * 1024u * 1024u;
// The largest picture side the browser decodes (the registry re-encodes previews at 1280x720, gallery at 1920x1080).
inline constexpr int ModRegistryImageSideLimit = 2048;

struct ModRegistryRequirement
{
    std::string mod;
    // The least version.
    std::string version;
    // The first version that no longer fits (mod.yml requires' `below`); empty without an upper bound.
    std::string below;
};

// The requirement as the selection reads a mod.yml's (ContentModRequirement); nullopt when a version does not read.
std::optional<ContentModRequirement> contentModRequirementOf(const ModRegistryRequirement &requirement);

struct ModRegistryRelease
{
    std::string version;
    uint32_t apiMajor = 0;
    uint32_t apiMinor = 0;
    std::vector<std::string> worlds;
    std::vector<ModRegistryRequirement> requirements;
    uint64_t size = 0;
    // 64 lowercase hex characters.
    std::string sha256;
    // The registry's mirror first, then the modder's own URL.
    std::vector<std::string> urls;
    // UTC, ISO 8601; empty when unknown.
    std::string published;
    // Its mod.yml's `lua_api`, as the index carries it (not declared when the index has none).
    ContentModLuaApiRequirement luaApi;
};

struct ModRegistryPicture
{
    std::string url;
    std::string thumb;
    int width = 0;
    int height = 0;
    std::string caption;
};

struct ModRegistryMod
{
    std::string id;
    std::string name;
    std::string author;
    std::string summary;
    // An example mod for modders: listed after the others.
    bool example = false;
    // Paragraphs separated by a blank line.
    std::string description;
    std::vector<std::string> adds;
    std::vector<std::string> tags;
    std::map<std::string, std::string> links;
    ModRegistryPicture preview;
    std::vector<ModRegistryPicture> gallery;
    // The mod's page on the registry's website, where players like and comment.
    std::string page;
    uint64_t likes = 0;
    uint64_t downloads = 0;
    std::string updated;
    // Newest first.
    std::vector<ModRegistryRelease> releases;
};

struct ModRegistryIndex
{
    std::string name;
    std::string generated;
    std::string site;
    std::string privacy;
    std::string submit;
    std::string commentsUrl;
    std::vector<ModRegistryMod> mods;

    const ModRegistryMod *find(const std::string &id) const;
};

// Reads a verified index. Every URL must be HTTPS, the pictures, pages and comments on the site the index was fetched
// from (siteUrl, which the index's own `site` must equal); texts are capped and stripped of control characters, keys
// this game does not know are ignored. Nullopt with the reason when it breaks the schema.
std::optional<ModRegistryIndex> parseModRegistryIndex(
    const std::string &jsonText,
    const std::string &siteUrl,
    std::string &errorMessage);

struct ModRegistryComment
{
    std::string author;
    // UTC, ISO 8601.
    std::string date;
    std::string text;
};

struct ModRegistryModComments
{
    // All comments on the mod's discussion; `latest` holds the newest few, oldest first.
    uint64_t count = 0;
    std::vector<ModRegistryComment> latest;
};

using ModRegistryComments = std::map<std::string, ModRegistryModComments>;

// comments.json (unsigned, plain text from the registry's comments workflow): per mod, its latest comments. Texts are
// capped and stripped of control characters; links in them are text only.
std::optional<ModRegistryComments> parseModRegistryComments(const std::string &jsonText, std::string &errorMessage);

// The public keys the index may be signed with: the registry's slot 3 only (keys/mod_registry_ed25519.pub in the
// registry repository).
const std::vector<Engine::ManifestPublicKey> &modRegistryPublicKeys();
// A test key in slot 3 from 64 hex characters (a fixture index read from a local folder, never the network).
std::optional<Engine::ManifestPublicKey> modRegistryTestKey(const std::string &hex);
// Checks index.json.sig over the exact bytes of index.json with keys; only slot ModRegistryKeySlot is accepted.
bool verifyModRegistrySignature(
    const std::string &indexBytes,
    const std::string &signatureJson,
    const std::vector<Engine::ManifestPublicKey> &keys,
    std::string &errorMessage);

// An https://host/path address: a lowercase host of letters, digits, dots and hyphens (no user, no port), and a path
// of printable ASCII without backslashes or quotes.
struct HttpsUrl
{
    std::string host;
    // From the first '/', '/' when the address has none.
    std::string path;
};

std::optional<HttpsUrl> parseHttpsUrl(const std::string &url);
// A redirect's Location against the address that answered: an absolute https address, or a path from '/' on the same
// host. Nullopt for anything else (another scheme, a relative path).
std::optional<std::string> resolveModRegistryRedirect(const std::string &from, const std::string &location);
// Hosts a mod's ZIP may come from, its redirects included: GitHub, GitLab and Codeberg release storage, the
// registry's site, and the hosts of the release's own signed URLs.
bool isAllowedModDownloadHost(const std::string &host, const ModRegistryRelease &release, const std::string &siteUrl);

// How a release fits this game.
enum class ModRegistryFit
{
    // Written for this game's content API.
    Compatible,
    // Written for an older minor of this major: minor releases only add, so it installs, though it was made and
    // tested before this game.
    UntestedNewer,
    // Needs a newer minor or a newer major than this game has: refused.
    NeedsNewerGame,
    // Written for an older major: refused.
    OlderMajor,
    // A world it needs is not in this game: refused.
    MissingWorld,
};

// The release's `lua_api` is judged as activation judges it (contentModLuaApiProblem) against `pLuaApi`, this game's
// modLuaApi() when null: a Lua API of an older major is OlderMajor, any other shortfall NeedsNewerGame.
ModRegistryFit classifyModRegistryRelease(
    const ModRegistryRelease &release,
    uint32_t gameApiMajor,
    uint32_t gameApiMinor,
    const std::function<bool(const std::string &worldId)> &worldMounted,
    const ModLuaApi *pLuaApi = nullptr);
bool isInstallableModRegistryFit(ModRegistryFit fit);
// The newest release that installs on this game, or null.
const ModRegistryRelease *newestInstallableModRegistryRelease(
    const ModRegistryMod &mod,
    uint32_t gameApiMajor,
    uint32_t gameApiMinor,
    const std::function<bool(const std::string &worldId)> &worldMounted);

// What installing a release would leave of the mods folder's selection, before anything is downloaded (the Browse
// tab's preview; installing the required mods along stays the player's).
struct ModRegistryInstallPreview
{
    // The release's requirements that the installed mods do not meet (contentModRequirementProblems): a mod that is not
    // installed (RequiresMissing) or installed at a version outside the range (RequiresVersion, RequiresVersionBelow),
    // in the order of `requires`; `id` is the release's mod.
    std::vector<ContentModRefusal> missing;
    // Installed mods whose own `requires` would not take the release's version: `id` is that mod, the code and
    // arguments as for its refusal (`mod` is the release's mod). In both lists `below` is set whenever the
    // requirement has an upper bound.
    std::vector<ContentModRefusal> dependents;
};

// `installedVersions`: the installed mods' versions by id (the release's own mod left out by the caller or not);
// `installedRequirements`: the `requires` of each installed mod by id.
ModRegistryInstallPreview previewModRegistryInstall(
    const std::string &modId,
    const ModRegistryRelease &release,
    const std::map<std::string, ContentModVersion> &installedVersions,
    const std::map<std::string, std::vector<ContentModRequirement>> &installedRequirements);

enum class ModRegistrySort
{
    Likes,
    Downloads,
    Newest,
    Name,
};

// The order the Browse tab lists the mods in (indexes into mods): by the sort, example mods after the others, ties by
// name and id.
std::vector<size_t> sortModRegistryMods(const std::vector<ModRegistryMod> &mods, ModRegistrySort sort);
}
