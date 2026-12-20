#pragma once

#include "game/mods/ModRegistryClient.h"

#include <filesystem>
#include <functional>
#include <memory>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// The console's `mods registry ...` (scenarios and checks; the player uses the Mods screen's Browse tab):
//   fixture <folder> <public key hex>  test only: later commands read https://<host>/<path> from <folder>/<host>/<path>
//                                       and trust only that key (slot 3) for it; the network is not used
//   check                              fetches and verifies the index (the network unless a fixture is set)
//   list                               the mods with their fit for this game
//   install <id> [version]             downloads, checks and installs (the newest release that fits); a new mod
//                                       stays off, an update keeps the state the installed version had
// Each runs to its end before it returns; an install says what modRegistryInstalledLine says.

class ModRegistryConsole
{
public:
    // savesFolder: an install keeps the release it pushes out of .previous while a save there names it.
    ModRegistryConsole(std::filesystem::path modsRoot, std::filesystem::path savesFolder,
        std::function<bool(const std::string &worldId)> worldMounted);

    // args after "registry"; false with the reason in output when the command fails.
    bool run(const std::vector<std::string> &args, std::string &output);
    // The registry as the commands read it (the fixture's once one is set), for `mods restore`.
    ModRegistryClient &client();

private:
    std::filesystem::path m_modsRoot;
    std::filesystem::path m_savesFolder;
    std::function<bool(const std::string &worldId)> m_worldMounted;
    std::optional<std::filesystem::path> m_fixtureFolder;
    std::optional<Engine::ManifestPublicKey> m_fixtureKey;
    std::unique_ptr<ModRegistryClient> m_pClient;
};
}
