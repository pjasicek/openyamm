#pragma once

#include <cstdint>
#include <filesystem>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Engine
{
// One content pack of a release (tools/runtime_packs.py): a zip holding part of a package, mounted at a virtual folder.
struct AssetPackRecord
{
    std::string id;
    // "engine" or a world id.
    std::string package;
    // "/engine", "/worlds/<id>" or a folder below one of them.
    std::string mount;
    std::string file;
    uint64_t size = 0;
    std::string contentId;
    std::string sha256;
    // Set on the fonts, sounds and videos of a language pack (docs/LOCALIZATION.md): mounted only while that is
    // the interface language, and optional: downloaded only for a language the player chose.
    std::string language;
};

// The installed content: assets/index.json, written by the packager and the updater.
struct AssetPackIndex
{
    std::string release;
    std::string build;
    std::string profile;
    uint32_t contentFormat = 0;
    // Folder of the pack files, relative to the index file.
    std::string store;
    // index.json's packs, then its language_packs (a release index lists the languages' optional packs apart).
    std::vector<AssetPackRecord> packs;
};

inline constexpr const char *AssetPackIndexFileName = "index.json";
// The content format this binary reads; tools/package_runtime_assets.py CONTENT_FORMAT must match. Bump both when
// the binary needs new content or the content needs a new binary.
inline constexpr uint32_t SupportedContentFormat = 1;

// Parses and validates an index: known schema, unique ids and files, mounts inside their package. Files are not
// checked; hashing every pack on each start would be too slow, so hashes are checked on download and on request.
std::optional<AssetPackIndex> parseAssetPackIndex(const std::string &text, std::string &error);
// A pack mounts inside its package and has a plain .zip file name, so it can neither escape its store nor shadow
// another package.
bool validateAssetPackRecord(const AssetPackRecord &pack, std::string &error);
std::optional<AssetPackIndex> loadAssetPackIndex(const std::filesystem::path &path, std::string &error);
// Every pack file exists in the store with the size the index records.
bool validateAssetPackFiles(const AssetPackIndex &index, const std::filesystem::path &storeRoot, std::string &error);
// Every pack file exists in the store, whatever its size.
bool assetPackFilesExist(const AssetPackIndex &index, const std::filesystem::path &storeRoot, std::string &error);
// (Both skip a language's packs that are not installed: they are optional.)

// The languages an index has optional packs for, sorted.
std::vector<std::string> assetPackLanguages(const AssetPackIndex &index);
// The bytes of a language's packs missing from the store: 0 when it is installed (or has no packs).
uint64_t missingLanguagePackBytes(const AssetPackIndex &index, const std::filesystem::path &storeRoot,
                                  const std::string &language);

// How the content of a release installation is mounted; changing the game's files is described in
// packaging/MODDING.md.
// A content mod's folder (mod.yml format 2, docs/plans/CONTENT_MODS.md), <modsRoot>/<id>/. It is private: it is
// read only at the virtual folder AssetFileSystem::privateModPath gives it, where no game file is looked for, and only
// these files of it are found.
struct PrivateModRoot
{
    std::string id;
    // The files its manifest declares, relative to its folder.
    std::vector<std::string> files;
    // Folders whose every file is an asset of its own (assets/, and its cooked Android overlay cooked/android/).
    std::vector<std::string> directories;

    // Studio may stage dependencies from a different mods directory. Never read from a manifest.
    std::filesystem::path parentDirectory = {};

    bool operator==(const PrivateModRoot &other) const = default;
};

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
inline constexpr bool DefaultContentModAndroidOverlay = true;
#else
inline constexpr bool DefaultContentModAndroidOverlay = false;
#endif

struct InstalledContentOptions
{
    // <user data>/mods: its engine/ and worlds/<id>/ folders mount in front of the packs. Empty: no mods.
    std::filesystem::path modsRoot;
    // The named mods to mount (docs/NAMED_MODS.md): the folders <modsRoot>/<id>/, in this order, each in front of
    // the ones before it and behind the loose engine/ and worlds/ folders. The game chooses them at its start
    // (Game::mountNamedMods); they mount over a release's packs and over a development root alike. Empty: none.
    std::vector<std::string> namedMods;
    // The content mods that are on (format 2). None of them is ever one of namedMods: their folders are not mounted
    // over the game's files. Empty: none.
    std::vector<PrivateModRoot> privateMods;
    // Android and iOS select mobile textures under cooked/android/assets/ (modMobileTexturePath).
    // Desktop reads the BC textures under assets/. Tests can exercise either lookup.
    bool contentModAndroidOverlay = DefaultContentModAndroidOverlay;
    // [updates] keep_modified_packs: a pack whose size differs from the index is mounted anyway.
    bool acceptModifiedPacks = false;
    // The interface language (docs/LOCALIZATION.md), on every asset root: the fonts/, audio/ and videos/ folders of
    // its pack languages/<id>/ (engine/ and worlds/<id>/, as in mods/) mount in front of the game's, behind mods.
    // Empty or "en": none.
    std::string languageId;
    // <user data>/languages: the player's own language packs, mounted at languages/ in front of the shipped ones.
    std::filesystem::path userLanguagesRoot;
    // --extra-mount: development folders laid out like an asset root (engine/, worlds/<id>/), whose map files (maps,
    // events, textures) and engine files are read in front of a development asset root's: a map build is played
    // without copying it into the root. The first given is found first. Empty: none.
    std::vector<std::filesystem::path> extraMountRoots;
    // --mount-world: worlds whose world.yml says `mount: on_request` (a world being built, kept out of everyone else's
    // games: Kore, its PLAN rule 9) mounted for this run; such a world also mounts when it is the active world. Empty:
    // only the active one.
    std::vector<std::string> requestedWorlds;
};
}
