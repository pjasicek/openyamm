#include "game/content/ContentModInstaller.h"

#include "game/content/ContentModCharacters.h"
#include "game/content/ContentModMedia.h"

#include <physfs.h>
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <exception>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <system_error>
#include <tuple>

namespace OpenYAMM::Game
{
namespace
{
std::string pathText(const std::filesystem::path &path)
{
    const std::u8string text = path.generic_u8string();
    return std::string(text.begin(), text.end());
}

std::optional<std::string> readFileText(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);

    if (!file)
    {
        return std::nullopt;
    }

    std::ostringstream text;
    text << file.rdbuf();
    return text.str();
}

bool writeTextAtomically(const std::filesystem::path &path, const std::string &text, std::string &errorMessage)
{
    std::filesystem::path temporary = path;
    temporary += ".tmp";

    {
        std::ofstream file(temporary, std::ios::binary | std::ios::trunc);

        if (!file || !(file << text) || !file.flush())
        {
            errorMessage = "could not write " + pathText(temporary);
            return false;
        }
    }

    std::error_code error;
    std::filesystem::rename(temporary, path, error);

    if (error)
    {
        errorMessage = "could not replace " + pathText(path) + ": " + error.message();
        std::filesystem::remove(temporary, error);
        return false;
    }

    return true;
}

std::string lowerText(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

// The file `relativePath` of a content mod as a path on disk: inside the folder, a regular file, no link on the way.
// Nullopt with the reason otherwise.
std::optional<std::filesystem::path> containedContentModFile(
    const std::filesystem::path &modRoot,
    const std::string &relativePath,
    std::string &errorMessage)
{
    std::filesystem::path path = modRoot;
    std::istringstream parts(relativePath);
    std::string part;
    std::error_code error;

    if (!isContainedModPath(relativePath))
    {
        errorMessage = "its file " + relativePath + " is no path inside the mod";
        return std::nullopt;
    }

    while (std::getline(parts, part, '/'))
    {
        path /= part;

        if (std::filesystem::is_symlink(std::filesystem::symlink_status(path, error)))
        {
            errorMessage = "its file " + relativePath + " is or lies behind a link";
            return std::nullopt;
        }
    }

    if (!std::filesystem::is_regular_file(path, error))
    {
        errorMessage = "its file " + relativePath + " is missing";
        return std::nullopt;
    }

    return path;
}

std::optional<std::string> readContentModFile(
    const std::filesystem::path &modRoot,
    const std::string &relativePath,
    std::string &errorMessage)
{
    const std::optional<std::filesystem::path> contained =
        containedContentModFile(modRoot, relativePath, errorMessage);

    if (!contained)
    {
        return std::nullopt;
    }

    const std::filesystem::path &path = *contained;
    std::error_code error;

    if (std::filesystem::file_size(path, error) > ContentModTextFileLimit || error)
    {
        errorMessage = "its file " + relativePath + " is larger than 8 MiB";
        return std::nullopt;
    }

    std::optional<std::string> text = readFileText(path);

    if (!text)
    {
        errorMessage = "its file " + relativePath + " cannot be read";
    }

    return text;
}

// One file of an input to install: its path inside the mod, its size and where it is read from (a path on disk, or
// the entry's name in the archive).
struct InstallEntry
{
    std::string path;
    uintmax_t size = 0;
    std::string source;
};

// Files an operating system leaves in folders and archives it makes, which no mod means to carry.
bool isSystemLitter(const std::string &path)
{
    const size_t slash = path.find_last_of('/');
    const std::string name = slash == std::string::npos ? path : path.substr(slash + 1);
    return path.starts_with("__MACOSX/") || name == ".DS_Store";
}

// Why a listed file cannot be installed, or empty.
std::string entryProblem(const std::string &path)
{
    if (!isContainedModPath(path))
    {
        return path + " is no path inside the mod (absolute, '..', a backslash, a drive or a control character)";
    }

    if (!Engine::isAllowedModFile(path))
    {
        return path + " is no file type a mod may hold (" + [] {
            std::string list;

            for (const std::string_view extension : Engine::ModFileExtensions)
            {
                list += (list.empty() ? "." : ", .") + std::string(extension);
            }

            return list;
        }() + ")";
    }

    return {};
}

// How many of a mod folder's files (listFolder) `oymap mod zip` ships: all but the portrait frames a face atlas covers
// and the PNG sources of cooked pictures.
size_t shippedFileCount(const std::vector<InstallEntry> &entries)
{
    std::vector<std::string> paths;
    std::map<std::string, const InstallEntry *> byKey;

    for (const InstallEntry &entry : entries)
    {
        paths.push_back(entry.path);
        byKey.emplace(contentModPathKey(entry.path), &entry);
    }

    const auto readText = [&byKey](const std::string &path)
    {
        const auto found = byKey.find(contentModPathKey(path));

        if (found == byKey.end() || found->second->size > ContentModTextFileLimit)
        {
            return std::string();
        }

        const std::string &source = found->second->source;
        return readFileText(std::filesystem::path(std::u8string(source.begin(), source.end()))).value_or("");
    };
    const std::set<std::string> frames = contentModFaceAtlasFramesLeftOut(paths, readText);
    const std::set<std::string> sources =
        contentModCookedSourcesLeftOut(readText(NamedModManifestFileName), paths, readText);
    return size_t(std::count_if(paths.begin(), paths.end(),
        [&frames, &sources](const std::string &path)
        {
            const std::string key = contentModPathKey(path);
            return !frames.contains(key) && !sources.contains(key);
        }));
}

// Checks the listed files of an input together (case-duplicates, counts and sizes) after each one alone. `isFolder`:
// they are a folder's, whose sources that do not ship are not counted; an archive's files all count.
bool checkEntries(const std::vector<InstallEntry> &entries, bool isFolder, std::string &errorMessage)
{
    std::map<std::string, std::string> keys;
    uintmax_t total = 0;

    // The sources are only looked for when the plain count is over the limit.
    if (entries.size() > Engine::ModFileCountLimit)
    {
        const size_t count = isFolder ? shippedFileCount(entries) : entries.size();

        if (count > Engine::ModFileCountLimit)
        {
            errorMessage = std::string(isFolder ? "it ships " : "it holds ") + std::to_string(count)
                + " files; a mod ships at most " + std::to_string(Engine::ModFileCountLimit);
            return false;
        }
    }

    for (const InstallEntry &entry : entries)
    {
        const std::string problem = entryProblem(entry.path);

        if (!problem.empty())
        {
            errorMessage = problem;
            return false;
        }

        const auto [known, added] = keys.emplace(contentModPathKey(entry.path), entry.path);

        if (!added)
        {
            errorMessage = entry.path + " and " + known->second + " differ only in case, which one file on Windows "
                "and macOS would be";
            return false;
        }

        // A music track has its own cap, as when the private mount serves it (Engine::modFileSizeLimit).
        if (const uintmax_t limit = Engine::modFileSizeLimit(entry.path); entry.size > limit)
        {
            errorMessage = entry.path + " is larger than " + std::to_string(limit / (1024 * 1024)) + " MiB";
            return false;
        }

        total += entry.size;

        if (total > Engine::ModTotalSizeLimit)
        {
            errorMessage = "its files are larger than " + std::to_string(Engine::ModTotalSizeLimit / (1024 * 1024))
                + " MiB together";
            return false;
        }
    }

    return true;
}

// The root of an input whose top-level paths are `paths` (relative, forward slashes): "" when mod.yml is at its top,
// "<folder>/" when everything lies under one folder that holds mod.yml; nullopt otherwise.
std::optional<std::string> inputRoot(const std::vector<std::string> &paths)
{
    std::set<std::string> tops;
    bool topManifest = false;
    bool topFiles = false;

    for (const std::string &path : paths)
    {
        const size_t slash = path.find('/');
        topManifest = topManifest || path == NamedModManifestFileName;
        topFiles = topFiles || slash == std::string::npos;
        tops.insert(slash == std::string::npos ? path : path.substr(0, slash));
    }

    if (topManifest)
    {
        return std::string();
    }

    if (topFiles || tops.size() != 1)
    {
        return std::nullopt;
    }

    const std::string root = *tops.begin() + "/";
    const bool manifest = std::find(paths.begin(), paths.end(), root + NamedModManifestFileName) != paths.end();
    return manifest ? std::optional<std::string>(root) : std::nullopt;
}

// The files of a folder, without following links: a link, or anything that is neither a folder nor a regular file,
// refuses it.
bool listFolder(const std::filesystem::path &folder, std::vector<InstallEntry> &entries, std::string &errorMessage)
{
    std::error_code error;
    std::vector<InstallEntry> found;

    for (std::filesystem::recursive_directory_iterator entry(folder, error), end; !error && entry != end;
         entry.increment(error))
    {
        const std::string path = pathText(entry->path().lexically_relative(folder));
        std::error_code typeError;

        if (isSystemLitter(path))
        {
            continue;
        }

        if (entry->is_symlink(typeError))
        {
            errorMessage = path + " is a link: a mod holds files only";
            return false;
        }

        if (entry->is_directory(typeError))
        {
            continue;
        }

        if (!entry->is_regular_file(typeError))
        {
            errorMessage = path + " is no regular file";
            return false;
        }

        found.push_back({path, entry->file_size(typeError), pathText(entry->path())});

        if (found.size() > Engine::ModFolderFileCountLimit)
        {
            errorMessage = "it holds more than " + std::to_string(Engine::ModFolderFileCountLimit)
                + " files, its sources included";
            return false;
        }
    }

    if (error)
    {
        errorMessage = "cannot read the folder " + pathText(folder) + ": " + error.message();
        return false;
    }

    entries = std::move(found);
    return true;
}

uint32_t littleEndian(const std::string &bytes, size_t offset, size_t count)
{
    uint32_t value = 0;

    for (size_t index = 0; index < count; ++index)
    {
        value |= uint32_t(static_cast<unsigned char>(bytes[offset + index])) << (8 * index);
    }

    return value;
}

// The entries of a ZIP from its central directory, read before anything is extracted: names as stored (the checks
// see what an unpacker would write), sizes as declared, and links and other special files by their Unix mode.
bool listZip(const std::filesystem::path &archive, std::vector<InstallEntry> &entries, std::string &errorMessage)
{
    constexpr uint32_t EndSignature = 0x06054b50;
    constexpr uint32_t EntrySignature = 0x02014b50;
    constexpr size_t EndSize = 22;
    constexpr size_t EntrySize = 46;
    constexpr uint32_t UnixHost = 3;
    constexpr uint32_t FileTypeMask = 0170000;
    constexpr uint32_t RegularFile = 0100000;
    constexpr uint32_t Directory = 0040000;
    std::ifstream file(archive, std::ios::binary);
    std::error_code error;
    const uintmax_t archiveSize = std::filesystem::file_size(archive, error);

    if (!file || error)
    {
        errorMessage = "cannot read the archive " + pathText(archive);
        return false;
    }

    if (archiveSize > Engine::ModTotalSizeLimit + Engine::ModTotalSizeLimit / 8 || archiveSize < EndSize)
    {
        errorMessage = archiveSize < EndSize ? "the archive is no ZIP" : "the archive is larger than a mod may be";
        return false;
    }

    // The end record lies within the last 64 KiB and 22 bytes (its comment is at most 65535 bytes).
    const uintmax_t tailSize = std::min<uintmax_t>(archiveSize, EndSize + 65535);
    std::string tail(size_t(tailSize), '\0');
    file.seekg(std::streamoff(archiveSize - tailSize));
    file.read(tail.data(), std::streamsize(tail.size()));
    size_t end = std::string::npos;

    for (size_t at = tail.size() - EndSize + 1; at-- > 0;)
    {
        if (littleEndian(tail, at, 4) == EndSignature)
        {
            end = at;
            break;
        }
    }

    if (!file || end == std::string::npos)
    {
        errorMessage = "the archive is no ZIP (no end of its central directory)";
        return false;
    }

    const uint32_t entryCount = littleEndian(tail, end + 10, 2);
    const uint32_t directorySize = littleEndian(tail, end + 12, 4);
    const uint32_t directoryOffset = littleEndian(tail, end + 16, 4);

    if (littleEndian(tail, end + 4, 2) != 0 || littleEndian(tail, end + 6, 2) != 0
        || entryCount != littleEndian(tail, end + 8, 2))
    {
        errorMessage = "the archive spans several disks";
        return false;
    }

    if (entryCount == 0xffff || directorySize == 0xffffffffu || directoryOffset == 0xffffffffu)
    {
        errorMessage = "the archive is a ZIP64, which a mod's size never needs";
        return false;
    }

    if (uintmax_t(directoryOffset) + directorySize > archiveSize || entryCount > Engine::ModFileCountLimit * 2)
    {
        errorMessage = uintmax_t(directoryOffset) + directorySize > archiveSize
            ? "the archive's central directory lies outside it" : "the archive holds too many entries";
        return false;
    }

    std::string directory(directorySize, '\0');
    file.seekg(std::streamoff(directoryOffset));
    file.read(directory.data(), std::streamsize(directory.size()));

    if (!file)
    {
        errorMessage = "cannot read the archive's central directory";
        return false;
    }

    std::vector<InstallEntry> found;
    size_t at = 0;

    for (uint32_t index = 0; index < entryCount; ++index)
    {
        if (at + EntrySize > directory.size() || littleEndian(directory, at, 4) != EntrySignature)
        {
            errorMessage = "the archive's central directory is damaged";
            return false;
        }

        const uint32_t host = littleEndian(directory, at + 4, 2) >> 8;
        const uint32_t flags = littleEndian(directory, at + 8, 2);
        const uint32_t compressedSize = littleEndian(directory, at + 20, 4);
        const uint32_t size = littleEndian(directory, at + 24, 4);
        const uint32_t nameLength = littleEndian(directory, at + 28, 2);
        const uint32_t extraLength = littleEndian(directory, at + 30, 2);
        const uint32_t commentLength = littleEndian(directory, at + 32, 2);
        const uint32_t mode = littleEndian(directory, at + 38, 4) >> 16;

        if (at + EntrySize + nameLength + extraLength + commentLength > directory.size())
        {
            errorMessage = "the archive's central directory is damaged";
            return false;
        }

        const std::string name = directory.substr(at + EntrySize, nameLength);
        at += EntrySize + nameLength + extraLength + commentLength;

        if ((flags & 1u) != 0)
        {
            errorMessage = name + " is encrypted";
            return false;
        }

        if (size == 0xffffffffu || compressedSize == 0xffffffffu)
        {
            errorMessage = name + " is a ZIP64 entry, which a mod's size never needs";
            return false;
        }

        const uint32_t fileType = host == UnixHost ? (mode & FileTypeMask) : 0;

        if (fileType != 0 && fileType != RegularFile && fileType != Directory)
        {
            errorMessage = name + (fileType == 0120000 ? " is a link: a mod holds files only" : " is no regular file");
            return false;
        }

        if (fileType == Directory || name.ends_with('/'))
        {
            // A folder: its name must still be a path inside the mod.
            const std::string folder = name.ends_with('/') ? name.substr(0, name.size() - 1) : name;

            if (!isSystemLitter(name) && !isContainedModPath(folder))
            {
                errorMessage = name + " is no path inside the mod (absolute, '..', a backslash, a drive or a control "
                    "character)";
                return false;
            }

            continue;
        }

        if (!isSystemLitter(name))
        {
            found.push_back({name, size, name});
        }
    }

    entries = std::move(found);
    return true;
}

// The bytes of one archive entry, read through PhysicsFS from `mountPoint`, at most `size` bytes.
bool readZipEntry(const std::string &mountPoint, const InstallEntry &entry, std::string &bytes,
    std::string &errorMessage)
{
    PHYSFS_File *pFile = PHYSFS_openRead((mountPoint + "/" + entry.source).c_str());

    if (pFile == nullptr)
    {
        errorMessage = "cannot read " + entry.source + " in the archive: "
            + PHYSFS_getErrorByCode(PHYSFS_getLastErrorCode());
        return false;
    }

    bytes.assign(size_t(entry.size), '\0');
    const PHYSFS_sint64 read = entry.size == 0 ? 0 : PHYSFS_readBytes(pFile, bytes.data(), entry.size);
    char extra = 0;
    const bool longer = PHYSFS_readBytes(pFile, &extra, 1) > 0;
    PHYSFS_close(pFile);

    if (read != PHYSFS_sint64(entry.size) || longer)
    {
        errorMessage = entry.source + " in the archive is not the size its directory gives";
        return false;
    }

    return true;
}

// An input opened for reading its files: a folder, or a ZIP mounted in PhysicsFS (initialised here when the caller
// has not, as the updater's extraction does) for as long as it lives.
class InstallInput
{
public:
    ~InstallInput()
    {
        if (!m_archive.empty())
        {
            PHYSFS_unmount(m_archive.c_str());
        }

        if (m_initializedHere)
        {
            PHYSFS_deinit();
        }
    }

    bool open(const std::filesystem::path &source, std::string &errorMessage)
    {
        std::error_code error;
        m_zip = lowerText(source.extension().string()) == ".zip";

        if (!m_zip)
        {
            if (!std::filesystem::is_directory(source, error))
            {
                errorMessage = pathText(source) + " is neither a mod folder nor a .zip";
                return false;
            }

            return listFolder(source, m_entries, errorMessage);
        }

        if (!std::filesystem::is_regular_file(source, error) || !listZip(source, m_entries, errorMessage))
        {
            errorMessage = errorMessage.empty() ? "cannot read the archive " + pathText(source) : errorMessage;
            return false;
        }

        m_initializedHere = PHYSFS_isInit() == 0;

        if (m_initializedHere && PHYSFS_init(nullptr) == 0)
        {
            m_initializedHere = false;
            errorMessage = std::string("PhysicsFS: ") + PHYSFS_getErrorByCode(PHYSFS_getLastErrorCode());
            return false;
        }

        // A mount point of its own, after the game's search path: nothing of the game's is shadowed.
        static uint32_t mountCount = 0;
        m_mountPoint = "/.content_mod_install_" + std::to_string(++mountCount);
        const std::string archive = pathText(std::filesystem::absolute(source, error));

        if (PHYSFS_mount(archive.c_str(), m_mountPoint.c_str(), 1) == 0)
        {
            errorMessage = "cannot open the archive: " + std::string(PHYSFS_getErrorByCode(PHYSFS_getLastErrorCode()));
            return false;
        }

        m_archive = archive;
        return true;
    }

    const std::vector<InstallEntry> &entries() const
    {
        return m_entries;
    }

    bool isArchive() const
    {
        return m_zip;
    }

    void setEntries(std::vector<InstallEntry> entries)
    {
        m_entries = std::move(entries);
    }

    bool read(const InstallEntry &entry, std::string &bytes, std::string &errorMessage) const
    {
        if (m_zip)
        {
            return readZipEntry(m_mountPoint, entry, bytes, errorMessage);
        }

        std::optional<std::string> text = readFileText(entry.source);

        if (!text || text->size() != entry.size)
        {
            errorMessage = "cannot read " + entry.path;
            return false;
        }

        bytes = std::move(*text);
        return true;
    }

private:
    bool m_zip = false;
    bool m_initializedHere = false;
    std::string m_mountPoint;
    std::string m_archive;
    std::vector<InstallEntry> m_entries;
};

// A staging folder that is removed when it goes out of scope, unless it was published (its path cleared); the
// staging folder goes too when nothing is left in it.
struct ScratchFolder
{
    std::filesystem::path path;

    ~ScratchFolder()
    {
        std::error_code error;

        if (!path.empty())
        {
            std::filesystem::remove_all(path, error);

            if (std::filesystem::is_empty(path.parent_path(), error) && !error)
            {
                std::filesystem::remove(path.parent_path(), error);
            }
        }
    }
};

// A free name <staging>/<id>-<n>, other than `taken` (a name chosen for a folder that has not moved there yet).
std::filesystem::path freeStagingFolder(
    const std::filesystem::path &modsRoot,
    const std::string &id,
    const std::filesystem::path &taken = {})
{
    std::error_code error;

    for (uint32_t number = 1;; ++number)
    {
        const std::filesystem::path folder = modsRoot / ContentModStagingFolder / (id + "-" + std::to_string(number));

        if (folder != taken && !std::filesystem::exists(std::filesystem::symlink_status(folder, error)))
        {
            return folder;
        }
    }
}

// Removes the staging folder when nothing is left in it.
void tidyStaging(const std::filesystem::path &modsRoot)
{
    std::error_code error;
    const std::filesystem::path staging = modsRoot / ContentModStagingFolder;

    if (std::filesystem::is_directory(staging, error) && std::filesystem::is_empty(staging, error))
    {
        std::filesystem::remove(staging, error);
    }
}

std::string scalarOf(const std::string &yamlText, const char *pKey)
{
    try
    {
        const YAML::Node root = YAML::Load(yamlText);
        return root.IsMap() && root[pKey] && root[pKey].IsScalar() ? root[pKey].Scalar() : std::string();
    }
    catch (const std::exception &)
    {
        return {};
    }
}

bool pathExists(const std::filesystem::path &path)
{
    std::error_code error;
    return std::filesystem::exists(std::filesystem::symlink_status(path, error));
}

// The version mod.yml of a folder gives, or empty.
std::string folderVersion(const std::filesystem::path &folder)
{
    return scalarOf(readFileText(folder / NamedModManifestFileName).value_or(""), "version");
}

// Whether enabled.yml lists the mod; false when it is missing or does not read.
bool listedAsEnabled(const std::filesystem::path &modsRoot, const std::string &id)
{
    const std::optional<std::string> text = readFileText(modsRoot / EnabledModListFileName);
    std::string error;
    const std::optional<std::vector<std::string>> ids = text ? parseEnabledModList(*text, error) : std::nullopt;
    return ids && std::find(ids->begin(), ids->end(), id) != ids->end();
}

// Moves a folder by a rename; false with the reason.
bool moveFolder(const std::filesystem::path &from, const std::filesystem::path &to, std::string &problem)
{
    std::error_code error;
    std::filesystem::create_directories(to.parent_path(), error);
    std::filesystem::rename(from, to, error);

    if (error)
    {
        problem = "cannot move " + pathText(from) + " to " + pathText(to) + ": " + error.message();
        return false;
    }

    return true;
}

// What a publication is about to do, written before its first rename (ContentModJournalSuffix). Folder names are
// those inside the staging folder.
struct PublicationJournal
{
    // "install", "rollback" or "remove".
    std::string operation;
    std::string id;
    // install: the staged new folder; rollback: where the installed folder waits while the earlier one moves in.
    std::string moved;
    // The older .previous folder moved out to be deleted; empty when there was none.
    std::string discard;
    // Where `discard` is kept instead, <archive>/<id>/<archive>; empty: it is deleted.
    std::string archive;
    // install: `moved` came from <archive>/<id>/<origin> (a restore) and goes back there when the step is undone.
    std::string origin;
    // install: an installed folder moves to .previous.
    bool replaced = false;
    // remove: enabled.yml as it was before the removal, and whether it listed the mod.
    std::vector<std::string> enabled;
    bool wasEnabled = false;
};

bool isArchiveName(const std::string &name)
{
    const size_t dash = name.rfind('-');

    if (dash == std::string::npos || dash == 0 || name.size() - dash - 1 != ContentModArchiveFingerprintDigits)
    {
        return false;
    }

    const bool versionCharacters = std::all_of(name.begin(), name.begin() + ptrdiff_t(dash),
        [](char character)
        {
            return std::isalnum(static_cast<unsigned char>(character)) != 0 || character == '.' || character == '+'
                || character == '_';
        });
    const bool hexDigits = std::all_of(name.begin() + ptrdiff_t(dash) + 1, name.end(),
        [](char character)
        { return (character >= '0' && character <= '9') || (character >= 'a' && character <= 'f'); });
    return versionCharacters && hexDigits && name.front() != '.' && name.find("..") == std::string::npos;
}

std::filesystem::path archivePath(const std::filesystem::path &modsRoot, const std::string &id, const std::string &name)
{
    return modsRoot / ContentModArchiveFolder / id / name;
}

// Removes <archive>/<id> and the archive folder when nothing is left in them.
void tidyArchive(const std::filesystem::path &modsRoot, const std::string &id)
{
    std::error_code error;
    const std::filesystem::path archive = modsRoot / ContentModArchiveFolder;

    for (const std::filesystem::path &folder : {archive / id, archive})
    {
        if (std::filesystem::is_directory(folder, error) && std::filesystem::is_empty(folder, error))
        {
            std::filesystem::remove(folder, error);
        }
    }
}

// The older .previous folder a publication moved out into the staging folder: kept in the archive under `name`, or
// deleted when name is empty or the archive holds the same files under that name already. An archived folder of that
// name with other files (damaged or edited; the name was given for the folder that comes now) is replaced. False with
// the reason when it could not be moved into the archive: it stays where it is, and so does the journal, for the next
// start to try again.
bool finishDiscard(const std::filesystem::path &modsRoot, const std::string &id, const std::filesystem::path &discard,
    const std::string &name, std::string &problem)
{
    std::error_code error;
    const std::filesystem::path archived = archivePath(modsRoot, id, name);

    if (name.empty() || (pathExists(archived) && sameContentModFolderFiles(discard, archived)))
    {
        std::filesystem::remove_all(discard, error);
        return true;
    }

    if (pathExists(archived))
    {
        // Out whole first, so that the archive never holds half a folder under the name.
        const std::filesystem::path aside = freeStagingFolder(modsRoot, id, discard);

        if (!moveFolder(archived, aside, problem))
        {
            return false;
        }

        std::cerr << "Mods: the archived " << id << " " << name << " had other files than its name stands for; the "
                     "release that left .previous replaces it\n";

        if (!moveFolder(discard, archived, problem))
        {
            std::string back;
            moveFolder(aside, archived, back);
            return false;
        }

        std::filesystem::remove_all(aside, error);
        return true;
    }

    return moveFolder(discard, archived, problem);
}

std::filesystem::path journalPath(const std::filesystem::path &modsRoot, const std::string &id)
{
    return modsRoot / ContentModStagingFolder / (id + ContentModJournalSuffix);
}

bool writeJournal(const std::filesystem::path &modsRoot, const PublicationJournal &journal, std::string &errorMessage)
{
    std::error_code error;
    std::filesystem::create_directories(modsRoot / ContentModStagingFolder, error);
    std::string text = "# A mod's publication that has not finished; the game finishes or undoes it at its "
                             "next start.\nformat: 1\noperation: "
        + journal.operation + "\nid: " + journal.id + "\nmoved: \"" + journal.moved + "\"\ndiscard: \""
        + journal.discard + "\"\narchive: \"" + journal.archive + "\"\norigin: \"" + journal.origin
        + "\"\nreplaced: " + (journal.replaced ? "true" : "false") + "\nwasEnabled: "
        + (journal.wasEnabled ? "true" : "false") + "\nenabled: [";

    for (size_t index = 0; index < journal.enabled.size(); ++index)
    {
        text += (index == 0 ? "" : ", ") + journal.enabled[index];
    }

    return writeTextAtomically(journalPath(modsRoot, journal.id), text + "]\n", errorMessage);
}

std::optional<PublicationJournal> readJournal(const std::filesystem::path &path)
{
    const std::optional<std::string> text = readFileText(path);

    if (!text)
    {
        return std::nullopt;
    }

    try
    {
        const YAML::Node root = YAML::Load(*text);
        PublicationJournal journal;

        if (!root.IsMap() || root["format"].as<int>(0) != 1)
        {
            return std::nullopt;
        }

        journal.operation = root["operation"].as<std::string>("");
        journal.id = root["id"].as<std::string>("");
        journal.moved = root["moved"].as<std::string>("");
        journal.discard = root["discard"].as<std::string>("");
        journal.archive = root["archive"].as<std::string>("");
        journal.origin = root["origin"].as<std::string>("");
        journal.replaced = root["replaced"].as<bool>(false);
        journal.wasEnabled = root["wasEnabled"].as<bool>(false);

        // Journals from before the removal kept the enabled list have none.
        if (const YAML::Node enabled = root["enabled"]; enabled && enabled.IsSequence())
        {
            for (const YAML::Node &id : enabled)
            {
                if (!id.IsScalar() || !isValidNamedModId(id.Scalar()))
                {
                    return std::nullopt;
                }

                journal.enabled.push_back(id.Scalar());
            }
        }

        const auto plainName = [](const std::string &name)
        { return name.empty() || (isContainedModPath(name) && name.find('/') == std::string::npos); };
        const auto archiveName = [](const std::string &name) { return name.empty() || isArchiveName(name); };

        if (!isValidNamedModId(journal.id) || !plainName(journal.moved) || !plainName(journal.discard)
            || !archiveName(journal.archive) || !archiveName(journal.origin)
            || (journal.operation != "install" && journal.operation != "rollback" && journal.operation != "remove"))
        {
            return std::nullopt;
        }

        return journal;
    }
    catch (const std::exception &)
    {
        return std::nullopt;
    }
}

void removeJournal(const std::filesystem::path &modsRoot, const std::string &id)
{
    std::error_code error;
    std::filesystem::remove(journalPath(modsRoot, id), error);
}

// Finishes or undoes one publication from its journal (recoverContentModPublications).
ContentModRecovery recoverPublication(const std::filesystem::path &modsRoot, const PublicationJournal &journal)
{
    const std::filesystem::path target = modsRoot / journal.id;
    const std::filesystem::path previous = modsRoot / ContentModPreviousFolder / journal.id;
    const std::filesystem::path staging = modsRoot / ContentModStagingFolder;
    const std::filesystem::path moved = journal.moved.empty() ? std::filesystem::path() : staging / journal.moved;
    const std::filesystem::path discard =
        journal.discard.empty() ? std::filesystem::path() : staging / journal.discard;
    ContentModRecovery recovery;
    recovery.id = journal.id;
    recovery.operation = journal.operation;
    recovery.recovered = true;
    std::string problem;
    const auto failed = [&recovery](const std::string &reason)
    {
        recovery.recovered = false;
        recovery.message = reason;
    };

    if (journal.operation == "install")
    {
        bool finished = false;

        if (!pathExists(target) && journal.replaced)
        {
            // The installed folder went to .previous and the new one never came in: the installed one goes back.
            if (pathExists(previous) && moveFolder(previous, target, problem))
            {
                recovery.message = "the update did not finish; the installed version is back";
            }
            else if (!moved.empty() && pathExists(moved) && moveFolder(moved, target, problem))
            {
                recovery.message = "the update did not finish; the staged version was put in place";
            }
            else
            {
                failed("the update did not finish, and neither the installed nor the new folder could be put back ("
                    + (problem.empty() ? std::string("both are gone") : problem) + ")");
            }
        }
        else if (!moved.empty() && pathExists(moved))
        {
            // The new folder never came in: the installed folder (or none) stays.
            recovery.message = pathExists(target) ? "the install did not finish; the installed version stays"
                                                  : "the install did not finish; the mod is not installed";
        }
        else
        {
            recovery.message = "the install had finished";
            finished = true;
        }

        // An older previous folder that went out to be deleted comes back where the update was undone.
        if (recovery.recovered && !finished && !discard.empty() && pathExists(discard) && !pathExists(previous)
            && !moveFolder(discard, previous, problem))
        {
            recovery.message += "; the version kept for a rollback is lost (" + problem + ")";
        }
    }
    else if (journal.operation == "rollback")
    {
        const bool movedThere = !moved.empty() && pathExists(moved);

        if (movedThere && !pathExists(target))
        {
            // The installed folder went aside and the earlier one never came in: it comes back.
            if (moveFolder(moved, target, problem))
            {
                recovery.message = "the rollback did not finish; the installed version is back";
            }
            else
            {
                failed("the rollback did not finish, and the installed folder waits in " + pathText(moved) + " ("
                    + problem + ")");
            }
        }
        else if (movedThere && !pathExists(previous))
        {
            // The earlier folder is in; the one it replaced becomes the previous one.
            if (moveFolder(moved, previous, problem))
            {
                recovery.message = "the rollback is finished";
            }
            else
            {
                failed("the rollback is in place, but the version it replaced waits in " + pathText(moved) + " ("
                    + problem + ")");
            }
        }
        else if (movedThere)
        {
            failed("the rollback did not finish, and a folder waits in " + pathText(moved));
        }
        else
        {
            recovery.message = "the rollback had finished or not begun";
        }
    }
    else if (pathExists(target))
    {
        // The installed folder never moved: the removal is undone, the older kept folder and the list as they were.
        recovery.message = "the removal did not finish; the mod stays installed";

        if (!discard.empty() && pathExists(discard) && !pathExists(previous) && !moveFolder(discard, previous, problem))
        {
            failed("the removal did not finish, and the version kept for a rollback waits in " + pathText(discard)
                + " (" + problem + ")");
        }
        else if (journal.wasEnabled && !listedAsEnabled(modsRoot, journal.id)
                 && !writeTextAtomically(modsRoot / EnabledModListFileName, formatEnabledModList(journal.enabled),
                     problem))
        {
            failed("the removal did not finish, and enabled.yml could not be put back (" + problem + ")");
        }
    }
    else if (pathExists(previous))
    {
        // The installed folder is in .previous: the removal is finished, the mod off.
        recovery.message = "the removal had finished";

        if (!setNamedModEnabled(modsRoot, journal.id, false, problem))
        {
            failed("the removal had finished, but enabled.yml could not be changed (" + problem + ")");
        }
    }
    else
    {
        failed("the removal did not finish, and the mod's folder is neither installed nor in "
            + pathText(modsRoot / ContentModPreviousFolder));
    }

    if (recovery.recovered)
    {
        std::error_code error;

        // A restored release that did not come in goes back to the archive; a staged install is deleted.
        if (!moved.empty() && pathExists(moved))
        {
            if (journal.origin.empty())
            {
                std::filesystem::remove_all(moved, error);
            }
            else if (!moveFolder(moved, archivePath(modsRoot, journal.id, journal.origin), problem))
            {
                failed("the archived release waits in " + pathText(moved) + " (" + problem + ")");
            }
        }

        // The older kept version that went out: into the archive when the journal names a place there.
        if (!discard.empty() && pathExists(discard) && !finishDiscard(modsRoot, journal.id, discard, journal.archive,
                problem))
        {
            failed("the release kept for older saves waits in " + pathText(discard) + " (" + problem + ")");
        }
    }

    if (recovery.recovered)
    {
        removeJournal(modsRoot, journal.id);
        tidyStaging(modsRoot);
    }

    recovery.version = pathExists(target) ? folderVersion(target) : std::string();
    return recovery;
}

// Recovers the journal of one id, if there is one; false with the reason when its folders could not be put back.
bool recoverBefore(const std::filesystem::path &modsRoot, const std::string &id, std::string &errorMessage)
{
    const std::filesystem::path path = journalPath(modsRoot, id);

    if (!pathExists(path))
    {
        return true;
    }

    const std::optional<PublicationJournal> journal = readJournal(path);

    if (!journal || journal->id != id)
    {
        errorMessage = "an earlier change of " + id + " left " + pathText(path) + ", which does not read";
        return false;
    }

    const ContentModRecovery recovery = recoverPublication(modsRoot, *journal);

    if (!recovery.recovered)
    {
        errorMessage = "an earlier change of " + id + " did not finish: " + recovery.message;
        return false;
    }

    return true;
}

// The archive name hooks.archiveName gives the older .previous folder; false with the reason when the hook refuses the
// publication or gives no archive name.
bool keptName(const ContentModPublishHooks &hooks, const std::string &id, const std::filesystem::path &folder,
    std::string &name, std::string &errorMessage)
{
    name.clear();

    if (hooks.archiveName && !hooks.archiveName(id, folder, name, errorMessage))
    {
        return false;
    }

    if (!name.empty() && !isArchiveName(name))
    {
        errorMessage = "'" + name + "' is no name to keep " + pathText(folder) + " under in the archive";
        return false;
    }

    return true;
}

enum class PublishOutcome
{
    Published,
    Failed,
    Stopped,
};

// The renames of an install (its step 6), shared with a restore from the archive. Under a journal: `source` moves to
// `staged` when it is elsewhere (a restore: the archived release, `origin` its archive name), the older .previous
// folder out, <mods>/<id> to .previous, `staged` in, then the older folder into the archive (hooks.archiveName) or
// deleted. A failure puts back what had moved; Stopped (tests) leaves everything as it is.
PublishOutcome publishFolder(const std::filesystem::path &modsRoot, const std::string &id,
    const std::filesystem::path &source, const std::filesystem::path &staged, const std::string &origin,
    const ContentModPublishHooks &hooks, ContentModPublishStop stop, std::string &errorMessage)
{
    const std::filesystem::path target = modsRoot / id;
    const std::filesystem::path previous = modsRoot / ContentModPreviousFolder / id;
    PublicationJournal journal;
    journal.operation = "install";
    journal.id = id;
    journal.moved = pathText(staged.filename());
    journal.origin = origin;
    journal.replaced = pathExists(target);
    std::filesystem::path discard;

    if (journal.replaced && pathExists(previous))
    {
        discard = freeStagingFolder(modsRoot, id, staged);
        journal.discard = pathText(discard.filename());

        if (!keptName(hooks, id, previous, journal.archive, errorMessage))
        {
            return PublishOutcome::Failed;
        }
    }

    if (!writeJournal(modsRoot, journal, errorMessage))
    {
        return PublishOutcome::Failed;
    }

    std::string problem;
    // A failure before the new folder is in: the archived release goes back, the journal goes.
    const auto undo = [&]()
    {
        if (source != staged && pathExists(staged) && !moveFolder(staged, source, problem))
        {
            errorMessage += "; the archived release waits in " + pathText(staged) + " until the game's next start "
                "puts it back";
            return PublishOutcome::Failed;
        }

        removeJournal(modsRoot, id);
        tidyStaging(modsRoot);
        return PublishOutcome::Failed;
    };

    if (source != staged && !moveFolder(source, staged, problem))
    {
        errorMessage = "cannot take " + id + " out of the archive: " + problem;
        removeJournal(modsRoot, id);
        tidyStaging(modsRoot);
        return PublishOutcome::Failed;
    }

    if (stop == ContentModPublishStop::Journal)
    {
        return PublishOutcome::Stopped;
    }

    // The older previous folder goes whole into the staging folder before it is deleted or archived, so that no
    // half-deleted folder is ever left to roll back to.
    if (!discard.empty() && !moveFolder(previous, discard, problem))
    {
        errorMessage = "cannot move the older kept version of " + id + " out: " + problem;
        return undo();
    }

    if (stop == ContentModPublishStop::OlderPreviousAside)
    {
        return PublishOutcome::Stopped;
    }

    if (journal.replaced && !moveFolder(target, previous, problem))
    {
        errorMessage = "cannot move the installed " + id + " aside: " + problem;

        if (!discard.empty() && !moveFolder(discard, previous, problem))
        {
            // The journal stays: the next start keeps or deletes the older folder.
            return PublishOutcome::Failed;
        }

        return undo();
    }

    if (stop == ContentModPublishStop::InstalledAside)
    {
        return PublishOutcome::Stopped;
    }

    if (!moveFolder(staged, target, problem))
    {
        errorMessage = "cannot move the new " + id + " into place: " + problem;

        if (journal.replaced && !moveFolder(previous, target, problem))
        {
            // The journal stays: the next start (or install) puts the installed folder back.
            errorMessage += "; the installed " + id + " could not be moved back either (" + problem
                + "): it waits in " + pathText(previous) + " until the game's next start puts it back";
            return PublishOutcome::Failed;
        }

        if (!discard.empty())
        {
            moveFolder(discard, previous, problem);
        }

        return undo();
    }

    if (stop == ContentModPublishStop::ReplacementIn)
    {
        return PublishOutcome::Stopped;
    }

    if (!discard.empty() && !finishDiscard(modsRoot, id, discard, journal.archive, problem))
    {
        // Published; the journal stays, and the next start moves the older release into the archive.
        std::cerr << "Mods: " << id << " is installed, but the release kept for older saves waits in "
                  << pathText(discard) << ": " << problem << '\n';
        return PublishOutcome::Published;
    }

    removeJournal(modsRoot, id);
    tidyStaging(modsRoot);
    return PublishOutcome::Published;
}
}

bool isContentModAddOnListingFile(const std::string &path)
{
    constexpr size_t NameLimit = 64;

    if (path == "listing.yml")
    {
        return true;
    }

    const std::string_view folder = "listing/";
    const std::string_view extension = ".png";

    if (!path.starts_with(folder) || !path.ends_with(extension)
        || path.size() <= folder.size() + extension.size()
        || path.size() > folder.size() + NameLimit + extension.size())
    {
        return false;
    }

    const std::string name = path.substr(folder.size(), path.size() - folder.size() - extension.size());
    return std::all_of(name.begin(), name.end(),
        [](char character)
        {
            return (character >= 'a' && character <= 'z') || (character >= '0' && character <= '9')
                || character == '-' || character == '_';
        });
}

std::string contentModFolderFileProblem(const std::filesystem::path &modRoot)
{
    std::vector<InstallEntry> entries;
    std::string errorMessage;

    if (!listFolder(modRoot, entries, errorMessage))
    {
        return errorMessage;
    }

    return checkEntries(entries, true, errorMessage) ? std::string() : errorMessage;
}

bool isValidNamedModId(const std::string &id)
{
    return !id.empty() && id != "engine" && id != "worlds"
        && std::all_of(id.begin(), id.end(),
            [](char character)
            {
                return (character >= 'a' && character <= 'z') || (character >= '0' && character <= '9')
                    || character == '_';
            });
}

std::optional<std::vector<std::string>> parseEnabledModList(const std::string &yamlText, std::string &errorMessage)
{
    errorMessage.clear();
    std::vector<std::string> ids;

    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        // An empty file enables nothing.
        if (!root || root.IsNull())
        {
            return ids;
        }

        if (!root.IsMap() || !root["format"] || root["format"].as<int>(0) != 1)
        {
            errorMessage = "enabled.yml needs format: 1";
            return std::nullopt;
        }

        const YAML::Node enabled = root["enabled"];

        if (enabled && !enabled.IsSequence() && !enabled.IsNull())
        {
            errorMessage = "enabled.yml's 'enabled' must be a list of mod ids";
            return std::nullopt;
        }

        for (const YAML::Node &idNode : enabled)
        {
            if (!idNode.IsScalar() || !isValidNamedModId(idNode.Scalar()))
            {
                errorMessage = "enabled.yml lists '" + (idNode.IsScalar() ? idNode.Scalar() : std::string("?"))
                    + "', which is no mod id";
                return std::nullopt;
            }

            if (std::find(ids.begin(), ids.end(), idNode.Scalar()) == ids.end())
            {
                ids.push_back(idNode.Scalar());
            }
        }
    }
    catch (const std::exception &exception)
    {
        errorMessage = std::string("enabled.yml: ") + exception.what();
        return std::nullopt;
    }

