#pragma once

namespace OpenYAMM::Game
{
enum class GameplayTouchRole
{
    Hud,
    // A HUD control whose tap clicks on release and whose held finger is a long press, the right button at the
    // finger (the solo action bar's keys: a tap uses one, a long press opens its slot selector).
    HudLongPress,
    Inspect,
    FlyUp,
    FlyDown
};

struct GameplayTouchControl
{
    GameplayTouchRole role = GameplayTouchRole::Hud;
    float x = 0;
    float y = 0;
    float width = 0;
    float height = 0;

    bool contains(float pointX, float pointY) const
    {
        return pointX >= x && pointX < x + width && pointY >= y && pointY < y + height;
    }
};
}
