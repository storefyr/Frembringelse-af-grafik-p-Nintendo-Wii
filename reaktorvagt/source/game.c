#include "game.h"
#include "navigation.h"

#include <math.h>
#include <string.h>

#define REAKTORVAGT_ATTACK_DURATION 6u
#define REAKTORVAGT_PATROL_RADIUS 2.0f
#define REAKTORVAGT_ATTACK_DOT_MIN 0.35f

static void emit_event(ReaktorvagtGame *game, uint32_t event)
{
    game->step_events |= event;
    game->events |= event;
}

static int attack_allowed(const ReaktorvagtGame *game, float facing,
    MotorVector from, MotorVector to)
{
    float x = to.x - from.x;
    float z = to.z - from.z;
    float distance_squared = x * x + z * z;
    float dot;

    if (motor_segment_blocked(&game->level, from, to)) {
        return 0;
    }
    if (distance_squared <= 0.000001f) {
        return 1;
    }
    dot = (x * sinf(facing) + z * cosf(facing)) / sqrtf(distance_squared);
    return dot >= REAKTORVAGT_ATTACK_DOT_MIN;
}

static void reset_actors(ReaktorvagtGame *game, int checkpoint)
{
    MotorVector player_position = checkpoint ? game->checkpoint_spawn : game->player_spawn;

    motor_body_init(&game->player, &game->level, player_position,
        game->rules.player_radius, 1.4f);
    motor_body_init(&game->enemy, &game->level, game->enemy_spawn,
        game->rules.enemy_radius, 1.5f);
    game->player_facing = atan2f(game->enemy_spawn.x - player_position.x,
        game->enemy_spawn.z - player_position.z);
    game->enemy_facing = atan2f(player_position.x - game->enemy_spawn.x,
        player_position.z - game->enemy_spawn.z);
    game->pending_pressed = 0;
    game->player_health = game->rules.player_health;
    game->enemy_health = game->rules.enemy_health;
    game->player_attack_steps = 0;
    game->player_attack_cooldown = 0;
    game->player_attack_hit = 0;
    game->enemy_attack_cooldown = 0;
    game->enemy_attack_windup = 0;
    game->enemy_mode = REAKTORVAGT_ENEMY_PATROL;
    game->patrol_step = 0;
    game->enemy_navigation_valid = 0;
    game->checkpoint_inside = 0;
    game->phase = REAKTORVAGT_PHASE_PLAYING;
}

void reaktorvagt_game_init(ReaktorvagtGame *game, const ReaktorvagtContent *content)
{
    memset(game, 0, sizeof(*game));
    game->level = content->level;
    game->rules = content->rules;
    game->player_spawn = content->player_spawn;
    game->enemy_spawn = content->enemy_spawn;
    game->checkpoint_spawn = content->checkpoint_spawn;
    motor_clock_init(&game->clock);
    reset_actors(game, 0);
}

void reaktorvagt_game_restart(ReaktorvagtGame *game)
{
    int checkpoint = game->checkpoint_active != 0u;

    motor_clock_init(&game->clock);
    reset_actors(game, checkpoint);
    emit_event(game, REAKTORVAGT_EVENT_RESTART);
}

void reaktorvagt_game_cancel_pending_input(ReaktorvagtGame *game)
{
    game->pending_pressed = 0;
}

static void move_player(ReaktorvagtGame *game, uint32_t held)
{
    float x = 0.0f;
    float z = 0.0f;
    float length;
    float speed = game->rules.player_speed * (float)MOTOR_FIXED_STEP_MS / 1000.0f;

    if (held & MOTOR_INPUT_LEFT) x -= 1.0f;
    if (held & MOTOR_INPUT_RIGHT) x += 1.0f;
    if (held & MOTOR_INPUT_UP) z -= 1.0f;
    if (held & MOTOR_INPUT_DOWN) z += 1.0f;
    length = sqrtf(x * x + z * z);
    if (length > 0.0f) {
        x = x / length * speed;
        z = z / length * speed;
        game->player_facing = atan2f(x, z);
        motor_move_body(&game->level, &game->player, x, z);
    }
}