    return ids;
}

std::string formatEnabledModList(const std::vector<std::string> &ids)
{
    std::string text = "# The named mods that are on, in the order they mount: a later one in front "
                       "(docs/NAMED_MODS.md).\nformat: 1\nenabled: [";

    for (size_t index = 0; index < ids.size(); ++index)
    {
        text += (index == 0 ? "" : ", ") + ids[index];
    }

    return text + "]\n";
}

bool setNamedModEnabled(
    const std::filesystem::path &modsRoot,
    const std::string &id,
    bool enabled,
    std::string &errorMessage)
{
    errorMessage.clear();
    const std::filesystem::path enabledPath = modsRoot / EnabledModListFileName;
    std::vector<std::string> ids;
    std::error_code error;

    if (std::filesystem::exists(enabledPath, error))
    {
        const std::optional<std::string> text = readFileText(enabledPath);
        std::optional<std::vector<std::string>> listed = text ? parseEnabledModList(*text, errorMessage)
                                                              : std::nullopt;

        if (!listed)
        {
            errorMessage = pathText(enabledPath) + " is not changed: "
                + (text ? errorMessage : std::string("it cannot be read"));
            return false;
        }

        ids = std::move(*listed);
    }

    const bool listed = std::find(ids.begin(), ids.end(), id) != ids.end();

    if (enabled)
    {
        if (!isValidNamedModId(id)
            || !std::filesystem::is_regular_file(modsRoot / id / NamedModManifestFileName, error))
        {
            errorMessage = "no mod " + id + " is installed in " + pathText(modsRoot);
            return false;
        }

        if (listed)
        {
            return true;
        }

        ids.push_back(id);
    }
    else
    {
        if (!listed)
        {
            return true;
        }

        std::erase(ids, id);
    }

    std::filesystem::create_directories(modsRoot, error);
    return writeTextAtomically(enabledPath, formatEnabledModList(ids), errorMessage);
}

