#include "game/ui/screens/ModsScreen.h"

#include "engine/Localization.h"
#include "engine/UserDataPaths.h"
#include "engine/Utf8Text.h"
#include "game/content/ContentManifest.h"
#include "game/content/ContentModArchive.h"
#include "game/content/ContentModInstaller.h"
#include "game/ui/CalendarText.h"
#include "game/ui/ModsPageText.h"

#include <SDL3/SDL_dialog.h>
#include <SDL3/SDL_misc.h>
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <cctype>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <iterator>

namespace OpenYAMM::Game
{
namespace
{
// Colours (ABGR) and sizes (design units) of the approved mockups, level_generation/ui/mods_page_20261220/mods.css.
constexpr uint32_t IvoryColor = 0xffc6e3efu;
constexpr uint32_t TextColor = 0xffbdd7e2u;
constexpr uint32_t MutedColor = 0xffa5b1aau;
constexpr uint32_t LabelColor = 0xff84b0c2u;
constexpr uint32_t FactLabelColor = 0xffa3b2aeu;
constexpr uint32_t NumberColor = 0xff7798a3u;
constexpr uint32_t HeadingColor = 0xffa8d1e6u;
constexpr uint32_t BadColor = 0xff829ae3u;
constexpr uint32_t OkColor = 0xff8fc9a9u;
constexpr uint32_t GoldColor = 0xffa0e1ffu;
constexpr uint32_t GoldBorder = 0xff60a6c9u;
// The likes line (mods.css .likes): brass glyph, light count, dim separator.
constexpr uint32_t LikeGlyphColor = 0xff91c8e1u;
constexpr uint32_t LikeCountColor = 0xffa4dbf2u;
constexpr uint32_t LikeSeparatorColor = 0xff8a958cu;
constexpr uint32_t GreyBorder = 0xff606b64u;
constexpr uint32_t GreyText = 0xffbfcdc9u;
constexpr uint32_t PendingColor = 0xff8acdf0u;
constexpr uint32_t NoteColor = 0xffa8b9b8u;
constexpr uint32_t RuleColor = 0x55538295u;
constexpr uint32_t ToggleOnColor = 0xffa8dcf1u;
constexpr uint32_t ToggleOffColor = 0xff93a09au;
constexpr uint32_t PrimaryText = 0xfface4ffu;
constexpr uint32_t DangerText = 0xffaac0edu;
constexpr uint32_t QuietText = 0xffafc5cbu;
constexpr uint32_t ButtonText = 0xffa4d1e8u;
constexpr uint32_t DisabledText = 0xff7d8680u;
constexpr uint32_t PictureSelected = 0xffa2d7f0u;
constexpr uint32_t ThumbBorder = 0xff55615bu;
constexpr uint32_t ZipBorder = 0x995e8da2u;
constexpr uint32_t ImageBackground = 0xff121a14u;
// Notices: gold, refused, done.
constexpr uint32_t NoticeText = 0xffabdcf0u;
constexpr uint32_t NoticeBorder = 0x9960a6c9u;
constexpr uint32_t NoticeFill = 0x991a3c4au;
constexpr uint32_t BadNoticeText = 0xffaec2f1u;
constexpr uint32_t BadNoticeBorder = 0xaa495a8du;
constexpr uint32_t BadNoticeFill = 0x991a244au;
constexpr uint32_t OkNoticeText = 0xffc2e6d5u;
constexpr uint32_t OkNoticeBorder = 0xaa5e8a6fu;
constexpr uint32_t OkNoticeFill = 0x991c3826u;

constexpr const char *Arrus = "menu_arrus";
constexpr const char *Lucida = "menu_lucida";
constexpr const char *Fondamento = "fondamento";
constexpr const char *GlyphRoot = "hud_x2/menus/omenu_glyph_";

constexpr float RowHeight = 47.0f;
constexpr float ProblemHeight = 11.0f;
constexpr float RowGap = 4.3f;
constexpr float ScrollbarSpace = 7.0f;
constexpr float SmallButtonHeight = 17.0f;
constexpr float SmallButtonSize = 10.13f;
// Pictures are kept at most this wide; a mod's listing images are 16:9 and up to 1920 wide.
constexpr int ImageWidthLimit = 640;
// The mod registry's website (devdocs/plans/MOD_REGISTRY.md); the in-game Browse tab is RG3's.
constexpr const char *RegistrySite = "mods.jasicek.net";
constexpr const char *RegistryUrl = "https://mods.jasicek.net/";
// The Browse tab's cache in the mods folder (ModRegistryClient.h); the catalogue reads no dot folder.
constexpr const char *RegistryCacheFolder = ".registry";
// A registry picture shown large (the details) is kept up to this width.
constexpr int RegistryPictureWidthLimit = 1280;
constexpr uintmax_t ListingFileLimit = 256u * 1024u;
constexpr uintmax_t ImageFileLimit = 8u * 1024u * 1024u;

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
constexpr bool TouchLayout = true;
#else
constexpr bool TouchLayout = false;
#endif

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

// The id a mod.yml gives, before its reader (which needs the id) reads it.
std::string manifestId(const std::string &yamlText)
{
    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        if (root.IsMap() && root["id"] && root["id"].IsScalar())
        {
            return root["id"].Scalar();
        }
    }
    catch (const std::exception &)
    {
    }

    return {};
}

// What a mod.yml says of a mod for its row.
struct ManifestFacts
{
    std::string name;
    std::string version;
    std::string author;
    std::vector<std::string> worlds;
    std::vector<std::string> requiredMods;
    std::vector<std::string> newMaps;
    std::vector<std::string> changedMaps;
    std::vector<ContentModRequirement> requirements;
};

void addMap(ManifestFacts &facts, const std::string &kind, const std::string &file)
{
    (kind == ContentModMapKindNew ? facts.newMaps : facts.changedMaps).push_back(file);
}

ManifestFacts factsOf(const ContentModManifest &manifest)
{
    ManifestFacts facts{manifest.name, manifest.versionText, manifest.author, manifest.worlds, {}, {}, {},
        manifest.requirements};

    for (const ContentModRequirement &requirement : manifest.requirements)
    {
        facts.requiredMods.push_back(requirement.id);
    }

    if (manifest.isTranslationAddOn())
    {
        facts.requiredMods.push_back(manifest.translationFor);
    }

    for (const ContentModMapEntry &map : manifest.maps)
    {
        addMap(facts, map.kind, map.file);
    }

    return facts;
}

ManifestFacts factsOf(const NamedModManifest &manifest)
{
    ManifestFacts facts{manifest.name, manifest.version, manifest.author, manifest.worlds, {}, {}, {}, {}};

    for (const NamedModMap &map : manifest.maps)
    {
        addMap(facts, map.kind, map.file);
    }

    return facts;
}

// A mod.yml read for its facts; nullopt when it is no mod.yml either reader takes.
std::optional<ManifestFacts> readManifestFacts(const std::string &yamlText, const std::string &id)
{
    std::string error;
    const std::optional<uint32_t> format = readModManifestFormat(yamlText, error);

    if (format == 2u)
    {
        if (const std::optional<ContentModManifest> manifest = parseContentModManifest(yamlText, id, error))
        {
            return factsOf(*manifest);
        }
    }
    else if (format == NamedModManifestFormat)
    {
        if (const std::optional<NamedModManifest> manifest = parseNamedModManifest(yamlText, id, error))
        {
            return factsOf(*manifest);
        }
    }

    return std::nullopt;
}

// A newer version: by the content mods' version order where both read as one, else any other text.
bool isNewerVersion(const std::string &candidate, const std::string &installed)
{
    const std::optional<ContentModVersion> candidateVersion = parseContentModVersion(candidate);
    const std::optional<ContentModVersion> installedVersion = parseContentModVersion(installed);

    if (candidateVersion && installedVersion)
    {
        return *candidateVersion > *installedVersion;
    }

    return candidate != installed;
}

// Halves a picture until it is at most widthLimit wide (each pixel the mean of four).
void shrinkImage(Engine::ImagePixelsBgra &image, int widthLimit = ImageWidthLimit)
{
    while (image.width > widthLimit && image.height >= 2)
    {
        const int width = image.width / 2;
        const int height = image.height / 2;
        std::vector<uint8_t> pixels(size_t(width) * size_t(height) * 4);

        for (int y = 0; y < height; ++y)
        {
            for (int x = 0; x < width; ++x)
            {
                for (int channel = 0; channel < 4; ++channel)
                {
                    const auto at = [&](int sourceX, int sourceY)
                    { return uint32_t(image.pixels[(size_t(sourceY) * size_t(image.width) + sourceX) * 4 + channel]); };
                    const uint32_t sum =
                        at(x * 2, y * 2) + at(x * 2 + 1, y * 2) + at(x * 2, y * 2 + 1) + at(x * 2 + 1, y * 2 + 1);
                    pixels[(size_t(y) * size_t(width) + x) * 4 + channel] = uint8_t(sum / 4);
                }
            }
        }

        image.width = width;
        image.height = height;
        image.pixels = std::move(pixels);
    }
}

std::string joined(const std::vector<std::string> &items)
{
    std::string text;

    for (const std::string &item : items)
    {
        text += (text.empty() ? "" : ", ") + item;
    }

    return text;
}
}

bool gameCanRestartItself()
{
#if defined(_WIN32) || (defined(__linux__) && !defined(__ANDROID__))
    return true;
#else
    return false;
#endif
}

ModsScreen::ModsScreen(const Engine::AssetFileSystem &assetFileSystem, GameAudioSystem *pAudio, Setup setup)
    : MenuDesignScreen(assetFileSystem, false, pAudio), m_setup(std::move(setup))
{
    rescan();
}

AppMode ModsScreen::mode() const
{
    return AppMode::MainMenu;
}

void ModsScreen::onEnter()
{
    if (!m_entries.empty() && m_selectedId.empty())
    {
        selectEntry(0);
    }

    // An install, rollback or removal the game was closed in the middle of, as this start put it right.
    if (!m_recoveriesTold && !m_setup.recoveries.empty())
    {
        m_recoveriesTold = true;
        std::string body;
        bool allRecovered = true;

        for (const ContentModRecovery &recovery : m_setup.recoveries)
        {
            body += (body.empty() ? "" : "\n") + contentModRecoveryText(nameOf(recovery.id), recovery.recovered,
                recovery.version);
            allRecovered = allRecovered && recovery.recovered;
        }

        confirm(allRecovered ? Engine::tr("An unfinished change was put right")
                             : Engine::tr("An unfinished change needs a look"),
            body, {Engine::tr("OK")}, [](int) {});
    }
}

