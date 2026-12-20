#pragma once

#include "game/content/ContentModInstaller.h"
#include "game/mods/ModRegistry.h"

#include <atomic>
#include <cstdint>
#include <filesystem>
#include <functional>
#include <map>
#include <memory>
#include <mutex>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// The console's line after an install (`mods registry install`): where it went and the state it keeps, a new mod off,
// an update on or off as it was (modInstalledText says the same on the Mods page).
std::string modRegistryInstalledLine(const ContentModInstallResult &result);

// Gets an https address for the mod browser.
class ModRegistryFetcher
{
public:
    using Sink = std::function<bool(const char *pData, size_t size)>;

    virtual ~ModRegistryFetcher() = default;

    // Passes the body of url to sink, at most limit bytes. The first address and every redirect must be https and on a
    // host allowedHost accepts; at most five redirects. False with the reason when a step fails, the body is larger
    // than limit, sink returns false or cancel is set.
    virtual bool fetch(
        const std::string &url,
        uint64_t limit,
        const std::function<bool(const std::string &host)> &allowedHost,
        const Sink &sink,
        const std::atomic<bool> &cancel,
        std::string &errorMessage) = 0;
};

// The network (the updater's HTTP transport, Engine::createPlatformHttpTransport); null where the game has none.
std::unique_ptr<ModRegistryFetcher> createNetworkModRegistryFetcher();
// A local copy of the registry for tests: https://<host>/<path> is read from <folder>/<host>/<path>.
std::unique_ptr<ModRegistryFetcher> createFolderModRegistryFetcher(const std::filesystem::path &folder);

// The Browse tab's side of the mod registry (devdocs/plans/MOD_REGISTRY.md): it fetches the index only when asked,
// refuses an index whose signature does not verify with the registry's key, keeps the last verified one in the cache
// folder (verified again when it is read), fetches the pictures, and installs a release: the ZIP is downloaded from
// its signed addresses into a temporary file, its size and SHA-256 are checked against the index, and only then does
// the shared installer (installContentMod) check and publish it. A mod is never turned on here.
// Its background work runs on two threads of its own (the list and installs, and pictures); the destructor stops them.
class ModRegistryClient
{
public:
    struct Options
    {
        std::string siteUrl = ModRegistrySiteUrl;
        std::filesystem::path modsRoot;
        // The last verified index.json with its signature and comments.json, and the pictures: <mods>/.registry.
        std::filesystem::path cacheFolder;
        std::vector<Engine::ManifestPublicKey> keys = modRegistryPublicKeys();
        // Null: this platform has no network for it (the Browse tab says so).
        std::unique_ptr<ModRegistryFetcher> pFetcher;
        // Whether this game has a world; the releases for worlds it lacks do not install. Called only on the thread
        // that calls install or installNow.
        std::function<bool(const std::string &worldId)> worldMounted;
        // Given to every install (the game's: keep a release older saves name, contentModArchiveHooks).
        ContentModPublishHooks publishHooks;
    };

    enum class ListState
    {
        // Nothing fetched or cached yet.
        Empty,
        Loading,
        Ready,
        // The index could not be fetched (offline, a server error).
        Failed,
        // The signature does not verify: nothing from it is used.
        Refused,
        // Signed, but this game cannot read it (a newer format).
        Unreadable,
    };

    struct List
    {
        ListState state = ListState::Empty;
        std::shared_ptr<const ModRegistryIndex> pIndex;
        std::shared_ptr<const ModRegistryComments> pComments;
        // The index shown was read from the cache, not fetched this time.
        bool fromCache = false;
        // A refresh that failed while an older index is shown.
        bool refreshFailed = false;
        std::string error;
    };

    enum class ImageState
    {
        Loading,
        Ready,
        // Failed, or not fetched because nothing was fetched from the network yet.
        Missing,
    };

    enum class InstallFailure
    {
        None,
        // No such mod or release in the index, or it does not install on this game.
        NotInstallable,
        // Every address failed (network, HTTP or host rules).
        Download,
        // A download's size or SHA-256 did not match the index.
        Checksum,
        // The ZIP holds another mod or version than the index says.
        WrongMod,
        // The shared installer refused it.
        Installer,
        Cancelled,
    };

