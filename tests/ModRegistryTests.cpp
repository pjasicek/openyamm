#include "engine/update/Sha256.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/ContentModManifest.h"
#include "game/events/ModLuaApi.h"
#include "game/mods/ModRegistry.h"
#include "game/mods/ModRegistryClient.h"

#include <doctest/doctest.h>
#include <monocypher-ed25519.h>
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <chrono>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <vector>

// The mod registry's Browse tab (RG3 of docs/plans/modding_finish/FINISH_PLAN.md, design in
// docs/plans/MOD_REGISTRY.md): the signed index, its parsing, the download rules, compatibility, sorting, and an
// install from the local fixture registry in tests/fixtures/mod_registry (written by its make_fixture.py).
namespace
{
using namespace OpenYAMM;
using namespace OpenYAMM::Game;

const std::filesystem::path FixtureRoot = std::filesystem::path(OPENYAMM_SOURCE_DIR) / "tests/fixtures/mod_registry";
// A stored snapshot of the published index, its signature and comments (2026-12-20), not the registry as it is now:
// these tests never go on the network. The folder keeps the name live/ because the Mods page tours in
// level_generation/ui/mods_page_20261220/native read it too. The published index itself is checked by
// tests/mod_registry_publication_check.sh ("mod registry publication: ...", skipped in the shards).
const std::filesystem::path SnapshotRoot = FixtureRoot / "live";

std::string readText(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    REQUIRE_MESSAGE(file, path.generic_string());
    return std::string(std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>());
}

std::filesystem::path temporaryFolder(const std::string &name)
{
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_mod_registry_" + name + "_" + std::to_string(ticks));
    std::filesystem::create_directories(path);
    return path;
}

std::string base64(const uint8_t *pBytes, size_t size)
{
    constexpr const char *Alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    std::string text;

    for (size_t index = 0; index < size; index += 3)
    {
        const uint32_t chunk = (uint32_t(pBytes[index]) << 16)
            | (index + 1 < size ? uint32_t(pBytes[index + 1]) << 8 : 0u) | (index + 2 < size ? pBytes[index + 2] : 0u);
        text += Alphabet[(chunk >> 18) & 63];
        text += Alphabet[(chunk >> 12) & 63];
        text += index + 1 < size ? Alphabet[(chunk >> 6) & 63] : '=';
        text += index + 2 < size ? Alphabet[chunk & 63] : '=';
    }

    return text;
}

// A key pair from a seed byte, and a signature file over message in the updater's format.
struct TestSigner
{
    explicit TestSigner(uint8_t seedByte)
    {
        uint8_t seed[32];

        for (size_t index = 0; index < 32; ++index)
        {
            seed[index] = uint8_t(seedByte + index * 5);
        }

        crypto_ed25519_key_pair(secretKey, publicKey.key.data(), seed);
        publicKey.slot = ModRegistryKeySlot;
    }

    std::string sign(const std::string &message, int slot = ModRegistryKeySlot) const
    {
        uint8_t signature[64];
        crypto_ed25519_sign(signature, secretKey, reinterpret_cast<const uint8_t *>(message.data()), message.size());
        return "{\"key\": " + std::to_string(slot) + ", \"algorithm\": \"ed25519\", \"signature\": \""
            + base64(signature, 64) + "\"}";
    }

    uint8_t secretKey[64] = {};
    Engine::ManifestPublicKey publicKey;
};

ModRegistryIndex snapshotIndex()
{
    std::string error;
    const std::optional<ModRegistryIndex> index =
        parseModRegistryIndex(readText(SnapshotRoot / "index.json"), ModRegistrySiteUrl, error);
    REQUIRE_MESSAGE(index, error);
    return *index;
}

ModRegistryRelease release(const std::string &api, std::vector<std::string> worlds = {})
{
    ModRegistryRelease release;
    const size_t dot = api.find('.');
    release.apiMajor = uint32_t(std::stoul(api.substr(0, dot)));
    release.apiMinor = uint32_t(std::stoul(api.substr(dot + 1)));
    release.worlds = std::move(worlds);
    return release;
}

ModRegistryClient::Options fixtureOptions(const std::filesystem::path &modsRoot)
{
    ModRegistryClient::Options options;
    options.modsRoot = modsRoot;
    options.cacheFolder = modsRoot / ".registry";
    std::string key = readText(FixtureRoot / "test_key.pub");
    key.erase(std::remove(key.begin(), key.end(), '\n'), key.end());
    const std::optional<Engine::ManifestPublicKey> testKey = modRegistryTestKey(key);
    REQUIRE(testKey);
    options.keys = {*testKey};
    options.pFetcher = createFolderModRegistryFetcher(FixtureRoot / "site");
    options.worldMounted = [](const std::string &world) { return world == "mm6"; };
    return options;
}

bool folderHasEntries(const std::filesystem::path &folder)
{
    std::error_code error;
    return std::filesystem::exists(folder, error) && !std::filesystem::is_empty(folder, error);
}
}