void ModsScreen::rescan()
{
    const NamedModCatalog catalog = readNamedModCatalog(m_setup.modsRoot);
    m_enabledIds = catalog.enabledIds;
    m_enabledListError = catalog.enabledListError;
    m_changes = modsFolderChanges(m_setup.startState, modsFolderState(catalog));

    // Without a change the start's decisions stand; after one, the folder is resolved as the next start will.
    NamedModCatalog predicted = catalog;

    if (!m_changes.empty() && m_setup.resolveContext)
    {
        resolveNamedMods(predicted, *m_setup.resolveContext);
    }

    const NamedModCatalog &decided =
        m_changes.empty() || !m_setup.resolveContext ? m_setup.startCatalog : predicted;
    std::vector<Entry> entries;

    for (const NamedModEntry &mod : catalog.mods)
    {
        Entry entry;
        entry.id = mod.id;
        entry.source = m_setup.modsRoot / mod.id;
        std::optional<ManifestFacts> facts;

        if (mod.contentManifest)
        {
            facts = factsOf(*mod.contentManifest);
        }
        else if (mod.manifest)
        {
            facts = factsOf(*mod.manifest);
        }

        if (facts)
        {
            entry.name = facts->name;
            entry.version = facts->version;
            entry.author = facts->author;
            entry.worlds = facts->worlds;
            entry.requiredMods = facts->requiredMods;
            entry.requirements = facts->requirements;
            entry.newMaps = facts->newMaps;
            entry.changedMaps = facts->changedMaps;
        }
        else
        {
            entry.name = mod.id;
        }

        const auto place = std::find(m_enabledIds.begin(), m_enabledIds.end(), mod.id);
        entry.on = place != m_enabledIds.end();

        if (const NamedModEntry *pDecided = decided.find(mod.id))
        {
            entry.state = pDecided->state;
            entry.code = pDecided->code;
            entry.args = pDecided->args;
        }

        if (mod.format == 0)
        {
            // Unreadable, on or off: the player sees why.
            entry.state = NamedModState::Refused;
            entry.code = ContentModProblemCode::Manifest;
            entry.args.clear();
        }

        if (const std::optional<std::string> text =
                readFile(entry.source / ContentModListingFileName, ListingFileLimit))
        {
            std::string error;
            entry.listing = parseContentModListing(*text, error);

            if (!entry.listing)
            {
                std::cerr << "Mods: " << mod.id << ": " << error << '\n';
            }
        }

        const std::filesystem::path previous =
            m_setup.modsRoot / ContentModPreviousFolder / mod.id / NamedModManifestFileName;

        if (const std::optional<std::string> text = readFile(previous, ListingFileLimit))
        {
            const std::optional<ManifestFacts> previousFacts = readManifestFacts(*text, mod.id);
            entry.previousVersion = previousFacts ? previousFacts->version : std::string("?");
        }

        for (const ModsFolderChange &change : m_changes)
        {
            if (change.id == mod.id)
            {
                entry.change = change.kind;
            }
        }

        entries.push_back(std::move(entry));
    }

    // The mods that are on in their load order, then the others by name.
    std::stable_sort(entries.begin(), entries.end(),
        [this](const Entry &left, const Entry &right)
        {
            if (left.on != right.on)
            {
                return left.on;
            }

            if (left.on)
            {
                return std::find(m_enabledIds.begin(), m_enabledIds.end(), left.id)
                    < std::find(m_enabledIds.begin(), m_enabledIds.end(), right.id);
            }

            return Engine::Utf8::lower(left.name) < Engine::Utf8::lower(right.name);
        });

    size_t order = 0;

    for (Entry &entry : entries)
    {
        if (entry.on)
        {
            entry.order = order++;
        }
    }

    // ZIPs put into the mods folder: an update of an installed mod, or a mod to install.
    std::vector<std::filesystem::path> zips;
    std::error_code error;

    for (const std::filesystem::directory_entry &file : std::filesystem::directory_iterator(m_setup.modsRoot, error))
    {
        std::error_code fileError;
        std::string extension = file.path().extension().string();
        std::transform(extension.begin(), extension.end(), extension.begin(),
            [](unsigned char character) { return char(std::tolower(character)); });

        if (extension == ".zip" && file.is_regular_file(fileError))
        {
            zips.push_back(file.path());
        }
    }

    std::sort(zips.begin(), zips.end());

    for (const std::filesystem::path &zip : zips)
    {
        std::string id;
        std::optional<Entry> zipEntry = readZipEntry(zip, id);
        auto installed = std::find_if(entries.begin(), entries.end(),
            [&id](const Entry &entry) { return !entry.zip && !id.empty() && entry.id == id; });

        if (installed != entries.end())
        {
            if (zipEntry && isNewerVersion(zipEntry->version, installed->version)
                && (installed->updateZip.empty() || isNewerVersion(zipEntry->version, installed->updateVersion)))
            {
                installed->updateZip = zip;
                installed->updateVersion = zipEntry->version;
            }

            continue;
        }

        if (!zipEntry)
        {
            zipEntry = Entry{};
            zipEntry->zip = true;
            zipEntry->source = zip;
            zipEntry->name = zip.filename().string();
            zipEntry->state = NamedModState::Refused;
            zipEntry->code = ContentModProblemCode::Manifest;
        }

        entries.push_back(std::move(*zipEntry));
    }

    m_entries = std::move(entries);

    // The selection follows its mod; a mod that left the list hands it to the first row.
    const auto selected = std::find_if(m_entries.begin(), m_entries.end(),
        [this](const Entry &entry)
        { return entry.zip == m_selectedZip && (entry.zip ? entry.source.string() : entry.id) == m_selectedId; });

    if (selected == m_entries.end())
    {
        m_selectedId.clear();

        if (!m_entries.empty())
        {
            selectEntry(0);
        }
    }

    m_revealSelection = true;
}

std::optional<ModsScreen::Entry> ModsScreen::readZipEntry(const std::filesystem::path &zipPath, std::string &id)
{
    std::map<std::string, std::string> files;
    std::string error;

    if (!readContentModPackageFiles(zipPath, {NamedModManifestFileName, ContentModListingFileName}, ListingFileLimit,
            files, error)
        || !files.contains(NamedModManifestFileName))
    {
        std::cerr << "Mods: " << zipPath.generic_string() << " is no mod: " << error << '\n';
        return std::nullopt;
    }

    id = manifestId(files[NamedModManifestFileName]);
    const std::optional<ManifestFacts> facts = readManifestFacts(files[NamedModManifestFileName], id);

    if (!facts)
    {
        return std::nullopt;
    }

    Entry entry;
    entry.zip = true;
    entry.id = id;
    entry.source = zipPath;
    entry.name = facts->name;
    entry.version = facts->version;
    entry.author = facts->author;
    entry.worlds = facts->worlds;
    entry.requiredMods = facts->requiredMods;
    entry.newMaps = facts->newMaps;
    entry.changedMaps = facts->changedMaps;

    if (files.contains(ContentModListingFileName))
    {
        entry.listing = parseContentModListing(files[ContentModListingFileName], error);
    }

    if (entry.listing)
    {
        std::vector<std::string> pictures = {entry.listing->preview};

        for (const ContentModListingPicture &picture : entry.listing->gallery)
        {
            pictures.push_back(picture.image);
        }

        readContentModPackageFiles(zipPath, pictures, ImageFileLimit, entry.zipFiles, error);
    }

    return entry;
}

std::string ModsScreen::nameOf(const std::string &id) const
{
    for (const Entry &entry : m_entries)
    {
        if (!entry.zip && entry.id == id)
        {
            return entry.name;
        }
    }

    return id;
}

const std::optional<std::string> &ModsScreen::worldName(const std::string &worldId)
{
    const auto found = m_worldNames.find(worldId);

    if (found != m_worldNames.end())
    {
        return found->second;
    }

    std::string error;
    const std::optional<WorldManifest> manifest =
        isWorldPackageMounted(assetFileSystem(), worldId)
        ? loadWorldManifest(assetFileSystem(), "worlds/" + worldId + "/world.yml", worldId, error)
        : std::nullopt;
    return m_worldNames[worldId] =
               manifest ? std::optional<std::string>(Engine::localizeKnown(manifest->name)) : std::nullopt;
}

const Engine::ImagePixelsBgra *ModsScreen::image(const Entry &entry, const std::string &path)
{
    const std::string key = entry.source.generic_string() + "|" + path;
    const auto found = m_images.find(key);

    if (found != m_images.end())
    {
        return found->second ? &*found->second : nullptr;
    }

    // One picture decoded a frame keeps a long list from stalling.
    if (m_decodedThisFrame)
    {
        return nullptr;
    }

    m_decodedThisFrame = true;
    std::optional<std::string> bytes;

    if (entry.zip)
    {
        const auto file = entry.zipFiles.find(path);
        bytes = file != entry.zipFiles.end() ? std::optional(file->second) : std::nullopt;
    }
    else
    {
        bytes = readFile(entry.source / path, ImageFileLimit);
    }

    std::optional<Engine::ImagePixelsBgra> pixels;

    if (bytes)
    {
        pixels = Engine::decodeImagePixelsBgra(std::vector<uint8_t>(bytes->begin(), bytes->end()), path);
    }

    if (pixels)
    {
        shrinkImage(*pixels);
    }

    const auto inserted = m_images.emplace(key, std::move(pixels)).first;
    return inserted->second ? &*inserted->second : nullptr;
}

void ModsScreen::drawImage(const Entry &entry, const std::string &path, const Rect &rect, bool dim)
{
    drawPicture(entry.source.generic_string() + "|" + path, path.empty() ? nullptr : image(entry, path), rect, dim);
}

void ModsScreen::drawPicture(const std::string &key, const Engine::ImagePixelsBgra *pImage, const Rect &rect, bool dim)
{
    drawSolidRect(rect, ImageBackground);

    if (pImage != nullptr && pImage->width > 0 && pImage->height > 0)
    {
        const float scale = std::max(rect.width / pImage->width, rect.height / pImage->height);
        const Rect imageRect = {rect.x + (rect.width - pImage->width * scale) / 2,
            rect.y + (rect.height - pImage->height * scale) / 2, pImage->width * scale, pImage->height * scale};
        // Within the list's or the details' clip, which is put back after.
        Rect clip = rect;

        if (m_clip)
        {
            const float right = std::min(clip.x + clip.width, m_clip->x + m_clip->width);
            const float bottom = std::min(clip.y + clip.height, m_clip->y + m_clip->height);
            clip.x = std::max(clip.x, m_clip->x);
            clip.y = std::max(clip.y, m_clip->y);
            clip.width = std::max(0.0f, right - clip.x);
            clip.height = std::max(0.0f, bottom - clip.y);
        }

        setClipRect(clip);
        drawPixelsBgra(key, pImage->width, pImage->height, pImage->pixels, imageRect);
        setClipRect(m_clip);
    }
    else
    {
        const float size = std::min(rect.width, rect.height) * 0.45f;
        drawTextureColor("hud_x2/menus/omenu_seal.png",
            {rect.x + (rect.width - size) / 2, rect.y + (rect.height - size) / 2, size, size}, 0x60ffffffu);
    }

    if (dim)
    {
        drawSolidRect(rect, 0x73000000u);
    }

    outline(rect, ThumbBorder);
}

float ModsScreen::drawBadge(float x, float y, const std::string &text, uint32_t textColor, uint32_t borderColor,
    uint32_t fillColor)
{
    const float unit = designScale();
    const float size = 8.32f;
    const float width = measureTextWidth(Lucida, text, unit * size / std::max(1, fontHeight(Lucida))) + 9.6f * unit;
    const Rect rect = {x, y, width, 11.5f * unit};

    if ((fillColor >> 24) != 0)
    {
        drawSolidRect(rect, fillColor);
    }

    outline(rect, borderColor);
    textInRect({rect.x, rect.y + 0.5f * unit, rect.width, rect.height}, text, Lucida, size, textColor, true);
    return width;
}

std::string ModsScreen::changeText(ModChangeKind kind) const
{
    switch (kind)
    {
    case ModChangeKind::Installed:
        return Engine::tr("Installed");
    case ModChangeKind::Updated:
        return Engine::tr("Updated");
    case ModChangeKind::Removed:
        return Engine::tr("Removed");
    case ModChangeKind::TurnedOn:
        return Engine::tr("Turned on");
    case ModChangeKind::TurnedOff:
        return Engine::tr("Turned off");
    case ModChangeKind::MovedUp:
        return Engine::tr("Moved up");
    case ModChangeKind::MovedDown:
        return Engine::tr("Moved down");
    }

    return {};
}

std::string ModsScreen::problemText(const Entry &entry, bool full) const
{
    if (entry.code.empty())
    {
        return {};
    }

    return contentModProblemText(entry.code, entry.args, [this](const std::string &id) { return nameOf(id); }, full);
}

void ModsScreen::selectEntry(size_t index)
{
    if (index >= m_entries.size())
    {
        return;
    }

    const Entry &entry = m_entries[index];
    const std::string id = entry.zip ? entry.source.string() : entry.id;

    if (id != m_selectedId || entry.zip != m_selectedZip)
    {
        m_selectedId = id;
        m_selectedZip = entry.zip;
        m_selectedPicture = 0;
        m_detailScroll = 0;
    }
}

float ModsScreen::rowHeight(const Entry &entry) const
{
    const bool problem = entry.state == NamedModState::Refused || entry.state == NamedModState::Waiting;
    return RowHeight + (problem && !entry.code.empty() ? ProblemHeight : 0);
}

