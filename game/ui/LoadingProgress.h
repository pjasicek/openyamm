#pragma once

namespace OpenYAMM::Game
{
// The share of a map load's time that has passed when its stage ends, measured on outdoor and indoor maps
// (OPENYAMM_MAP_LOAD_TIMING=1). Only the pace of the loading bar depends on them.
constexpr float LoadingMapDataFraction = 0.27f;
constexpr float LoadingViewFraction = 0.80f;
constexpr float LoadingSessionFraction = 0.82f;

// How full the loading bar is. The stages of a load are few and uneven, so the bar does not jump to them: it runs at
// the pace that would fill it when the load is expected to end, and every finished stage corrects that expectation.
// It never runs back and is full only when the load is complete.
class LoadingProgress
{
public:
    void begin(double nowSeconds, double expectedSeconds);
    // A stage ended: this fraction of the load's time is behind it.
    void reach(double nowSeconds, float fraction);
    float advance(double nowSeconds);
    void complete();
    float fraction() const;
    double elapsedSeconds(double nowSeconds) const;

private:
    double m_startSeconds = 0.0;
    double m_lastSeconds = 0.0;
    double m_expectedEndSeconds = 0.0;
    double m_expectedSeconds = 0.0;
    float m_reached = 0.0f;
    float m_fraction = 0.0f;
};
}
