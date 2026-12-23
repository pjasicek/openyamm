#include "doctest/doctest.h"
#include "engine/net/ByteStream.h"
#include "game/coop/CoopCharacter.h"
#include "game/coop/CoopCodec.h"
#include "game/gameplay/HouseServiceRuntime.h"
#include "game/gameplay/SharedPouch.h"
#include "game/items/InventoryBags.h"
#include "game/maps/SaveGame.h"
#include "game/party/CampaignState.h"
#include "game/party/Party.h"
#include "tests/RegressionGameData.h"

#include <chrono>
#include <filesystem>
#include <string>

using namespace OpenYAMM::Game;

// The players' shared pouch of a co-op world: every item is in one place, before and after each request.
namespace
{
InventoryItem thing(uint32_t itemId)
{
    InventoryItem item;
    item.objectDescriptionId = itemId;
    return item;
}

// Two players' parties in one world, as a host's game holds them.
struct TwoPlayers
{
    CampaignState campaign;
    Party host;
    Party guest;

    TwoPlayers()
    {
        REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
        const OpenYAMM::Tests::RegressionGameData &data = OpenYAMM::Tests::regressionGameData();

        for (Party *pParty : {&host, &guest})
        {
            Character member = {};
            member.name = "Member";
            pParty->seed(PartySeed{{member}});
            pParty->setItemTable(&data.itemTable);
            pParty->setItemEnchantTables(&data.standardItemEnchantTable, &data.specialItemEnchantTable);
            pParty->bindCampaign(&campaign);
        }

        campaign.setSharedPouchOpen(true);
    }

    size_t swords() const
    {
        size_t count = 0;

        for (const InventoryItem &item : campaign.sharedPouch())
        {
            count += item.objectDescriptionId == 1 ? 1 : 0;
        }

        return count + size_t(host.inventoryItemCount(1) + guest.inventoryItemCount(1));
    }
};

SharedPouch::Give intoBags(Party &party)
{
    return [&party](const InventoryItem &item) { return party.tryGrantInventoryItem(item); };
}
}

TEST_CASE("shared pouch: an item goes in from one player's hand and comes out to another, once")
{
    TwoPlayers game;
    std::optional<InventoryItem> hand = thing(1);
    const SharedPouch::Result put = SharedPouch::put(game.host, hand, thing(1));
    CHECK_EQ(put.count, 1u);
    CHECK_FALSE(hand.has_value());
    REQUIRE_EQ(game.campaign.sharedPouch().size(), 1u);
    CHECK_EQ(game.swords(), 1u);

    // The request again, repeated by a slow line: the hand is empty, so nothing moves.
    CHECK_EQ(SharedPouch::put(game.host, hand, thing(1)).count, 0u);
    CHECK_EQ(game.swords(), 1u);

    // Both want it: the first gets it, the other nothing.
    const InventoryItem seen = game.campaign.sharedPouch().front();
    CHECK_EQ(SharedPouch::take(game.guest, seen, intoBags(game.guest)).count, 1u);
    CHECK_EQ(SharedPouch::take(game.host, seen, intoBags(game.host)).count, 0u);
    CHECK_EQ(game.guest.inventoryItemCount(1), 1);
    CHECK_EQ(game.host.inventoryItemCount(1), 0);
    CHECK_EQ(game.swords(), 1u);
}

TEST_CASE("shared pouch: a refusal leaves everything where it is")
{
    TwoPlayers game;
    std::optional<InventoryItem> hand = thing(2);

    // The hand holds something else than the request names: the player changed it while the line was slow.
    CHECK_EQ(SharedPouch::put(game.host, hand, thing(1)).count, 0u);
    CHECK(hand.has_value());

    // No room for the taker: the item stays.
    REQUIRE_EQ(SharedPouch::put(game.host, hand, thing(2)).count, 1u);
    const InventoryItem seen = game.campaign.sharedPouch().front();
    CHECK_EQ(SharedPouch::take(game.guest, seen, [](const InventoryItem &) { return false; }).count, 0u);
    CHECK_EQ(game.campaign.sharedPouch().size(), 1u);

    // Switched off: nothing goes in, what is there comes out, and the pouch is there until it is empty.
    game.campaign.setSharedPouchOpen(false);
    hand = thing(1);
    CHECK_EQ(SharedPouch::put(game.host, hand, thing(1)).count, 0u);
    CHECK(hand.has_value());
    CHECK(game.guest.hasPouch(ItemPouch::Shared));
    CHECK_EQ(SharedPouch::take(game.guest, seen, intoBags(game.guest)).count, 1u);
    CHECK_FALSE(game.guest.hasPouch(ItemPouch::Shared));
}