void ModsScreen::drawRow(size_t index, const Rect &rect)
{
    const Entry &entry = m_entries[index];
    const float unit = designScale();
    const auto at = [&](float x, float y, float width, float height)
    { return Rect{rect.x + x * unit, rect.y + y * unit, width * unit, height * unit}; };
    const bool selected = (entry.zip ? entry.source.string() : entry.id) == m_selectedId && entry.zip == m_selectedZip;
    const std::string id = "mods-row-" + std::to_string(index);

    if (entry.zip)
    {
        if (hotspot(id, rect).activated)
        {
            selectEntry(index);
        }

        drawSolidRect(rect, selected ? 0x30427f9du : 0x60141d1bu);
        // A dashed edge: not installed yet.
        const float dash = 4.0f * unit;
        const float line = std::max(1.0f, unit);

        for (float x = rect.x; x < rect.x + rect.width; x += dash * 1.75f)
        {
            const float width = std::min(dash, rect.x + rect.width - x);
            drawSolidRect({x, rect.y, width, line}, selected ? PictureSelected : ZipBorder);
            drawSolidRect({x, rect.y + rect.height - line, width, line}, selected ? PictureSelected : ZipBorder);
        }

        for (float y = rect.y; y < rect.y + rect.height; y += dash * 1.75f)
        {
            const float height = std::min(dash, rect.y + rect.height - y);
            drawSolidRect({rect.x, y, line, height}, selected ? PictureSelected : ZipBorder);
            drawSolidRect({rect.x + rect.width - line, y, line, height}, selected ? PictureSelected : ZipBorder);
        }
    }
    else if (button(id, rect, "", "save_row", true, selected))
    {
        selectEntry(index);
    }

    if (entry.order)
    {
        textInRect(at(2, 0, 16, RowHeight), std::to_string(*entry.order + 1), Fondamento, 11.73f, NumberColor, true);
    }

    drawImage(entry, entry.listing ? entry.listing->preview : std::string(), at(22.4f, 6.7f, 59.7f, 33.6f),
        !entry.on && !entry.zip);
    const float controlsLeft = entry.zip ? 222.0f : TouchLayout ? 233.0f : 214.4f;
    const float textWidth = controlsLeft - 94.0f;

    if (entry.zip)
    {
        textInRect(at(90, 9, textWidth, 13), entry.source.filename().string(), Lucida, 10.88f, IvoryColor);
        textInRect(at(90, 25.5f, textWidth, 10), Engine::tr("Found in the mods folder"), Lucida, 9.6f, MutedColor);
        const bool readable = entry.code.empty();

        if (smallButton(id + "-install", at(controlsLeft, 14.5f, 52, SmallButtonHeight), Engine::tr("Install"),
                selected ? PrimaryText : ButtonText, readable))
        {
            selectEntry(index);
            requestInstall(entry.source);
            return;
        }
    }
    else
    {
        const uint32_t nameColor = entry.on ? IvoryColor : 0xff9aaaaeu;
        float nameWidth = textWidth;

        // An example mod's badge sits beside its name, which is set smaller when both do not fit.
        if (entry.listing && entry.listing->example)
        {
            const std::string badge = Engine::tr("Example");
            const float badgeWidth =
                measureTextWidth(Lucida, badge, unit * 8.32f / std::max(1, fontHeight(Lucida))) / unit + 9.6f;
            const float scale = unit * 13.44f / std::max(1, fontHeight(Arrus));
            nameWidth = std::min(textWidth - badgeWidth - 4,
                std::ceil(measureTextWidth(Arrus, entry.name, scale) / unit) + 0.5f);
            drawBadge(rect.x + (90 + nameWidth + 4) * unit, rect.y + 9.5f * unit, badge, GreyText, GreyBorder, 0);
        }

        textInRect(at(90, 7, nameWidth, 15), entry.name, Arrus, 13.44f, nameColor);
        std::string meta = entry.version;

        if (!entry.author.empty())
        {
            meta += (meta.empty() ? "" : " · ") + entry.author;
        }

        const float metaScale = unit * 9.6f / std::max(1, fontHeight(Lucida));
        const float metaWidth = std::min(textWidth * unit, measureTextWidth(Lucida, meta, metaScale));
        textInRect({rect.x + 90 * unit, rect.y + 25 * unit, metaWidth + unit, 10 * unit}, meta, Lucida, 9.6f,
            MutedColor);
        float badgeX = rect.x + 90 * unit + metaWidth + 5 * unit;
        const float badgeLimit = rect.x + controlsLeft * unit - 2 * unit;

        // Badges that do not fit before the controls are left out; the details say the same.
        const auto badge = [&](const std::string &text, uint32_t textColor, uint32_t border, uint32_t fill)
        {
            const float width =
                measureTextWidth(Lucida, text, unit * 8.32f / std::max(1, fontHeight(Lucida))) + 9.6f * unit;

            if (badgeX + width <= badgeLimit)
            {
                badgeX += drawBadge(badgeX, rect.y + 24.2f * unit, text, textColor, border, fill) + 4 * unit;
            }
        };

        if (!entry.updateZip.empty())
        {
            badge(Engine::tr("Update {version}", {{"version", entry.updateVersion}}), GoldColor, GoldBorder,
                0xb01a3c4au);
        }

        if (entry.change)
        {
            badge(entry.id == m_freshId ? Engine::tr("New") : changeText(*entry.change), GoldColor, GoldBorder, 0);
        }

        const Rect toggle = at(controlsLeft, 14.4f, 44.8f, 18.1f);

        if (button(id + "-toggle", toggle, "", entry.on ? "toggle_on" : "toggle_off", m_enabledListError.empty()))
        {
            selectEntry(index);
            std::string error;
            apply(setNamedModEnabled(m_setup.modsRoot, entry.id, !entry.on, error),
                (entry.on ? "turning off " : "turning on ") + entry.id, error);
            return;
        }

        textInRect({toggle.x + 19 * unit, toggle.y, toggle.width - 20 * unit, toggle.height},
            entry.on ? Engine::tr("On") : Engine::tr("Off"), Lucida, 9.6f, entry.on ? ToggleOnColor : ToggleOffColor);

        if (!TouchLayout && entry.on && entry.order)
        {
            const size_t onCount = size_t(std::count_if(m_entries.begin(), m_entries.end(),
                [](const Entry &other) { return other.order.has_value(); }));
            const std::array<std::pair<const char *, bool>, 2> arrows = {
                {{"up", *entry.order > 0}, {"down", *entry.order + 1 < onCount}}};

            for (size_t arrow = 0; arrow < arrows.size(); ++arrow)
            {
                const Rect square = at(263, arrow == 0 ? 9.2f : 24.6f, 16, 13.2f);
                const bool enabled = arrows[arrow].second && m_enabledListError.empty();

                if (button(id + "-" + arrows[arrow].first, square, "", "button_square", enabled))
                {
                    selectEntry(index);
                    std::string error;
                    apply(moveNamedMod(m_setup.modsRoot, entry.id, arrow == 0 ? -1 : 1, error),
                        "moving " + entry.id, error);
                    return;
                }

                drawTextureColor(std::string(GlyphRoot) + arrows[arrow].first + ".png",
                    {square.x + 4 * unit, square.y + 2.6f * unit, 8 * unit, 8 * unit},
                    enabled ? 0xffb8d8e8u : 0xff59635du);
            }
        }
    }

    if (rowHeight(entry) > RowHeight)
    {
        const std::string text = entry.state == NamedModState::Waiting
            ? problemText(entry, false)
            : Engine::tr("Refused: {problem}", {{"problem", problemText(entry, false)}});
        textInRect(at(12, RowHeight - 3, 266, 10.5f), text, Lucida, 9.6f,
            entry.state == NamedModState::Waiting ? PendingColor : BadColor);
    }
    else if (entry.zip && !entry.code.empty())
    {
        textInRect(at(90, 34, textWidth, 10), problemText(entry, false), Lucida, 8.96f, BadColor);
    }
}

void ModsScreen::drawList()
{
    const Rect viewport = designRect("ModsListViewport");
    const float unit = designScale();
    std::vector<float> tops;
    float contentHeight = 0;

    for (const Entry &entry : m_entries)
    {
        tops.push_back(contentHeight);
        contentHeight += rowHeight(entry) + RowGap;
    }

    const float noteTop = contentHeight + 2;
    contentHeight = noteTop + 12;

    // Up and Down move the selection.
    std::optional<size_t> selected;

    for (size_t index = 0; index < m_entries.size(); ++index)
    {
        const Entry &entry = m_entries[index];

        if ((entry.zip ? entry.source.string() : entry.id) == m_selectedId && entry.zip == m_selectedZip)
        {
            selected = index;
        }
    }

    if (!modalOpen() && !m_entries.empty())
    {
        const int delta = int(keyPressed(SDL_SCANCODE_DOWN)) - int(keyPressed(SDL_SCANCODE_UP));

        if (delta != 0)
        {
            selected = size_t(std::clamp(int(selected.value_or(0)) + delta, 0, int(m_entries.size()) - 1));
            selectEntry(*selected);
            m_revealSelection = true;
        }
    }

    if (m_revealSelection && selected)
    {
        const float top = tops[*selected];
        const float bottom = top + rowHeight(m_entries[*selected]);
        m_listScroll = std::clamp(m_listScroll, bottom - viewport.height / unit, top);
        m_revealSelection = false;
    }

    scrollViewport(viewport, contentHeight, m_listScroll, RowHeight + RowGap);
    clipTo(viewport);
    const float rowWidth = viewport.width - ScrollbarSpace * unit;

    for (size_t index = 0; index < m_entries.size(); ++index)
    {
        const Rect rect = {viewport.x, viewport.y + (tops[index] - m_listScroll) * unit, rowWidth,
            rowHeight(m_entries[index]) * unit};

        if (rect.y + rect.height < viewport.y || rect.y > viewport.y + viewport.height)
        {
            continue;
        }

        const size_t count = m_entries.size();
        drawRow(index, rect);

        // A change rescanned the list: the rest of this frame's rows are gone.
        if (m_entries.size() != count || index >= m_entries.size())
        {
            break;
        }
    }

    textInRect({viewport.x + unit, viewport.y + (noteTop - m_listScroll) * unit, rowWidth, 10 * unit},
        Engine::tr("Mods load from the top; a later mod's data comes after an earlier one's."), Lucida, 8.96f,
        MutedColor);
    clipTo(std::nullopt);
}

float ModsScreen::drawNotice(float x, float y, float width, const std::string &text, uint32_t textColor,
    uint32_t borderColor, uint32_t fillColor, const std::string &glyph)
{
    const float unit = designScale();
    const float textLeft = 22.0f * unit;
    const float pad = 5.0f * unit;
    const float textHeight = textBlockHeight(text, Lucida, 10.24f, width - textLeft - pad * 2);
    const Rect rect = {x, y, width, textHeight + pad * 2};
    drawSolidRect(rect, fillColor);
    outline(rect, borderColor);
    drawTextureColor(std::string(GlyphRoot) + glyph + ".png",
        {x + 7.5f * unit, y + rect.height / 2 - 4 * unit, 8 * unit, 8 * unit}, textColor);
    textInRect({x + textLeft, y + pad, width - textLeft - pad, textHeight + unit}, text, Lucida, 10.24f, textColor);
    return rect.height;
}

