/**
 * @file Content.cpp
 * @brief The weapon, enemy and treasure tables.
 * @author Rene Weller
 */
#include "Content.h"

namespace kepler
{

namespace
{

// id, shot, cooldown, damage, speed, range, ammo max, ammo per shot, glow colour, first upgrade price
const WeaponDef Weapons[WeaponCount] = {
    { "blaster", "bolt", 0.26f, 1.0f, 560, 420, 0, 0, 0x40E0FF, 300 },
    { "repeater", "bolt_rapid", 0.085f, 0.55f, 660, 380, 300, 1, 0xFF9030, 400 },
    { "scatter", "pellet", 0.5f, 0.8f, 520, 200, 60, 1, 0xFFE040, 400 },
    { "ricochet", "disc", 0.34f, 1.3f, 430, 1100, 80, 1, 0x60FF80, 500 },
    { "cryo", "cryo", 0.4f, 0.3f, 380, 300, 60, 1, 0xA0F0FF, 500 },
    { "lancer", "laser", 0.6f, 2.6f, 0, 640, 40, 1, 0xFF4050, 600 },
    { "mortar", "mortar", 0.7f, 3.5f, 380, 0, 30, 1, 0xB060FF, 600 },
    { "arc", "arc", 0.3f, 1.4f, 0, 160, 120, 2, 0x60A0FF, 700 },
    { "seeker", "seeker", 0.65f, 1.3f, 300, 800, 45, 1, 0xFF50D0, 700 },
    // part 2: a gust that throws back, a harpoon that reels in, sand that slows, a parrot drone that shoots itself
    { "gale", "gust", 0.35f, 0.5f, 520, 210, 60, 1, 0xB8F0FF, 450 },
    { "harpoon", "harpoon", 0.7f, 2.6f, 760, 430, 30, 1, 0x70D0E0, 550 },
    { "sandblaster", "sand", 0.12f, 0.35f, 460, 170, 200, 1, 0xF0C070, 450 },
    { "parrot", "parrot", 0.6f, 0.8f, 0, 320, 40, 4, 0xFF6040, 700 },
};

// id, brain (unused for bosses), family, hp, speed, touch damage, box, score, shot, child, armour. The order is the
// fighting style (World::stepBoss by kind 1-4): 1 the walker with missiles and stomps, 2 the flier, 3 the slow giant
// with slams and a beam, 4 the hovering final boss -- not the episode (the SPHINX ENGINE closes episode 3).
const EnemyDef Bosses[] = {
    { "sphinx", BrainE::HEAVY, FamilyE::ROBOT, 110, 80, 25, 60, 78, 8000, "missile", "scarab", false },
    { "stormcaller", BrainE::FLIER, FamilyE::ROBOT, 75, 115, 25, 84, 60, 5000, "acid", "gullbot", false },
    { "leviathan", BrainE::CHARGER, FamilyE::CREATURE, 100, 55, 30, 76, 108, 6500, "shard", "", false },
    { "echo", BrainE::GUNSHIP, FamilyE::GLOAM, 170, 130, 30, 68, 84, 12000, "enemy_orb", "deckbot", false },
};

}   // namespace

const EnemyDef *bossDef( const std::string &id, int &kind )
{
    for ( int i = 0; i < 4; ++i )
        if ( id == Bosses[i].m_id )
        {
            kind = i + 1;
            return &Bosses[i];
        }
    return nullptr;
}

const WeaponDef &weapon( WeaponE w )
{
    int i = (int)w;
    return Weapons[i >= 0 && i < WeaponCount ? i : 0];
}

WeaponE weaponOf( const std::string &id )
{
    for ( int i = 0; i < WeaponCount; ++i )
        if ( id == Weapons[i].m_id ) return (WeaponE)i;
    return WeaponE::COUNT;
}

const std::vector<EnemyDef> &enemyDefs()
{
    using B = BrainE;
    using F = FamilyE;
    static const std::vector<EnemyDef> defs = {
        // Episode 1: Nimbus Skyharbor -- sky pirates' machines and the storm.
        { "deckhand", B::WALKER, F::ROBOT, 2, 55, 12, 26, 20, 100, "", "", false },
        { "skygunner", B::SHOOTER, F::ROBOT, 3, 40, 15, 22, 40, 150, "enemy_bolt", "", false },
        { "gullbot", B::FLIER, F::ROBOT, 2, 75, 12, 26, 20, 120, "", "", false },
        { "stormbuoy", B::FLOATER, F::ROBOT, 1, 45, 25, 20, 20, 80, "", "", false },
        { "ballooner", B::BOMBER, F::ROBOT, 3, 60, 12, 22, 22, 200, "grenade", "", false },
        { "cargoclaw", B::CHARGER, F::ROBOT, 5, 60, 20, 34, 28, 250, "", "", false },
        { "ropemonkey", B::HOPPER, F::CREATURE, 3, 100, 15, 26, 24, 150, "", "", false },
        { "nestbarge", B::SPAWNER, F::ROBOT, 12, 0, 15, 44, 44, 600, "", "gullbot", false },
        // Episode 2: Pelagia's reef life and the pirates' divers.
        { "shellcrab", B::WALKER, F::CREATURE, 4, 50, 15, 30, 22, 150, "", "", true },
        { "squirter", B::LOBBER, F::CREATURE, 4, 0, 15, 26, 34, 200, "acid", "", false },
        { "jellyfloat", B::FLIER, F::CREATURE, 2, 70, 12, 26, 18, 120, "", "", false },
        { "urchin", B::DROPPER, F::CREATURE, 3, 0, 20, 24, 30, 180, "", "", false },
        { "puffer", B::FLOATER, F::CREATURE, 1, 35, 20, 18, 18, 100, "spore", "", false },
        { "sharkbot", B::CHARGER, F::ROBOT, 5, 85, 20, 36, 30, 250, "", "", false },
        { "diver", B::SHOOTER, F::ROBOT, 4, 45, 15, 26, 38, 200, "enemy_bolt", "", false },
        { "clamhatch", B::SPAWNER, F::CREATURE, 14, 0, 15, 48, 48, 700, "", "jellyfloat", false },
        // Episode 3: Kharra's desert creatures and the founders' old guards.
        { "scarab", B::WALKER, F::CREATURE, 4, 60, 15, 30, 20, 150, "", "", false },
        { "vulturebot", B::SWOOPER, F::ROBOT, 2, 160, 15, 26, 20, 150, "", "", false },
        { "sandhopper", B::HOPPER, F::CREATURE, 3, 100, 15, 24, 26, 160, "", "", false },
        { "sunturret", B::TURRET, F::ROBOT, 5, 0, 12, 26, 26, 220, "enemy_orb", "", false },
        { "tombguard", B::WALKER, F::ROBOT, 6, 45, 18, 30, 36, 300, "", "", true },
        { "sandshark", B::BURROWER, F::CREATURE, 4, 75, 20, 30, 24, 200, "", "", false },
        { "jackal", B::CHARGER, F::ROBOT, 5, 95, 20, 36, 26, 280, "", "", false },
        { "obelisk", B::SPAWNER, F::ROBOT, 16, 0, 15, 48, 64, 800, "", "scarab", false },
        // Episode 4: the Hollow Crown's automaton crews, taken over by the Echo.
        { "deckbot", B::WALKER, F::GLOAM, 5, 55, 15, 24, 42, 220, "", "", false },
        { "musketeer", B::SHOOTER, F::GLOAM, 5, 50, 15, 24, 42, 250, "enemy_bolt", "", false },
        { "parrotbot", B::FLIER, F::GLOAM, 3, 90, 12, 26, 18, 150, "", "", false },
        { "cannoneer", B::HEAVY, F::GLOAM, 12, 35, 25, 40, 50, 500, "grenade", "", false },
        { "jetcorsair", B::GUNSHIP, F::GLOAM, 4, 90, 15, 26, 36, 300, "enemy_bolt", "", false },
        { "phantom", B::BLINKER, F::GLOAM, 4, 0, 15, 24, 36, 350, "enemy_orb", "", false },
        { "echoeye", B::BEAMER, F::GLOAM, 6, 0, 15, 28, 28, 350, "", "", false },
        { "brig", B::SPAWNER, F::GLOAM, 18, 0, 15, 44, 44, 900, "", "deckbot", false },
        // One kind per episode that fights in its own way (after the blocks of eight, with their episode).
        { "fanbot", B::GUSTER, F::ROBOT, 4, 0, 10, 26, 26, 220, "", "", false, 1 },
        { "tidebiter", B::EEL, F::CREATURE, 3, 0, 20, 30, 22, 220, "", "", false, 2 },
        { "sunsniper", B::SNIPER, F::ROBOT, 4, 30, 18, 24, 40, 280, "shard", "", false, 3 },
        { "riggerbot", B::RIDER, F::GLOAM, 6, 45, 15, 24, 42, 320, "enemy_bolt", "", false, 4 },
        { "deflector", B::MIRROR, F::GLOAM, 5, 35, 15, 24, 40, 300, "enemy_bolt", "", false, 4 },
    };
    return defs;
}

bool slipperyTheme( const std::string &theme )
{
    return theme == "sunken";
}

bool hotTheme( const std::string &theme )
{
    return theme == "rig" || theme == "vault" || theme == "crown";
}

int episodeOf( const EnemyDef &d )
{
    if ( d.m_episode ) return d.m_episode;
    const std::vector<EnemyDef> &defs = enemyDefs();
    return &d >= defs.data() && &d < defs.data() + defs.size() ? (int)( &d - defs.data() ) / 8 + 1 : 1;
}

const EnemyDef *enemyDef( const std::string &id )
{
    for ( const EnemyDef &d : enemyDefs() )
        if ( id == d.m_id ) return &d;
    return nullptr;
}

const std::vector<TreasureDef> &treasures()
{
    static const std::vector<TreasureDef> t = {
        { "gem", 100 }, { "chip", 200 }, { "cube", 300 }, { "idol", 500 }, { "crown", 1000 } };
    return t;
}

int Progress::ammoMax( WeaponE w ) const
{
    int base = weapon( w ).m_ammoMax;
    return m_upgrade[(int)w] >= 2 ? base * 3 / 2 : base;
}

bool Progress::unlocked( int episode, int level ) const
{
    if ( level <= 1 ) return true;
    auto it = m_best.find( levelId( episode, level - 1 ) );
    return it != m_best.end() && it->second.m_done;
}

const char *awardKey( AwardE a )
{
    static const char *keys[AW_COUNT] = {
        "award.first_crystal", "award.episode1", "award.episode2", "award.episode3", "award.episode4",
        "award.warden_clean", "award.brood_clean", "award.colossus_clean", "award.gloam_clean", "award.secret1",
        "award.secret2", "award.secret3", "award.secret4", "award.kills100", "award.kills500", "award.kills1500",
        "award.crystals250", "award.crystals750", "award.treasure_level", "award.unhurt_level", "award.secrets_level",
        "award.par_level", "award.medals10", "award.medals40", "award.medals_all", "award.all_weapons",
        "award.full_upgrade", "award.all_upgrades", "award.armour3", "award.lore10", "award.lore_all", "award.rich",
        "award.frozen10", "award.ricochet3", "award.elite25", "award.boss_rush", "award.new_game_plus",
        "award.hard_episode", "award.no_death_episode", "award.editor" };
    int i = (int)a;
    return i >= 0 && i < AW_COUNT ? keys[i] : "award.?";
}

std::string levelId( int episode, int level )
{
    return "e" + std::to_string( episode ) + "l" + std::to_string( level );
}

}   // namespace kepler