bool setEnabledModList(
    const std::filesystem::path &modsRoot,
    const std::vector<std::string> &ids,
    std::string &errorMessage)
{
    std::error_code error;

    for (const std::string &id : ids)
    {
        if (!isValidNamedModId(id)
            || !std::filesystem::is_regular_file(modsRoot / id / NamedModManifestFileName, error))
        {
            errorMessage = "no mod " + id + " is installed in " + pathText(modsRoot);
            return false;
        }
    }

    std::filesystem::create_directories(modsRoot, error);
    return writeTextAtomically(modsRoot / EnabledModListFileName, formatEnabledModList(ids), errorMessage);
}

std::optional<ContentModManifest> readContentModFolder(
    const std::filesystem::path &modRoot,
    const std::string &manifestText,
    const std::string &folderName,
    std::string &errorMessage)
{
    std::optional<ContentModManifest> manifest = parseContentModManifest(manifestText, folderName, errorMessage);

    if (!manifest)
    {
        return std::nullopt;
    }

    std::error_code error;

    for (const char *pReplacementFolder : {"engine", "worlds"})
    {
        if (std::filesystem::exists(std::filesystem::symlink_status(modRoot / pReplacementFolder, error)))
        {
            errorMessage = std::string("it holds the folder ") + pReplacementFolder + "/: a format 2 mod replaces "
                "no game file (that layout is format 1's)";
            return std::nullopt;
        }
    }

    // A folder copied in by hand is held to the installer's rules: file types, links, case, counts and sizes.
    const std::string fileProblem = contentModFolderFileProblem(modRoot);

    if (!fileProblem.empty())
    {
        errorMessage = fileProblem;
        return std::nullopt;
    }

    for (ContentModTableEntry &table : manifest->tables)
    {
        std::optional<std::string> text = readContentModFile(modRoot, table.path, errorMessage);

        if (!text)
        {
            return std::nullopt;
        }

        table.text = std::move(*text);
    }

    // A new map: its geometry, and the files beside it that the game reads for it (contentModMapCompanionSuffixes),
    // those the folder holds. The game reads them only through the map's row (MapStatsEntry::contentOwner).
    for (ContentModMapEntry &map : manifest->maps)
    {
        if (map.kind != ContentModMapKindNew)
        {
            std::optional<std::string> operations = readContentModFile(modRoot, map.operationsPath, errorMessage);

            if (!operations)
            {
                return std::nullopt;
            }

            map.operationsText = std::move(*operations);
            continue;
        }

        if (!containedContentModFile(modRoot, contentModMapFilePath(map.file), errorMessage))
        {
            return std::nullopt;
        }

        map.files = {contentModMapFilePath(map.file)};
        const std::string stem = map.file.substr(0, map.file.size() - 4);

        for (const std::string_view suffix : ContentModMapCompanionSuffixes)
        {
            const std::string path = contentModMapFilePath(stem + std::string(suffix));
            std::error_code statusError;

            if (!std::filesystem::exists(std::filesystem::symlink_status(modRoot / path, statusError)))
            {
                continue;
            }

            if (!containedContentModFile(modRoot, path, errorMessage))
            {
                return std::nullopt;
            }

            map.files.push_back(path);
        }
    }

    // Every file the manifest declares, enumerated as the game mounts them (NamedModCatalog::privateRoots): scripts
    // and binding files too, so that no install publishes a mod whose mounting would put the selection aside.
    for (const std::string &file : declaredContentModFiles(*manifest))
    {
        if (!containedContentModFile(modRoot, file, errorMessage))
        {
            return std::nullopt;
        }
    }

    // Its translations, by path: languages/<language>/text/mod.po, each a real file inside the folder.
    const std::filesystem::path languagesRoot = modRoot / "languages";

    if (std::filesystem::exists(std::filesystem::symlink_status(languagesRoot, error)))
    {
        if (std::filesystem::is_symlink(std::filesystem::symlink_status(languagesRoot, error))
            || !std::filesystem::is_directory(languagesRoot, error))
        {
            errorMessage = "its languages folder is a link or no folder";
            return std::nullopt;
        }

        for (std::filesystem::directory_iterator entry(languagesRoot, error), end; !error && entry != end;
             entry.increment(error))
        {
            const std::string path = contentModTranslationPath(pathText(entry->path().filename()));
            std::error_code fileError;

            if (!contentModTranslationLanguage(path)
                || !std::filesystem::exists(std::filesystem::symlink_status(modRoot / path, fileError)))
            {
                continue;
            }

            // The catalogue is read when its language is the active one; here it only has to be a file of the mod.
            if (!readContentModFile(modRoot, path, errorMessage))
            {
                return std::nullopt;
            }

            manifest->translationLanguages.push_back(*contentModTranslationLanguage(path));
        }

        std::sort(manifest->translationLanguages.begin(), manifest->translationLanguages.end());
    }

    if (!manifest->isTranslationAddOn())
    {
        return manifest;
    }

    // A translation add-on is its manifest and catalogues, and the listing the Mods page shows (never mounted): any
    // other file would be gameplay content nobody checks.
    constexpr size_t AddOnEntryLimit = 512;
    size_t entryCount = 0;

    for (std::filesystem::recursive_directory_iterator entry(modRoot, error), end; !error && entry != end;
         entry.increment(error))
    {
        const std::string path = pathText(entry->path().lexically_relative(modRoot));
        std::error_code typeError;

        if (++entryCount > AddOnEntryLimit)
        {
            errorMessage = "a translation add-on holds its manifest, its catalogues and its listing only; this folder "
                "holds more than " + std::to_string(AddOnEntryLimit) + " entries";
            return std::nullopt;
        }

        if (entry->is_symlink(typeError))
        {
            errorMessage = "its " + path + " is a link";
            return std::nullopt;
        }

        if (entry->is_directory(typeError))
        {
            continue;
        }

        if (path != NamedModManifestFileName && !contentModTranslationLanguage(path)
            && !isContentModAddOnListingFile(path))
        {
            errorMessage = "a translation add-on holds only mod.yml, languages/<language>/text/mod.po, listing.yml "
                "and listing/<name>.png; it also holds " + path;
            return std::nullopt;
        }
    }

    if (manifest->translationLanguages.empty())
    {
        errorMessage = "a translation add-on needs a catalogue at languages/<language>/text/mod.po";
        return std::nullopt;
    }

    return manifest;
}

