#pragma once

#include "game/content/ContentManifest.h"
#include "game/ui/MenuDesignScreen.h"

#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class LoadingOverlayScreen : public MenuDesignScreen
{
public:
    enum class Presentation
    {
        Fullscreen,
        DungeonTransition
    };

    explicit LoadingOverlayScreen(const Engine::AssetFileSystem &assetFileSystem);
    ~LoadingOverlayScreen() override;

    AppMode mode() const override;

    void setPresentation(Presentation presentation);
    void setBackgroundTextureName(const std::string &textureName);
    // How full the bar is, 0 to 1.
    void setProgress(float progress);
    // The page's own progress animation (world.yml loadingAnimations); empty: the loading bar.
    void setProgressLayers(const std::vector<WorldLoadingLayer> &layers);
    bgfx::FrameBufferHandle createTransitionBackground(int width, int height);

private:
    void drawScreen(float deltaSeconds) override;
    void drawTransition();
    void drawHourglass(const Rect &rect);
    // Filled width of the loading bar, in the 640 x 480 units of the page.
    float progressBarFilledWidth();

    Presentation m_presentation = Presentation::Fullscreen;
    std::string m_backgroundTextureName = "loading1";
    float m_progress = 0.0f;
    std::vector<WorldLoadingLayer> m_progressLayers;
    // Read from the bar's artwork when it is first drawn.
    std::optional<std::vector<float>> m_progressRectangleEnds;
    uint64_t m_animationStartTicks = 0;
    bgfx::FrameBufferHandle m_transitionBackground = BGFX_INVALID_HANDLE;
};
}
