#ifndef REAKTORVAGT_GAME_H
#define REAKTORVAGT_GAME_H

#include "motor.h"

#define REAKTORVAGT_EVENT_ATTACK (1u << 0)
#define REAKTORVAGT_EVENT_ENEMY_HIT (1u << 1)
#define REAKTORVAGT_EVENT_PLAYER_HIT (1u << 2)
#define REAKTORVAGT_EVENT_CHECKPOINT (1u << 3)
#define REAKTORVAGT_EVENT_WON (1u << 4)
#define REAKTORVAGT_EVENT_LOST (1u << 5)
#define REAKTORVAGT_EVENT_RESTART (1u << 6)
#define REAKTORVAGT_EVENT_ENEMY_ATTACK (1u << 7)

typedef enum {
    REAKTORVAGT_PHASE_PLAYING,
    REAKTORVAGT_PHASE_WON,
    REAKTORVAGT_PHASE_LOST
} ReaktorvagtPhase;

typedef enum {
    REAKTORVAGT_ENEMY_PATROL,
    REAKTORVAGT_ENEMY_CHASE,
    REAKTORVAGT_ENEMY_ATTACK
} ReaktorvagtEnemyMode;

typedef struct {
    float player_speed;
    float enemy_speed;
    float player_radius;
    float enemy_radius;
    float melee_range;
    float enemy_range;
    float aggro_range;
    float checkpoint_radius;
    uint32_t player_health;
    uint32_t enemy_health;
    uint32_t player_attack_cooldown;
    uint32_t enemy_attack_cooldown;
    uint32_t enemy_attack_windup;
} ReaktorvagtRules;

typedef struct {
    MotorLevel level;
    ReaktorvagtRules rules;
    MotorVector player_spawn;
    MotorVector enemy_spawn;
    MotorVector checkpoint_spawn;
} ReaktorvagtContent;

typedef struct {
    MotorClock clock;
    MotorLevel level;
    ReaktorvagtRules rules;
    MotorVector player_spawn;
    MotorVector enemy_spawn;
    MotorVector checkpoint_spawn;
    MotorBody player;
    MotorBody enemy;
    float player_facing;
    float enemy_facing;
    uint32_t player_health;
    uint32_t enemy_health;
    uint32_t player_attack_steps;
    uint32_t player_attack_cooldown;
    uint32_t player_attack_hit;
    uint32_t enemy_attack_cooldown;
    uint32_t enemy_attack_windup;
    uint32_t enemy_mode;
    uint32_t patrol_step;
    MotorVector enemy_navigation_target;
    MotorVector enemy_navigation_waypoint;
    uint32_t enemy_navigation_valid;
    uint32_t checkpoint_active;
    uint32_t checkpoint_inside;
    uint32_t events;
    uint32_t step_events;
    uint32_t pending_pressed;
    ReaktorvagtPhase phase;
} ReaktorvagtGame;

typedef struct {
    MotorVector player_position;
    MotorVector enemy_position;
    float player_facing;
    float enemy_facing;
    float attack_strength;
    uint32_t player_health;
    uint32_t enemy_health;
    uint32_t enemy_mode;
    uint32_t checkpoint_active;
    ReaktorvagtPhase phase;
} ReaktorvagtView;

void reaktorvagt_game_init(ReaktorvagtGame *game, const ReaktorvagtContent *content);
void reaktorvagt_game_restart(ReaktorvagtGame *game);
void reaktorvagt_game_cancel_pending_input(ReaktorvagtGame *game);
uint32_t reaktorvagt_game_advance(ReaktorvagtGame *game, uint32_t held, uint32_t pressed,
    uint32_t elapsed_ms);
uint32_t reaktorvagt_game_take_events(ReaktorvagtGame *game);
void reaktorvagt_game_view(const ReaktorvagtGame *game, ReaktorvagtView *view);

#endif
