#include "core/StagedMods.h"

#include "core/Project.h"
#include "game/content/ContentModInstaller.h"

#include <algorithm>
#include <cctype>

namespace OpenYAMM::Studio
{
namespace
{
std::string lowerCopy(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(), [](unsigned char character)
    {
        return static_cast<char>(std::tolower(character));
    });
    return text;
}

// A path of a mod's binding file on disk: its own art (assets/...) in its folder; the game's (engine/..., worlds/...)
// as written, which the readers take from the asset root. Nullopt for a path the game refuses.
std::optional<std::string> diskAssetPath(const StagedContentMod &mod, const std::string &path)
{
    std::string error;
    const std::optional<std::string> resolved = Game::resolveContentModAssetPath(mod.manifest.id, path, error);

    if (!resolved)
    {
        return std::nullopt;
    }

    return *resolved == path ? path : (mod.folder / path).lexically_normal().generic_string();
}
}

std::optional<Game::ContentModManifest> readContentModAt(std::filesystem::path folder, std::string &errorMessage)
{
    std::string text;
    std::string formatError;

    if (folder.filename().empty())
    {
        folder = folder.parent_path();
    }

    if (!readTextFile(folder / "mod.yml", text))
    {
        errorMessage = folder.generic_string() + " has no mod.yml";
        return std::nullopt;
    }

    const std::optional<uint32_t> format = Game::readModManifestFormat(text, formatError);

    if (!format || *format != Game::ContentModManifestFormat)
    {
        errorMessage = format ? "mod.yml has format " + std::to_string(*format) + ": these checks are for content "
            "mods (format 2)" : "mod.yml: " + formatError;
        return std::nullopt;
    }

    return Game::readContentModFolder(folder, text, folder.filename().generic_string(), errorMessage);
}

std::string stagedModsRecordText(const std::vector<std::filesystem::path> &folders)
{
    YAML::Emitter emitter;
    emitter << YAML::BeginMap << YAML::Key << "mods" << YAML::Value << YAML::BeginSeq;

    for (const std::filesystem::path &folder : folders)
    {
        std::error_code error;
        std::filesystem::path absolute = std::filesystem::absolute(folder, error).lexically_normal();

        if (absolute.filename().empty())
        {
            absolute = absolute.parent_path();
        }

        emitter << absolute.generic_string();
    }

    emitter << YAML::EndSeq << YAML::EndMap;
    return "# Written by oymap mod stage: the content mods whose records this mount's tables hold, in the order the "
           "game\n# turns them on. Map Studio reads their decoration model bindings and their Lua from these folders "
           "(the game\n# does not read this file).\n"
        + std::string(emitter.c_str()) + "\n";
}

std::vector<StagedContentMod> stagedContentMods(const std::filesystem::path &mount, std::vector<std::string> &warnings)
{
    std::vector<StagedContentMod> mods;
    std::string text;

    if (mount.empty() || !readTextFile(mount / StagedModsFileName, text))
    {
        return mods;
    }

    YAML::Node folders;

    try
    {
        folders = YAML::Load(text)["mods"];
    }
    catch (const YAML::Exception &exception)
    {
        warnings.push_back((mount / StagedModsFileName).generic_string() + " does not read: " + exception.what()
            + " (stage the mod again: oymap mod stage)");
        return mods;
    }

    for (size_t index = 0; folders && folders.IsSequence() && index < folders.size(); ++index)
    {
        const std::filesystem::path folder = folders[index].as<std::string>("");
        std::string errorMessage;
        std::optional<Game::ContentModManifest> manifest = readContentModAt(folder, errorMessage);

        if (!manifest)
        {
            warnings.push_back("the staged mod " + folder.generic_string() + " does not read: " + errorMessage
                + " (stage the mod again: oymap mod stage)");
            continue;
        }

        mods.push_back({std::move(*manifest), folder});
    }

    return mods;
}

std::vector<YAML::Node> contentModDecorationBindings(const std::vector<StagedContentMod> &mods, bool indoors,
    std::vector<std::string> &warnings)
{
    std::vector<YAML::Node> entries;

    for (const StagedContentMod &mod : mods)
    {
        const Game::ContentModBinding *pBinding =
            mod.manifest.findBinding(indoors ? "indoor_decoration_models" : "decoration_models");
        std::string text;

        if (pBinding == nullptr || !readTextFile(mod.folder / pBinding->path, text))
        {
            continue;
        }

        try
        {
            const YAML::Node document = YAML::Load(text);

            for (const YAML::Node &source : document["decorations"])
            {
                YAML::Node entry = YAML::Clone(source);
                const auto resolve = [&mod](YAML::Node node)
                {
                    if (node && node.IsScalar())
                    {
                        if (const std::optional<std::string> path = diskAssetPath(mod, node.Scalar()))
                        {
                            node = *path;
                        }
                    }
                };

                // collision_model as Map Studio reads it (a proxy's path; `lod` is no path and stays).
                for (const char *pKey : {"model", "animated", "free_model", "collision_model"})
                {
                    resolve(entry[pKey]);
                }

                for (YAML::Node part : entry["parts"])
                {
                    resolve(part);
                }

                entries.push_back(entry);
            }
        }
        catch (const YAML::Exception &exception)
        {
            warnings.push_back(mod.manifest.id + ": " + pBinding->path + " does not read: " + exception.what());
        }
    }

    return entries;
}

Game::ContentModFileReader contentModFolderReader(const std::vector<StagedContentMod> &mods)
{
    return [mods](const std::string &modId, const std::string &path) -> std::optional<std::string>
    {
        const auto mod = std::find_if(mods.begin(), mods.end(),
            [&modId](const StagedContentMod &candidate) { return candidate.manifest.id == modId; });
        std::string text;

        if (mod == mods.end() || !readTextFile(mod->folder / path, text))
        {
            return std::nullopt;
        }

        return text;
    };
}

std::vector<Game::ContentModManifest> manifestsOf(const std::vector<StagedContentMod> &mods)
{
    std::vector<Game::ContentModManifest> manifests;

    for (const StagedContentMod &mod : mods)
    {
        manifests.push_back(mod.manifest);
    }

    return manifests;
}

std::string contentOwnerOfMap(const std::vector<StagedContentMod> &mods, const std::string &world,
    const std::string &mapFileName)
{
    const std::string file = lowerCopy(mapFileName);

    for (const StagedContentMod &mod : mods)
    {
        for (const Game::ContentModMapEntry &map : mod.manifest.maps)
        {
            if (map.kind == Game::ContentModMapKindNew && map.world == world && map.file == file)
            {
                return mod.manifest.id;
            }
        }
    }

    return {};
}
}