static void update_player_attack(ReaktorvagtGame *game, uint32_t pressed)
{
    float range_squared = game->rules.melee_range * game->rules.melee_range;

    if (game->player_attack_cooldown > 0u) {
        game->player_attack_cooldown--;
    }
    if ((pressed & MOTOR_INPUT_ATTACK) && game->player_attack_cooldown == 0u) {
        game->player_attack_steps = REAKTORVAGT_ATTACK_DURATION;
        game->player_attack_cooldown = game->rules.player_attack_cooldown;
        game->player_attack_hit = 0;
        emit_event(game, REAKTORVAGT_EVENT_ATTACK);
    }
    if (game->player_attack_steps > 0u) {
        if (!game->player_attack_hit &&
            motor_distance_squared_xz(game->player.position, game->enemy.position) <= range_squared &&
            attack_allowed(game, game->player_facing, game->player.position, game->enemy.position)) {
            game->player_attack_hit = 1;
            if (game->enemy_health > 0u) {
                game->enemy_health--;
            }
            emit_event(game, REAKTORVAGT_EVENT_ENEMY_HIT);
            if (game->enemy_health == 0u) {
                game->phase = REAKTORVAGT_PHASE_WON;
                emit_event(game, REAKTORVAGT_EVENT_WON);
            }
        }
        game->player_attack_steps--;
    }
}

static void move_enemy_toward(ReaktorvagtGame *game, float target_x, float target_z)
{
    float x = target_x - game->enemy.position.x;
    float z = target_z - game->enemy.position.z;
    float length = sqrtf(x * x + z * z);
    float speed = game->rules.enemy_speed * (float)MOTOR_FIXED_STEP_MS / 1000.0f;

    if (length > 0.0001f) {
        x = x / length * speed;
        z = z / length * speed;
        if (length < speed) {
            x = target_x - game->enemy.position.x;
            z = target_z - game->enemy.position.z;
        }
        game->enemy_facing = atan2f(x, z);
        motor_move_body(&game->level, &game->enemy, x, z);
    }
}

static void move_enemy_navigated(ReaktorvagtGame *game, MotorVector target)
{
    MotorVector next;
    float target_change = motor_distance_squared_xz(target, game->enemy_navigation_target);
    float waypoint_change = motor_distance_squared_xz(game->enemy.position,
        game->enemy_navigation_waypoint);
    int refresh = !game->enemy_navigation_valid || target_change > 0.04f ||
        waypoint_change < 0.0025f;

    if (!motor_segment_blocked_radius(&game->level, game->enemy.position,
        target, game->rules.enemy_radius)) {
        game->enemy_navigation_valid = 0;
        move_enemy_toward(game, target.x, target.z);
        return;
    }
    if (refresh) {
        if (!motor_navigation_next(&game->level, game->enemy.position, target,
            game->rules.enemy_radius, &next)) {
            game->enemy_navigation_valid = 0;
            return;
        }
        game->enemy_navigation_target = target;
        game->enemy_navigation_waypoint = next;
        game->enemy_navigation_valid = 1;
    } else {
        next = game->enemy_navigation_waypoint;
    }
    move_enemy_toward(game, next.x, next.z);
}

static void update_enemy(ReaktorvagtGame *game)
{
    float distance_squared = motor_distance_squared_xz(game->enemy.position, game->player.position);
    float attack_range_squared = game->rules.enemy_range * game->rules.enemy_range;
    float aggro_range_squared = game->rules.aggro_range * game->rules.aggro_range;

    if (distance_squared <= aggro_range_squared) {
        game->enemy_facing = atan2f(game->player.position.x - game->enemy.position.x,
            game->player.position.z - game->enemy.position.z);
    }
    if (game->enemy_attack_cooldown > 0u) {
        game->enemy_attack_cooldown--;
    }
    if (game->enemy_attack_windup > 0u) {
        game->enemy_attack_windup--;
        game->enemy_mode = REAKTORVAGT_ENEMY_ATTACK;
        if (game->enemy_attack_windup == 0u) {
            if (distance_squared <= attack_range_squared * 1.5f &&
                attack_allowed(game, game->enemy_facing, game->enemy.position, game->player.position)) {
                if (game->player_health > 0u) {
                    game->player_health--;
                }
                emit_event(game, REAKTORVAGT_EVENT_PLAYER_HIT);
                if (game->player_health == 0u) {
                    game->phase = REAKTORVAGT_PHASE_LOST;
                    emit_event(game, REAKTORVAGT_EVENT_LOST);
                }
            }
            game->enemy_attack_cooldown = game->rules.enemy_attack_cooldown;
        }
        return;
    }
    if (distance_squared <= attack_range_squared && game->enemy_attack_cooldown == 0u &&
        attack_allowed(game, game->enemy_facing, game->enemy.position, game->player.position)) {
        game->enemy_mode = REAKTORVAGT_ENEMY_ATTACK;
        game->enemy_navigation_valid = 0;
        game->enemy_attack_windup = game->rules.enemy_attack_windup;
        emit_event(game, REAKTORVAGT_EVENT_ENEMY_ATTACK);
        return;
    }
    if (distance_squared <= aggro_range_squared) {
        if (game->enemy_mode != REAKTORVAGT_ENEMY_CHASE) {
            game->enemy_navigation_valid = 0;
        }
        game->enemy_mode = REAKTORVAGT_ENEMY_CHASE;
        move_enemy_navigated(game, game->player.position);
        return;
    }
    {
        MotorVector target;

        if (game->enemy_mode != REAKTORVAGT_ENEMY_PATROL) {
            game->enemy_navigation_valid = 0;
        }
        game->enemy_mode = REAKTORVAGT_ENEMY_PATROL;
        game->patrol_step++;
        target.x = game->enemy_spawn.x +
            cosf((float)game->patrol_step * 0.025f) * REAKTORVAGT_PATROL_RADIUS;
        target.y = game->enemy.position.y;
        target.z = game->enemy_spawn.z +
            sinf((float)game->patrol_step * 0.025f) * REAKTORVAGT_PATROL_RADIUS;
        move_enemy_navigated(game, target);
    }
}