TEST_CASE("mod registry: the stored snapshot of the index verifies with the compiled-in registry key and parses")
{
    const std::string bytes = readText(SnapshotRoot / "index.json");
    const std::string signature = readText(SnapshotRoot / "index.json.sig");
    std::string error;
    CHECK_MESSAGE(verifyModRegistrySignature(bytes, signature, modRegistryPublicKeys(), error), error);

    const ModRegistryIndex index = snapshotIndex();
    CHECK(index.site == ModRegistrySiteUrl);
    CHECK(index.commentsUrl == "https://mods.jasicek.net/comments.json");
    REQUIRE(index.find("bloodmoon_isle") != nullptr);
    const ModRegistryMod &mod = *index.find("bloodmoon_isle");
    CHECK(mod.name == "Bloodmoon Isle");
    CHECK(mod.example);
    CHECK(mod.adds.size() == 5);
    CHECK(mod.gallery.size() == 5);
    CHECK(mod.gallery[0].caption == "The shrine over the dungeon");
    CHECK(mod.preview.thumb.starts_with(ModRegistrySiteUrl));
    CHECK(mod.page == "https://mods.jasicek.net/mods/bloodmoon_isle/");
    CHECK(mod.description.find("\n\n") != std::string::npos);
    REQUIRE(mod.releases.size() == 2);
    CHECK(mod.releases[0].version == "1.0.1");
    CHECK(mod.releases[0].apiMajor == 1);
    CHECK(mod.releases[0].apiMinor == 0);
    CHECK(mod.releases[0].worlds == std::vector<std::string>{"mm7"});
    CHECK(mod.releases[0].size == 18715372);
    CHECK(mod.releases[0].urls.size() == 2);

    std::string commentsError;
    const std::optional<ModRegistryComments> comments =
        parseModRegistryComments(readText(SnapshotRoot / "comments.json"), commentsError);
    REQUIRE_MESSAGE(comments, commentsError);
    CHECK(comments->contains("bloodmoon_isle"));
}

TEST_CASE("mod registry: the compiled-in key is the registry repository's")
{
    const std::filesystem::path keyFile =
        std::filesystem::path(OPENYAMM_SOURCE_DIR).parent_path() / "openyamm-mods/keys/mod_registry_ed25519.pub";

    REQUIRE(modRegistryPublicKeys().size() == 1);
    CHECK(modRegistryPublicKeys()[0].slot == 3);

    // Without the registry repository beside this one the comparison is not made: said as a warning, never counted as
    // a pass of it. The published index is checked against the key by tests/mod_registry_publication_check.sh.
    if (!std::filesystem::exists(keyFile))
    {
        WARN_MESSAGE(false, "NOT CHECKED: no clone of openyamm-mods beside the repository, the compiled-in key was not "
            "compared with keys/mod_registry_ed25519.pub; run tests/mod_registry_publication_check.sh");
        return;
    }

    std::string hex = readText(keyFile);
    hex.erase(std::remove_if(hex.begin(), hex.end(), [](char character) { return std::isspace(character); }),
        hex.end());
    const std::optional<Engine::ManifestPublicKey> key = modRegistryTestKey(hex);
    REQUIRE(key);
    CHECK(modRegistryPublicKeys()[0].key == key->key);
}

