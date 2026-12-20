#include "game/mods/ModRegistryClient.h"

#include "engine/update/HttpTransport.h"
#include "engine/update/Sha256.h"

#include <yaml-cpp/yaml.h>

#include <chrono>
#include <condition_variable>
#include <deque>
#include <fstream>
#include <iostream>
#include <iterator>
#include <set>
#include <thread>

namespace OpenYAMM::Game
{
namespace
{
constexpr int RedirectLimit = 5;
// A fetch of the list or a picture that takes longer than this is given up; a mod's ZIP runs until it is cancelled.
constexpr std::chrono::seconds SiteFileTimeout{90};
constexpr uintmax_t ManifestLimit = 256u * 1024u;
constexpr const char *PngSignature = "\x89PNG\r\n\x1a\n";

class NetworkFetcher final : public ModRegistryFetcher
{
public:
    explicit NetworkFetcher(std::unique_ptr<Engine::HttpTransport> pTransport)
        : m_pTransport(std::move(pTransport))
    {
    }

    bool fetch(
        const std::string &url,
        uint64_t limit,
        const std::function<bool(const std::string &host)> &allowedHost,
        const Sink &sink,
        const std::atomic<bool> &cancel,
        std::string &errorMessage) override
    {
        std::string address = url;

        for (int hop = 0; hop <= RedirectLimit; ++hop)
        {
            const std::optional<HttpsUrl> parsed = parseHttpsUrl(address);

            if (!parsed || !allowedHost(parsed->host))
            {
                errorMessage = "refused address " + address;
                return false;
            }

            uint64_t received = 0;
            bool tooLarge = false;
            bool refused = false;
            std::string redirect;
            std::string transportError;
            const int status = m_pTransport->getWithoutRedirects(address,
                [&](const char *pData, size_t size)
                {
                    if (cancel)
                    {
                        return false;
                    }

                    received += size;

                    if (received > limit)
                    {
                        tooLarge = true;
                        return false;
                    }

                    refused = !sink(pData, size);
                    return !refused;
                },
                redirect, transportError);

            if (cancel)
            {
                errorMessage = "cancelled";
                return false;
            }

            if (tooLarge)
            {
                errorMessage = address + " is larger than " + std::to_string(limit) + " bytes";
                return false;
            }

            if (refused)
            {
                errorMessage = "stopped while reading " + address;
                return false;
            }

            if (status >= 300 && status < 400)
            {
                const std::optional<std::string> next = resolveModRegistryRedirect(address, redirect);

                if (!next)
                {
                    errorMessage = "refused redirect from " + address + " to " + redirect;
                    return false;
                }

                address = *next;
                continue;
            }

            if (status != 200)
            {
                errorMessage = transportError.empty() ? "HTTP " + std::to_string(status) + " for " + address
                                                      : transportError;
                return false;
            }

            return true;
        }

        errorMessage = "too many redirects from " + url;
        return false;
    }

private:
    std::unique_ptr<Engine::HttpTransport> m_pTransport;
};

class FolderFetcher final : public ModRegistryFetcher
{
public:
    explicit FolderFetcher(std::filesystem::path folder)
        : m_folder(std::move(folder))
    {
    }