void ModsScreen::drawDetails(const Entry &entry)
{
    const float unit = designScale();
    const Rect preview = designRect("ModsDetailPreview");
    const std::vector<ContentModListingPicture> gallery =
        entry.listing ? entry.listing->gallery : std::vector<ContentModListingPicture>();
    const std::string shown = m_selectedPicture > 0 && m_selectedPicture <= gallery.size()
        ? gallery[m_selectedPicture - 1].image
        : entry.listing ? entry.listing->preview : std::string();
    drawImage(entry, shown, preview, false);
    labelIn("ModsDetailName", designRect("ModsDetailName"), entry.name);
    std::vector<std::string> worldNames;

    for (const std::string &world : entry.worlds)
    {
        worldNames.push_back(worldName(world).value_or(world));
    }

    std::string meta = entry.version;

    for (const std::string &part : {entry.author,
             entry.zip ? Engine::tr("not installed yet") : joined(worldNames)})
    {
        if (!part.empty())
        {
            meta += (meta.empty() ? "" : " · ") + part;
        }
    }

    labelIn("ModsDetailMeta", designRect("ModsDetailMeta"), meta);
    labelIn("ModsDetailSummary", designRect("ModsDetailSummary"),
        entry.listing ? entry.listing->summary : std::string());

    // The scrolling part: notices, what it adds, its pictures, its description, what it needs and changes.
    const Rect viewport = designRect("ModsDetailViewport");
    const float width = viewport.width - 16 * unit;
    scrollViewport(viewport, m_detailHeight, m_detailScroll, 33);
    clipTo(viewport);
    float y = viewport.y - m_detailScroll * unit;
    const float x = viewport.x;
    const bool problem = !entry.code.empty();

    // The summary's own box holds three lines; an example mod's plain line comes first under it.
    if (entry.listing && entry.listing->example)
    {
        const std::string line = Engine::tr("An example mod for modders. Small and not meant as a full adventure.");
        const float height = textBlockHeight(line, Lucida, 9.6f, width);
        textInRect({x, y, width, height + unit}, line, Lucida, 9.6f, MutedColor);
        y += height + 6 * unit;
    }

    if (!entry.zip && entry.id == m_freshId)
    {
        y += drawNotice(x, y, width, Engine::tr("Installed. It stays off until you turn it on."), OkNoticeText,
                 OkNoticeBorder, OkNoticeFill, "check")
            + 6 * unit;
    }

    if (problem)
    {
        const std::string full = problemText(entry, true);
        const std::string text = entry.zip || entry.state == NamedModState::Waiting ? full
            : m_changes.empty() ? Engine::tr("Refused at the last start: {problem}", {{"problem", full}})
                                : Engine::tr("The next start refuses it: {problem}", {{"problem", full}});
        const bool waiting = entry.state == NamedModState::Waiting;
        y += drawNotice(x, y, width, text, waiting ? NoticeText : BadNoticeText,
                 waiting ? NoticeBorder : BadNoticeBorder, waiting ? NoticeFill : BadNoticeFill, "diamond")
            + 6 * unit;
    }

    if (!entry.zip && entry.change && entry.id != m_freshId)
    {
        y += drawNotice(x, y, width,
                 Engine::tr("{change}: restart the game to apply.", {{"change", changeText(*entry.change)}}),
                 NoticeText, NoticeBorder, NoticeFill, "diamond")
            + 6 * unit;
    }

    if (!entry.updateZip.empty())
    {
        y += drawNotice(x, y, width,
                 Engine::tr("Version {version} is in the mods folder. Saves made with {current} need {current}; "
                            "after Update, Roll back brings it back.",
                     {{"version", entry.updateVersion}, {"current", entry.version}}),
                 NoticeText, NoticeBorder, NoticeFill, "diamond")
            + 6 * unit;
    }

    const auto section = [&](const std::string &title)
    {
        y += 6 * unit;
        textInRect({x, y, width, 9 * unit}, Engine::Utf8::upper(title), Lucida, 8.32f, LabelColor);
        y += 12 * unit;
        drawSolidRect({x, y, width, std::max(1.0f, unit * 0.6f)}, RuleColor);
        y += 4.5f * unit;
    };

    if (entry.listing && !entry.listing->adds.empty())
    {
        section(Engine::tr("Adds"));

        for (const std::string &line : entry.listing->adds)
        {
            const float height = textBlockHeight(line, Arrus, 11.52f, width - 11 * unit);
            drawTextureColor(std::string(GlyphRoot) + "diamond.png",
                {x + 1.5f * unit, y + 3.2f * unit, 5.5f * unit, 5.5f * unit}, 0xff77aec6u);
            textInRect({x + 11 * unit, y, width - 11 * unit, height + unit}, line, Arrus, 11.52f, TextColor);
            y += height + 3 * unit;
        }
    }

    if (!gallery.empty())
    {
        section(Engine::tr("Pictures"));
        constexpr float ThumbWidth = 61.9f;
        constexpr float ThumbHeight = 34.7f;
        constexpr float ThumbGap = 5.3f;
        const size_t perRow = std::max<size_t>(1, size_t((width / unit + ThumbGap) / (ThumbWidth + ThumbGap)));

        for (size_t index = 0; index < gallery.size(); ++index)
        {
            const Rect thumb = {x + float(index % perRow) * (ThumbWidth + ThumbGap) * unit,
                y + float(index / perRow) * (ThumbHeight + ThumbGap) * unit, ThumbWidth * unit, ThumbHeight * unit};

            if (hotspot("mods-picture-" + std::to_string(index), thumb).activated)
            {
                m_selectedPicture = m_selectedPicture == index + 1 ? 0 : index + 1;
            }

            drawImage(entry, gallery[index].image, thumb, false);

            if (m_selectedPicture == index + 1)
            {
                outline({thumb.x - unit, thumb.y - unit, thumb.width + 2 * unit, thumb.height + 2 * unit},
                    PictureSelected);
                outline(thumb, PictureSelected);
            }
        }

        y += float((gallery.size() + perRow - 1) / perRow) * (ThumbHeight + ThumbGap) * unit;

        if (m_selectedPicture > 0 && m_selectedPicture <= gallery.size())
        {
            const std::string &caption = gallery[m_selectedPicture - 1].caption;
            const float height = textBlockHeight(caption, Lucida, 8.96f, width);
            textInRect({x, y, width, height + unit}, caption, Lucida, 8.96f, MutedColor);
            y += height + 3 * unit;
        }
    }

    if (entry.listing && !entry.listing->description.empty())
    {
        section(Engine::tr("About"));

        for (const std::string &paragraph : contentModListingParagraphs(entry.listing->description))
        {
            const float height = textBlockHeight(paragraph, Arrus, 10.88f, width);
            textInRect({x, y, width, height + unit}, paragraph, Arrus, 10.88f, TextColor);
            y += height + 5 * unit;
        }
    }

    section(Engine::tr("Needs and changes"));
    std::string worlds;
    bool worldsMounted = true;

    for (const std::string &world : entry.worlds)
    {
        worlds += (worlds.empty() ? "" : ", ") + worldName(world).value_or(world);
        worldsMounted = worldsMounted && worldName(world).has_value();
    }

    std::vector<std::string> requiredNames;

    for (const std::string &id : entry.requiredMods)
    {
        requiredNames.push_back(nameOf(id));
    }

    const std::array<std::pair<std::string, std::string>, 4> facts = {{
        {Engine::tr("World"), worlds.empty() ? Engine::tr("any") : worlds},
        {Engine::tr("Other mods"), requiredNames.empty() ? Engine::tr("none") : joined(requiredNames)},
        {Engine::tr("New maps"), entry.newMaps.empty() ? Engine::tr("none") : joined(entry.newMaps)},
        {Engine::tr("Changed maps"), entry.changedMaps.empty() ? Engine::tr("none") : joined(entry.changedMaps)},
    }};
    const float columnWidth = (width - 12 * unit) / 2;

    for (size_t row = 0; row < facts.size(); row += 2)
    {
        float rowHeightPixels = 0;

        for (size_t column = 0; column < 2; ++column)
        {
            const auto &[name, value] = facts[row + column];
            const float left = x + float(column) * (columnWidth + 12 * unit);
            textInRect({left, y, columnWidth, 9.5f * unit}, name, Lucida, 8.96f, FactLabelColor);
            const float valueHeight = textBlockHeight(value, Arrus, 10.88f, columnWidth - 10 * unit);
            textInRect({left, y + 11 * unit, columnWidth - 10 * unit, valueHeight + unit}, value, Arrus, 10.88f,
                TextColor);

            if (row + column == 0 && !entry.worlds.empty())
            {
                const float valueWidth =
                    measureTextWidth(Arrus, value, unit * 10.88f / std::max(1, fontHeight(Arrus)));
                drawTextureColor(std::string(GlyphRoot) + (worldsMounted ? "check.png" : "minus.png"),
                    {left + std::min(valueWidth, columnWidth - 10 * unit) + 3 * unit, y + 12.5f * unit, 8 * unit,
                        8 * unit},
                    worldsMounted ? OkColor : BadColor);
            }

            rowHeightPixels = std::max(rowHeightPixels, 11 * unit + valueHeight);
        }

        y += rowHeightPixels + 6 * unit;
    }

    m_detailHeight = (y - viewport.y) / unit + m_detailScroll;
    clipTo(std::nullopt);
    drawDetailActions(entry);
}

float ModsScreen::smallButtonWidth(const std::string &text)
{
    const float scale = designScale() * SmallButtonSize / std::max(1, fontHeight(Fondamento));
    return std::max(40.0f, measureTextWidth(Fondamento, text, scale) / designScale() + 20);
}

bool ModsScreen::smallButton(const std::string &id, const Rect &rect, const std::string &text, uint32_t textColor,
    bool enabled)
{
    const bool activated = button(id, rect, "", "button_small", enabled);
    textInRect(rect, text, Fondamento, SmallButtonSize, enabled ? textColor : DisabledText, true);
    return activated;
}

void ModsScreen::drawDetailActions(const Entry &entry)
{
    const Rect area = designRect("ModsDetailActions");
    const float unit = designScale();
    drawSolidRect({area.x, area.y - 5 * unit, area.width, std::max(1.0f, unit * 0.6f)}, 0x33538295u);
    float x = area.x;
    const auto next = [&](const std::string &id, const std::string &text, uint32_t color, bool enabled = true)
    {
        const float width = smallButtonWidth(text) * unit;
        const bool activated = smallButton(id, {x, area.y, width, SmallButtonHeight * unit}, text, color, enabled);
        x += width + 5.3f * unit;
        return activated;
    };

    if (entry.zip)
    {
        if (next("mods-install", Engine::tr("Install"), PrimaryText, entry.code.empty()))
        {
            requestInstall(entry.source);
            return;
        }

        const bool listed = std::find(m_enabledIds.begin(), m_enabledIds.end(), entry.id) != m_enabledIds.end();
        textInRect({x, area.y, area.x + area.width - x, SmallButtonHeight * unit},
            listed ? Engine::tr("Checked first. The list of mods that are on names it: it is on from the next start.")
                   : Engine::tr("Checked first. It stays off until you turn it on."),
            Lucida, 8.96f, MutedColor);
        return;
    }

    std::string error;

    if (!entry.updateZip.empty() && next("mods-update", Engine::tr("Update"), PrimaryText))
    {
        requestInstall(entry.updateZip);
        return;
    }

    if (next("mods-toggle", entry.on ? Engine::tr("Turn off") : Engine::tr("Turn on"), ButtonText,
            m_enabledListError.empty()))
    {
        apply(setNamedModEnabled(m_setup.modsRoot, entry.id, !entry.on, error),
            (entry.on ? "turning off " : "turning on ") + entry.id, error);
        return;
    }

    if (TouchLayout && entry.order)
    {
        const size_t onCount = size_t(std::count_if(m_entries.begin(), m_entries.end(),
            [](const Entry &other) { return other.order.has_value(); }));

        if (next("mods-move-up", Engine::tr("Move up"), ButtonText, *entry.order > 0 && m_enabledListError.empty()))
        {
            apply(moveNamedMod(m_setup.modsRoot, entry.id, -1, error), "moving " + entry.id, error);
            return;
        }

        if (next("mods-move-down", Engine::tr("Move down"), ButtonText,
                *entry.order + 1 < onCount && m_enabledListError.empty()))
        {
            apply(moveNamedMod(m_setup.modsRoot, entry.id, 1, error), "moving " + entry.id, error);
            return;
        }
    }

    if (!entry.previousVersion.empty()
        && next("mods-rollback", Engine::tr("Roll back to {version}", {{"version", entry.previousVersion}}),
            QuietText))
    {
        apply(rollbackContentMod(m_setup.modsRoot, entry.id, error), "rolling back " + entry.id, error);
        return;
    }

    const float removeWidth = smallButtonWidth(Engine::tr("Remove")) * unit;

    if (smallButton("mods-remove", {area.x + area.width - removeWidth, area.y, removeWidth, SmallButtonHeight * unit},
            Engine::tr("Remove"), DangerText))
    {
        requestRemove(entry);
    }
}

float ModsScreen::registryLink(const std::string &id, float right, float y, bool centred)
{
    const float unit = designScale();
    const std::string text = Engine::tr("Find more mods at {site}", {{"site", RegistrySite}});
    const float width = smallButtonWidth(text) * unit;
    const Rect rect{centred ? right - width / 2 : right - width, y, width, SmallButtonHeight * unit};

    if (smallButton(id, rect, text, ButtonText))
    {
        if (!SDL_OpenURL(RegistryUrl))
        {
            std::cerr << "Mods: the browser did not open " << RegistryUrl << ": " << SDL_GetError() << '\n';
            confirm(Engine::tr("Open this address in your browser"), RegistryUrl, {Engine::tr("Close")},
                [](int) {}, true);
        }
    }

    return width;
}

void ModsScreen::drawEmpty()
{
    const Rect area = designRect("ModsEmpty");
    const float unit = designScale();
    const float seal = 40 * unit;
    drawTexture("hud_x2/menus/omenu_seal.png", {area.x + (area.width - seal) / 2, area.y, seal, seal});
    textInRect({area.x - 100 * unit, area.y + 48 * unit, area.width + 200 * unit, 20 * unit}, Engine::tr("No mods yet"),
        Fondamento, 16.53f, HeadingColor, true);
    textInRect({area.x - 100 * unit, area.y + 74 * unit, area.width + 200 * unit, 28 * unit},
        Engine::tr("Put a mod's ZIP or folder into the mods folder, or install one from a file."), Lucida, 9.6f,
        MutedColor, true);
#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
    const float width = smallButtonWidth(Engine::tr("Open the mods folder")) * unit;

    if (smallButton("mods-open-folder", {area.x + (area.width - width) / 2, area.y + 110 * unit, width,
            SmallButtonHeight * unit}, Engine::tr("Open the mods folder"), PrimaryText))
    {
        std::error_code error;
        std::filesystem::create_directories(m_setup.modsRoot, error);
        SDL_OpenURL(Engine::folderUrl(m_setup.modsRoot).c_str());
    }

    registryLink("mods-registry-empty", area.x + area.width / 2, area.y + 133 * unit, true);
#else
    registryLink("mods-registry-empty", area.x + area.width / 2, area.y + 110 * unit, true);
#endif
}