bool installContentMod(
    const std::filesystem::path &source,
    const std::filesystem::path &modsRoot,
    ContentModInstallResult &result,
    std::string &errorMessage,
    ContentModPublishStop stop,
    const ContentModPublishHooks &hooks)
{
    ContentModStaged staged;

    if (!stageContentMod(source, modsRoot, staged, errorMessage, hooks))
    {
        result = staged.result;
        return false;
    }

    return publishStagedContentMod(modsRoot, staged, result, errorMessage, stop, hooks);
}

bool stageContentMod(
    const std::filesystem::path &source,
    const std::filesystem::path &modsRoot,
    ContentModStaged &staged,
    std::string &errorMessage,
    const ContentModPublishHooks &hooks)
{
    staged = ContentModStaged();
    ContentModInstallResult &result = staged.result;
    InstallInput input;

    if (!input.open(source, errorMessage))
    {
        return false;
    }

    // 1. Exactly one root mod.yml: at the top, or under the input's one folder.
    std::vector<std::string> names;

    for (const InstallEntry &entry : input.entries())
    {
        // A name that leaves the input is refused as such, before it can decide where the mod's root is.
        if (!isContainedModPath(entry.path))
        {
            errorMessage = entryProblem(entry.path);
            return false;
        }

        names.push_back(entry.path);
    }

    const std::optional<std::string> root = inputRoot(names);

    if (!root)
    {
        errorMessage = pathText(source.filename()) + " holds no mod.yml at its top or under its one folder";
        return false;
    }

    std::vector<InstallEntry> entries;

    for (InstallEntry entry : input.entries())
    {
        entry.path = entry.path.substr(root->size());
        entries.push_back(std::move(entry));
    }

    // 2. Every file checked before anything is written.
    if (!checkEntries(entries, !input.isArchive(), errorMessage))
    {
        return false;
    }

    input.setEntries(entries);
    const auto manifestEntry = std::find_if(entries.begin(), entries.end(),
        [](const InstallEntry &entry) { return entry.path == NamedModManifestFileName; });
    std::string manifestText;

    if (manifestEntry->size > ContentModTextFileLimit || !input.read(*manifestEntry, manifestText, errorMessage))
    {
        errorMessage = errorMessage.empty() ? "its mod.yml is larger than 8 MiB" : errorMessage;
        return false;
    }

    const std::optional<uint32_t> format = readModManifestFormat(manifestText, errorMessage);

    if (!format || (*format != 1 && *format != ContentModManifestFormat))
    {
        errorMessage = "mod.yml: " + (format ? "format " + std::to_string(*format) + " is no format this game reads"
                                             : errorMessage);
        return false;
    }

    result.format = *format;
    result.id = scalarOf(manifestText, "id");
    result.version = scalarOf(manifestText, "version");

    if (*format == ContentModManifestFormat ? !isValidContentModId(result.id) : !isValidNamedModId(result.id))
    {
        errorMessage = "mod.yml's id '" + result.id + "' is no mod id (lower case letters, digits and underscores, "
            "from a letter, at most " + std::to_string(ContentModIdMaxLength) + " characters)";
        return false;
    }

    // An earlier change of this mod that a process left half done is finished or undone first.
    if (!recoverBefore(modsRoot, result.id, errorMessage))
    {
        return false;
    }

    // 3. Copied into a staging folder of its own, removed again whatever happens before it is published.
    std::error_code error;
    ScratchFolder stage;
    stage.path = freeStagingFolder(modsRoot, result.id);

    if (!std::filesystem::create_directories(stage.path, error) || error)
    {
        errorMessage = "cannot make " + pathText(stage.path) + ": " + error.message();
        return false;
    }

    for (const InstallEntry &entry : entries)
    {
        std::string bytes;
        const std::filesystem::path target = stage.path / std::u8string(entry.path.begin(), entry.path.end());

        if (!input.read(entry, bytes, errorMessage))
        {
            return false;
        }

        std::filesystem::create_directories(target.parent_path(), error);
        std::ofstream file(target, std::ios::binary | std::ios::trunc);

        if (!file || !file.write(bytes.data(), std::streamsize(bytes.size())) || !file.flush())
        {
            errorMessage = "cannot write " + pathText(target);
            return false;
        }

        result.byteCount += bytes.size();
    }

    result.fileCount = entries.size();

    // 4. The game's own reader on the staged folder.
    if (*format == ContentModManifestFormat && !readContentModFolder(stage.path, manifestText, result.id, errorMessage))
    {
        errorMessage = "the game does not read it: " + errorMessage;
        return false;
    }

    // 5. The game's own last check (a restore: the release a save names).
    if (hooks.checkStaged && !hooks.checkStaged(stage.path, errorMessage))
    {
        return false;
    }

    staged.folder = stage.path;
    stage.path.clear();
    return true;
}