    bool fetch(
        const std::string &url,
        uint64_t limit,
        const std::function<bool(const std::string &host)> &allowedHost,
        const Sink &sink,
        const std::atomic<bool> &cancel,
        std::string &errorMessage) override
    {
        const std::optional<HttpsUrl> parsed = parseHttpsUrl(url);

        if (!parsed || !allowedHost(parsed->host))
        {
            errorMessage = "refused address " + url;
            return false;
        }

        std::filesystem::path path = m_folder / parsed->host;
        const std::string localPath = parsed->path.substr(0, parsed->path.find_first_of("?#"));
        size_t start = 1;

        while (start <= localPath.size())
        {
            const size_t end = std::min(localPath.find('/', start), localPath.size());
            const std::string segment = localPath.substr(start, end - start);

            if (segment == "." || segment == "..")
            {
                errorMessage = "refused address " + url;
                return false;
            }

            if (!segment.empty())
            {
                path /= segment;
            }

            start = end + 1;
        }

        std::ifstream file(path, std::ios::binary);

        if (!file)
        {
            errorMessage = "HTTP 404 for " + url;
            return false;
        }

        std::vector<char> buffer(64 * 1024);
        uint64_t received = 0;

        while (file)
        {
            file.read(buffer.data(), std::streamsize(buffer.size()));
            const size_t size = size_t(file.gcount());

            if (size == 0)
            {
                break;
            }

            received += size;

            if (cancel)
            {
                errorMessage = "cancelled";
                return false;
            }

            if (received > limit)
            {
                errorMessage = url + " is larger than " + std::to_string(limit) + " bytes";
                return false;
            }

            if (!sink(buffer.data(), size))
            {
                errorMessage = "stopped while reading " + url;
                return false;
            }
        }

        return true;
    }

private:
    std::filesystem::path m_folder;
};

std::optional<std::string> readFile(const std::filesystem::path &path, uintmax_t limit)
{
    std::error_code error;
    const uintmax_t size = std::filesystem::file_size(path, error);

    if (error || size > limit)
    {
        return std::nullopt;
    }

    std::ifstream file(path, std::ios::binary);

    if (!file)
    {
        return std::nullopt;
    }

    return std::string(std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>());
}

// Through a temporary file and a rename, so a cut write leaves the old file.
bool writeFile(const std::filesystem::path &path, const std::string &bytes)
{
    std::error_code error;
    std::filesystem::create_directories(path.parent_path(), error);
    const std::filesystem::path temporary = path.string() + ".tmp";
    {
        std::ofstream file(temporary, std::ios::binary | std::ios::trunc);
        file.write(bytes.data(), std::streamsize(bytes.size()));

        if (!file)
        {
            return false;
        }
    }
    std::filesystem::rename(temporary, path, error);
    return !error;
}

void removeFile(const std::filesystem::path &path)
{
    std::error_code error;
    std::filesystem::remove(path, error);
}

// A ZIP's root mod.yml: its id and version.
bool readZipIdentity(const std::filesystem::path &zip, std::string &id, std::string &version, std::string &error)
{
    std::map<std::string, std::string> files;

    if (!readContentModPackageFiles(zip, {NamedModManifestFileName}, ManifestLimit, files, error)
        || !files.contains(NamedModManifestFileName))
    {
        error = error.empty() ? "it has no mod.yml" : error;
        return false;
    }

    try
    {
        const YAML::Node root = YAML::Load(files[NamedModManifestFileName]);

        if (root.IsMap() && root["id"] && root["id"].IsScalar() && root["version"] && root["version"].IsScalar())
        {
            id = root["id"].Scalar();
            version = root["version"].Scalar();
            return true;
        }
    }
    catch (const std::exception &exception)
    {
        error = exception.what();
        return false;
    }

    error = "its mod.yml names no id and version";
    return false;
}

bool sameVersion(const std::string &left, const std::string &right)
{
    const std::optional<ContentModVersion> leftVersion = parseContentModVersion(left);
    const std::optional<ContentModVersion> rightVersion = parseContentModVersion(right);
    return leftVersion && rightVersion ? *leftVersion == *rightVersion : left == right;
}
}

std::string modRegistryInstalledLine(const ContentModInstallResult &result)
{
    const std::string where = "Installed " + result.id + " " + result.version + " into "
        + result.folder.generic_string();

    if (!result.updated)
    {
        return where + (result.enabled ? "; enabled.yml lists it already, so it is on from the next start."
                                       : "; it stays off until it is turned on.");
    }

    return where + " (an update); " + result.previousVersion + " is kept for a rollback"
        + (result.enabled ? "; it stays on, and the new version loads at the next start."
                          : "; it stays off, as it was.");
}

std::unique_ptr<ModRegistryFetcher> createNetworkModRegistryFetcher()
{
    std::unique_ptr<Engine::HttpTransport> pTransport = Engine::createPlatformHttpTransport();
    return pTransport != nullptr ? std::make_unique<NetworkFetcher>(std::move(pTransport)) : nullptr;
}

std::unique_ptr<ModRegistryFetcher> createFolderModRegistryFetcher(const std::filesystem::path &folder)
{
    return std::make_unique<FolderFetcher>(folder);
}

// One thread running its jobs in order. Jobs not started when it stops are dropped.
class ModRegistryClient::JobQueue
{
public:
    JobQueue()
        : m_thread([this]() { run(); })
    {
    }

