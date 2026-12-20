#pragma once

#include "engine/ImageAssetLoader.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/ContentModListing.h"
#include "game/content/ModsFolderState.h"
#include "game/content/NamedMods.h"
#include "game/mods/ModRegistryClient.h"
#include "game/ui/MenuDesignScreen.h"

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
// Whether this build can start itself again (Restart now); elsewhere the button quits the game.
bool gameCanRestartItself();

// The Mods screen of the main menu (devdocs/NAMED_MODS.md, "The Mods screen"; mockups in
// level_generation/ui/mods_page_20261220/): its Installed tab lists the mods folder (each mod with its listing.yml,
// version, author, on or off, its place in the load order and why it is refused) and the mod ZIPs put into the folder
// by hand; it turns mods on and off, orders them, installs, updates, rolls back and removes them through the shared
// installer (ContentModInstaller.h), and says what waits for the next start. Its Browse tab shows the mod registry
// (devdocs/plans/MOD_REGISTRY.md): nothing is fetched until the player asks, the signed index is verified
// (ModRegistryClient.h), and a mod installs through the same installer and stays off. Its frame is menu/mods.yml; the
// rows, cards and details are laid out in code.
class ModsScreen : public MenuDesignScreen
{
  public:
    struct Setup
    {
        std::filesystem::path modsRoot;
        // The saves folder: an update or removal names the saves made with the version it replaces, and keeps that
        // version for them (ContentModArchive.h).
        std::filesystem::path savesFolder;
        // The mods as this start of the game decided them (states and refusals), and its folder state.
        NamedModCatalog startCatalog;
        ModsFolderState startState;
        // What the next start resolves the folder against, to tell which changed mods it would refuse; nullopt when
        // it could not be read (then only this start's refusals are shown).
        std::optional<NamedModResolveContext> resolveContext;
        std::function<void()> back;
        // Restart now (gameCanRestartItself), else Quit.
        std::function<void()> restart;
        // Installs, rollbacks and removals an ended process left half done, as this start finished or undid them
        // (recoverContentModPublications): told once when the screen opens.
        std::vector<ContentModRecovery> recoveries;
    };

    ModsScreen(const Engine::AssetFileSystem &assetFileSystem, GameAudioSystem *pAudio, Setup setup);
    AppMode mode() const override;
    void onEnter() override;

  private:
    struct Entry
    {
        // A mod in the folder, or a ZIP in it that holds no update of an installed mod.
        bool zip = false;
        std::string id;
        std::string name;
        std::string version;
        std::string author;
        std::vector<std::string> worlds;
        std::vector<std::string> requiredMods;
        // Its `requires` with their version ranges (a format 2 mod).
        std::vector<ContentModRequirement> requirements;
        std::vector<std::string> newMaps;
        std::vector<std::string> changedMaps;
        // The mod's folder, or the ZIP.
        std::filesystem::path source;
        bool on = false;
        // Its place among the mods that are on (from 0), when it is on.
        std::optional<size_t> order;
        NamedModState state = NamedModState::Off;
        std::string code;
        ContentModProblemArgs args;
        std::optional<ContentModListing> listing;
        std::optional<ModChangeKind> change;
        // A newer ZIP of it in the mods folder.
        std::filesystem::path updateZip;
        std::string updateVersion;
        // The version kept in .previous for a rollback.
        std::string previousVersion;
        // A ZIP's files read for its row: its pictures by path.
        std::map<std::string, std::string> zipFiles;
    };

    struct FilePick
    {
        std::mutex mutex;
        bool finished = false;
        std::optional<std::filesystem::path> file;
    };

    enum class Tab
    {
        Installed,
        Browse,
    };

    // What a registry mod is to this game: installed or not, the release Install takes, and its badge.
    struct RegistryOffer
    {
        const Entry *pInstalled = nullptr;
        // The newest release that installs here, or null.
        const ModRegistryRelease *pRelease = nullptr;
        // pRelease is newer than the installed version.
        bool update = false;
        // Why the newest release does not install (when pRelease is null).
        ModRegistryFit fit = ModRegistryFit::Compatible;
        std::string badge;
        uint32_t badgeText = 0;
        uint32_t badgeBorder = 0;
        uint32_t badgeFill = 0;
    };

    void drawScreen(float deltaSeconds) override;
    void drawTabs();
    void rescan();
    std::optional<Entry> readZipEntry(const std::filesystem::path &zipPath, std::string &id);
    std::string nameOf(const std::string &id) const;
    const std::optional<std::string> &worldName(const std::string &worldId);
    const Engine::ImagePixelsBgra *image(const Entry &entry, const std::string &path);
    void drawImage(const Entry &entry, const std::string &path, const Rect &rect, bool dim);
    // A picture fitted to cover rect (the seal when there is none yet), clipped to the list's or details' clip.
    void drawPicture(const std::string &key, const Engine::ImagePixelsBgra *pImage, const Rect &rect, bool dim);