// The publication acceptance check (review R2#11): the index the registry publishes now, verified with this game's own
// key list and read with its own parser. Skipped in the shards (no network in tests): the script
// tests/mod_registry_publication_check.sh downloads index.json and index.json.sig into a folder and runs this case by
// name with --no-skip, OPENYAMM_REGISTRY_PUBLICATION_DIR naming the folder.
TEST_CASE("mod registry publication: the published index verifies with the release key and parses" * doctest::skip())
{
    const char *pFolder = std::getenv("OPENYAMM_REGISTRY_PUBLICATION_DIR");
    REQUIRE_MESSAGE((pFolder != nullptr && pFolder[0] != '\0'),
        "OPENYAMM_REGISTRY_PUBLICATION_DIR is not set: run tests/mod_registry_publication_check.sh");
    const std::filesystem::path folder = pFolder;
    REQUIRE_MESSAGE(std::filesystem::is_regular_file(folder / "index.json"), (folder / "index.json").string());
    REQUIRE_MESSAGE(std::filesystem::is_regular_file(folder / "index.json.sig"), (folder / "index.json.sig").string());
    const std::string bytes = readText(folder / "index.json");
    const std::string signature = readText(folder / "index.json.sig");
    CHECK(bytes.size() <= ModRegistryIndexLimit);
    CHECK(signature.size() <= ModRegistrySignatureLimit);

    std::string error;
    REQUIRE_MESSAGE(verifyModRegistrySignature(bytes, signature, modRegistryPublicKeys(), error), error);
    const std::optional<ModRegistryIndex> index = parseModRegistryIndex(bytes, ModRegistrySiteUrl, error);
    REQUIRE_MESSAGE(index, error);
    CHECK(index->site == ModRegistrySiteUrl);
    // The example is the registry's first entry; every listed mod has a release with a download.
    CHECK(index->find("bloodmoon_isle") != nullptr);

    for (const ModRegistryMod &mod : index->mods)
    {
        CHECK_MESSAGE(!mod.releases.empty(), mod.id);

        for (const ModRegistryRelease &release : mod.releases)
        {
            CHECK_MESSAGE(!release.urls.empty(), mod.id << " " << release.version);
            CHECK_MESSAGE(release.sha256.size() == 64, mod.id << " " << release.version);
        }
    }

    MESSAGE("published index: " << index->mods.size() << " mods, " << bytes.size() << " bytes");
}

TEST_CASE("mod registry: signatures, good, bad and with the wrong key")
{
    const TestSigner signer(1);
    const TestSigner other(77);
    const std::string message = readText(SnapshotRoot / "index.json");
    std::string error;

    CHECK(verifyModRegistrySignature(message, signer.sign(message), {signer.publicKey}, error));

    // One byte changed.
    std::string tampered = message;
    tampered[tampered.size() / 2] ^= 1;
    CHECK_FALSE(verifyModRegistrySignature(tampered, signer.sign(message), {signer.publicKey}, error));
    CHECK(error.find("invalid") != std::string::npos);

    // Signed by another key in the registry's slot.
    CHECK_FALSE(verifyModRegistrySignature(message, other.sign(message), {signer.publicKey}, error));

    // A release key's slot is never the registry's, even with a matching key.
    Engine::ManifestPublicKey releaseSlot = signer.publicKey;
    releaseSlot.slot = 1;
    CHECK_FALSE(verifyModRegistrySignature(message, signer.sign(message, 1), {releaseSlot}, error));

    // The snapshot signed with the production key, against a test key.
    CHECK_FALSE(verifyModRegistrySignature(message, readText(SnapshotRoot / "index.json.sig"), {signer.publicKey},
        error));

    // Malformed signature files.
    CHECK_FALSE(verifyModRegistrySignature(message, "{}", {signer.publicKey}, error));
    CHECK_FALSE(verifyModRegistrySignature(message, "{\"key\": 3, \"algorithm\": \"rsa\", \"signature\": \"AA==\"}",
        {signer.publicKey}, error));
    CHECK_FALSE(verifyModRegistrySignature(message, std::string(ModRegistrySignatureLimit + 1, ' '),
        {signer.publicKey}, error));

    CHECK_FALSE(modRegistryTestKey("xyz"));
    CHECK_FALSE(modRegistryTestKey(std::string(64, 'G')));
    CHECK(modRegistryTestKey(std::string(64, 'a')));
}