void ModsScreen::drawFooter()
{
    if (action("ModsBackButton", true, Engine::tr("Back")) || (!modalOpen() && keyPressed(SDL_SCANCODE_ESCAPE)))
    {
        m_setup.back();
        return;
    }

    const size_t changes = m_changes.size();
    std::string note;
    uint32_t color = 0;

    if (!m_enabledListError.empty())
    {
        note = Engine::tr("enabled.yml in the mods folder cannot be read, so no mod is on. The game's log file, "
                          "openyamm.log, says why.");
        color = BadColor;
    }
    else if (changes > 0)
    {
        note = Engine::trn("Restart required: {count} change waits for the next start.",
            "Restart required: {count} changes wait for the next start.", uint64_t(changes),
            {{"count", int64_t(changes)}});
        color = PendingColor;
    }
    else if (m_entries.empty())
    {
        note = Engine::tr("Mods folder: {folder}", {{"folder", m_setup.modsRoot.generic_string()}});
    }
    else
    {
        note = Engine::tr("Changes take effect when the game restarts.");
    }

    label("ModsFooterNote", note, color);
#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
    if (action("ModsInstallButton", m_filePick == nullptr, Engine::tr("Install from file")))
    {
        requestInstallFromFile();
    }

    finishInstallFromFile();
#endif

    if (action("ModsRestartButton", changes > 0,
            gameCanRestartItself() ? Engine::tr("Restart now") : Engine::tr("Quit")))
    {
        m_setup.restart();
    }
}

void ModsScreen::drawScreen(float deltaSeconds)
{
    static_cast<void>(deltaSeconds);
    m_decodedThisFrame = false;
    loadDesign("menu/mods");
    beginDesign("Mods");
    drawDesign();
    drawTabs();

    if (m_tab == Tab::Browse)
    {
        drawBrowse();
        followRegistryInstall();
        drawConfirmation();
        return;
    }

    const Rect tab = designRect("ModsBrowseTab");
    const size_t modCount = size_t(std::count_if(m_entries.begin(), m_entries.end(),
        [](const Entry &entry) { return !entry.zip; }));
    const size_t zipCount = m_entries.size() - modCount;
    const size_t refusedCount = size_t(std::count_if(m_entries.begin(), m_entries.end(),
        [](const Entry &entry) { return !entry.zip && entry.state == NamedModState::Refused; }));
    const size_t updateCount = size_t(std::count_if(m_entries.begin(), m_entries.end(),
        [](const Entry &entry) { return !entry.updateZip.empty(); }));
    std::string count = Engine::trn("{count} mod", "{count} mods", uint64_t(modCount), {{"count", int64_t(modCount)}});

    if (updateCount > 0)
    {
        count += " · "
            + Engine::trn("{count} update", "{count} updates", uint64_t(updateCount),
                {{"count", int64_t(updateCount)}});
    }

    if (refusedCount > 0)
    {
        count += " · " + Engine::tr("{count} refused", {{"count", int64_t(refusedCount)}});
    }

    if (zipCount > 0)
    {
        count += " · "
            + Engine::trn("{count} ZIP to install", "{count} ZIPs to install", uint64_t(zipCount),
                {{"count", int64_t(zipCount)}});
    }

    // The registry's website at the header's right, the counts before it (with no mods, under "No mods yet").
    const Rect countRect = designRect("ModsCount");
    const float unit = designScale();
    const float linkWidth = m_entries.empty() ? 0.0f
        : registryLink("mods-registry", countRect.x + countRect.width,
            tab.y + (tab.height - SmallButtonHeight * unit) / 2, false);
    labelIn("ModsCount", {tab.x + tab.width + 10 * unit, countRect.y,
        countRect.x + countRect.width - linkWidth - 8 * unit - (tab.x + tab.width + 10 * unit), countRect.height},
        count);

    if (m_entries.empty())
    {
        drawEmpty();
    }
    else
    {
        drawList();
        const auto selected = std::find_if(m_entries.begin(), m_entries.end(),
            [this](const Entry &entry)
            { return entry.zip == m_selectedZip && (entry.zip ? entry.source.string() : entry.id) == m_selectedId; });

        if (selected != m_entries.end())
        {
            // A copy: an action of the details rescans the list.
            const Entry entry = *selected;
            drawDetails(entry);
        }
    }

    drawFooter();
    followRegistryInstall();
    drawConfirmation();
}

void ModsScreen::drawTabs()
{
    const std::array<std::pair<Tab, const char *>, 2> tabs = {
        {{Tab::Installed, "ModsInstalledTab"}, {Tab::Browse, "ModsBrowseTab"}}};

    for (const auto &[tab, id] : tabs)
    {
        const Rect rect = designRect(id);
        const bool selected = m_tab == tab;

        if (selected)
        {
            skin("tab_selected", rect, true);
        }

        const Hotspot input = hotspot(std::string("mods-tab-") + id, rect);

        if (input.activated && !selected)
        {
            if (tab == Tab::Browse)
            {
                openBrowse();
            }
            else
            {
                m_tab = Tab::Installed;
            }
        }

        label(id, tab == Tab::Installed ? Engine::trc("mods tab", "Installed") : Engine::trc("mods tab", "Browse"),
            selected ? 0 : input.hovered ? 0xffd6ecf6u : 0xffb5c6cdu);
    }
}

void ModsScreen::openBrowse()
{
    m_tab = Tab::Browse;

    if (m_pRegistry != nullptr)
    {
        return;
    }

    // No network here: the player starts it with Check for mods. The last verified list shows meanwhile.
    ModRegistryClient::Options options;
    options.modsRoot = m_setup.modsRoot;
    options.cacheFolder = m_setup.modsRoot / RegistryCacheFolder;
    options.pFetcher = createNetworkModRegistryFetcher();
    options.worldMounted = [this](const std::string &world) { return worldName(world).has_value(); };
    options.publishHooks = publishHooks();
    m_pRegistry = std::make_unique<ModRegistryClient>(std::move(options));
    m_pRegistry->loadCache();
}

ModsScreen::RegistryOffer ModsScreen::offerFor(const ModRegistryMod &mod)
{
    RegistryOffer offer;
    const auto mounted = [this](const std::string &world) { return worldName(world).has_value(); };

    for (const Entry &entry : m_entries)
    {
        offer.pInstalled = !entry.zip && entry.id == mod.id ? &entry : offer.pInstalled;
    }

    offer.pRelease = newestInstallableModRegistryRelease(mod, ContentModApiMajor, ContentModApiMinor, mounted);

    if (offer.pInstalled != nullptr)
    {
        offer.update = offer.pRelease != nullptr && isNewerVersion(offer.pRelease->version, offer.pInstalled->version);
        offer.badge = offer.update ? Engine::tr("Update {version}", {{"version", offer.pRelease->version}})
                                   : Engine::tr("Installed");
        offer.badgeText = offer.update ? GoldColor : GreyText;
        offer.badgeBorder = offer.update ? GoldBorder : GreyBorder;
        offer.badgeFill = offer.update ? 0xb01a3c4au : 0;
        return offer;
    }

    // Not installed: the release Install takes, or why the newest one does not install.
    const ModRegistryRelease *pShown = offer.pRelease;

    for (const ModRegistryRelease &release : mod.releases)
    {
        if (offer.pRelease == nullptr && (pShown == nullptr || isNewerVersion(release.version, pShown->version)))
        {
            pShown = &release;
        }
    }

    offer.fit = classifyModRegistryRelease(*pShown, ContentModApiMajor, ContentModApiMinor, mounted);
    offer.badge = fitText(*pShown, offer.fit);
    const bool installable = offer.pRelease != nullptr;
    offer.badgeText =
        !installable ? BadNoticeText : offer.fit == ModRegistryFit::Compatible ? OkNoticeText : NoticeText;
    offer.badgeBorder =
        !installable ? BadNoticeBorder : offer.fit == ModRegistryFit::Compatible ? OkNoticeBorder : NoticeBorder;
    return offer;
}

ModRegistryInstallPreview ModsScreen::installPreview(const ModRegistryMod &mod, const RegistryOffer &offer) const
{
    std::map<std::string, ContentModVersion> versions;
    std::map<std::string, std::vector<ContentModRequirement>> requirements;

    // The mods that are on: an installed mod that is off is no requirement met, and nothing turns it off.
    for (const Entry &entry : m_entries)
    {
        if (entry.zip || entry.id == mod.id || !entry.on)
        {
            continue;
        }

        if (const std::optional<ContentModVersion> version = parseContentModVersion(entry.version))
        {
            versions[entry.id] = *version;
        }

        requirements[entry.id] = entry.requirements;
    }

    return offer.pRelease != nullptr ? previewModRegistryInstall(mod.id, *offer.pRelease, versions, requirements)
                                     : ModRegistryInstallPreview();
}

std::vector<std::string> ModsScreen::installPreviewLines(const ModRegistryInstallPreview &preview) const
{
    // A mod by its name: installed, or in the registry's list, else its id.
    const auto name = [this](const std::string &id)
    {
        const std::string installed = nameOf(id);

        if (installed == id && m_pRegistry != nullptr)
        {
            const ModRegistryClient::List list = m_pRegistry->list();
            const ModRegistryMod *pMod = list.pIndex != nullptr ? list.pIndex->find(id) : nullptr;
            return pMod != nullptr ? pMod->name : id;
        }

        return installed;
    };
    std::vector<std::string> lines;

    for (const ContentModRefusal &missing : preview.missing)
    {
        // A required mod that is installed but off: turning it on does when its version is in the range; else the
        // line says the version it needs.
        ContentModRequirement requirement;
        std::optional<ContentModVersion> minimum;

        for (const auto &[key, value] : missing.args)
        {
            requirement.id = key == "mod" ? value : requirement.id;
            minimum = key == "version" ? parseContentModVersion(value) : minimum;
            requirement.belowVersion = key == "below" ? parseContentModVersion(value) : requirement.belowVersion;
        }

        const auto installedOff = std::find_if(m_entries.begin(), m_entries.end(),
            [&requirement](const Entry &entry) { return !entry.zip && !entry.on && entry.id == requirement.id; });
        const std::optional<ContentModVersion> offVersion =
            installedOff != m_entries.end() ? parseContentModVersion(installedOff->version) : std::nullopt;

        if (missing.code == ContentModProblemCode::RequiresMissing && minimum && offVersion)
        {
            requirement.minimumVersion = *minimum;
            std::optional<ContentModRefusal> problem = contentModRequirementVersionProblem(requirement, *offVersion);

            if (!problem)
            {
                lines.push_back(modRequiredOffText(name(requirement.id)));
                continue;
            }

            if (requirement.belowVersion
                && std::none_of(problem->args.begin(), problem->args.end(),
                    [](const std::pair<std::string, std::string> &argument) { return argument.first == "below"; }))
            {
                problem->args.emplace_back("below", requirement.belowVersion->text());
            }

            lines.push_back(modInstallPreviewText(*problem, std::string(), name));
            continue;
        }

        lines.push_back(modInstallPreviewText(missing, std::string(), name));
    }

    for (const ContentModRefusal &dependent : preview.dependents)
    {
        lines.push_back(modInstallPreviewText(dependent, dependent.id, name));
    }

    return lines;
}

std::string ModsScreen::fitText(const ModRegistryRelease &release, ModRegistryFit fit)
{
    switch (fit)
    {
    case ModRegistryFit::Compatible:
        return Engine::tr("Fits");
    case ModRegistryFit::UntestedNewer:
        return Engine::tr("Untested");
    case ModRegistryFit::NeedsNewerGame:
        return Engine::tr("Needs a newer OpenYAMM");
    case ModRegistryFit::OlderMajor:
        return Engine::tr("Made for an older OpenYAMM");
    case ModRegistryFit::MissingWorld:
        for (const std::string &world : release.worlds)
        {
            if (!worldName(world))
            {
                return Engine::tr("Needs {world}", {{"world", Engine::Utf8::upper(world)}});
            }
        }
        break;
    }

    return {};
}

const Engine::ImagePixelsBgra *ModsScreen::registryImage(const std::string &url, int widthLimit)
{
    const auto found = m_registryImages.find(url);

    if (found != m_registryImages.end())
    {
        return found->second ? &*found->second : nullptr;
    }

    // One picture decoded a frame, as on the Installed tab.
    if (m_pRegistry == nullptr || m_decodedThisFrame)
    {
        return nullptr;
    }

    std::vector<uint8_t> bytes;

    if (m_pRegistry->image(url, bytes) != ModRegistryClient::ImageState::Ready)
    {
        return nullptr;
    }

    m_decodedThisFrame = true;
    std::optional<Engine::ImagePixelsBgra> pixels;
    const std::optional<Engine::ImageDimensions> size = Engine::readImageDimensions(bytes);

    // The registry re-encodes every picture; anything larger than it makes is not decoded.
    if (size && size->width > 0 && size->height > 0 && size->width <= ModRegistryImageSideLimit
        && size->height <= ModRegistryImageSideLimit)
    {
        pixels = Engine::decodeImagePixelsBgra(bytes, "registry.png");
    }

    if (pixels)
    {
        shrinkImage(*pixels, widthLimit);
    }
    else
    {
        std::cerr << "Mods: the registry picture " << url << " does not decode\n";
    }

    const auto inserted = m_registryImages.emplace(url, std::move(pixels)).first;
    return inserted->second ? &*inserted->second : nullptr;
}