    enum class InstallStage
    {
        Idle,
        Downloading,
        Installing,
        Done,
        Failed,
    };

    struct InstallStatus
    {
        InstallStage stage = InstallStage::Idle;
        std::string modId;
        std::string version;
        uint64_t doneBytes = 0;
        uint64_t totalBytes = 0;
        InstallFailure failure = InstallFailure::None;
        std::string error;
        ContentModInstallResult result;
    };

    explicit ModRegistryClient(Options options);
    ~ModRegistryClient();
    ModRegistryClient(const ModRegistryClient &) = delete;
    ModRegistryClient &operator=(const ModRegistryClient &) = delete;

    bool hasNetwork() const;
    // Shows the cached index when it still verifies; never touches the network.
    void loadCache();
    // Fetches index.json, its signature and comments.json in the background.
    void refresh();
    // The same, waiting for it (the console and tests). False with the reason.
    bool refreshNow(std::string &errorMessage);
    List list() const;

    // A picture of the index (its bytes when Ready). Pictures are fetched only after a refresh of this session asked
    // the network; before that only the cached ones show.
    ImageState image(const std::string &url, std::vector<uint8_t> &bytes);

    // Installs (or updates) the mod's release in the background; false when another install runs.
    bool install(const std::string &modId, const std::string &version);
    // The same, waiting for it (the console, tests and a restore of the mods a save needs, which checks the staged
    // folder with checkStaged before it is published).
    bool installNow(const std::string &modId, const std::string &version, InstallStatus &status,
        const std::function<bool(const std::filesystem::path &stagedFolder, std::string &errorMessage)> &checkStaged =
            {});
    void cancelInstall();
    InstallStatus installStatus() const;
    // Back to Idle after the caller has shown a finished install.
    void clearInstallStatus();
    // Downloads a release of the index into `zip` and checks it (size and SHA-256 against the index, the mod and
    // version its mod.yml names) without installing it, waiting for it; `cancel` stops it. installStatus() follows it
    // (Done once the ZIP is checked). False with the reason in status.
    bool downloadNow(const std::string &modId, const std::string &version, const std::filesystem::path &zip,
        InstallStatus &status, const std::atomic<bool> &cancel);
    // Stops every fetch at its next check (a refresh, pictures, an install); nothing is fetched afterwards. For an owner
    // that is about to wait for work it runs on another thread.
    void stop();

private:
    class JobQueue;

    // Downloads and checks the release into `zip`; false with the failure and the reason.
    bool downloadRelease(const std::string &modId, const ModRegistryRelease &release, const std::filesystem::path &zip,
        const std::atomic<bool> &cancel, InstallFailure &failure, std::string &errorMessage);

    struct ImageEntry
    {
        ImageState state = ImageState::Loading;
        std::vector<uint8_t> bytes;
    };

    void runRefresh();
    void runImage(const std::string &url);
    // The release to install, checked against this game; nullopt (and the install failed) when there is none.
    std::optional<ModRegistryRelease> startInstall(const std::string &modId, const std::string &version);
    void runInstall(const std::string &modId, const ModRegistryRelease &release, const ContentModPublishHooks &hooks);
    // The body of url within limit, from the site's host only.
    std::optional<std::string> fetchSiteFile(const std::string &url, uint64_t limit, std::string &errorMessage);
    void setInstallFailure(InstallFailure failure, const std::string &errorMessage);
    std::filesystem::path imageCachePath(const std::string &url) const;

    Options m_options;
    mutable std::mutex m_mutex;
    List m_list;
    bool m_networkUsed = false;
    std::map<std::string, ImageEntry> m_images;
    InstallStatus m_install;
    std::atomic<bool> m_stopping = false;
    std::atomic<bool> m_cancelInstall = false;
    // Last: destroyed first, so their threads stop before what they use goes.
    std::unique_ptr<JobQueue> m_pImageJobs;
    std::unique_ptr<JobQueue> m_pJobs;
};
}
