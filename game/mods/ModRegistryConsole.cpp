#include "game/mods/ModRegistryConsole.h"

#include "game/content/ContentModArchive.h"
#include "game/content/ContentModManifest.h"

namespace OpenYAMM::Game
{
namespace
{
constexpr const char *Usage =
    "Usage: mods registry fixture <folder> <public key hex> | check | list | install <id> [version]";

const char *fitName(ModRegistryFit fit)
{
    switch (fit)
    {
    case ModRegistryFit::Compatible:
        return "fits";
    case ModRegistryFit::UntestedNewer:
        return "fits, untested (an older API minor)";
    case ModRegistryFit::NeedsNewerGame:
        return "needs a newer game";
    case ModRegistryFit::OlderMajor:
        return "made for an older API major";
    case ModRegistryFit::MissingWorld:
        return "needs a world this game lacks";
    }

    return "?";
}

const char *failureName(ModRegistryClient::InstallFailure failure)
{
    switch (failure)
    {
    case ModRegistryClient::InstallFailure::None:
        return "none";
    case ModRegistryClient::InstallFailure::NotInstallable:
        return "not installable";
    case ModRegistryClient::InstallFailure::Download:
        return "download failed";
    case ModRegistryClient::InstallFailure::Checksum:
        return "checksum mismatch";
    case ModRegistryClient::InstallFailure::WrongMod:
        return "wrong mod in the ZIP";
    case ModRegistryClient::InstallFailure::Installer:
        return "the installer refused it";
    case ModRegistryClient::InstallFailure::Cancelled:
        return "cancelled";
    }

    return "?";
}
}

ModRegistryConsole::ModRegistryConsole(
    std::filesystem::path modsRoot,
    std::filesystem::path savesFolder,
    std::function<bool(const std::string &worldId)> worldMounted)
    : m_modsRoot(std::move(modsRoot)), m_savesFolder(std::move(savesFolder)), m_worldMounted(std::move(worldMounted))
{
}

ModRegistryClient &ModRegistryConsole::client()
{
    if (m_pClient == nullptr)
    {
        ModRegistryClient::Options options;
        options.modsRoot = m_modsRoot;
        options.worldMounted = m_worldMounted;
        options.publishHooks = contentModArchiveHooks(m_savesFolder);

        if (m_fixtureFolder && m_fixtureKey)
        {
            // A fixture keeps its own cache: the Browse tab's cache only ever holds what the registry's key signed.
            options.cacheFolder = m_modsRoot / ".registry_fixture";
            options.keys = {*m_fixtureKey};
            options.pFetcher = createFolderModRegistryFetcher(*m_fixtureFolder);
        }
        else
        {
            options.cacheFolder = m_modsRoot / ".registry";
            options.pFetcher = createNetworkModRegistryFetcher();
        }

        m_pClient = std::make_unique<ModRegistryClient>(std::move(options));
    }

    return *m_pClient;
}

bool ModRegistryConsole::run(const std::vector<std::string> &args, std::string &output)
{
    if (args.size() == 3 && args[0] == "fixture")
    {
        m_fixtureKey = modRegistryTestKey(args[2]);

        if (!m_fixtureKey || !std::filesystem::is_directory(args[1]))
        {
            output = "mods registry fixture needs a folder and a public key of 64 lowercase hex characters";
            m_fixtureKey.reset();
            return false;
        }

        m_fixtureFolder = std::filesystem::path(args[1]);
        m_pClient.reset();
        output = "The mod registry is read from " + m_fixtureFolder->generic_string() + " with a test key.";
        return true;
    }

    if (args.size() == 1 && args[0] == "check")
    {
        std::string error;

        if (!client().refreshNow(error))
        {
            output = "The mod registry's index was refused or not fetched: " + error;
            return false;
        }

        const ModRegistryClient::List list = client().list();
        output = "Verified index (" + list.pIndex->generated + "): " + std::to_string(list.pIndex->mods.size())
            + " mods, comments for " + std::to_string(list.pComments != nullptr ? list.pComments->size() : 0) + ".";
        return true;
    }

    const ModRegistryClient::List list = client().list();

    if (args.size() == 1 && args[0] == "list")
    {
        if (list.pIndex == nullptr)
        {
            output = "No verified index: run mods registry check first.";
            return false;
        }

        output = "Mods in the registry's index:";

        for (const size_t index : sortModRegistryMods(list.pIndex->mods, ModRegistrySort::Likes))
        {
            const ModRegistryMod &mod = list.pIndex->mods[index];
            const ModRegistryRelease *pRelease =
                newestInstallableModRegistryRelease(mod, ContentModApiMajor, ContentModApiMinor, m_worldMounted);
            const ModRegistryRelease &shown = pRelease != nullptr ? *pRelease : mod.releases.front();
            output += "\n  " + mod.id + " " + shown.version + ": "
                + fitName(classifyModRegistryRelease(shown, ContentModApiMajor, ContentModApiMinor, m_worldMounted))
                + "; likes " + std::to_string(mod.likes) + ", downloads " + std::to_string(mod.downloads)
                + (mod.example ? ", example" : "");
        }

        return true;
    }

    if ((args.size() == 2 || args.size() == 3) && args[0] == "install")
    {
        const ModRegistryMod *pMod = list.pIndex != nullptr ? list.pIndex->find(args[1]) : nullptr;

        if (pMod == nullptr)
        {
            output = "No mod " + args[1] + " in a verified index: run mods registry check first.";
            return false;
        }

        std::string version = args.size() == 3 ? args[2] : std::string();

        if (version.empty())
        {
            const ModRegistryRelease *pRelease =
                newestInstallableModRegistryRelease(*pMod, ContentModApiMajor, ContentModApiMinor, m_worldMounted);
            version = pRelease != nullptr ? pRelease->version : pMod->releases.front().version;
        }

        ModRegistryClient::InstallStatus status;

        if (!client().installNow(pMod->id, version, status))
        {
            output = "Not installed (" + std::string(failureName(status.failure)) + "): " + status.error;
            return false;
        }

        output = modRegistryInstalledLine(status.result);
        return true;
    }

    output = Usage;
    return false;
}
}