void ModsScreen::drawLikes(float x, float y, uint64_t likes, uint64_t downloads, float size)
{
    // As the mockup: the brass thumbs-up (the GitHub likes on the mod's page), the count, then the downloads.
    const float unit = designScale();
    const float glyph = size * 0.95f * unit;
    drawTextureColor(std::string(GlyphRoot) + "like.png", {x, y + (size * 1.1f * unit - glyph) / 2, glyph, glyph},
        LikeGlyphColor);
    const float scale = unit * size / std::max(1, fontHeight(Lucida));
    const std::string count = std::to_string(likes);
    // The text wrapper drops edge spaces, so the separator's gaps are measured here.
    const std::string separator = "·";
    const float gap = 4.5f * unit;
    float textX = x + glyph + 3.5f * unit;
    textInRect({textX, y, 100 * unit, size * 1.2f * unit}, count, Lucida, size, LikeCountColor);
    textX += measureTextWidth(Lucida, count, scale) + gap;
    textInRect({textX, y, 20 * unit, size * 1.2f * unit}, separator, Lucida, size, LikeSeparatorColor);
    textX += measureTextWidth(Lucida, separator, scale) + gap;
    textInRect({textX, y, 150 * unit, size * 1.2f * unit},
        Engine::trn("{count} download", "{count} downloads", downloads, {{"count", int64_t(downloads)}}), Lucida,
        size, MutedColor);
}

bool ModsScreen::drawBrowseMessage(const std::string &heading, const std::string &line, const std::string &buttonText,
    const std::string &note)
{
    const Rect area = designRect("ModsEmpty");
    const float unit = designScale();
    const float seal = 40 * unit;
    drawTexture("hud_x2/menus/omenu_seal.png", {area.x + (area.width - seal) / 2, area.y, seal, seal});
    const Rect wide = {area.x - 130 * unit, area.y, area.width + 260 * unit, area.height};
    textInRect({wide.x, area.y + 48 * unit, wide.width, 20 * unit}, heading, Fondamento, 16.53f, HeadingColor, true);
    textInRect({wide.x, area.y + 73 * unit, wide.width, 24 * unit}, line, Lucida, 9.6f, MutedColor, true);
    bool activated = false;
    float y = area.y + 102 * unit;

    if (!buttonText.empty())
    {
        const float width = std::max(110.0f, smallButtonWidth(buttonText) * 1.3f) * unit;
        activated = button("mods-browse-message", {area.x + (area.width - width) / 2, y, width, 22 * unit},
            buttonText, "button");
        y += 30 * unit;
    }

    if (!note.empty())
    {
        textInRect({wide.x + 40 * unit, y, wide.width - 80 * unit, 26 * unit}, note, Lucida, 8.96f, NoteColor,
            true);
    }

    return activated;
}

void ModsScreen::drawBrowse()
{
    if (m_pRegistry == nullptr)
    {
        openBrowse();
    }

    const ModRegistryClient::List list = m_pRegistry->list();
    const Rect tab = designRect("ModsBrowseTab");
    const Rect countRect = designRect("ModsCount");
    const float unit = designScale();

    if (list.pIndex != nullptr)
    {
        size_t updates = 0;

        for (const ModRegistryMod &mod : list.pIndex->mods)
        {
            updates += offerFor(mod).update ? 1 : 0;
        }

        std::string count = Engine::trn("{count} mod", "{count} mods", uint64_t(list.pIndex->mods.size()),
            {{"count", int64_t(list.pIndex->mods.size())}});

        if (updates > 0)
        {
            count += " · "
                + Engine::trn("{count} update", "{count} updates", uint64_t(updates), {{"count", int64_t(updates)}});
        }

        labelIn("ModsCount", {tab.x + tab.width + 10 * unit, countRect.y,
            countRect.x + countRect.width - (tab.x + tab.width + 10 * unit), countRect.height}, count);
    }

    const ModRegistryMod *pOpen = list.pIndex != nullptr && !m_browseModId.empty()
        ? list.pIndex->find(m_browseModId)
        : nullptr;

    if (pOpen != nullptr)
    {
        drawBrowseDetails(*pOpen, list);
    }
    else if (list.pIndex != nullptr)
    {
        m_browseModId.clear();
        drawBrowseGrid(list);
    }
    else if (!m_pRegistry->hasNetwork())
    {
        drawBrowseMessage(Engine::tr("Mods cannot be fetched here"),
            Engine::tr("Find mods at {site} and put their ZIP into the mods folder.", {{"site", RegistrySite}}), {},
            {});
    }
    else
    {
        bool check = false;

        switch (list.state)
        {
        case ModRegistryClient::ListState::Empty:
        case ModRegistryClient::ListState::Ready:
            check = drawBrowseMessage(Engine::tr("Find new mods"),
                Engine::tr("Every mod in the list was checked and approved before it was added."),
                Engine::tr("Check for mods"), Engine::tr("Checking for mods contacts GitHub."));
            break;
        case ModRegistryClient::ListState::Loading:
            drawBrowseMessage(Engine::tr("Checking for mods..."),
                Engine::tr("The signed mod list comes from {site}.", {{"site", RegistrySite}}), {}, {});
            break;
        case ModRegistryClient::ListState::Failed:
            check = drawBrowseMessage(Engine::tr("The mod list could not be fetched"),
                Engine::tr("Check the connection and try again. Your installed mods are not affected."),
                Engine::tr("Try again"), list.error);
            break;
        case ModRegistryClient::ListState::Refused:
            check = drawBrowseMessage(Engine::tr("The mod list was refused"),
                Engine::tr("Its signature does not match, so nothing from it was used."), Engine::tr("Try again"),
                Engine::tr("This can mean a broken download or a tampered copy. Try again later. Your installed "
                           "mods are not affected."));
            break;
        case ModRegistryClient::ListState::Unreadable:
            check = drawBrowseMessage(Engine::tr("This game cannot read the mod list"),
                Engine::tr("The list is newer than this game. A newer OpenYAMM reads it."), Engine::tr("Try again"),
                {});
            break;
        }

        if (check)
        {
            m_pRegistry->refresh();
        }
    }

    drawBrowseFooter(list);
}

void ModsScreen::drawBrowseGrid(const ModRegistryClient::List &list)
{
    const ModRegistryIndex &index = *list.pIndex;
    const float unit = designScale();
    const std::array<std::pair<ModRegistrySort, std::string>, 4> sorts = {{
        {ModRegistrySort::Likes, Engine::tr("Most liked")},
        {ModRegistrySort::Downloads, Engine::tr("Most downloaded")},
        {ModRegistrySort::Newest, Engine::tr("Newest")},
        {ModRegistrySort::Name, Engine::tr("Name")},
    }};
    std::string sortName;
    std::vector<std::string> sortChoices;

    for (const auto &[sort, name] : sorts)
    {
        sortName = sort == m_browseSort ? name : sortName;
        sortChoices.push_back(name);
    }

    if (selectBox("mods-browse-sort", designRect("ModsBrowseSort"),
            Engine::tr("Sort: {order}", {{"order", sortName}}), true, 9.6f))
    {
        confirm(Engine::tr("Sort the mods"), {}, sortChoices,
            [this, sorts](int choice)
            {
                if (choice >= 0 && size_t(choice) < sorts.size())
                {
                    m_browseSort = sorts[size_t(choice)].first;
                    m_browseScroll = 0;
                }
            },
            true);
    }

    std::string stamp;
    uint32_t stampColor = 0;

    if (list.state == ModRegistryClient::ListState::Loading)
    {
        stamp = Engine::tr("Checking for mods...");
        stampColor = PendingColor;
    }
    else if (list.refreshFailed)
    {
        stamp = Engine::tr("Not refreshed (no connection). The list is from {date}.",
            {{"date", formatUtcDate(index.generated)}});
        stampColor = BadColor;
    }
    else
    {
        stamp = Engine::tr("Mod list from {date}", {{"date", formatUtcDate(index.generated)}});
    }

    label("ModsBrowseStamp", stamp, stampColor);

    const Rect viewport = designRect("ModsBrowseGrid");
    const Rect card = designRect("ModsBrowseCard");
    constexpr float CardGapX = 9.6f;
    constexpr float CardGapY = 6.4f;
    const float cardHeight = card.height / unit;
    const std::vector<size_t> order = sortModRegistryMods(index.mods, m_browseSort);
    const size_t rows = (order.size() + 1) / 2;
    const float contentHeight = float(rows) * (cardHeight + CardGapY);
    scrollViewport(viewport, contentHeight, m_browseScroll, cardHeight + CardGapY);
    clipTo(viewport);

    if (order.empty())
    {
        textInRect({viewport.x, viewport.y + 40 * unit, viewport.width, 14 * unit},
            Engine::tr("The registry lists no mods yet."), Lucida, 9.6f, MutedColor, true);
    }

    for (size_t place = 0; place < order.size(); ++place)
    {
        const Rect rect = {viewport.x + float(place % 2) * (card.width + CardGapX * unit),
            viewport.y + (float(place / 2) * (cardHeight + CardGapY) - m_browseScroll) * unit, card.width,
            card.height};

        if (rect.y + rect.height < viewport.y || rect.y > viewport.y + viewport.height)
        {
            continue;
        }

        drawBrowseCard(index.mods[order[place]], place, rect);

        if (!m_browseModId.empty())
        {
            break;
        }
    }

    clipTo(std::nullopt);
    revealFocus(viewport, m_browseScroll);
}

void ModsScreen::drawBrowseCard(const ModRegistryMod &mod, size_t index, const Rect &rect)
{
    const float unit = designScale();
    const auto at = [&](float x, float y, float width, float height)
    { return Rect{rect.x + x * unit, rect.y + y * unit, width * unit, height * unit}; };
    const RegistryOffer offer = offerFor(mod);

    if (button("mods-card-" + std::to_string(index), rect, "", "save_row"))
    {
        m_browseModId = mod.id;
        m_browsePicture = 0;
        m_browseDetailScroll = 0;
    }

    drawPicture(mod.preview.thumb, registryImage(mod.preview.thumb, ImageWidthLimit), at(5.9f, 5.3f, 92.3f, 52.3f),
        false);
    const float width = rect.width / unit;
    const float textLeft = 106.0f;
    const float textWidth = width - textLeft - 8;
    float nameWidth = textWidth;
    float afterName = 0;
    const float badgeScale = unit * 8.32f / std::max(1, fontHeight(Lucida));

    // An example mod's badge beside its name, the author after both when there is room.
    if (mod.example)
    {
        const std::string badge = Engine::tr("Example");
        const float badgeWidth = measureTextWidth(Lucida, badge, badgeScale) / unit + 9.6f;
        nameWidth = std::min(textWidth - badgeWidth - 4,
            std::ceil(measureTextWidth(Arrus, mod.name, unit * 13.44f / std::max(1, fontHeight(Arrus))) / unit) + 0.5f);
        drawBadge(rect.x + (textLeft + nameWidth + 4) * unit, rect.y + 7.5f * unit, badge, GreyText, GreyBorder, 0);
        afterName = nameWidth + 4 + badgeWidth;
    }
    else
    {
        nameWidth = std::min(textWidth,
            std::ceil(measureTextWidth(Arrus, mod.name, unit * 13.44f / std::max(1, fontHeight(Arrus))) / unit) + 0.5f);
        afterName = nameWidth;
    }

    textInRect(at(textLeft, 4.5f, nameWidth, 15), mod.name, Arrus, 13.44f, IvoryColor);

    if (afterName + 12 < textWidth)
    {
        textInRect(at(textLeft + afterName + 6, 6.5f, textWidth - afterName - 6, 12), mod.author, Lucida, 8.96f,
            MutedColor);
    }

    textInRect(at(textLeft, 21.5f, textWidth, 22), mod.summary, Lucida, 9.28f, TextColor);
    drawLikes(rect.x + textLeft * unit, rect.y + 46.5f * unit, mod.likes, mod.downloads, 9.28f);
    const float badgeWidth = measureTextWidth(Lucida, offer.badge, badgeScale) + 9.6f * unit;
    drawBadge(rect.x + rect.width - 8 * unit - badgeWidth, rect.y + 46 * unit, offer.badge, offer.badgeText,
        offer.badgeBorder, offer.badgeFill);
}