TEST_CASE("shared pouch: a temporary enchantment's time does not make it another item")
{
    TwoPlayers game;
    InventoryItem burning = thing(1);
    burning.temporaryBonusRemainingSeconds = 100.0f;
    std::optional<InventoryItem> hand = burning;
    hand->temporaryBonusRemainingSeconds = 99.5f;
    CHECK_EQ(SharedPouch::put(game.guest, hand, burning).count, 1u);
}

TEST_CASE("shared pouch: the putter's skills identify and repair what goes in, and nobody else's")
{
    TwoPlayers game;
    game.guest.member(0)->skills["IdentifyItem"] = {"IdentifyItem", 10, SkillMastery::Grandmaster};
    game.guest.member(0)->skills["RepairItem"] = {"RepairItem", 10, SkillMastery::Grandmaster};
    InventoryItem found = thing(1);
    found.identified = false;
    found.broken = true;
    std::optional<InventoryItem> hand = found;
    REQUIRE_EQ(SharedPouch::put(game.host, hand, found).count, 1u);
    CHECK(game.campaign.sharedPouch().back().broken);
    hand = found;
    REQUIRE_EQ(SharedPouch::put(game.guest, hand, found).count, 1u);
    CHECK_FALSE(game.campaign.sharedPouch().back().broken);
    CHECK(game.campaign.sharedPouch().back().identified);
}

TEST_CASE("shared pouch: all new loot goes in at once, and what may not go in stays")
{
    TwoPlayers game;
    std::vector<InventoryItem> &loot = game.guest.pouchItemsMutable(ItemPouch::Loot);
    loot = {thing(1), thing(2), thing(999999)};
    CHECK_EQ(SharedPouch::putNewLoot(game.guest).count, 2u);
    REQUIRE_EQ(loot.size(), 1u);
    CHECK_EQ(loot.front().objectDescriptionId, 999999u);
    CHECK_EQ(game.campaign.sharedPouch().size(), 2u);
}

TEST_CASE("shared pouch: a sale pays every player the same, and the odd coins go to the seller")
{
    TwoPlayers game;
    const HouseEntry *pShop = OpenYAMM::Tests::regressionGameData().houseTable.get(1);
    REQUIRE(pShop != nullptr);
    InventoryItem sword = thing(1);
    sword.identified = true;
    std::optional<InventoryItem> hand = sword;
    REQUIRE_EQ(SharedPouch::put(game.host, hand, sword).count, 1u);
    const std::vector<InventoryItem> meant = game.campaign.sharedPouch();
    const int hostBefore = game.host.gold();
    const int guestBefore = game.guest.gold();
    const int price = HouseServiceRuntime::sellPrice(game.guest, OpenYAMM::Tests::regressionGameData().itemTable,
        OpenYAMM::Tests::regressionGameData().standardItemEnchantTable,
        OpenYAMM::Tests::regressionGameData().specialItemEnchantTable, *pShop, meant.front(), 0);
    REQUIRE_GT(price, 0);

    const SharedPouch::Result sold = SharedPouch::sell(game.guest, {&game.host, &game.guest}, *pShop, 0, meant);
    CHECK_EQ(sold.count, 1u);
    CHECK(game.campaign.sharedPouch().empty());
    CHECK_EQ(game.host.gold() - hostBefore, price / 2);
    CHECK_EQ(game.guest.gold() - guestBefore, price / 2 + price % 2);

    // The same request again sells nothing and pays nobody.
    CHECK_EQ(SharedPouch::sell(game.guest, {&game.host, &game.guest}, *pShop, 0, meant).count, 0u);
    CHECK_EQ(game.host.gold() - hostBefore, price / 2);
}