bool publishStagedContentMod(
    const std::filesystem::path &modsRoot,
    const ContentModStaged &staged,
    ContentModInstallResult &result,
    std::string &errorMessage,
    ContentModPublishStop stop,
    const ContentModPublishHooks &hooks)
{
    result = staged.result;

    if (!isValidNamedModId(result.id) || staged.folder.empty()
        || staged.folder.parent_path() != modsRoot / ContentModStagingFolder)
    {
        errorMessage = "no staged mod to publish";
        return false;
    }

    // Deleted whatever happens before it is published.
    ScratchFolder stage;
    stage.path = staged.folder;

    if (!recoverBefore(modsRoot, result.id, errorMessage))
    {
        return false;
    }

    // 6. Published by renames under a journal; the installed folder is kept in .previous for a rollback.
    const std::filesystem::path target = modsRoot / result.id;
    result.folder = target;
    result.updated = pathExists(target);
    result.enabled = listedAsEnabled(modsRoot, result.id);
    result.previousVersion = result.updated ? folderVersion(target) : std::string();
    const PublishOutcome outcome =
        publishFolder(modsRoot, result.id, stage.path, stage.path, {}, hooks, stop, errorMessage);

    if (outcome != PublishOutcome::Failed)
    {
        // Published, or stopped for the tests of an interrupted process: the staged folder stays as it is.
        stage.path.clear();
    }

    if (outcome == PublishOutcome::Stopped)
    {
        errorMessage = "stopped as if the process had ended";
    }

    return outcome == PublishOutcome::Published;
}