TEST_CASE("mod registry: the index is refused when it breaks the schema")
{
    const std::string snapshot = readText(SnapshotRoot / "index.json");
    std::string error;
    const auto refused = [&](std::string text, const std::string &site = ModRegistrySiteUrl)
    { return !parseModRegistryIndex(text, site, error); };
    const auto replaced = [&](const std::string &from, const std::string &to)
    {
        std::string text = snapshot;
        const size_t at = text.find(from);
        REQUIRE_MESSAGE(at != std::string::npos, from);
        return text.replace(at, from.size(), to);
    };

    CHECK(refused(snapshot, "https://mods.example.org/"));
    CHECK(refused(replaced("\"format\": 1", "\"format\": 2")));
    CHECK(refused(replaced("\"preview\": {\n    \"url\": \"https://mods.jasicek.net/",
        "\"preview\": {\n    \"url\": \"https://elsewhere.example.org/")));
    CHECK(refused(replaced("\"page\": \"https://mods.jasicek.net/", "\"page\": \"http://mods.jasicek.net/")));
    CHECK(refused(replaced("\"sha256\": \"6cc6", "\"sha256\": \"6CC6")));
    CHECK(refused(replaced("\"api\": \"1.0\"", "\"api\": \"1.0.2\"")));
    CHECK(refused(replaced("\"id\": \"bloodmoon_isle\"", "\"id\": \"Bloodmoon Isle\"")));
    CHECK(refused(replaced("\"likes\": 0", "\"likes\": -3")));
    CHECK(refused(replaced("\"https://github.com/pjasicek/openyamm-mods/releases",
        "\"ftp://github.com/pjasicek/openyamm-mods/releases")));
    CHECK(refused(std::string(40, '[') + std::string(40, ']')));
    CHECK(refused("not json {"));

    // Unknown keys are ignored; control characters and direction overrides are dropped from texts.
    const std::optional<ModRegistryIndex> extended = parseModRegistryIndex(
        replaced("\"name\": \"Bloodmoon Isle\"", "\"name\": \"Blood\\u202emoon\\u0007 Isle\", \"future_key\": [1]"),
        ModRegistrySiteUrl, error);
    REQUIRE_MESSAGE(extended, error);
    CHECK(extended->mods[0].name == "Bloodmoon Isle");
}

TEST_CASE("mod registry: comments.json is read as capped plain text")
{
    std::string longText(3000, 'x');
    const std::string json = "{\"format\": 1, \"mods\": {\"a_mod\": {\"count\": 30, \"comments\": ["
                             "{\"author\": \"kestrel\", \"date\": \"2026-12-19T08:00:00Z\", "
                             "\"text\": \"Line one\\nline two\\u0000\", \"url\": \"https://github.com/x\"},"
                             "{\"author\": \"tharin\", \"date\": \"2026-12-20T08:00:00Z\", \"text\": \""
        + longText + "\"}]}, \"Not An Id\": {\"comments\": []}}}";
    std::string error;
    const std::optional<ModRegistryComments> comments = parseModRegistryComments(json, error);
    REQUIRE_MESSAGE(comments, error);
    REQUIRE(comments->contains("a_mod"));
    CHECK_FALSE(comments->contains("Not An Id"));
    const ModRegistryModComments &modComments = comments->at("a_mod");
    CHECK(modComments.count == 30);
    REQUIRE(modComments.latest.size() == 2);
    CHECK(modComments.latest[0].author == "kestrel");
    CHECK(modComments.latest[0].text == "Line one\nline two");
    CHECK(modComments.latest[1].text.size() < 1600);
    CHECK_FALSE(parseModRegistryComments("{\"format\": 2, \"mods\": {}}", error));
}