TEST_CASE("shared pouch: a sale takes only the thing that was picked, not another like it")
{
    TwoPlayers game;
    const HouseEntry *pShop = OpenYAMM::Tests::regressionGameData().houseTable.get(1);
    REQUIRE(pShop != nullptr);

    for (int index = 0; index < 2; ++index)
    {
        InventoryItem item = thing(1);
        item.identified = true;
        std::optional<InventoryItem> hand = item;
        REQUIRE_EQ(SharedPouch::put(game.host, hand, item).count, 1u);
    }

    const std::vector<InventoryItem> seen = game.campaign.sharedPouch();
    REQUIRE_EQ(SharedPouch::take(game.host, seen[0], intoBags(game.host)).count, 1u);
    CHECK_EQ(SharedPouch::sell(game.guest, {&game.host, &game.guest}, *pShop, 0, {seen[0]}).count, 0u);
    REQUIRE_EQ(game.campaign.sharedPouch().size(), 1u);
    CHECK(game.campaign.sharedPouch().front() == seen[1]);
    CHECK_EQ(SharedPouch::sell(game.guest, {&game.host, &game.guest}, *pShop, 0, {seen[1]}).count, 1u);
}

TEST_CASE("shared pouch: a sale is split between all the players there are, and no coin is lost")
{
    TwoPlayers game;
    TwoPlayers others;
    const OpenYAMM::Tests::RegressionGameData &data = OpenYAMM::Tests::regressionGameData();
    const HouseEntry *pShop = data.houseTable.get(1);
    REQUIRE(pShop != nullptr);

    for (const std::vector<Party *> &parties : {std::vector<Party *>{&game.host, &game.guest, &others.host},
             std::vector<Party *>{&game.host, &game.guest, &others.host, &others.guest}})
    {
        std::vector<int> before;

        for (const Party *pParty : parties)
        {
            before.push_back(pParty->gold());
        }

        for (const uint32_t itemId : {1u, 2u, 11u})
        {
            InventoryItem item = thing(itemId);
            item.identified = true;
            std::optional<InventoryItem> hand = item;
            REQUIRE_EQ(SharedPouch::put(game.host, hand, item).count, 1u);
        }

        const std::vector<InventoryItem> meant = game.campaign.sharedPouch();
        int total = 0;

        for (const InventoryItem &item : meant)
        {
            total += HouseServiceRuntime::sellPrice(game.guest, data.itemTable, data.standardItemEnchantTable,
                data.specialItemEnchantTable, *pShop, item, 0);
        }

        CHECK_EQ(SharedPouch::sell(game.guest, parties, *pShop, 0, meant).count, 3u);
        const int share = total / int(parties.size());

        for (size_t index = 0; index < parties.size(); ++index)
        {
            const int extra = parties[index] == &game.guest ? total % int(parties.size()) : 0;
            CHECK_EQ(parties[index]->gold() - before[index], share + extra);
        }
    }
}

TEST_CASE("shared pouch: what lies in it is identified and repaired by the player whose skill can")
{
    TwoPlayers game;
    InventoryItem found = thing(1);
    found.identified = false;
    found.broken = true;
    std::optional<InventoryItem> hand = found;
    REQUIRE_EQ(SharedPouch::put(game.host, hand, found).count, 1u);
    const InventoryItem seen = game.campaign.sharedPouch().front();

    // Without the skill nothing changes, and the player is told why.
    CHECK(SharedPouch::needsLook(game.guest, seen));
    CHECK_FALSE(SharedPouch::canLookOver(game.guest, seen));
    SharedPouch::Result result = SharedPouch::lookOver(game.guest, seen);
    CHECK_EQ(result.count, 0u);
    CHECK_FALSE(result.status.empty());
    CHECK(game.campaign.sharedPouch().front() == seen);

    // Learned, or lent by another player, after it was put in.
    game.guest.member(0)->skills["IdentifyItem"] = {"IdentifyItem", 10, SkillMastery::Grandmaster};
    game.guest.member(0)->skills["RepairItem"] = {"RepairItem", 10, SkillMastery::Grandmaster};
    CHECK(SharedPouch::canLookOver(game.guest, seen));
    CHECK_EQ(SharedPouch::lookOver(game.guest, seen).count, 1u);
    REQUIRE_EQ(game.campaign.sharedPouch().size(), 1u);
    CHECK_FALSE(game.campaign.sharedPouch().front().broken);
    CHECK(game.campaign.sharedPouch().front().identified);
    CHECK_FALSE(SharedPouch::needsLook(game.guest, game.campaign.sharedPouch().front()));

    // The other player still saw it as it was: it is the same thing, and a look finds nothing more to do.
    result = SharedPouch::lookOver(game.host, seen);
    CHECK_EQ(result.count, 0u);
    CHECK(result.status.empty());
    CHECK_EQ(SharedPouch::take(game.host, seen, intoBags(game.host)).count, 1u);
    CHECK_EQ(game.swords(), 1u);
}