void discardStagedContentMod(const std::filesystem::path &modsRoot, const ContentModStaged &staged)
{
    if (!staged.folder.empty() && staged.folder.parent_path() == modsRoot / ContentModStagingFolder)
    {
        ScratchFolder stage;
        stage.path = staged.folder;
    }
}

bool sameContentModFolderFiles(const std::filesystem::path &left, const std::filesystem::path &right)
{
    // Every file by its path inside the folder with its size; false at the first link or other entry.
    const auto list = [](const std::filesystem::path &folder, std::map<std::string, uintmax_t> &files)
    {
        std::error_code error;

        for (std::filesystem::recursive_directory_iterator entry(folder, error), end; entry != end;
             entry.increment(error))
        {
            if (error)
            {
                return false;
            }

            std::error_code typeError;

            if (entry->is_symlink(typeError) || (!entry->is_directory(typeError) && !entry->is_regular_file(typeError)))
            {
                return false;
            }

            if (entry->is_regular_file(typeError))
            {
                const uintmax_t size = entry->file_size(typeError);

                if (typeError)
                {
                    return false;
                }

                files[pathText(entry->path().lexically_relative(folder))] = size;
            }
        }

        return !error;
    };
    std::map<std::string, uintmax_t> leftFiles;
    std::map<std::string, uintmax_t> rightFiles;

    if (!list(left, leftFiles) || !list(right, rightFiles) || leftFiles != rightFiles)
    {
        return false;
    }

    constexpr size_t ChunkSize = 1u << 16;
    std::vector<char> leftChunk(ChunkSize);
    std::vector<char> rightChunk(ChunkSize);

    for (const auto &[path, size] : leftFiles)
    {
        const std::filesystem::path relative = std::filesystem::u8path(path);
        std::ifstream leftFile(left / relative, std::ios::binary);
        std::ifstream rightFile(right / relative, std::ios::binary);

        for (uintmax_t done = 0; done < size;)
        {
            const std::streamsize count = std::streamsize(std::min<uintmax_t>(ChunkSize, size - done));

            if (!leftFile.read(leftChunk.data(), count) || !rightFile.read(rightChunk.data(), count)
                || !std::equal(leftChunk.begin(), leftChunk.begin() + count, rightChunk.begin()))
            {
                return false;
            }

            done += uintmax_t(count);
        }
    }

    return true;
}