static void update_checkpoint(ReaktorvagtGame *game)
{
    float radius_squared = game->rules.checkpoint_radius * game->rules.checkpoint_radius;
    int inside = motor_distance_squared_xz(game->player.position, game->checkpoint_spawn) <= radius_squared &&
        !motor_segment_blocked(&game->level, game->player.position, game->checkpoint_spawn);

    if (inside && !game->checkpoint_inside) {
        int first_activation = !game->checkpoint_active;

        game->checkpoint_active = 1;
        if (game->player_health < game->rules.player_health) {
            game->player_health = game->rules.player_health;
            emit_event(game, REAKTORVAGT_EVENT_CHECKPOINT);
        } else if (first_activation) {
            emit_event(game, REAKTORVAGT_EVENT_CHECKPOINT);
        }
    }
    game->checkpoint_inside = inside;
}

static void fixed_step(ReaktorvagtGame *game, uint32_t held, uint32_t pressed)
{
    motor_body_begin_step(&game->player);
    motor_body_begin_step(&game->enemy);
    if (game->phase != REAKTORVAGT_PHASE_PLAYING) {
        return;
    }
    move_player(game, held);
    update_player_attack(game, pressed);
    if (game->phase != REAKTORVAGT_PHASE_PLAYING) {
        return;
    }
    update_checkpoint(game);
    update_enemy(game);
}

uint32_t reaktorvagt_game_advance(ReaktorvagtGame *game, uint32_t held, uint32_t pressed,
    uint32_t elapsed_ms)
{
    uint32_t steps;
    uint32_t index;

    if ((pressed & MOTOR_INPUT_RESTART) && game->phase != REAKTORVAGT_PHASE_PLAYING) {
        game->pending_pressed = 0;
        reaktorvagt_game_restart(game);
        return 0;
    }
    if (game->phase != REAKTORVAGT_PHASE_PLAYING) {
        game->player_attack_steps = 0;
        game->pending_pressed = 0;
        game->step_events = 0;
        return 0;
    }
    game->pending_pressed |= pressed;
    game->step_events = 0;
    steps = motor_clock_advance(&game->clock, elapsed_ms);
    for (index = 0; index < steps; index++) {
        uint32_t step_pressed = game->pending_pressed;

        game->pending_pressed = 0;
        fixed_step(game, held, step_pressed);
        if (game->phase != REAKTORVAGT_PHASE_PLAYING) {
            game->player_attack_steps = 0;
            game->pending_pressed = 0;
            break;
        }
    }
    return steps;
}

uint32_t reaktorvagt_game_take_events(ReaktorvagtGame *game)
{
    uint32_t events = game->events;

    game->events = 0;
    return events;
}

void reaktorvagt_game_view(const ReaktorvagtGame *game, ReaktorvagtView *view)
{
    float alpha = motor_clock_alpha(&game->clock);

    view->player_position = motor_interpolate(game->player.previous, game->player.position, alpha);
    view->enemy_position = motor_interpolate(game->enemy.previous, game->enemy.position, alpha);
    view->player_facing = game->player_facing;
    view->enemy_facing = game->enemy_facing;
    view->attack_strength = (float)game->player_attack_steps / (float)REAKTORVAGT_ATTACK_DURATION;
    view->player_health = game->player_health;
    view->enemy_health = game->enemy_health;
    view->enemy_mode = game->enemy_mode;
    view->checkpoint_active = game->checkpoint_active;
    view->phase = game->phase;
}
