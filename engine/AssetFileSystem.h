#pragma once

#include "engine/AssetPackIndex.h"
#include "engine/AssetScaleTier.h"

#include <cstdint>
#include <filesystem>
#include <functional>
#include <memory>
#include <optional>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace OpenYAMM::Engine
{
struct AssetFileInfo
{
    uint64_t size = 0;
    int64_t modified = 0;
    bool archived = false;
    // The folder or archive the file is read from (the search root that provides it).
    std::filesystem::path source;
};

class AssetReadStream
{
public:
    ~AssetReadStream();

    AssetReadStream(const AssetReadStream &) = delete;
    AssetReadStream &operator=(const AssetReadStream &) = delete;
    AssetReadStream(AssetReadStream &&) noexcept;
    AssetReadStream &operator=(AssetReadStream &&) noexcept;

    bool isOpen() const;
    int64_t read(void *pBuffer, size_t byteCount);
    bool seek(uint64_t absoluteOffset);
    int64_t tell() const;
    int64_t length() const;
    const std::string &virtualPath() const;

private:
    struct Impl;

    explicit AssetReadStream(std::unique_ptr<Impl> pImpl);

    std::unique_ptr<Impl> m_pImpl;

    friend class AssetFileSystem;
};

class AssetFileSystem
{
public:
    AssetFileSystem();
    ~AssetFileSystem();

    AssetFileSystem(const AssetFileSystem &) = delete;
    AssetFileSystem &operator=(const AssetFileSystem &) = delete;

    bool initialize(
        const std::filesystem::path &basePath,
        const std::filesystem::path &assetRoot,
        AssetScaleTier assetScaleTier
    );
    bool initialize(
        const std::filesystem::path &basePath,
        const std::filesystem::path &assetRoot,
        AssetScaleTier assetScaleTier,
        const std::string &activeWorldId
    );
    bool initialize(
        const std::filesystem::path &basePath,
        const std::filesystem::path &assetRoot,
        AssetScaleTier assetScaleTier,
        const AssetScaleProfile &assetScaleProfile,
        const std::string &activeWorldId
    );
    // The installed content options apply only to a release's packs (assets/index.json), not to Android or
    // development roots.
    bool initialize(
        const std::filesystem::path &basePath,
        const std::filesystem::path &assetRoot,
        AssetScaleTier assetScaleTier,
        const AssetScaleProfile &assetScaleProfile,
        const std::string &activeWorldId,
        const InstalledContentOptions &installedContentOptions
    );
    bool switchActiveWorld(const std::string &activeWorldId);
    // Mounts these named mods (InstalledContentOptions::namedMods) in place of the current ones: everything is mounted
    // again, as by a world switch. The same list mounts nothing again.
    bool setNamedMods(const std::vector<std::string> &modIds);
    // Mounts these content mods' private folders (InstalledContentOptions::privateMods) in place of the current ones:
    // everything is mounted again. False, with the mounts as they were, when a folder holds engine/ or worlds/, or a
    // declared file is no path inside it, a link, missing, or declared twice (compared without case).
    bool setPrivateMods(const std::vector<PrivateModRoot> &mods);
    // The virtual path of a content mod's file: the only place its folder is read at. A file its manifest did not
    // declare does not exist there, and no alias, scale tier or other package is tried for it.
    static std::string privateModPath(const std::string &modId, const std::string &relativePath);
    // The files of a mounted content mod, relative to its folder, sorted; empty for a mod that is not mounted. Its
    // cooked Android overlay's files (cooked/android/...) are among them on every platform.
    std::vector<std::string> privateModFiles(const std::string &modId) const;
    // A mounted content mod's file as its folder holds it: never the cooked overlay file a read of its private path
    // takes in its place on mobile (InstalledContentOptions::contentModAndroidOverlay). What a save's fingerprint
    // covers, the same on every platform. Nothing for a file the mod does not serve.
    std::optional<std::vector<uint8_t>> readPrivateModFile(const std::string &modId,
        const std::string &relativePath) const;
    // The mounted content mods' icon files named `fileName` (with its extension, case ignored), directly in a mod's
    // assets/icons_x2/ or assets/icons/: their private paths, the first mod's first, a mod's icons_x2 file before its
    // icons one. The icon lookup (ImageAssetPaths.cpp) takes them only for a name no icon of the game has.
    std::vector<std::string> privateModIconPaths(const std::string &fileName) const;
    // Private map face textures by filename, with the mobile tier selected on resolution.
    std::vector<std::string> privateModTexturePaths(const std::string &fileName) const;
    const InstalledContentOptions &installedContentOptions() const;
    bool mountDevelopmentRoot(const std::filesystem::path &assetRoot);
    bool exists(const std::string &virtualPath) const;
    // Returns the selected virtual file path, including its actual scale directory, also inside archives.
    std::optional<std::string> resolveExistingFilePath(const std::string &virtualPath) const;
    std::optional<AssetFileInfo> fileInfo(const std::string &virtualPath) const;
    // Sorted entry names of a virtual directory over every mount and alias; kept until refreshLookupCache().
    std::vector<std::string> enumerate(const std::string &virtualPath) const;
    std::unique_ptr<AssetReadStream> openReadStream(const std::string &virtualPath) const;
    std::optional<std::vector<uint8_t>> readBinaryFile(const std::string &virtualPath) const;
    std::optional<std::string> readTextFile(const std::string &virtualPath) const;
    std::optional<std::filesystem::path> resolvePhysicalPath(const std::string &virtualPath) const;
    std::vector<std::string> getSearchPaths() const;
    const std::filesystem::path &getDevelopmentRoot() const;
    const std::string &getActiveWorldId() const;
    AssetScaleTier getAssetScaleTier() const;
    AssetScaleTier getAssetScaleTier(AssetScaleCategory assetScaleCategory) const;
    AssetScaleTier getAssetScaleTierForVirtualPath(const std::string &virtualPath) const;
    const AssetScaleProfile &getAssetScaleProfile() const;
    // A release's interface language has optional packs (fonts, sounds, videos) that are not downloaded yet: the game
    // shows English until the updater has them.
    bool languagePacksMissing() const;
    // The download size of a release language's optional packs not installed; 0 when installed or not a release.
    uint64_t missingLanguagePackBytes(const std::string &languageId) const;
    // Call after editing mounted files, with asset readers stopped. Mount changes invalidate automatically.
    void refreshLookupCache() const;
    uint64_t contentGeneration() const;
    void shutdown();

private:
    struct LookupCache;
    std::optional<std::string> findCaseInsensitiveVirtualPath(const std::string &virtualPath) const;
    struct SearchMount
    {
        std::filesystem::path root;
        std::string mountPoint;
        // The package root a content pack belongs to ("engine", "worlds/mm6"); the mount point otherwise.
        std::string packageMountPoint;
        bool archive = false;
        // A language's pack: in front of the packs whose files it replaces, but it does not decide which package an
        // unqualified request searches first (the active world's base packs do).
        bool languagePack = false;
        // A content mod's private folder: no unqualified request searches it.
        bool privateMod = false;
    };

    bool isInitialized() const;
    bool validateTierDirectories(const std::filesystem::path &assetRoot) const;
    bool validateTierDirectoriesInMountedPackages() const;
    bool isPackagedAssetRoot(const std::filesystem::path &assetRoot) const;
    bool isAndroidApkAssetRoot(const std::filesystem::path &assetRoot) const;
    bool mountDevelopmentPackageRoots(const std::filesystem::path &assetRoot, const std::string &activeWorldId);
    bool mountPackagedAssetRoot(const std::filesystem::path &assetRoot, const std::string &activeWorldId);
    bool mountAndroidApkAssetRoot(const std::string &activeWorldId);
    bool mountPackageArchiveIfPresent(const std::filesystem::path &archivePath, bool appendToPath);
    // The engine/ and worlds/<id>/ folders of mods/ in front of every pack; logs each file they bring.
    bool mountMods(const std::filesystem::path &modsRoot);
    // The named mods (InstalledContentOptions::namedMods) in their order: in a release each one's engine/ and
    // worlds/<id>/ as mountMods mounts the loose folders, on a development root each one as an extra mount.
    bool mountNamedMods(bool packagedRoot);
    // The content mods' folders (InstalledContentOptions::privateMods), each at its private virtual folder, with the
    // files that may be read there (m_privateModFiles).
    bool mountPrivateMods();
    // Logs the files of package folders (a folder and its package: engine, worlds/<id>) as mods bring them, each line
    // after `logPrefix`, at most `loggedFileBudget` lines (lowered by the count logged), and drops the folders without
    // files; the number of files.
    size_t logModFiles(
        std::vector<std::pair<std::filesystem::path, std::string>> &folders,
        const std::string &logPrefix,
        size_t &loggedFileBudget) const;
    // A development folder in front of a development asset root (InstalledContentOptions::extraMountRoot).
    bool mountExtraDevelopmentRoot(const std::filesystem::path &extraRoot);
    // A folder laid out like a development asset root, mounted in front of it (the extra mount, a named mod).
    bool mountDevelopmentOverlayRoot(const std::filesystem::path &overlayRoot);
    // The player's language packs at languages/, and the active pack's fonts, sounds, voices and videos in front of
    // the game's (docs/LOCALIZATION.md). A pack replaces nothing else.
    bool mountLanguagePack(bool packagedRoot);
    // Mounts the content packs of an index: the active world's in front, then the engine's and the other worlds'.
    bool mountContentPacks(
        const AssetPackIndex &index,
        const std::string &activeWorldId,
        const std::function<bool(const AssetPackRecord &, bool appendToPath)> &mountPack);
    bool mountSearchRoot(const std::filesystem::path &assetRoot, bool appendToPath);
    bool mountSearchRootAt(
        const std::filesystem::path &assetRoot,
        const std::string &mountPoint,
        bool appendToPath,
        const std::string &packageMountPoint = {},
        bool languagePack = false,
        bool privateMod = false
    );
    void recordSearchMount(SearchMount searchMount, bool appendToPath);
    bool validateMergedIconRoots(const std::filesystem::path &assetRoot) const;
    bool validateMergedAudioRoots(const std::filesystem::path &assetRoot) const;
    bool validateMergedMusicRoots(const std::filesystem::path &assetRoot) const;
    bool validateMergedPackageRoots(
        const std::filesystem::path &assetRoot,
        const char *pPackageDirectoryName,
        const char *pAssetTypeName
    ) const;
    bool mountMergedWorldIconRoots(const std::filesystem::path &assetRoot, const std::string &activeWorldId);
    bool mountMergedWorldAudioRoots(const std::filesystem::path &assetRoot, const std::string &activeWorldId);
    bool mountMergedWorldMusicRoots(const std::filesystem::path &assetRoot, const std::string &activeWorldId);
    bool mountMergedWorldVideoRoots(const std::filesystem::path &assetRoot, const std::string &activeWorldId);
    bool mountMergedWorldMapRuntimeRoots(const std::filesystem::path &assetRoot, const std::string &activeWorldId);
    bool mountMergedWorldScaledPackageRoots(
        const std::filesystem::path &assetRoot,
        const std::string &activeWorldId,
        const char *pPackageDirectoryName,
        AssetScaleTier assetScaleTier
    );
    bool mountMergedWorldPackageRoots(
        const std::filesystem::path &assetRoot,
        const std::string &activeWorldId,
        const char *pPackageDirectoryName
    );
    bool loadIconPackagePolicy();
    // A read stream of a path resolveVirtualPathCandidates gave (no further lookup).
    std::unique_ptr<AssetReadStream> openResolvedReadStream(const std::string &resolvedPath) const;
    std::string resolveVirtualPath(const std::string &virtualPath) const;
    std::vector<std::string> resolveVirtualPathCandidates(const std::string &virtualPath) const;
    // Removes worlds/<id>/... paths of the worlds in m_unmountedWorldIds (nothing when there are none).
    void dropUnmountedWorldPaths(std::vector<std::string> &paths) const;
    static std::string normalizeVirtualPath(const std::string &virtualPath);
    static std::string normalizePackageId(const std::string &packageId, const std::string &defaultPackageId);
    static std::vector<std::string> expandPackageAliasCandidates(const std::string &virtualPath);
    static AssetScaleCategory assetScaleCategoryForVirtualPath(const std::string &virtualPath);
    static std::string baseTieredVirtualPath(const std::string &virtualPath);
    static std::string remapTieredVirtualPath(
        const std::string &virtualPath,
        const AssetScaleProfile &assetScaleProfile
    );

    bool m_isInitialized;
    std::filesystem::path m_basePath;
    std::filesystem::path m_developmentRoot;
    std::string m_activeWorldId;
    // A release whose active world no content pack holds (a world a mod brings): its unqualified requests search
    // the world's own folder first, as an installed world's packs are searched first.
    std::string m_packlessActiveWorldMount;
    // The release's other worlds that no content pack holds (worlds named mods bring, not active): their unqualified
    // requests are searched after the packs, as a development root mounts every world, so the global scripts and other
    // shared files of a mod's world reach every world's maps.
    std::vector<std::string> m_packlessWorldMounts;
    AssetScaleTier m_assetScaleTier;
    AssetScaleProfile m_assetScaleProfile;
    InstalledContentOptions m_installedContentOptions;
    // The development root's (and extra mounts') worlds whose world.yml says `mount: on_request` and which are neither
    // requested (InstalledContentOptions::requestedWorlds) nor active: no merged folder, no listing of worlds/ holds
    // them, so no manifest, table, map or icon of theirs is seen. Empty for every other root.
    std::vector<std::string> m_unmountedWorldIds;
    // Package-owned icon roots override user scale preferences after a content migration.
    std::vector<std::pair<std::string, AssetScaleTier>> m_iconPackages;
    std::vector<SearchMount> m_searchMounts;
    // The files of the mounted content mods: the lower case virtual path to the path as its mod spells it.
    std::unordered_map<std::string, std::string> m_privateModFiles;
    // Desktop path (lower case) to actual mobile path, including the x4 to x2 change for map faces.
    // Empty on desktop.
    std::unordered_map<std::string, std::string> m_privateModOverlay;
    // The content mods' icons: the lower case file name to its private paths (privateModIconPaths).
    std::unordered_map<std::string, std::vector<std::string>> m_privateModIcons;
    std::unordered_map<std::string, std::vector<std::string>> m_privateModTextures;
    bool m_androidApkAssetRoot;
    bool m_languagePacksMissing = false;
    std::vector<std::pair<std::string, uint64_t>> m_missingLanguageBytes;
    std::unique_ptr<LookupCache> m_pLookupCache;
    mutable uint64_t m_contentGeneration = 0;
};
}