std::vector<ContentModRecovery> recoverContentModPublications(const std::filesystem::path &modsRoot)
{
    std::vector<ContentModRecovery> recoveries;
    std::vector<std::filesystem::path> journals;
    std::error_code error;

    for (std::filesystem::directory_iterator entry(modsRoot / ContentModStagingFolder, error), end;
         !error && entry != end; entry.increment(error))
    {
        std::error_code typeError;

        if (pathText(entry->path().filename()).ends_with(ContentModJournalSuffix) && entry->is_regular_file(typeError))
        {
            journals.push_back(entry->path());
        }
    }

    std::sort(journals.begin(), journals.end());

    for (const std::filesystem::path &path : journals)
    {
        const std::optional<PublicationJournal> journal = readJournal(path);

        if (!journal)
        {
            ContentModRecovery recovery;
            std::string name = pathText(path.filename());
            recovery.id = name.substr(0, name.size() - std::string_view(ContentModJournalSuffix).size());
            recovery.message = pathText(path) + " does not read: the mods folder needs a look by hand";
            recoveries.push_back(std::move(recovery));
            continue;
        }

        recoveries.push_back(recoverPublication(modsRoot, *journal));
    }

    return recoveries;
}

bool readContentModPackageFiles(
    const std::filesystem::path &source,
    const std::vector<std::string> &paths,
    uintmax_t sizeLimit,
    std::map<std::string, std::string> &files,
    std::string &errorMessage)
{
    files.clear();
    InstallInput input;

    if (!input.open(source, errorMessage))
    {
        return false;
    }

    std::vector<std::string> names;

    for (const InstallEntry &entry : input.entries())
    {
        names.push_back(entry.path);
    }

    const std::optional<std::string> root = inputRoot(names);

    if (!root)
    {
        errorMessage = pathText(source.filename()) + " holds no mod.yml at its top or under its one folder";
        return false;
    }

    for (const InstallEntry &entry : input.entries())
    {
        if (!entry.path.starts_with(*root) || entry.size > sizeLimit)
        {
            continue;
        }

        const std::string path = entry.path.substr(root->size());

        if (std::find(paths.begin(), paths.end(), path) == paths.end() || !isContainedModPath(path))
        {
            continue;
        }

        std::string bytes;

        if (!input.read(entry, bytes, errorMessage))
        {
            return false;
        }

        files.emplace(path, std::move(bytes));
    }

    return true;
}

bool readContentModPackageIdentity(
    const std::filesystem::path &source,
    std::string &id,
    std::string &version,
    std::string &errorMessage)
{
    id.clear();
    version.clear();
    std::map<std::string, std::string> files;

    if (!readContentModPackageFiles(source, {NamedModManifestFileName}, ContentModTextFileLimit, files, errorMessage))
    {
        return false;
    }

    const std::string &manifest = files[NamedModManifestFileName];
    id = scalarOf(manifest, "id");
    version = scalarOf(manifest, "version");
    return true;
}

bool removeContentMod(const std::filesystem::path &modsRoot, const std::string &id, std::string &errorMessage,
    const ContentModPublishHooks &hooks, ContentModPublishStop stop)
{
    const std::filesystem::path target = modsRoot / id;
    const std::filesystem::path previous = modsRoot / ContentModPreviousFolder / id;
    std::error_code error;

    if (!isValidNamedModId(id) || !std::filesystem::is_directory(target, error))
    {
        errorMessage = "no mod " + id + " is installed in " + pathText(modsRoot);
        return false;
    }

    if (!recoverBefore(modsRoot, id, errorMessage))
    {
        return false;
    }

    // The journal holds the enabled list as it is, so an interrupted removal can put it back; a list that does not
    // read stops the removal before anything changes.
    PublicationJournal journal;
    journal.operation = "remove";
    journal.id = id;
    const std::filesystem::path enabledPath = modsRoot / EnabledModListFileName;

    if (pathExists(enabledPath))
    {
        const std::optional<std::string> text = readFileText(enabledPath);
        const std::optional<std::vector<std::string>> listed =
            text ? parseEnabledModList(*text, errorMessage) : std::nullopt;

        if (!listed)
        {
            errorMessage = id + " is not removed: " + pathText(enabledPath) + " "
                + (text ? "does not read: " + errorMessage : std::string("cannot be read"));
            return false;
        }

        journal.enabled = *listed;
        journal.wasEnabled = std::find(listed->begin(), listed->end(), id) != listed->end();
    }

    // The older kept version goes whole into the staging folder before it is deleted or archived.
    std::filesystem::path discard;

    if (pathExists(previous))
    {
        discard = freeStagingFolder(modsRoot, id);
        journal.discard = pathText(discard.filename());

        if (!keptName(hooks, id, previous, journal.archive, errorMessage))
        {
            return false;
        }
    }

    if (!writeJournal(modsRoot, journal, errorMessage))
    {
        return false;
    }

    const auto stopsAt = [&](ContentModPublishStop point)
    {
        errorMessage = stop == point ? "stopped as if the process had ended" : std::string();
        return stop == point;
    };
    std::string problem;
    // A failure: the folders back as they were, then the journal goes; it stays when even that fails, for the next
    // start to put right.
    const auto undo = [&](bool installedMoved)
    {
        std::string back;

        if ((installedMoved && !moveFolder(previous, target, back))
            || (!discard.empty() && pathExists(discard) && !moveFolder(discard, previous, back)))
        {
            errorMessage += "; the mod's folders could not all be put back (" + back + "): the game's next start "
                "puts them right";
            return false;
        }

        removeJournal(modsRoot, id);
        tidyStaging(modsRoot);
        return false;
    };

    if (stopsAt(ContentModPublishStop::Journal))
    {
        return false;
    }

    if (!discard.empty() && !moveFolder(previous, discard, problem))
    {
        errorMessage = "cannot move the older kept version of " + id + " out: " + problem;
        return undo(false);
    }

    if (stopsAt(ContentModPublishStop::OlderPreviousAside))
    {
        return false;
    }

    if (!moveFolder(target, previous, problem))
    {
        errorMessage = "cannot move " + id + " to " + pathText(previous) + ": " + problem;
        return undo(false);
    }

    if (stopsAt(ContentModPublishStop::InstalledAside))
    {
        return false;
    }

    // Off once its folder is gone: a mod listed in enabled.yml whose folder is gone would be named missing at every
    // start.
    if (journal.wasEnabled && !setNamedModEnabled(modsRoot, id, false, problem))
    {
        errorMessage = "cannot turn " + id + " off: " + problem;
        return undo(true);
    }

    if (stopsAt(ContentModPublishStop::EnabledListWritten))
    {
        return false;
    }

    if (!discard.empty() && !finishDiscard(modsRoot, id, discard, journal.archive, problem))
    {
        // Removed; the journal stays, and the next start moves the older release into the archive.
        std::cerr << "Mods: " << id << " is removed, but the release kept for older saves waits in "
                  << pathText(discard) << ": " << problem << '\n';
        return true;
    }

    removeJournal(modsRoot, id);
    tidyStaging(modsRoot);
    return true;
}