TEST_CASE("mod registry: https addresses and the hosts a download may use")
{
    const std::optional<HttpsUrl> url = parseHttpsUrl("https://github.com/a/b/releases/download/v1/x.zip?raw=1");
    REQUIRE(url);
    CHECK(url->host == "github.com");
    CHECK(url->path == "/a/b/releases/download/v1/x.zip?raw=1");
    CHECK(parseHttpsUrl("https://mods.jasicek.net")->path == "/");

    for (const char *pRefused : {"http://github.com/x.zip", "file:///etc/passwd", "https://user@github.com/x",
             "https://github.com:8443/x", "https://GitHub.com/x", "https:///x", "https://.github.com/x",
             "https://git hub.com/x", "https://github.com/x y", "https://github.com/a\\b", "ftp://github.com/x",
             "https://xn--github.com\x01/x", "HTTPS://github.com/x"})
    {
        CHECK_MESSAGE(!parseHttpsUrl(pRefused), pRefused);
    }

    CHECK(resolveModRegistryRedirect("https://github.com/a", "https://objects.githubusercontent.com/b")
        == std::optional<std::string>("https://objects.githubusercontent.com/b"));
    CHECK(resolveModRegistryRedirect("https://github.com/a", "/b/c")
        == std::optional<std::string>("https://github.com/b/c"));
    CHECK_FALSE(resolveModRegistryRedirect("https://github.com/a", "http://objects.githubusercontent.com/b"));
    CHECK_FALSE(resolveModRegistryRedirect("https://github.com/a", "//evil.example.org/b"));
    CHECK_FALSE(resolveModRegistryRedirect("https://github.com/a", "b/c"));
    CHECK_FALSE(resolveModRegistryRedirect("https://github.com/a", "file:///etc/passwd"));

    ModRegistryRelease modderRelease;
    modderRelease.urls = {"https://github.com/pjasicek/openyamm-mods/releases/download/sha256-x/m.zip",
        "https://files.modder.example.org/m.zip"};

    for (const char *pAllowed : {"github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com",
             "gitlab.com", "codeberg.org", "mods.jasicek.net", "files.modder.example.org"})
    {
        CHECK_MESSAGE(isAllowedModDownloadHost(pAllowed, modderRelease, ModRegistrySiteUrl), pAllowed);
    }

    for (const char *pRefused : {"evil.example.org", "githubusercontent.com", "github.com.evil.example.org",
             "drive.google.com", "modder.example.org"})
    {
        CHECK_MESSAGE(!isAllowedModDownloadHost(pRefused, modderRelease, ModRegistrySiteUrl), pRefused);
    }
}

TEST_CASE("mod registry: a release's fit for this game")
{
    const auto mounted = [](const std::string &world) { return world == "mm7"; };
    CHECK(classifyModRegistryRelease(release("1.0", {"mm7"}), 1, 0, mounted) == ModRegistryFit::Compatible);
    CHECK(classifyModRegistryRelease(release("1.0"), 1, 3, mounted) == ModRegistryFit::UntestedNewer);
    CHECK(classifyModRegistryRelease(release("1.4"), 1, 3, mounted) == ModRegistryFit::NeedsNewerGame);
    CHECK(classifyModRegistryRelease(release("2.0"), 1, 3, mounted) == ModRegistryFit::NeedsNewerGame);
    CHECK(classifyModRegistryRelease(release("0.9"), 1, 0, mounted) == ModRegistryFit::OlderMajor);
    CHECK(classifyModRegistryRelease(release("1.0", {"xeen"}), 1, 0, mounted) == ModRegistryFit::MissingWorld);
    CHECK(isInstallableModRegistryFit(ModRegistryFit::Compatible));
    CHECK(isInstallableModRegistryFit(ModRegistryFit::UntestedNewer));
    CHECK_FALSE(isInstallableModRegistryFit(ModRegistryFit::NeedsNewerGame));
    CHECK_FALSE(isInstallableModRegistryFit(ModRegistryFit::OlderMajor));
    CHECK_FALSE(isInstallableModRegistryFit(ModRegistryFit::MissingWorld));

    // The newest release that fits, whatever the index's order.
    ModRegistryMod mod;
    mod.releases = {release("1.5"), release("1.0"), release("1.0")};
    mod.releases[0].version = "2.0.0";
    mod.releases[1].version = "1.1.0";
    mod.releases[2].version = "1.10.0";
    const ModRegistryRelease *pNewest = newestInstallableModRegistryRelease(mod, 1, 0, mounted);
    REQUIRE(pNewest != nullptr);
    CHECK(pNewest->version == "1.10.0");
    mod.releases = {release("1.5")};
    CHECK(newestInstallableModRegistryRelease(mod, 1, 0, mounted) == nullptr);

    // The snapshot's example fits this game where MM7 is mounted.
    const ModRegistryIndex index = snapshotIndex();
    CHECK(classifyModRegistryRelease(index.mods[0].releases[0], ContentModApiMajor, ContentModApiMinor, mounted)
        == ModRegistryFit::UntestedNewer);
    CHECK(classifyModRegistryRelease(release("1.1"), 1, 0, mounted) == ModRegistryFit::NeedsNewerGame);
    CHECK(classifyModRegistryRelease(release("1.1"), 1, 1, mounted) == ModRegistryFit::Compatible);
    CHECK(classifyModRegistryRelease(release("1.2"), 1, 1, mounted) == ModRegistryFit::NeedsNewerGame);
    CHECK(classifyModRegistryRelease(release("1.2"), ContentModApiMajor, ContentModApiMinor, mounted)
        == ModRegistryFit::UntestedNewer);
    CHECK(classifyModRegistryRelease(release("1.3"), ContentModApiMajor, ContentModApiMinor, mounted)
        == ModRegistryFit::Compatible);
}

