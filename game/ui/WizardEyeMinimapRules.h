#pragma once

namespace OpenYAMM::Game
{
// A corpse is marked only while it still holds loot; an empty one sinks away and leaves nothing to find. A living
// actor is marked once it is known, hostile or not, whether or not it has noticed the party. Indoors it is known when
// it has MM's Nearby attribute (MM8 0x44012b: the party's AI range reached it, it saw the party or the party hit it)
// or stands in a room the party has mapped. Outdoors every living actor is known, unlike MM, which marks only Nearby
// actors: our view reaches past the AI range, and monsters the party can see belong on the minimap.
inline bool wizardEyeShowsActorMarker(bool isDead, bool corpseIsEmpty, bool known)
{
    if (isDead)
    {
        return !corpseIsEmpty;
    }

    return known;
}

// An actor wholly under an opaque liquid (a water volume with no see-through liquid face on its top) is not marked
// while the party is not in that water: nobody on land sees it (pins 008/109/110, the Isle of Ashes' Jellyspores). It
// shows again once any part of it rises above the surface or the party enters the water.
inline bool wizardEyeHidesSubmergedActor(bool liquidOpaque, float actorTopZ, float surfaceZ, bool partyInSameWater)
{
    return liquidOpaque && actorTopZ <= surfaceZ && !partyInSameWater;
}
}