bool moveNamedMod(
    const std::filesystem::path &modsRoot,
    const std::string &id,
    int offset,
    std::string &errorMessage)
{
    errorMessage.clear();
    const std::filesystem::path enabledPath = modsRoot / EnabledModListFileName;
    const std::optional<std::string> text = readFileText(enabledPath);
    std::optional<std::vector<std::string>> ids = text ? parseEnabledModList(*text, errorMessage) : std::nullopt;

    if (!ids)
    {
        errorMessage = pathText(enabledPath) + " is not changed: "
            + (text ? errorMessage : std::string("it cannot be read"));
        return false;
    }

    const auto found = std::find(ids->begin(), ids->end(), id);

    if (found == ids->end())
    {
        errorMessage = id + " is not on, so it has no place in the order";
        return false;
    }

    const ptrdiff_t from = found - ids->begin();
    const ptrdiff_t to = std::clamp<ptrdiff_t>(from + offset, 0, ptrdiff_t(ids->size()) - 1);

    if (to == from)
    {
        return true;
    }

    const std::string moved = *found;
    ids->erase(found);
    ids->insert(ids->begin() + to, moved);
    return writeTextAtomically(enabledPath, formatEnabledModList(*ids), errorMessage);
}

bool rollbackContentMod(
    const std::filesystem::path &modsRoot,
    const std::string &id,
    std::string &errorMessage,
    ContentModPublishStop stop)
{
    const std::filesystem::path target = modsRoot / id;
    const std::filesystem::path previous = modsRoot / ContentModPreviousFolder / id;
    std::error_code error;

    if (!isValidNamedModId(id))
    {
        errorMessage = id + " is no mod id";
        return false;
    }

    if (!recoverBefore(modsRoot, id, errorMessage))
    {
        return false;
    }

    if (!std::filesystem::is_directory(previous, error))
    {
        errorMessage = "no earlier version of " + id + " is kept in " + pathText(modsRoot / ContentModPreviousFolder);
        return false;
    }

    std::string problem;

    // A removed mod comes back by one rename, which needs no journal.
    if (!pathExists(target))
    {
        if (!moveFolder(previous, target, problem))
        {
            errorMessage = "cannot move the earlier " + id + " back: " + problem;
            return false;
        }

        return true;
    }

    // The current folder waits in the staging folder while the earlier one moves back, then becomes the previous one.
    const std::filesystem::path aside = freeStagingFolder(modsRoot, id);
    PublicationJournal journal;
    journal.operation = "rollback";
    journal.id = id;
    journal.moved = pathText(aside.filename());
    const auto stopsAt = [&](ContentModPublishStop point)
    {
        errorMessage = stop == point ? "stopped as if the process had ended" : std::string();
        return stop == point;
    };

    if (!writeJournal(modsRoot, journal, errorMessage) || stopsAt(ContentModPublishStop::Journal))
    {
        return false;
    }

    if (!moveFolder(target, aside, problem))
    {
        errorMessage = "cannot move the installed " + id + " aside: " + problem;
        removeJournal(modsRoot, id);
        tidyStaging(modsRoot);
        return false;
    }

    if (stopsAt(ContentModPublishStop::InstalledAside))
    {
        return false;
    }

    if (!moveFolder(previous, target, problem))
    {
        errorMessage = "cannot move the earlier " + id + " back: " + problem;

        if (!moveFolder(aside, target, problem))
        {
            // The journal stays: the next start (or change of this mod) puts the installed folder back.
            errorMessage += "; the installed " + id + " could not be moved back either (" + problem + "): it waits in "
                + pathText(aside) + " until the game's next start puts it back";
            return false;
        }

        removeJournal(modsRoot, id);
        tidyStaging(modsRoot);
        return false;
    }

    if (stopsAt(ContentModPublishStop::ReplacementIn))
    {
        return false;
    }

    if (!moveFolder(aside, previous, problem))
    {
        // The journal stays: the next start moves it to .previous.
        errorMessage = "the earlier " + id + " is back, but the one it replaced waits in " + pathText(aside) + ": "
            + problem;
        return false;
    }

    removeJournal(modsRoot, id);
    tidyStaging(modsRoot);
    return true;
}

std::string contentModArchiveName(const std::string &version, const std::string &fingerprint)
{
    if (fingerprint.size() < ContentModArchiveFingerprintDigits)
    {
        return {};
    }

    const std::string name = version + "-" + fingerprint.substr(0, ContentModArchiveFingerprintDigits);
    return isArchiveName(name) ? name : std::string();
}

bool ContentModArchivedRelease::is(const std::string &releaseVersion, const std::string &fingerprint) const
{
    return version == releaseVersion && fingerprint.starts_with(fingerprintPrefix);
}

std::vector<ContentModArchivedRelease> listContentModArchive(const std::filesystem::path &modsRoot)
{
    std::vector<ContentModArchivedRelease> releases;
    std::error_code error;

    for (std::filesystem::directory_iterator mod(modsRoot / ContentModArchiveFolder, error), end; !error && mod != end;
         mod.increment(error))
    {
        std::error_code typeError;
        const std::string id = pathText(mod->path().filename());

        if (!isValidNamedModId(id) || mod->is_symlink(typeError) || !mod->is_directory(typeError))
        {
            continue;
        }

        std::error_code releaseError;

        for (std::filesystem::directory_iterator entry(mod->path(), releaseError), last; !releaseError && entry != last;
             entry.increment(releaseError))
        {
            const std::string name = pathText(entry->path().filename());

            if (!isArchiveName(name) || entry->is_symlink(typeError) || !entry->is_directory(typeError))
            {
                continue;
            }

            const size_t dash = name.rfind('-');
            releases.push_back({id, name, name.substr(0, dash), name.substr(dash + 1), entry->path()});
        }
    }

    std::sort(releases.begin(), releases.end(),
        [](const ContentModArchivedRelease &left, const ContentModArchivedRelease &right)
        { return std::tie(left.id, left.name) < std::tie(right.id, right.name); });
    return releases;
}

bool restoreArchivedContentMod(
    const std::filesystem::path &modsRoot,
    const std::string &id,
    const std::string &name,
    std::string &errorMessage,
    ContentModPublishStop stop,
    const ContentModPublishHooks &hooks)
{
    if (!isValidNamedModId(id) || !isArchiveName(name))
    {
        errorMessage = id + " " + name + " is no archived release";
        return false;
    }

    if (!recoverBefore(modsRoot, id, errorMessage))
    {
        return false;
    }

    const std::filesystem::path source = archivePath(modsRoot, id, name);
    std::error_code error;

    if (std::filesystem::is_symlink(std::filesystem::symlink_status(source, error))
        || !std::filesystem::is_directory(source, error))
    {
        errorMessage = "the archive keeps no " + id + " " + name;
        return false;
    }

    // Read again as an install reads it: the game may have changed since it was archived.
    const std::optional<std::string> manifestText = readFileText(source / NamedModManifestFileName);

    if (!manifestText || scalarOf(*manifestText, "id") != id)
    {
        errorMessage = "the archived " + id + " " + name + " holds no mod.yml of " + id;
        return false;
    }

    const std::string fileProblem = contentModFolderFileProblem(source);

    if (!fileProblem.empty() || !readContentModFolder(source, *manifestText, id, errorMessage))
    {
        errorMessage = "the game does not read the archived " + id + " " + name + ": "
            + (fileProblem.empty() ? errorMessage : fileProblem);
        return false;
    }

    // The game's own last check: its name says which release it is, its files must still be that release.
    if (hooks.checkStaged && !hooks.checkStaged(source, errorMessage))
    {
        return false;
    }

    const std::filesystem::path staged = freeStagingFolder(modsRoot, id);
    const PublishOutcome outcome = publishFolder(modsRoot, id, source, staged, name, hooks, stop, errorMessage);

    if (outcome == PublishOutcome::Stopped)
    {
        errorMessage = "stopped as if the process had ended";
    }
    else if (outcome == PublishOutcome::Published)
    {
        tidyArchive(modsRoot, id);
    }

    return outcome == PublishOutcome::Published;
}

size_t pruneContentModArchive(
    const std::filesystem::path &modsRoot,
    const std::function<bool(const ContentModArchivedRelease &release)> &keep)
{
    size_t removed = 0;

    for (const ContentModArchivedRelease &release : listContentModArchive(modsRoot))
    {
        if (keep(release))
        {
            continue;
        }

        // Out of the archive whole first, so that no half-deleted release is ever left there to restore.
        const std::filesystem::path aside = freeStagingFolder(modsRoot, release.id);
        std::string problem;
        std::error_code error;

        if (!moveFolder(release.folder, aside, problem))
        {
            std::cerr << "Mods: the archived " << release.id << " " << release.name << " was not pruned: " << problem
                      << '\n';
            continue;
        }

        std::filesystem::remove_all(aside, error);
        tidyArchive(modsRoot, release.id);
        ++removed;
    }

    tidyStaging(modsRoot);
    return removed;
}
}