TEST_CASE("mod registry: the game's https grammar takes and refuses the registry's shared address cases")
{
    // A copy of openyamm-mods/tests/fixtures/client_urls.json: the registry checks every address of the index with
    // the same cases, so the two grammars cannot drift apart. Refresh the copy when the registry's changes.
    const YAML::Node cases = YAML::Load(readText(FixtureRoot / "client_urls.json"));
    REQUIRE(cases["accept"].size() > 0);
    REQUIRE(cases["refuse"].size() > 0);

    for (const YAML::Node &url : cases["accept"])
    {
        CHECK_MESSAGE(parseHttpsUrl(url.Scalar()), url.Scalar());
    }

    for (const YAML::Node &url : cases["refuse"])
    {
        CHECK_MESSAGE(!parseHttpsUrl(url.Scalar()), url.Scalar());
    }
}

TEST_CASE("mod registry: a release's lua_api is read and judged as activation judges it")
{
    const std::string snapshot = readText(SnapshotRoot / "index.json");
    std::string error;
    const auto withLuaApi = [&](const std::string &luaApi)
    {
        std::string text = snapshot;
        const size_t at = text.find("\"sha256\": \"");
        REQUIRE(at != std::string::npos);
        text.insert(at, "\"lua_api\": " + luaApi + ", ");
        return parseModRegistryIndex(text, ModRegistrySiteUrl, error);
    };

    // An older index without the key, and null: nothing declared.
    CHECK_FALSE(snapshotIndex().mods[0].releases[0].luaApi.declared);
    const std::optional<ModRegistryIndex> none = withLuaApi("null");
    REQUIRE_MESSAGE(none, error);
    CHECK_FALSE(none->mods[0].releases[0].luaApi.declared);

    const std::optional<ModRegistryIndex> declared =
        withLuaApi("{\"version\": \"1.2\", \"features\": {\"observers\": 2, \"timers\": 1}}");
    REQUIRE_MESSAGE(declared, error);
    const ContentModLuaApiRequirement &luaApi = declared->mods[0].releases[0].luaApi;
    CHECK(luaApi.declared);
    CHECK(luaApi.major == 1);
    CHECK(luaApi.minor == 2);
    REQUIRE(luaApi.features.size() == 2);
    CHECK(luaApi.features[0].name == "observers");
    CHECK(luaApi.features[0].revision == 2);
    REQUIRE(withLuaApi("{\"version\": \"1.0\", \"features\": {}}"));

    for (const char *pBroken : {"{\"version\": \"1.0.0\"}", "{\"version\": \"one\"}", "{\"features\": {}}", "\"1.0\"",
             "{\"version\": \"1.0\", \"features\": {\"observers\": 0}}",
             "{\"version\": \"1.0\", \"features\": {\"Observers\": 1}}",
             "{\"version\": \"1.0\", \"features\": [\"observers\"]}"})
    {
        CHECK_MESSAGE(!withLuaApi(pBroken), pBroken);
    }

    // The game's contract: 1.3 with observers at revision 2.
    ModLuaApi game;
    game.version = "1.3";
    game.features = {{"observers", 2}};
    const auto mounted = [](const std::string &) { return true; };
    const auto fit = [&](const std::string &version, std::vector<ContentModLuaFeature> features)
    {
        ModRegistryRelease scripts = release("1.0");
        scripts.luaApi.declared = true;
        const size_t dot = version.find('.');
        scripts.luaApi.major = uint32_t(std::stoul(version.substr(0, dot)));
        scripts.luaApi.minor = uint32_t(std::stoul(version.substr(dot + 1)));
        scripts.luaApi.features = std::move(features);
        return classifyModRegistryRelease(scripts, 1, 0, mounted, &game);
    };

    CHECK(classifyModRegistryRelease(release("1.0"), 1, 0, mounted, &game) == ModRegistryFit::Compatible);
    CHECK(fit("1.3", {}) == ModRegistryFit::Compatible);
    CHECK(fit("1.0", {{"observers", 2}}) == ModRegistryFit::Compatible);
    CHECK(fit("1.4", {}) == ModRegistryFit::NeedsNewerGame);
    CHECK(fit("2.0", {}) == ModRegistryFit::NeedsNewerGame);
    CHECK(fit("0.9", {}) == ModRegistryFit::OlderMajor);
    CHECK(fit("1.0", {{"observers", 3}}) == ModRegistryFit::NeedsNewerGame);
    CHECK(fit("1.0", {{"weather", 1}}) == ModRegistryFit::NeedsNewerGame);

    // A newer release that activation would refuse is never the one Browse offers.
    ModRegistryMod mod;
    mod.releases = {release("1.0"), release("1.0")};
    mod.releases[0].version = "1.1.0";
    mod.releases[0].luaApi = {true, 1, 0, {{"weather", 1}}};
    mod.releases[1].version = "1.0.0";
    const ModRegistryRelease *pOffered = newestInstallableModRegistryRelease(mod, 1, 0, mounted);
    REQUIRE(pOffered != nullptr);
    CHECK(pOffered->version == "1.0.0");
}

