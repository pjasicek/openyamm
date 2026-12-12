#pragma once

#include <cstdint>

namespace OpenYAMM::Game
{
enum class SpellId : uint32_t
{
    None = 0,
    TorchLight = 1,
    FireBolt = 2,
    FireResistance = 3,
    FireAura = 4,
    Haste = 5,
    Fireball = 6,
    FireSpike = 7,
    Immolation = 8,
    MeteorShower = 9,
    Inferno = 10,
    Incinerate = 11,
    WizardEye = 12,
    FeatherFall = 13,
    AirResistance = 14,
    Sparks = 15,
    Jump = 16,
    Shield = 17,
    LightningBolt = 18,
    Invisibility = 19,
    Implosion = 20,
    Fly = 21,
    Starburst = 22,
    Awaken = 23,
    PoisonSpray = 24,
    WaterResistance = 25,
    IceBolt = 26,
    WaterWalk = 27,
    RechargeItem = 28,
    AcidBurst = 29,
    EnchantItem = 30,
    TownPortal = 31,
    IceBlast = 32,
    LloydsBeacon = 33,
    Stun = 34,
    Slow = 35,
    EarthResistance = 36,
    DeadlySwarm = 37,
    StoneSkin = 38,
    Blades = 39,
    StoneToFlesh = 40,
    RockBlast = 41,
    Telekinesis = 42,
    DeathBlossom = 43,
    MassDistortion = 44,
    DetectLife = 45,
    Bless = 46,
    Fate = 47,
    TurnUndead = 48,
    RemoveCurse = 49,
    Preservation = 50,
    Heroism = 51,
    SpiritLash = 52,
    RaiseDead = 53,
    SharedLife = 54,
    Resurrection = 55,
    Telepathy = 56,
    RemoveFear = 57,
    MindResistance = 58,
    MindBlast = 59,
    Charm = 60,
    CureParalysis = 61,
    Berserk = 62,
    MassFear = 63,
    CureInsanity = 64,
    PsychicShock = 65,
    Enslave = 66,
    CureWeakness = 67,
    Heal = 68,
    BodyResistance = 69,
    Harm = 70,
    Regeneration = 71,
    CurePoison = 72,
    Hammerhands = 73,
    CureDisease = 74,
    ProtectionFromMagic = 75,
    FlyingFist = 76,
    PowerCure = 77,
    LightBolt = 78,
    DestroyUndead = 79,
    DispelMagic = 80,
    Paralyze = 81,
    SummonWisp = 82,
    DayOfGods = 83,
    PrismaticLight = 84,
    DayOfProtection = 85,
    HourOfPower = 86,
    Sunray = 87,
    DivineIntervention = 88,
    Reanimate = 89,
    ToxicCloud = 90,
    VampiricWeapon = 91,
    ShrinkingRay = 92,
    Shrapmetal = 93,
    ControlUndead = 94,
    PainReflection = 95,
    DarkGrasp = 96,
    DragonBreath = 97,
    Armageddon = 98,
    SoulDrinker = 99,
    Glamour = 100,
    TravelersBoon = 101,
    Blind = 102,
    DarkfireBolt = 103,
    Unused104 = 104,
    Unused105 = 105,
    Unused106 = 106,
    Unused107 = 107,
    Unused108 = 108,
    Unused109 = 109,
    Unused110 = 110,
    Lifedrain = 111,
    Levitate = 112,
    VampireCharm = 113,
    Mistform = 114,
    Unused115 = 115,
    Unused116 = 116,
    Unused117 = 117,
    Unused118 = 118,
    Unused119 = 119,
    Unused120 = 120,
    Unused121 = 121,
    Fear = 122,
    FlameBlast = 123,
    Flight = 124,
    WingBuffet = 125,
    Unused126 = 126,
    Unused127 = 127,
    Unused128 = 128,
    Unused129 = 129,
    Unused130 = 130,
    Unused131 = 131,
    Unused132 = 132,
    // Arcane Magic, the tenth school (devdocs/plans/ARCANE_IMPLEMENTATION.md).
    ArcaneMagicArrow = 133,
    ArcaneForceWave = 134,
    ArcaneSilence = 135,
    ArcaneMark = 136,
    ArcaneSpellReaver = 137,
    ArcaneMissiles = 138,
    ArcaneWardingRune = 139,
    ArcanePowerDraw = 140,
    ArcaneCage = 141,
    ArcaneManaStorm = 142,
    ArcaneTimeStop = 143,
    // Summoning, the Summoner layer's school (devdocs/plans/SUMMONER_IMPLEMENTATION.md). A Summoner knows each spell
    // once its Summoning mastery reaches the spell's (summoningSpellMastery), without books.
    SummonBeast = 144,
    SummonWardAlly = 145,
    SummonMendAlly = 146,
    SummonFiend = 147,
    SummonEmpowerAlly = 148,
    SummonSwap = 149,
    SummonSpiritLink = 150,
    SummonBulwark = 151,
    SummonSacrificeAlly = 152,
    SummonConjureSwarm = 153,
    SummonGreaterSummoning = 154,
    // The class ability pages of the advanced_classes layer (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md phase 3):
    // the Barbarian's Fury and the Jarl's Runes, one ability per mastery step, known from the mastery alone and paid
    // from the class bar (game/rules/ClassAbilities.h).
    FuryCleave = 155,
    FurySecondWind = 156,
    FuryFrenzy = 157,
    // The Runes page since Thunder Bolt replaced Fire Rune (ADVANCED_CLASSES_IMPLEMENTATION.md, "The Jarl's Runes page:
    // Thunder Bolt replaces Fire Rune"): rows renumbered in place, the page's first row its Novice ability.
    RunesThunderRune = 158,
    RunesThunderBolt = 159,
    RunesThunderclap = 160,
    // The Barbarian's solo page (ADVANCED_CLASSES_IMPLEMENTATION.md, "The Barbarian's solo page"): offered only in a
    // MAW solo run with talents, where the Fury page shows Terrify in Cleave's place and Whirlwind in Frenzy's.
    FuryTerrify = 161,
    FuryWhirlwind = 162,
};

constexpr uint32_t spellIdValue(SpellId spellId)
{
    return static_cast<uint32_t>(spellId);
}

constexpr SpellId spellIdFromValue(uint32_t spellId)
{
    return static_cast<SpellId>(spellId);
}

constexpr bool isSpellId(uint32_t rawSpellId, SpellId spellId)
{
    return rawSpellId == spellIdValue(spellId);
}

constexpr bool spellIdInRange(uint32_t rawSpellId, SpellId first, SpellId last)
{
    return rawSpellId >= spellIdValue(first) && rawSpellId <= spellIdValue(last);
}
}
