#pragma once

#include "game/arcomage/ArcomageAi.h"
#include "game/arcomage/ArcomageRules.h"
#include "game/audio/SoundIds.h"
#include "game/ui/MenuScreenBase.h"

#include <array>
#include <optional>
#include <random>
#include <vector>

namespace OpenYAMM::Game
{
class GameAudioSystem;

class ArcomageScreen : public MenuScreenBase
{
public:
    ArcomageScreen(
        const Engine::AssetFileSystem &assetFileSystem,
        GameAudioSystem *pGameAudioSystem,
        const ArcomageLibrary &library,
        uint32_t houseId,
        const std::string &playerName,
        const std::string &opponentName,
        int winGoldReward,
        uint32_t randomSeed);

    AppMode mode() const override;

    bool shouldClose() const;
    const ArcomageState &state() const;

private:
    enum class CardAnimationKind : uint8_t
    {
        None = 0,
        PlayCard,
        DiscardCard,
    };

    struct LogicalLayout
    {
        float rootX = 0.0f;
        float rootY = 0.0f;
        float scale = 1.0f;
    };

    struct HandCardPlacement
    {
        size_t handIndex = 0;
        Rect logicalRect = {};
    };

    struct CardAnimation
    {
        CardAnimationKind kind = CardAnimationKind::None;
        size_t playerIndex = 0;
        size_t handIndex = 0;
        size_t shownCardIndex = 0;
        uint32_t cardId = 0;
        std::optional<size_t> concealedHandIndex;
        Rect originRect = {};
        float elapsedSeconds = 0.0f;
        // The previous turn's cards this move took off the table; they slide back to the deck.
        std::array<std::optional<ArcomagePlayedCard>, 10> clearedTableCards = {};
        // A played card's effects show when it reaches the centre: until then the counters show this state.
        std::optional<ArcomageState> preImpactState;
    };

    // Cards dealt at the start of a turn fly from the deck one after another.
    struct DrawAnimation
    {
        size_t playerIndex = 0;
        std::vector<size_t> handIndices;
        float elapsedSeconds = 0.0f;
    };

    struct SparkBurst
    {
        float x = 0.0f;
        float y = 0.0f;
        int remainingSparks = 0;
        bool gain = false;
    };

    struct Spark
    {
        float x = 0.0f;
        float y = 0.0f;
        float speedX = 0.0f;
        float speedY = 0.0f;
        int remainingTicks = 0;
        bool gain = false;
        bool large = false;
    };

    void drawScreen(float deltaSeconds) override;
    Rect scaleLogicalRect(const LogicalLayout &layout, const Rect &logicalRect) const;
    MenuScreenBase::SourceRect cardSourceRect(const ArcomageCardDefinition &card) const;
    Rect shownCardLogicalRect(size_t index) const;
    Rect handCardLogicalRect(
        const ArcomagePlayerState &player,
        size_t handIndex,
        std::optional<size_t> hoveredHandIndex) const;
    void drawBuildings(const LogicalLayout &layout);
    void drawPanels(const LogicalLayout &layout);
    void drawShownCards(const LogicalLayout &layout);
    void drawAnimatedCard(const LogicalLayout &layout);
    void drawClearedTableCards(const LogicalLayout &layout);
    void drawDealtCard(const LogicalLayout &layout);
    void drawSparks(const LogicalLayout &layout);
    void drawDigits(
        const LogicalLayout &layout,
        int value,
        float logicalX,
        float logicalY,
        const SourceRect &zeroDigit,
        float advance);
    const ArcomagePlayerState &displayedPlayer(size_t playerIndex) const;
    std::vector<HandCardPlacement> drawCurrentHand(const LogicalLayout &layout);
    void drawScreenText(
        const LogicalLayout &layout,
        const std::string &fontName,
        const std::string &text,
        float logicalX,
        float logicalY,
        bool centered,
        uint32_t colorAbgr = 0xffffffffu,
        float scale = 1.0f);
    void updateHumanInput(const LogicalLayout &layout, const std::vector<HandCardPlacement> &handPlacements);
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    void updateAndroidHumanInput(
        const LogicalLayout &layout,
        const std::vector<HandCardPlacement> &handPlacements);
#endif
    void updateAiTurn(float deltaSeconds);
    void updateResultDelay(float deltaSeconds);
    void updateCardAnimation(float deltaSeconds);
    void applyCardImpact();
    void updateDrawAnimation(float deltaSeconds);
    void startDrawAnimation(const ArcomageState &previousState);
    bool isDealtCardPending(size_t playerIndex, size_t handIndex) const;
    void startSparkBursts(const ArcomageState &previousState, const ArcomageState &currentState);
    void updateSparks(float deltaSeconds);
    void updateFinishInput();
    bool updateResignInput();
    bool hasCardAnimation() const;
    bool isAnimating() const;
    bool startCardAnimation(CardAnimationKind kind, size_t handIndex, const Rect &originRect);
    bool startTurnIfNeeded();
    void playArcomageSound(SoundId soundId) const;
    void playRepeatedArcomageSound(SoundId soundId, int count) const;
    void playResultSound(const ArcomageResult &previousResult, const ArcomageResult &currentResult);
    void playTurnStartSounds(const ArcomageState &previousState, const ArcomageState &currentState);
    void playActionSounds(
        CardAnimationKind kind,
        const ArcomageState &previousState,
        const ArcomageState &currentState);
    void playDeltaSounds(const ArcomageState &previousState, const ArcomageState &currentState) const;
    std::string resultText() const;
    std::string hoveredCardText() const;
    int currentHandCount() const;

    GameAudioSystem *m_pGameAudioSystem = nullptr;
    const ArcomageLibrary *m_pLibrary = nullptr;
    ArcomageRules m_rules;
    ArcomageAi m_ai;
    ArcomageState m_state = {};
    mutable std::optional<size_t> m_hoveredHandIndex;
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    std::optional<size_t> m_androidPressedHandIndex;
#endif
    bool m_escapeLatch = false;
    // Escape asked to resign; a second Escape confirms.
    bool m_resignPrompt = false;
    bool m_shouldClose = false;
    std::optional<CardAnimation> m_cardAnimation;
    std::optional<DrawAnimation> m_drawAnimation;
    std::vector<SparkBurst> m_sparkBursts;
    std::vector<Spark> m_sparks;
    float m_sparkTickSeconds = 0.0f;
    std::mt19937 m_sparkRandom;
    float m_aiDecisionDelaySeconds = 0.0f;
    float m_resultDelaySeconds = 0.0f;
    int m_winGoldReward = 0;
};
}