TEST_CASE("mod registry: sorting by likes, downloads, newest and name, example mods last")
{
    const auto mod = [](const std::string &id, const std::string &name, uint64_t likes, uint64_t downloads,
                         const std::string &updated, bool example)
    {
        ModRegistryMod entry;
        entry.id = id;
        entry.name = name;
        entry.likes = likes;
        entry.downloads = downloads;
        entry.updated = updated;
        entry.example = example;
        return entry;
    };
    const std::vector<ModRegistryMod> mods = {
        mod("ravens", "Ravenshore Night Market", 212, 1630, "2026-12-10T00:00:00Z", false),
        mod("example", "Bloodmoon Isle", 999, 9999, "2026-12-20T00:00:00Z", true),
        mod("goblins", "goblinwatch Tales", 97, 640, "2026-12-18T00:00:00Z", false),
        mod("frost", "Frostwatch Outpost", 97, 486, "2026-12-01T00:00:00Z", false),
    };
    const auto ids = [&](ModRegistrySort sort)
    {
        std::vector<std::string> order;

        for (const size_t index : sortModRegistryMods(mods, sort))
        {
            order.push_back(mods[index].id);
        }

        return order;
    };

    CHECK(ids(ModRegistrySort::Likes) == std::vector<std::string>{"ravens", "frost", "goblins", "example"});
    CHECK(ids(ModRegistrySort::Downloads) == std::vector<std::string>{"ravens", "goblins", "frost", "example"});
    CHECK(ids(ModRegistrySort::Newest) == std::vector<std::string>{"goblins", "ravens", "frost", "example"});
    CHECK(ids(ModRegistrySort::Name) == std::vector<std::string>{"frost", "goblins", "ravens", "example"});
}

