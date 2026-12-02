#include "game/tables/ItemTable.h"

#include <doctest/doctest.h>

using namespace OpenYAMM::Game;

TEST_CASE("item set names: the id's last part in words, each capitalized (the zh-cn translators, 2026-12-02)")
{
    CHECK(itemSetDisplayName("hesper:set/kreegan_chitin") == "Kreegan Chitin");
    CHECK(itemSetDisplayName("xeen:set/seasons") == "Seasons");
    CHECK(itemSetDisplayName("mm9:set/broderick") == "Broderick");
    CHECK(itemSetDisplayName("plain_set") == "Plain Set");
}