    // The Browse tab.
    void openBrowse();
    void drawBrowse();
    // The middle of the tab before a list is there: the seal, a heading, a line, a button and a note; whether the
    // button was pressed.
    bool drawBrowseMessage(const std::string &heading, const std::string &line, const std::string &buttonText,
        const std::string &note);
    void drawBrowseGrid(const ModRegistryClient::List &list);
    void drawBrowseCard(const ModRegistryMod &mod, size_t index, const Rect &rect);
    void drawBrowseDetails(const ModRegistryMod &mod, const ModRegistryClient::List &list);
    // The details' scrolling part from y (pixels); returns where it ends.
    float drawBrowseSections(const ModRegistryMod &mod, const RegistryOffer &offer,
        const ModRegistryClient::List &list, float x, float y, float width);
    void drawBrowseFooter(const ModRegistryClient::List &list);
    RegistryOffer offerFor(const ModRegistryMod &mod);
    // What installing the offer's release would leave of the selection (previewModRegistryInstall over the mods that
    // are on: an installed mod that is off counts as missing), and its sentences: the mods the player must also install
    // or turn on, the mods that are on it would turn off.
    ModRegistryInstallPreview installPreview(const ModRegistryMod &mod, const RegistryOffer &offer) const;
    std::vector<std::string> installPreviewLines(const ModRegistryInstallPreview &preview) const;
    std::string fitText(const ModRegistryRelease &release, ModRegistryFit fit);
    // A picture of the registry by its URL, decoded once it has arrived.
    const Engine::ImagePixelsBgra *registryImage(const std::string &url, int widthLimit);
    void drawLikes(float x, float y, uint64_t likes, uint64_t downloads, float size);
    void requestRegistryInstall(const ModRegistryMod &mod, const RegistryOffer &offer);
    void startRegistryInstall(const std::string &id, const std::string &name, const std::string &version);
    void followRegistryInstall();
    void openRegistryPage(const std::string &url);
    // A badge after a row's version (Turned on, Update 1.1.0) at x, y (pixels); returns its width.
    float drawBadge(float x, float y, const std::string &text, uint32_t textColor, uint32_t borderColor,
        uint32_t fillColor);
    void drawList();
    float rowHeight(const Entry &entry) const;
    void drawRow(size_t index, const Rect &rect);
    void drawDetails(const Entry &entry);
    // A notice box at the top of the details (pixels from y); returns its height.
    float drawNotice(float x, float y, float width, const std::string &text, uint32_t textColor,
        uint32_t borderColor, uint32_t fillColor, const std::string &glyph);
    void drawDetailActions(const Entry &entry);
    void drawEmpty();
    // The button to the mod registry's website, right-aligned ending at right (or centred on it); its width.
    float registryLink(const std::string &id, float right, float y, bool centred);
    void drawFooter();
    // The small buttons of the details: their width for a text (design units), and the button.
    float smallButtonWidth(const std::string &text);
    bool smallButton(const std::string &id, const Rect &rect, const std::string &text, uint32_t textColor,
        bool enabled = true);
    std::string changeText(ModChangeKind kind) const;
    std::string problemText(const Entry &entry, bool full) const;
    void selectEntry(size_t index);
    void install(const std::filesystem::path &source);
    // Every install of a ZIP (the file picker, a ZIP in the mods folder, an Update) asks the one question
    // (modInstallQuestion: what it replaces, downgrades and the same version included, the saves made with the
    // installed version, the state the mod is in afterwards) before install, unless there is nothing to say.
    void requestInstall(const std::filesystem::path &source);
    void apply(bool succeeded, const std::string &what, const std::string &error);
    void requestInstallFromFile();
    void finishInstallFromFile();
    void requestRemove(const Entry &entry);
    // The saves made with the mod's installed version, in a sentence (modAffectedSavesText).
    std::string affectedSavesText(const std::string &id, const std::string &name, const std::string &version) const;
    ContentModPublishHooks publishHooks() const;
    // The list's or the details' clip, kept so that a picture's own clip can be put back.
    void clipTo(const std::optional<Rect> &rect);

    Setup m_setup;
    std::vector<Entry> m_entries;
    std::vector<ModsFolderChange> m_changes;
    // The mods that are on in the order they load, as the folder lists them now.
    std::vector<std::string> m_enabledIds;
    std::string m_enabledListError;
    std::string m_selectedId;
    bool m_selectedZip = false;
    size_t m_selectedPicture = 0;
    // The id of the mod installed last from a file or ZIP while this screen was open (its New badge).
    std::string m_freshId;
    float m_listScroll = 0;
    float m_detailScroll = 0;
    // The details' height at the last frame, for their scroll box.
    float m_detailHeight = 0;
    bool m_revealSelection = false;
    std::map<std::string, std::optional<Engine::ImagePixelsBgra>> m_images;
    bool m_decodedThisFrame = false;
    // A world's name by id; nullopt when this game does not have the world.
    std::map<std::string, std::optional<std::string>> m_worldNames;
    std::shared_ptr<FilePick> m_filePick;
    std::optional<Rect> m_clip;

    Tab m_tab = Tab::Installed;
    // Made when the Browse tab first opens.
    std::unique_ptr<ModRegistryClient> m_pRegistry;
    ModRegistrySort m_browseSort = ModRegistrySort::Likes;
    // The mod whose details are open; empty on the cards.
    std::string m_browseModId;
    size_t m_browsePicture = 0;
    float m_browseScroll = 0;
    float m_browseDetailScroll = 0;
    float m_browseDetailHeight = 0;
    // Registry pictures by URL; nullopt when one does not decode.
    std::map<std::string, std::optional<Engine::ImagePixelsBgra>> m_registryImages;
    // An install from the registry whose progress the open dialog shows.
    bool m_followingInstall = false;
    std::string m_installName;
    bool m_recoveriesTold = false;
};
} // namespace OpenYAMM::Game