    ~JobQueue()
    {
        {
            std::lock_guard lock(m_mutex);
            m_stopping = true;
        }
        m_condition.notify_all();
        m_thread.join();
    }

    void push(std::function<void()> job)
    {
        {
            std::lock_guard lock(m_mutex);
            m_jobs.push_back(std::move(job));
        }
        m_condition.notify_all();
    }

private:
    void run()
    {
        while (true)
        {
            std::function<void()> job;
            {
                std::unique_lock lock(m_mutex);
                m_condition.wait(lock, [this]() { return m_stopping || !m_jobs.empty(); });

                if (m_stopping)
                {
                    return;
                }

                job = std::move(m_jobs.front());
                m_jobs.pop_front();
            }
            job();
        }
    }

    std::mutex m_mutex;
    std::condition_variable m_condition;
    std::deque<std::function<void()>> m_jobs;
    bool m_stopping = false;
    std::thread m_thread;
};

ModRegistryClient::ModRegistryClient(Options options)
    : m_options(std::move(options))
{
    m_pImageJobs = std::make_unique<JobQueue>();
    m_pJobs = std::make_unique<JobQueue>();
}

ModRegistryClient::~ModRegistryClient()
{
    m_stopping = true;
    m_cancelInstall = true;
    m_pJobs.reset();
    m_pImageJobs.reset();
}

bool ModRegistryClient::hasNetwork() const
{
    return m_options.pFetcher != nullptr;
}

void ModRegistryClient::loadCache()
{
    const std::optional<std::string> index = readFile(m_options.cacheFolder / "index.json", ModRegistryIndexLimit);
    const std::optional<std::string> signature =
        readFile(m_options.cacheFolder / "index.json.sig", ModRegistrySignatureLimit);

    if (!index || !signature)
    {
        return;
    }

    std::string error;
    std::optional<ModRegistryIndex> parsed;

    if (verifyModRegistrySignature(*index, *signature, m_options.keys, error))
    {
        parsed = parseModRegistryIndex(*index, m_options.siteUrl, error);
    }

    if (!parsed)
    {
        std::cerr << "Mod registry: the cached index is not used: " << error << '\n';
        return;
    }

    std::shared_ptr<const ModRegistryComments> pComments;

    if (const std::optional<std::string> comments =
            readFile(m_options.cacheFolder / "comments.json", ModRegistryCommentsLimit))
    {
        if (std::optional<ModRegistryComments> parsedComments = parseModRegistryComments(*comments, error))
        {
            pComments = std::make_shared<const ModRegistryComments>(std::move(*parsedComments));
        }
    }

    std::lock_guard lock(m_mutex);

    if (m_list.state == ListState::Empty)
    {
        m_list.state = ListState::Ready;
        m_list.pIndex = std::make_shared<const ModRegistryIndex>(std::move(*parsed));
        m_list.pComments = pComments;
        m_list.fromCache = true;
    }
}

void ModRegistryClient::refresh()
{
    {
        std::lock_guard lock(m_mutex);

        if (m_list.state == ListState::Loading)
        {
            return;
        }

        // An index on screen stays (pIndex) while the new one comes.
        m_list.state = ListState::Loading;
        m_list.refreshFailed = false;
        m_list.error.clear();
    }
    m_pJobs->push([this]() { runRefresh(); });
}

bool ModRegistryClient::refreshNow(std::string &errorMessage)
{
    {
        std::lock_guard lock(m_mutex);
        m_list.state = ListState::Loading;
    }
    runRefresh();
    std::lock_guard lock(m_mutex);
    errorMessage = m_list.error;
    return m_list.state == ListState::Ready && !m_list.refreshFailed;
}

ModRegistryClient::List ModRegistryClient::list() const
{
    std::lock_guard lock(m_mutex);
    return m_list;
}

std::optional<std::string> ModRegistryClient::fetchSiteFile(
    const std::string &url,
    uint64_t limit,
    std::string &errorMessage)
{
    if (m_options.pFetcher == nullptr)
    {
        errorMessage = "this platform cannot fetch mods";
        return std::nullopt;
    }

    const std::optional<HttpsUrl> site = parseHttpsUrl(m_options.siteUrl);
    const std::string siteHost = site ? site->host : std::string();
    const std::chrono::steady_clock::time_point deadline = std::chrono::steady_clock::now() + SiteFileTimeout;
    std::string bytes;
    bool late = false;

    if (!m_options.pFetcher->fetch(url, limit, [&siteHost](const std::string &host) { return host == siteHost; },
            [&](const char *pData, size_t size)
            {
                late = std::chrono::steady_clock::now() > deadline;
                bytes.append(pData, size);
                return !late;
            },
            m_stopping, errorMessage))
    {
        errorMessage = late ? url + " took too long" : errorMessage;
        return std::nullopt;
    }

    return bytes;
}

void ModRegistryClient::runRefresh()
{
    std::string error;
    const std::string indexUrl = m_options.siteUrl + "index.json";
    const std::optional<std::string> index = fetchSiteFile(indexUrl, ModRegistryIndexLimit, error);
    std::optional<std::string> signature;

    if (index)
    {
        signature = fetchSiteFile(indexUrl + ".sig", ModRegistrySignatureLimit, error);
    }

    ListState failure = ListState::Failed;
    std::optional<ModRegistryIndex> parsed;

    if (index && signature)
    {
        if (!verifyModRegistrySignature(*index, *signature, m_options.keys, error))
        {
            failure = ListState::Refused;
        }
        else if (!(parsed = parseModRegistryIndex(*index, m_options.siteUrl, error)))
        {
            failure = ListState::Unreadable;
        }
    }

    if (!parsed)
    {
        std::cerr << "Mod registry: " << indexUrl << ": " << error << '\n';
        std::lock_guard lock(m_mutex);
        m_list.error = error;

        // A list shown before stays; a refused signature shows the refusal whatever was there.
        if (m_list.pIndex != nullptr && failure == ListState::Failed)
        {
            m_list.state = ListState::Ready;
            m_list.refreshFailed = true;
        }
        else
        {
            m_list.state = failure;
            m_list.pIndex.reset();
            m_list.pComments.reset();
        }

        return;
    }

    // Comments are a courtesy: without them the list still shows.
    std::shared_ptr<const ModRegistryComments> pComments;
    std::string commentsError;
    const std::optional<std::string> comments =
        fetchSiteFile(parsed->commentsUrl, ModRegistryCommentsLimit, commentsError);
    std::optional<ModRegistryComments> parsedComments;

    if (comments)
    {
        parsedComments = parseModRegistryComments(*comments, commentsError);
    }

    if (parsedComments)
    {
        pComments = std::make_shared<const ModRegistryComments>(std::move(*parsedComments));
    }
    else
    {
        std::cerr << "Mod registry: no comments: " << commentsError << '\n';
    }

    if (!writeFile(m_options.cacheFolder / "index.json", *index)
        || !writeFile(m_options.cacheFolder / "index.json.sig", *signature)
        || (comments && parsedComments && !writeFile(m_options.cacheFolder / "comments.json", *comments)))
    {
        std::cerr << "Mod registry: the index could not be cached in " << m_options.cacheFolder.generic_string()
                  << '\n';
    }

    // Pictures the new index no longer names leave the cache.
    std::set<std::string> kept;

    for (const ModRegistryMod &mod : parsed->mods)
    {
        kept.insert(imageCachePath(mod.preview.url).filename().string());
        kept.insert(imageCachePath(mod.preview.thumb).filename().string());

        for (const ModRegistryPicture &picture : mod.gallery)
        {
            kept.insert(imageCachePath(picture.url).filename().string());
            kept.insert(imageCachePath(picture.thumb).filename().string());
        }
    }

    std::error_code iterateError;

    for (const std::filesystem::directory_entry &file :
        std::filesystem::directory_iterator(m_options.cacheFolder / "images", iterateError))
    {
        if (!kept.contains(file.path().filename().string()))
        {
            removeFile(file.path());
        }
    }

    std::cout << "Mod registry: " << parsed->mods.size() << " mods in the verified index of " << m_options.siteUrl
              << " (" << parsed->generated << ")\n";
    std::lock_guard lock(m_mutex);
    m_list.state = ListState::Ready;
    m_list.pIndex = std::make_shared<const ModRegistryIndex>(std::move(*parsed));
    m_list.pComments = pComments;
    m_list.fromCache = false;
    m_list.refreshFailed = false;
    m_list.error.clear();
    m_networkUsed = true;
    // Pictures that failed before may come now.
    std::erase_if(m_images, [](const auto &entry) { return entry.second.state == ImageState::Missing; });
}

std::filesystem::path ModRegistryClient::imageCachePath(const std::string &url) const
{
    return m_options.cacheFolder / "images" / (Engine::sha256Hex(url.data(), url.size()) + ".png");
}

ModRegistryClient::ImageState ModRegistryClient::image(const std::string &url, std::vector<uint8_t> &bytes)
{
    std::unique_lock lock(m_mutex);
    const auto found = m_images.find(url);

    if (found != m_images.end())
    {
        if (found->second.state == ImageState::Ready)
        {
            bytes = found->second.bytes;
        }

        return found->second.state;
    }

    // Only the index's own pictures, which are all on its site.
    if (m_list.pIndex == nullptr || !url.starts_with(m_options.siteUrl))
    {
        return ImageState::Missing;
    }

    if (const std::optional<std::string> cached = readFile(imageCachePath(url), ModRegistryImageLimit))
    {
        ImageEntry &entry = m_images[url];
        entry.state = ImageState::Ready;
        entry.bytes.assign(cached->begin(), cached->end());
        bytes = entry.bytes;
        return ImageState::Ready;
    }

    if (!m_networkUsed || m_options.pFetcher == nullptr)
    {
        return ImageState::Missing;
    }

    m_images[url].state = ImageState::Loading;
    lock.unlock();
    m_pImageJobs->push([this, url]() { runImage(url); });
    return ImageState::Loading;
}

void ModRegistryClient::runImage(const std::string &url)
{
    std::string error;
    std::optional<std::string> bytes = fetchSiteFile(url, ModRegistryImageLimit, error);

    if (bytes && !bytes->starts_with(std::string_view(PngSignature, 8)))
    {
        bytes.reset();
        error = "not a PNG picture";
    }

    if (bytes)
    {
        writeFile(imageCachePath(url), *bytes);
    }
    else
    {
        std::cerr << "Mod registry: picture " << url << ": " << error << '\n';
    }

    std::lock_guard lock(m_mutex);
    ImageEntry &entry = m_images[url];
    entry.state = bytes ? ImageState::Ready : ImageState::Missing;

    if (bytes)
    {
        entry.bytes.assign(bytes->begin(), bytes->end());
    }
}

bool ModRegistryClient::install(const std::string &modId, const std::string &version)
{
    {
        std::lock_guard lock(m_mutex);

        if (m_install.stage == InstallStage::Downloading || m_install.stage == InstallStage::Installing)
        {
            return false;
        }
    }

    if (const std::optional<ModRegistryRelease> release = startInstall(modId, version))
    {
        m_pJobs->push([this, modId, release]() { runInstall(modId, *release, m_options.publishHooks); });
    }

    return true;
}

bool ModRegistryClient::installNow(const std::string &modId, const std::string &version, InstallStatus &status,
    const std::function<bool(const std::filesystem::path &stagedFolder, std::string &errorMessage)> &checkStaged)
{
    if (const std::optional<ModRegistryRelease> release = startInstall(modId, version))
    {
        ContentModPublishHooks hooks = m_options.publishHooks;
        hooks.checkStaged = checkStaged ? checkStaged : hooks.checkStaged;
        runInstall(modId, *release, hooks);
    }

    status = installStatus();
    return status.stage == InstallStage::Done;
}

std::optional<ModRegistryRelease> ModRegistryClient::startInstall(const std::string &modId, const std::string &version)
{
    std::shared_ptr<const ModRegistryIndex> pIndex;
    {
        std::lock_guard lock(m_mutex);
        m_install = InstallStatus{};
        m_install.stage = InstallStage::Downloading;
        m_install.modId = modId;
        m_install.version = version;
        m_cancelInstall = false;
        pIndex = m_list.pIndex;
    }
    const ModRegistryMod *pMod = pIndex != nullptr ? pIndex->find(modId) : nullptr;
    const ModRegistryRelease *pRelease = nullptr;

    if (pMod != nullptr)
    {
        for (const ModRegistryRelease &release : pMod->releases)
        {
            pRelease = release.version == version ? &release : pRelease;
        }
    }

    const std::function<bool(const std::string &)> worldMounted =
        m_options.worldMounted ? m_options.worldMounted : [](const std::string &) { return true; };

    if (pRelease == nullptr || m_options.pFetcher == nullptr || pRelease->size > Engine::ModTotalSizeLimit
        || !isInstallableModRegistryFit(
            classifyModRegistryRelease(*pRelease, ContentModApiMajor, ContentModApiMinor, worldMounted)))
    {
        setInstallFailure(InstallFailure::NotInstallable,
            modId + " " + version + " is not a release in the index that installs on this game");
        return std::nullopt;
    }

    std::lock_guard lock(m_mutex);
    m_install.totalBytes = pRelease->size;
    return *pRelease;
}

void ModRegistryClient::cancelInstall()
{
    m_cancelInstall = true;
}

ModRegistryClient::InstallStatus ModRegistryClient::installStatus() const
{
    std::lock_guard lock(m_mutex);
    return m_install;
}

void ModRegistryClient::clearInstallStatus()
{
    std::lock_guard lock(m_mutex);

    if (m_install.stage == InstallStage::Done || m_install.stage == InstallStage::Failed)
    {
        m_install = InstallStatus{};
    }
}

void ModRegistryClient::setInstallFailure(InstallFailure failure, const std::string &errorMessage)
{
    std::cerr << "Mod registry: install failed: " << errorMessage << '\n';
    std::lock_guard lock(m_mutex);
    m_install.stage = InstallStage::Failed;
    m_install.failure = m_cancelInstall ? InstallFailure::Cancelled : failure;
    m_install.error = errorMessage;
}

void ModRegistryClient::stop()
{
    m_stopping = true;
    m_cancelInstall = true;
}

bool ModRegistryClient::downloadNow(const std::string &modId, const std::string &version,
    const std::filesystem::path &zip, InstallStatus &status, const std::atomic<bool> &cancel)
{
    if (const std::optional<ModRegistryRelease> release = startInstall(modId, version))
    {
        InstallFailure failure = InstallFailure::None;
        std::string error;

        if (!downloadRelease(modId, *release, zip, cancel, failure, error))
        {
            setInstallFailure(cancel ? InstallFailure::Cancelled : failure, error);
        }
        else
        {
            std::lock_guard lock(m_mutex);
            m_install.stage = InstallStage::Done;
        }
    }

    status = installStatus();
    return status.stage == InstallStage::Done;
}

void ModRegistryClient::runInstall(const std::string &modId, const ModRegistryRelease &release,
    const ContentModPublishHooks &hooks)
{
    // Downloads wait in the installer's own staging folder, which the mods catalogue does not read.
    const std::filesystem::path zip = m_options.modsRoot / ContentModStagingFolder / ("download-" + modId + ".zip");
    InstallFailure failure = InstallFailure::None;
    std::string error;

    if (!downloadRelease(modId, release, zip, m_cancelInstall, failure, error))
    {
        setInstallFailure(failure, error);
        return;
    }

    {
        std::lock_guard lock(m_mutex);
        m_install.stage = InstallStage::Installing;
    }

    ContentModInstallResult result;
    const bool installed =
        installContentMod(zip, m_options.modsRoot, result, error, ContentModPublishStop::None, hooks);
    removeFile(zip);

    if (!installed)
    {
        setInstallFailure(InstallFailure::Installer, error);
        return;
    }

    std::cout << "Mod registry: installed " << result.id << " " << result.version << " (SHA-256 "
              << release.sha256 << ")" << (result.updated ? ", update of " + result.previousVersion : "") << '\n';
    std::lock_guard lock(m_mutex);
    m_install.stage = InstallStage::Done;
    m_install.result = result;
}

bool ModRegistryClient::downloadRelease(const std::string &modId, const ModRegistryRelease &release,
    const std::filesystem::path &zip, const std::atomic<bool> &cancel, InstallFailure &failure,
    std::string &errorMessage)
{
    const ModRegistryRelease *pRelease = &release;
    const std::string &version = release.version;
    std::filesystem::path part = zip;
    part += ".part";
    std::error_code fileError;
    std::filesystem::create_directories(zip.parent_path(), fileError);
    removeFile(part);
    removeFile(zip);
    failure = InstallFailure::Download;
    std::string error;
    bool verified = false;

    for (const std::string &url : pRelease->urls)
    {
        if (cancel)
        {
            break;
        }

        std::ofstream file(part, std::ios::binary | std::ios::trunc);
        Engine::Sha256 hash;
        uint64_t written = 0;
        bool tooLarge = false;
        std::string fetchError;
        const bool fetched = file && m_options.pFetcher->fetch(url, pRelease->size + 1,
            [&](const std::string &host) { return isAllowedModDownloadHost(host, *pRelease, m_options.siteUrl); },
            [&](const char *pData, size_t size)
            {
                if (written + size > pRelease->size)
                {
                    tooLarge = true;
                    return false;
                }

                file.write(pData, std::streamsize(size));
                hash.update(pData, size);
                written += size;
                std::lock_guard lock(m_mutex);
                m_install.doneBytes = written;
                return bool(file);
            },
            cancel, fetchError);
        file.close();

        if (tooLarge || (fetched && written != pRelease->size))
        {
            failure = InstallFailure::Checksum;
            error = url + " is not " + std::to_string(pRelease->size) + " bytes as the index says";
            continue;
        }

        if (!fetched || !file)
        {
            error = fetchError.empty() ? "cannot write " + part.generic_string() : fetchError;
            continue;
        }

        const std::string digest = hash.finishHex();

        if (digest != pRelease->sha256)
        {
            failure = InstallFailure::Checksum;
            error = url + " has SHA-256 " + digest + ", the index says " + pRelease->sha256;
            continue;
        }

        std::filesystem::rename(part, zip, fileError);

        if (fileError)
        {
            error = "cannot rename " + part.generic_string() + ": " + fileError.message();
            break;
        }

        verified = true;
        break;
    }

    removeFile(part);

    if (!verified)
    {
        errorMessage = cancel && error.empty() ? std::string("cancelled") : error;
        return false;
    }

    std::string zipId;
    std::string zipVersion;

    if (!readZipIdentity(zip, zipId, zipVersion, error) || zipId != modId || !sameVersion(zipVersion, version))
    {
        removeFile(zip);
        failure = InstallFailure::WrongMod;
        errorMessage = error.empty() ? "the ZIP holds " + zipId + " " + zipVersion + ", not " + modId + " " + version
                                     : "the ZIP cannot be read: " + error;
        return false;
    }

    return true;
}
}