void ModsScreen::drawBrowseDetails(const ModRegistryMod &mod, const ModRegistryClient::List &list)
{
    const float unit = designScale();
    const RegistryOffer offer = offerFor(mod);
    std::vector<const ModRegistryPicture *> pictures;

    for (const ModRegistryPicture &picture : mod.gallery)
    {
        pictures.push_back(&picture);
    }

    if (pictures.empty())
    {
        pictures.push_back(&mod.preview);
    }

    // Left and Right step through the pictures.
    if (!modalOpen())
    {
        const int step = int(keyPressed(SDL_SCANCODE_RIGHT)) - int(keyPressed(SDL_SCANCODE_LEFT));
        m_browsePicture = size_t(std::clamp(int(m_browsePicture) + step, 0, int(pictures.size()) - 1));
    }

    m_browsePicture = std::min(m_browsePicture, pictures.size() - 1);
    const ModRegistryPicture &shown = *pictures[m_browsePicture];
    // The full picture once it is there, its thumbnail until then.
    const Engine::ImagePixelsBgra *pFull = registryImage(shown.url, RegistryPictureWidthLimit);
    drawPicture(pFull != nullptr ? shown.url : shown.thumb,
        pFull != nullptr ? pFull : registryImage(shown.thumb, ImageWidthLimit), designRect("ModsBrowsePreview"),
        false);
    const Rect caption = designRect("ModsBrowseCaption");
    const std::string counter = Engine::tr("{index} of {count}",
        {{"index", int64_t(m_browsePicture + 1)}, {"count", int64_t(pictures.size())}});
    textInRect({caption.x, caption.y, caption.width - 50 * unit, caption.height}, shown.caption, Lucida, 9.28f,
        MutedColor);
    textInRect({caption.x + caption.width - 50 * unit, caption.y, 50 * unit, caption.height}, counter, Lucida, 9.28f,
        MutedColor, true);

    if (pictures.size() > 1)
    {
        const Rect strip = designRect("ModsBrowseThumbs");
        constexpr float ThumbGap = 5.3f;
        const float thumbWidth = std::min(61.9f,
            (strip.width / unit - ThumbGap * float(pictures.size() - 1)) / float(pictures.size()));
        const float thumbHeight = thumbWidth * 9 / 16;

        for (size_t index = 0; index < pictures.size(); ++index)
        {
            const Rect thumb = {strip.x + float(index) * (thumbWidth + ThumbGap) * unit, strip.y + unit,
                thumbWidth * unit, thumbHeight * unit};

            if (hotspot("mods-browse-picture-" + std::to_string(index), thumb).activated)
            {
                m_browsePicture = index;
            }

            drawPicture(pictures[index]->thumb, registryImage(pictures[index]->thumb, ImageWidthLimit), thumb,
                index != m_browsePicture);

            if (index == m_browsePicture)
            {
                outline({thumb.x - unit, thumb.y - unit, thumb.width + 2 * unit, thumb.height + 2 * unit},
                    PictureSelected);
                outline(thumb, PictureSelected);
            }
        }
    }

    // The right column: name, facts, likes, what Install does.
    labelIn("ModsDetailName", designRect("ModsBrowseName"), mod.name);
    const ModRegistryRelease *pFacts = offer.pRelease != nullptr ? offer.pRelease : &mod.releases.front();
    std::vector<std::string> worldNames;

    for (const std::string &world : pFacts->worlds)
    {
        worldNames.push_back(worldName(world).value_or(Engine::Utf8::upper(world)));
    }

    std::string meta = pFacts->version;

    for (const std::string &part : {mod.author, joined(worldNames)})
    {
        meta += part.empty() ? "" : " · " + part;
    }

    labelIn("ModsDetailMeta", designRect("ModsBrowseMeta"), meta);
    const Rect stats = designRect("ModsBrowseStats");
    drawLikes(stats.x, stats.y + 3 * unit, mod.likes, mod.downloads, 9.6f);
    const std::string likeText = Engine::tr("Like or comment on the website");
    const float likeWidth = smallButtonWidth(likeText) * unit;

    if (smallButton("mods-browse-like", {stats.x + stats.width - likeWidth, stats.y, likeWidth,
            SmallButtonHeight * unit}, likeText, ButtonText))
    {
        openRegistryPage(mod.page);
    }

    const Rect actions = designRect("ModsBrowseActions");
    float x = actions.x;
    x += drawBadge(x, actions.y + 2.75f * unit, offer.badge, offer.badgeText, offer.badgeBorder, offer.badgeFill)
        + 6 * unit;
    const bool busy = m_followingInstall;

    if (offer.pInstalled != nullptr && !offer.update)
    {
        const std::string text = Engine::tr("Show on Installed");
        const float width = smallButtonWidth(text) * unit;

        if (smallButton("mods-browse-show", {x, actions.y, width, SmallButtonHeight * unit}, text, ButtonText))
        {
            m_tab = Tab::Installed;
            m_selectedId = mod.id;
            m_selectedZip = false;
            m_selectedPicture = 0;
            m_detailScroll = 0;
            m_revealSelection = true;
        }
    }
    else if (offer.pRelease != nullptr)
    {
        const std::string text = offer.update
            ? Engine::tr("Update to {version}", {{"version", offer.pRelease->version}})
            : Engine::tr("Install");
        const float width = smallButtonWidth(text) * unit;

        if (smallButton("mods-browse-install", {x, actions.y, width, SmallButtonHeight * unit}, text, PrimaryText,
                !busy))
        {
            requestRegistryInstall(mod, offer);
        }

        char megabytes[32] = {};
        std::snprintf(megabytes, sizeof(megabytes), "%.1f", double(offer.pRelease->size) / 1000000.0);
        textInRect({x + width + 6 * unit, actions.y, actions.x + actions.width - x - width - 6 * unit,
                       SmallButtonHeight * unit},
            Engine::tr("{megabytes} MB", {{"megabytes", std::string(megabytes)}}), Lucida, 9.28f, MutedColor);
    }

    const Rect viewport = designRect("ModsBrowseDetailViewport");
    scrollViewport(viewport, m_browseDetailHeight, m_browseDetailScroll, 33);
    clipTo(viewport);
    const float end = drawBrowseSections(mod, offer, list, viewport.x,
        viewport.y - m_browseDetailScroll * unit, viewport.width - 12 * unit);
    m_browseDetailHeight = (end - viewport.y) / unit + m_browseDetailScroll;
    clipTo(std::nullopt);
    revealFocus(viewport, m_browseDetailScroll);
}

float ModsScreen::drawBrowseSections(const ModRegistryMod &mod, const RegistryOffer &offer,
    const ModRegistryClient::List &list, float x, float y, float width)
{
    const float unit = designScale();
    const auto section = [&](const std::string &title)
    {
        y += 6 * unit;
        textInRect({x, y, width, 9 * unit}, Engine::Utf8::upper(title), Lucida, 8.32f, LabelColor);
        y += 12 * unit;
        drawSolidRect({x, y, width, std::max(1.0f, unit * 0.6f)}, RuleColor);
        y += 4.5f * unit;
    };
    const auto notice = [&](const std::string &text, bool bad)
    {
        y += drawNotice(x, y, width, text, bad ? BadNoticeText : NoticeText, bad ? BadNoticeBorder : NoticeBorder,
                 bad ? BadNoticeFill : NoticeFill, "diamond")
            + 6 * unit;
    };

    if (mod.example)
    {
        const std::string line = Engine::tr("An example mod for modders. Small and not meant as a full adventure.");
        const float height = textBlockHeight(line, Lucida, 9.6f, width);
        textInRect({x, y, width, height + unit}, line, Lucida, 9.6f, MutedColor);
        y += height + 6 * unit;
    }

    if (offer.update)
    {
        notice(Engine::tr("Version {version} is out. Saves made with {current} need {current}; after the update, "
                          "Roll back on the Installed tab brings it back.",
                   {{"version", offer.pRelease->version}, {"current", offer.pInstalled->version}}),
            false);
    }
    else if (offer.pRelease == nullptr && offer.pInstalled == nullptr)
    {
        switch (offer.fit)
        {
        case ModRegistryFit::NeedsNewerGame:
            notice(Engine::tr("It needs a newer OpenYAMM. Update the game to install it."), true);
            break;
        case ModRegistryFit::OlderMajor:
            notice(Engine::tr("It was made for an older OpenYAMM and does not install on this one."), true);
            break;
        case ModRegistryFit::MissingWorld:
            notice(Engine::tr("It needs a world this game does not have: {badge}.", {{"badge", offer.badge}}), true);
            break;
        case ModRegistryFit::Compatible:
        case ModRegistryFit::UntestedNewer:
            break;
        }
    }
    else if (offer.pInstalled == nullptr && offer.fit == ModRegistryFit::UntestedNewer)
    {
        notice(Engine::tr("It was made for an earlier version of the game's mod format. It should work, but it was "
                          "not tested on this version."),
            false);
    }

    // The selection this install would leave: the mods it needs that are missing or at another version, and the
    // installed mods that would not take this version.
    if (offer.pRelease != nullptr && (offer.pInstalled == nullptr || offer.update))
    {
        const std::vector<std::string> lines = installPreviewLines(installPreview(mod, offer));

        if (!lines.empty())
        {
            std::string text;

            for (const std::string &line : lines)
            {
                text += (text.empty() ? "" : "\n") + line;
            }

            notice(text, true);
        }
        else if (!offer.pRelease->requirements.empty())
        {
            std::vector<std::string> required;

            for (const ModRegistryRequirement &requirement : offer.pRelease->requirements)
            {
                required.push_back(nameOf(requirement.mod));
            }

            notice(Engine::tr("It needs {mods}, which you have. Turn them on above it.", {{"mods", joined(required)}}),
                false);
        }
    }

    if (!mod.description.empty())
    {
        section(Engine::tr("About"));

        for (const std::string &paragraph : contentModListingParagraphs(mod.description))
        {
            const float height = textBlockHeight(paragraph, Arrus, 10.88f, width);
            textInRect({x, y, width, height + unit}, paragraph, Arrus, 10.88f, TextColor);
            y += height + 5 * unit;
        }
    }

    if (!mod.adds.empty())
    {
        section(Engine::tr("Adds"));

        for (const std::string &line : mod.adds)
        {
            const float height = textBlockHeight(line, Arrus, 11.52f, width - 11 * unit);
            drawTextureColor(std::string(GlyphRoot) + "diamond.png",
                {x + 1.5f * unit, y + 3.2f * unit, 5.5f * unit, 5.5f * unit}, 0xff77aec6u);
            textInRect({x + 11 * unit, y, width - 11 * unit, height + unit}, line, Arrus, 11.52f, TextColor);
            y += height + 3 * unit;
        }
    }

    section(Engine::tr("Versions"));
    const float badgeScale = unit * 8.32f / std::max(1, fontHeight(Lucida));
    const auto mounted = [this](const std::string &world) { return worldName(world).has_value(); };

    for (const ModRegistryRelease &release : mod.releases)
    {
        std::string badge;
        uint32_t badgeText = GreyText;
        uint32_t badgeBorder = GreyBorder;
        const ModRegistryFit fit =
            classifyModRegistryRelease(release, ContentModApiMajor, ContentModApiMinor, mounted);

        if (offer.pInstalled != nullptr && offer.pInstalled->version == release.version)
        {
            badge = Engine::tr("Installed");
        }
        else if (&release == offer.pRelease)
        {
            badge = offer.update ? Engine::tr("Update") : Engine::tr("Newest");
            badgeText = offer.update ? GoldColor : OkNoticeText;
            badgeBorder = offer.update ? GoldBorder : OkNoticeBorder;
        }
        else if (!isInstallableModRegistryFit(fit))
        {
            badge = fitText(release, fit);
            badgeText = BadNoticeText;
            badgeBorder = BadNoticeBorder;
        }
        else
        {
            badge = Engine::tr("Older");
        }

        textInRect({x + 2 * unit, y, 60 * unit, 14 * unit}, release.version, Arrus, 11.52f, TextColor);
        textInRect({x + 62 * unit, y, 120 * unit, 14 * unit},
            release.published.empty() ? std::string() : formatUtcDate(release.published), Lucida, 9.28f, MutedColor);
        const float badgeWidth = measureTextWidth(Lucida, badge, badgeScale) + 9.6f * unit;
        drawBadge(x + width - badgeWidth - 2 * unit, y + 1.5f * unit, badge, badgeText, badgeBorder, 0);
        y += 16 * unit;
        drawSolidRect({x, y, width, std::max(1.0f, unit * 0.6f)}, 0x33538295u);
        y += 3 * unit;
    }

    const ModRegistryModComments *pComments = nullptr;

    if (list.pComments != nullptr)
    {
        const auto found = list.pComments->find(mod.id);
        pComments = found != list.pComments->end() ? &found->second : nullptr;
    }

    const uint64_t commentCount = pComments != nullptr ? pComments->count : 0;
    section(Engine::tr("Latest comments") + " · " + std::to_string(commentCount));

    if (pComments == nullptr || pComments->latest.empty())
    {
        textInRect({x, y, width, 12 * unit}, Engine::tr("No comments yet."), Lucida, 9.28f, MutedColor);
        y += 15 * unit;
    }
    else
    {
        // The newest first, a few of them; the rest are on the website.
        size_t shown = 0;

        for (auto comment = pComments->latest.rbegin(); comment != pComments->latest.rend() && shown < 5;
             ++comment, ++shown)
        {
            const float authorScale = unit * 8.96f / std::max(1, fontHeight(Lucida));
            const float authorWidth = measureTextWidth(Lucida, comment->author, authorScale);
            textInRect({x, y, authorWidth + unit, 11 * unit}, comment->author, Lucida, 8.96f, LabelColor);
            textInRect({x + authorWidth + 6 * unit, y, width - authorWidth - 6 * unit, 11 * unit},
                formatUtcDate(comment->date), Lucida, 8.96f, MutedColor);
            y += 12 * unit;
            const float height = textBlockHeight(comment->text, Arrus, 10.88f, width);
            textInRect({x, y, width, height + unit}, comment->text, Arrus, 10.88f, TextColor);
            y += height + 5 * unit;
            drawSolidRect({x, y, width, std::max(1.0f, unit * 0.6f)}, 0x33538295u);
            y += 5 * unit;
        }
    }

    const std::string commentText = Engine::tr("Comment on the website");
    const float commentWidth = smallButtonWidth(commentText) * unit;

    if (smallButton("mods-browse-comment", {x, y, commentWidth, SmallButtonHeight * unit}, commentText, ButtonText))
    {
        openRegistryPage(mod.page);
    }

    y += SmallButtonHeight * unit + 6 * unit;
    return y;
}