TEST_CASE("mod registry: an install from the fixture registry checks the checksum before anything is written")
{
    const std::filesystem::path modsRoot = temporaryFolder("install");
    {
        std::ofstream enabled(modsRoot / EnabledModListFileName);
        enabled << "format: 1\nenabled: []\n";
    }
    ModRegistryClient client(fixtureOptions(modsRoot));
    std::string error;
    REQUIRE_MESSAGE(client.refreshNow(error), error);
    const ModRegistryClient::List list = client.list();
    REQUIRE(list.pIndex != nullptr);
    CHECK(list.pIndex->mods.size() == 3);
    REQUIRE(list.pComments != nullptr);
    CHECK(list.pComments->at("rg_fixture").latest.size() == 2);
    CHECK(std::filesystem::exists(modsRoot / ".registry/index.json"));
    CHECK(std::filesystem::exists(modsRoot / ".registry/index.json.sig"));

    // A checksum that does not match: refused, the mods folder gets nothing and the download is gone.
    ModRegistryClient::InstallStatus status;
    CHECK_FALSE(client.installNow("rg_bad_hash", "1.0.0", status));
    CHECK(status.failure == ModRegistryClient::InstallFailure::Checksum);
    CHECK_FALSE(std::filesystem::exists(modsRoot / "rg_bad_hash"));
    CHECK_FALSE(std::filesystem::exists(modsRoot / "rg_fixture"));
    CHECK_FALSE(folderHasEntries(modsRoot / ContentModStagingFolder));

    // A release that needs a newer game is not downloaded at all.
    CHECK_FALSE(client.installNow("rg_newer_api", "1.0.0", status));
    CHECK(status.failure == ModRegistryClient::InstallFailure::NotInstallable);
    CHECK_FALSE(client.installNow("rg_fixture", "9.9.9", status));
    CHECK(status.failure == ModRegistryClient::InstallFailure::NotInstallable);

    // The good one: its mirror address is missing, the modder's serves it; installed and left off.
    REQUIRE_MESSAGE(client.installNow("rg_fixture", "1.0.0", status), status.error);
    CHECK(status.result.id == "rg_fixture");
    CHECK(status.result.version == "1.0.0");
    CHECK(std::filesystem::exists(modsRoot / "rg_fixture/mod.yml"));
    CHECK(readText(modsRoot / EnabledModListFileName) == "format: 1\nenabled: []\n");
    CHECK_FALSE(folderHasEntries(modsRoot / ContentModStagingFolder));

    // A second client reads the verified cache without any fetch.
    ModRegistryClient::Options offline = fixtureOptions(modsRoot);
    offline.pFetcher.reset();
    ModRegistryClient cached(std::move(offline));
    cached.loadCache();
    CHECK(cached.list().state == ModRegistryClient::ListState::Ready);
    CHECK(cached.list().fromCache);

    std::filesystem::remove_all(modsRoot);
}

TEST_CASE("mod registry: an index signed with another key is refused whole, also from the cache")
{
    const std::filesystem::path modsRoot = temporaryFolder("refused");
    ModRegistryClient::Options options = fixtureOptions(modsRoot);
    options.keys = modRegistryPublicKeys();
    ModRegistryClient client(std::move(options));
    std::string error;
    CHECK_FALSE(client.refreshNow(error));
    CHECK(client.list().state == ModRegistryClient::ListState::Refused);
    CHECK(client.list().pIndex == nullptr);
    CHECK_FALSE(std::filesystem::exists(modsRoot / ".registry/index.json"));

    // A cached index whose signature no longer verifies is not shown.
    std::filesystem::create_directories(modsRoot / ".registry");
    std::filesystem::copy_file(FixtureRoot / "site/mods.jasicek.net/index.json", modsRoot / ".registry/index.json");
    std::filesystem::copy_file(FixtureRoot / "site/mods.jasicek.net/index.json.sig",
        modsRoot / ".registry/index.json.sig");
    ModRegistryClient::Options cachedOptions = fixtureOptions(modsRoot);
    cachedOptions.keys = modRegistryPublicKeys();
    ModRegistryClient cached(std::move(cachedOptions));
    cached.loadCache();
    CHECK(cached.list().state == ModRegistryClient::ListState::Empty);
    std::filesystem::remove_all(modsRoot);
}