TEST_CASE("shared pouch: nothing a party does with its own things reaches it")
{
    TwoPlayers game;
    std::optional<InventoryItem> hand = thing(1);
    REQUIRE_EQ(SharedPouch::put(game.host, hand, thing(1)).count, 1u);
    CHECK_EQ(game.host.inventoryItemCount(1), 0);
    CHECK_EQ(game.guest.inventoryItemCount(1), 0);
    const InventoryItem lying = game.campaign.sharedPouch().front();
    InventoryItem taken;
    CHECK_FALSE(InventoryBags::takeFromBag(
        game.host, 0, InventoryBags::SharedPouchBag, 1, lying.gridX, lying.gridY, taken));
    std::optional<InventoryItem> replaced;
    CHECK_FALSE(InventoryBags::placeInBag(
        game.host, 0, InventoryBags::SharedPouchBag, 1, thing(2), 0, 30, replaced));
    CHECK_EQ(game.campaign.sharedPouch().size(), 1u);
}

TEST_CASE("shared pouch: its request travels whole, and a bad one is refused")
{
    SharedPouch::Request request{SharedPouch::Operation::Sell, {thing(1), thing(2)}};
    request.items.back().gridY = 40;
    OpenYAMM::Engine::ByteWriter writer;
    CoopCodec::writeSharedPouchRequest(writer, request);
    OpenYAMM::Engine::ByteReader reader(writer.bytes());
    SharedPouch::Request received;
    REQUIRE(CoopCodec::readSharedPouchRequest(reader, received));
    CHECK(received.operation == request.operation);
    CHECK(received.items == request.items);

    std::vector<uint8_t> unknown = writer.bytes();
    unknown.front() = SharedPouch::OperationCount;
    OpenYAMM::Engine::ByteReader unknownReader(unknown);
    CHECK_FALSE(CoopCodec::readSharedPouchRequest(unknownReader, received));
    std::vector<uint8_t> cut = writer.bytes();
    cut.pop_back();
    OpenYAMM::Engine::ByteReader cutReader(cut);
    CHECK_FALSE(CoopCodec::readSharedPouchRequest(cutReader, received));
}

TEST_CASE("shared pouch: what an unanswered request gave away is left out of the character that goes home, once")
{
    Party::Snapshot character;
    Character first;
    Character second;
    second.inventory = {thing(1), thing(1), thing(2)};
    second.inventory[1].gridX = 5;
    character.members = {first, second};
    character.pouches[size_t(ItemPouch::Loot)] = {thing(3), thing(4)};
    character.waitingGivenItems = {thing(5)};

    // One of two that are alike, wherever it lies by now; the hand's thing, which waits last; new loot.
    leaveOutItems(character, {thing(1), thing(5), thing(3)});
    CHECK_EQ(character.members[1].inventory.size(), 2u);
    CHECK(character.waitingGivenItems.empty());
    REQUIRE_EQ(character.pouches[size_t(ItemPouch::Loot)].size(), 1u);
    CHECK_EQ(character.pouches[size_t(ItemPouch::Loot)].front().objectDescriptionId, 4u);

    // Put on while the request was under way. Another of its kind with another enchantment stays on.
    character.members[0].equipment.mainHand = 6;
    character.members[0].equipmentRuntime.mainHand.specialEnchantId = 3;
    character.members[0].equipment.offHand = 6;
    leaveOutItems(character, {thing(6)});
    CHECK_EQ(character.members[0].equipment.mainHand, 6u);
    CHECK_EQ(character.members[0].equipment.offHand, 0u);

    // Gone already: nothing else goes for it.
    leaveOutItems(character, {thing(6), thing(7)});
    CHECK_EQ(character.members[0].equipment.mainHand, 6u);
    CHECK_EQ(character.members[1].inventory.size(), 2u);
}

TEST_CASE("shared pouch: it is in the save of the game that runs the world (save 241)")
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.saveName = "shared pouch";
    save.party.members = {Character{}};
    save.party.campaign.sharedPouch = {thing(1), thing(2)};
    save.party.campaign.sharedPouch.back().gridY = 12;
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_shared_pouch_" + std::to_string(ticks) + ".oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK(restored->party.campaign.sharedPouch == save.party.campaign.sharedPouch);
}