void ModsScreen::drawBrowseFooter(const ModRegistryClient::List &list)
{
    const bool details = !m_browseModId.empty();

    if (action("ModsBackButton", true, Engine::tr("Back")) || (!modalOpen() && keyPressed(SDL_SCANCODE_ESCAPE)))
    {
        if (details)
        {
            m_browseModId.clear();
            return;
        }

        m_setup.back();
        return;
    }

    std::string note;

    if (details)
    {
        note = Engine::tr("Back returns to the cards.");
    }
    else if (list.pIndex != nullptr)
    {
        note = Engine::tr("Installed mods stay off until you turn them on.");
    }
    else if (list.state == ModRegistryClient::ListState::Empty && m_pRegistry->hasNetwork())
    {
        note = Engine::tr("Nothing is fetched until you press Check for mods.");
    }

    label("ModsFooterNote", note);

    if (!details && list.pIndex != nullptr
        && action("ModsRefreshButton", list.state != ModRegistryClient::ListState::Loading, Engine::tr("Refresh")))
    {
        m_pRegistry->refresh();
    }
}

void ModsScreen::requestRegistryInstall(const ModRegistryMod &mod, const RegistryOffer &offer)
{
    if (offer.pRelease == nullptr)
    {
        return;
    }

    const std::string id = mod.id;
    const std::string name = mod.name;
    const std::string version = offer.pRelease->version;
    // What it replaces, the saves made with the installed version, what else the player must install or turn on and
    // what this one turns off, said before anything is downloaded.
    const ContentModReplacement replacement = contentModReplacement(m_setup.modsRoot, m_setup.savesFolder, id);
    const ModInstallQuestion question = modInstallQuestion(name, replacement.installedVersion, version,
        replacement.listed, replacement.affectedSaves, installPreviewLines(installPreview(mod, offer)));

    if (!question.ask)
    {
        startRegistryInstall(id, name, version);
        return;
    }

    confirm(question.title, question.body, {Engine::tr("Cancel"), question.confirm},
        [this, id, name, version](int choice)
        {
            if (choice == 1)
            {
                startRegistryInstall(id, name, version);
            }
        });
}

void ModsScreen::startRegistryInstall(const std::string &id, const std::string &name, const std::string &version)
{
    if (m_pRegistry == nullptr || !m_pRegistry->install(id, version))
    {
        return;
    }

    m_installName = name;
    m_followingInstall = true;
    confirm(Engine::tr("Installing {mod}", {{"mod", name}}), Engine::tr("Starting the download..."),
        {Engine::tr("Cancel")},
        [this](int)
        {
            m_pRegistry->cancelInstall();
            m_followingInstall = false;
        });
}

void ModsScreen::followRegistryInstall()
{
    if (m_pRegistry == nullptr)
    {
        return;
    }

    const ModRegistryClient::InstallStatus status = m_pRegistry->installStatus();

    if (status.stage == ModRegistryClient::InstallStage::Idle)
    {
        return;
    }

    if (status.stage == ModRegistryClient::InstallStage::Downloading
        || status.stage == ModRegistryClient::InstallStage::Installing)
    {
        if (m_followingInstall && modalOpen())
        {
            const auto megabytes = [](uint64_t bytes)
            {
                char text[32] = {};
                std::snprintf(text, sizeof(text), "%.1f", double(bytes) / 1000000.0);
                return std::string(text);
            };
            setModalBody(status.stage == ModRegistryClient::InstallStage::Downloading
                    ? Engine::tr("Downloading: {done} of {total} MB",
                          {{"done", megabytes(status.doneBytes)}, {"total", megabytes(status.totalBytes)}})
                        + "\n"
                        + Engine::tr("Its size and checksum are checked against the signed mod list before "
                                     "anything is installed.")
                    : Engine::tr("Checked. Checking the mod's files and installing it..."));
        }

        return;
    }

    if (m_followingInstall)
    {
        closeConfirmation();
        m_followingInstall = false;
    }

    m_pRegistry->clearInstallStatus();
    m_images.clear();
    rescan();

    if (status.stage == ModRegistryClient::InstallStage::Done)
    {
        m_freshId = status.result.updated ? std::string() : status.result.id;
        m_selectedId = status.result.id;
        m_selectedZip = false;
        m_selectedPicture = 0;
        m_detailScroll = 0;
        m_revealSelection = true;
        // The state the mod keeps: a new one is off, an update keeps its own (the installer never turns one on).
        const ModsDialogText text = modInstalledText(m_installName, status.result.updated, status.result.enabled);
        confirm(text.title, text.body, {Engine::tr("Stay here"), Engine::tr("Go to Installed")},
            [this](int choice)
            {
                if (choice == 1)
                {
                    m_tab = Tab::Installed;
                }
            });
        return;
    }

    std::string reason;

    switch (status.failure)
    {
    case ModRegistryClient::InstallFailure::Cancelled:
        return;
    case ModRegistryClient::InstallFailure::NotInstallable:
        reason = Engine::tr("This release does not install on this game.");
        break;
    case ModRegistryClient::InstallFailure::Download:
        reason = Engine::tr("The download failed. Check the connection and try again.");
        break;
    case ModRegistryClient::InstallFailure::Checksum:
        reason = Engine::tr("The download does not match the signed mod list, so nothing was installed.");
        break;
    case ModRegistryClient::InstallFailure::WrongMod:
        reason = Engine::tr("The download holds another mod than the list says, so nothing was installed.");
        break;
    case ModRegistryClient::InstallFailure::Installer:
    case ModRegistryClient::InstallFailure::None:
        reason = Engine::tr("The game's checks refused the mod, so nothing was installed.");
        break;
    }

    confirm(Engine::tr("The mod could not be installed"),
        reason + "\n" + Engine::tr("The game's log file, openyamm.log, says why."), {Engine::tr("OK")}, [](int) {});
}

void ModsScreen::openRegistryPage(const std::string &url)
{
    // Only the registry's own pages (the index checks them).
    if (!url.starts_with(ModRegistrySiteUrl))
    {
        return;
    }

    if (!SDL_OpenURL(url.c_str()))
    {
        std::cerr << "Mods: the browser did not open " << url << ": " << SDL_GetError() << '\n';
        confirm(Engine::tr("Open this address in your browser"), url, {Engine::tr("Close")}, [](int) {}, true);
    }
}

void ModsScreen::install(const std::filesystem::path &source)
{
    ContentModInstallResult result;
    std::string error;

    if (!installContentMod(source, m_setup.modsRoot, result, error, ContentModPublishStop::None, publishHooks()))
    {
        std::cerr << "Mods: " << source.generic_string() << " was not installed: " << error << '\n';
        confirm(Engine::tr("The mod could not be installed"),
            Engine::tr("The game's log file, openyamm.log, says why."), {Engine::tr("OK")}, [](int) {});
        rescan();
        return;
    }

    std::cout << "Mods: installed " << result.id << " " << result.version << " from " << source.generic_string()
              << (result.updated ? " (update of " + result.previousVersion + ")" : std::string()) << '\n';
    m_freshId = result.updated ? std::string() : result.id;
    m_selectedId = result.id;
    m_selectedZip = false;
    m_selectedPicture = 0;
    m_detailScroll = 0;
    // A changed folder's pictures are read again.
    m_images.clear();
    rescan();
}

void ModsScreen::apply(bool succeeded, const std::string &what, const std::string &error)
{
    if (!succeeded)
    {
        std::cerr << "Mods: " << what << " failed: " << error << '\n';
        confirm(Engine::tr("The mods folder could not be changed"),
            Engine::tr("The game's log file, openyamm.log, says why."), {Engine::tr("OK")}, [](int) {});
    }

    m_images.clear();
    rescan();
}

void ModsScreen::requestInstallFromFile()
{
    m_filePick = std::make_shared<FilePick>();
    static const SDL_DialogFileFilter Filters[] = {{"Mod (ZIP)", "zip"}};
    SDL_ShowOpenFileDialog(
        [](void *pUserData, const char *const *pFileList, int)
        {
            std::unique_ptr<std::shared_ptr<FilePick>> pPick(static_cast<std::shared_ptr<FilePick> *>(pUserData));
            std::lock_guard lock((*pPick)->mutex);

            if (pFileList != nullptr && pFileList[0] != nullptr)
            {
                (*pPick)->file = std::filesystem::path(pFileList[0]);
            }

            (*pPick)->finished = true;
        },
        new std::shared_ptr<FilePick>(m_filePick), nullptr, Filters, 1, nullptr, false);
}

void ModsScreen::finishInstallFromFile()
{
    if (m_filePick == nullptr)
    {
        return;
    }

    std::optional<std::filesystem::path> file;
    {
        std::lock_guard lock(m_filePick->mutex);

        if (!m_filePick->finished)
        {
            return;
        }

        file = m_filePick->file;
    }
    m_filePick.reset();

    if (file)
    {
        requestInstall(*file);
    }
}

void ModsScreen::requestRemove(const Entry &entry)
{
    const std::string id = entry.id;
    confirm(Engine::tr("Remove {mod}?", {{"mod", entry.name}}),
        Engine::tr("Its files are taken out of the mods folder.") + "\n"
            + affectedSavesText(entry.id, entry.name, entry.version),
        {Engine::tr("Cancel"), Engine::tr("Remove")},
        [this, id](int choice)
        {
            if (choice == 1)
            {
                std::string error;
                apply(removeContentMod(m_setup.modsRoot, id, error, publishHooks()), "removing " + id, error);
            }
        });
}

void ModsScreen::requestInstall(const std::filesystem::path &source)
{
    std::string id;
    std::string version;
    std::string error;

    // A file that names no mod is refused by the installer, which says why.
    if (!readContentModPackageIdentity(source, id, version, error) || !isValidNamedModId(id))
    {
        install(source);
        return;
    }

    // A mod by the name its row shows: installed, or the ZIP's own.
    const auto row = std::find_if(m_entries.begin(), m_entries.end(),
        [&source](const Entry &entry) { return entry.zip && entry.source == source && !entry.name.empty(); });
    const std::string name = row != m_entries.end() && nameOf(id) == id ? row->name : nameOf(id);
    const ContentModReplacement replacement = contentModReplacement(m_setup.modsRoot, m_setup.savesFolder, id);
    const ModInstallQuestion question = modInstallQuestion(name, replacement.installedVersion, version,
        replacement.listed, replacement.affectedSaves, {});

    if (!question.ask)
    {
        install(source);
        return;
    }

    confirm(question.title, question.body, {Engine::tr("Cancel"), question.confirm},
        [this, source](int choice)
        {
            if (choice == 1)
            {
                install(source);
            }
        });
}

std::string ModsScreen::affectedSavesText(const std::string &id, const std::string &name,
    const std::string &version) const
{
    return modAffectedSavesText(name, version, scanSaveContentMods(m_setup.savesFolder).savesNaming(id, version));
}

ContentModPublishHooks ModsScreen::publishHooks() const
{
    return contentModArchiveHooks(m_setup.savesFolder);
}

void ModsScreen::clipTo(const std::optional<Rect> &rect)
{
    m_clip = rect;
    setDesignClip(rect);
}
} // namespace OpenYAMM::Game
