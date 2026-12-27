import pygame
import settings
from sprites.sprite_loader import (
    GOKU_BACKGROUND_COLOR,
    GOKU_BACKGROUND_TOLERANCE,
    GOKU_SPRITE_FRAME,
    GOKU_WALK_FRAMES,
    load_actor_walk_cycle,
    select_actor_image,
)

class Player(pygame.sprite.Sprite):
    # Animation states
    IDLE   = "idle"
    RUN    = "run"
    JUMP   = "jump"
    ATTACK = "attack"   # ki blast or melee

    def __init__(self, x, y):
        super().__init__()
        self.width  = 28
        self.height = 48
        self._sprite_directions = load_actor_walk_cycle(
            "goku.png",
            GOKU_SPRITE_FRAME,
            (self.width, self.height),
            GOKU_BACKGROUND_TOLERANCE,
            GOKU_BACKGROUND_COLOR,
            animation_frames=GOKU_WALK_FRAMES,
            animation_region=(0, 31, self.width, self.height - 31),
        )
        self.image  = self._sprite_directions[0][0]
        self.rect   = self.image.get_rect(topleft=(x, y))

        # Physics
        self.vel       = pygame.math.Vector2(0, 0)
        self.on_ground = False
        self.facing    = 1          # 1 = right, -1 = left

        # Stats
        self.hp        = settings.PLAYER_MAX_HP
        self.lives     = settings.PLAYER_LIVES
        self.score     = 0
        self.dead      = False

        # Invincibility after hit
        self.invincible      = False
        self.invincible_timer = 0

        # Jump state — allow up to 2 jumps (double jump)
        self.jumps_left = 2
        self._jump_key_held = False   # prevents holding UP from firing both jumps at once

        # Attack state
        self.anim_state        = self.IDLE
        self.attack_timer      = 0
        self.melee_active      = False
        self.melee_hit_targets: set[pygame.sprite.Sprite] = set()
        self.image_offset_x    = 0
        self.ki_blast_cooldown = 0
        self.melee_cooldown    = 0

        # Visual blink for invincibility
        self._blink = True
        self._animation_tick = 0

        self._draw_self()

    # ------------------------------------------------------------------
    # Input & update
    # ------------------------------------------------------------------
    def handle_input(self, keys):
        # Horizontal movement
        self.vel.x = 0
        if keys[pygame.K_LEFT]:
            self.vel.x  = -settings.PLAYER_SPEED
            self.facing = -1
        if keys[pygame.K_RIGHT]:
            self.vel.x  = settings.PLAYER_SPEED
            self.facing = 1

        # Jump — double jump: allowed any time jumps_left > 0, key must be freshly pressed
        jump_pressed = keys[pygame.K_SPACE] or keys[pygame.K_UP]
        if jump_pressed and not self._jump_key_held and self.jumps_left > 0:
            self.vel.y       = settings.PLAYER_JUMP_FORCE
            self.on_ground   = False
            self.jumps_left -= 1
        self._jump_key_held = jump_pressed

        # Ki blast — returns True if should fire
        fire_ki = False
        if keys[pygame.K_z] and self.ki_blast_cooldown <= 0:
            fire_ki = True
            self.ki_blast_cooldown = 20
            self.anim_state  = self.ATTACK
            self.attack_timer = 15

        # Melee — returns True if should activate hitbox
        do_melee = False
        if keys[pygame.K_x] and self.melee_cooldown <= 0:
            do_melee = True
            self.melee_cooldown = settings.MELEE_DURATION + 10
            self.melee_active   = True
            self.melee_hit_targets.clear()
            self.attack_timer   = settings.MELEE_DURATION
            self.anim_state     = self.ATTACK

        return fire_ki, do_melee

    def update(self, dt, platforms):
        # Cooldowns
        if self.ki_blast_cooldown > 0:
            self.ki_blast_cooldown -= 1
        if self.melee_cooldown > 0:
            self.melee_cooldown -= 1

        # Attack animation timer
        if self.attack_timer > 0:
            self.attack_timer -= 1
            if self.attack_timer <= 0:
                self.melee_active = False
                self.anim_state   = self.IDLE

        # Gravity
        self.vel.y += settings.GRAVITY
        if self.vel.y > settings.MAX_FALL_SPEED:
            self.vel.y = settings.MAX_FALL_SPEED

        # Apply movement and resolve collisions
        self.rect.x += int(self.vel.x)
        self._collide_x(platforms)

        self.rect.y += int(self.vel.y)
        self._collide_y(platforms)

        # Keep player within map left boundary
        if self.rect.left < 0:
            self.rect.left = 0

        # Determine animation state if not attacking
        if self.anim_state != self.ATTACK:
            if not self.on_ground:
                self.anim_state = self.JUMP
            elif abs(self.vel.x) > 0.1:
                self.anim_state = self.RUN
            else:
                self.anim_state = self.IDLE

        # Invincibility countdown
        if self.invincible:
            self.invincible_timer -= 1
            self._blink = not self._blink
            if self.invincible_timer <= 0:
                self.invincible = False
                self._blink     = True

        self._animation_tick += 1
        self._draw_self()

    # ------------------------------------------------------------------
    # Collision helpers
    # ------------------------------------------------------------------
    def _collide_x(self, platforms):
        hits = pygame.sprite.spritecollide(self, platforms, False)
        for tile in hits:
            if self.vel.x > 0:
                self.rect.right = tile.rect.left
            elif self.vel.x < 0:
                self.rect.left  = tile.rect.right

    def _collide_y(self, platforms):
        self.on_ground = False
        hits = pygame.sprite.spritecollide(self, platforms, False)
        for tile in hits:
            if self.vel.y > 0:
                self.rect.bottom = tile.rect.top
                self.vel.y       = 0
                self.on_ground   = True
                self.jumps_left  = 2   # reset double jump on landing
            elif self.vel.y < 0:
                self.rect.top  = tile.rect.bottom
                self.vel.y     = 0

    # ------------------------------------------------------------------
    # Damage / death
    # ------------------------------------------------------------------
    def take_damage(self, amount: int):
        if self.invincible or self.dead:
            return
        self.hp -= amount
        self.invincible       = True
        self.invincible_timer = settings.PLAYER_INVINCIBLE_DURATION
        self._blink           = False
        if self.hp <= 0:
            self.hp = 0
            self._lose_life()

    def _lose_life(self):
        self.lives -= 1
        if self.lives <= 0:
            self.dead = True
        else:
            self.hp         = settings.PLAYER_MAX_HP
            self.invincible = True
            self.invincible_timer = settings.PLAYER_INVINCIBLE_DURATION * 2

    def get_melee_rect(self) -> pygame.Rect:
        """Returns the hitbox rect in world space for the current melee attack.
        Sized to match PUNCH_REACH so it lines up with the visible fist."""
        reach  = self.PUNCH_EXTENSION
        height = self.PUNCH_HEIGHT
        y = self.rect.top + self.height // 2 - height // 2 + 1
        if self.facing == 1:
            return pygame.Rect(self.rect.left + self.width, y, reach, height)
        else:
            return pygame.Rect(self.rect.right - self.width - reach, y, reach, height)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------

    # How far the punch fist extends beyond the body (pixels)
    PUNCH_REACH = 12
    PUNCH_FIST_WIDTH = 6
    PUNCH_HEIGHT = 8
    PUNCH_EXTENSION = PUNCH_REACH + PUNCH_FIST_WIDTH

    def _draw_self(self):
        if not self._blink:
            image_width = self.width + (
                self.PUNCH_EXTENSION if self.melee_active else 0
            )
            self.image = pygame.Surface((image_width, self.height), pygame.SRCALPHA)
            self.image_offset_x = (
                -self.PUNCH_EXTENSION
                if self.melee_active and self.facing == -1
                else 0
            )
            return

        self.image_offset_x = 0
        if not self.melee_active:
            self.image = select_actor_image(
                self._sprite_directions,
                self.facing,
                1,
                self.anim_state == self.RUN,
                self._animation_tick,
                frame_duration=12,
            )
            return

        base = self._sprite_directions[0][0]
        self.image = pygame.Surface(
            (self.width + self.PUNCH_EXTENSION, self.height), pygame.SRCALPHA
        )
        outline = (26, 33, 51)
        sleeve = (203, 115, 0)
        skin = (255, 213, 165)
        wristband = (12, 55, 222)
        arm_y = self.height // 2
        canvas_width = self.width + self.PUNCH_EXTENSION
        shoulder_x = self.width - 8
        elbow_x = self.width + 4
        wrist_x = self.width + self.PUNCH_REACH - 3
        fist_x = self.width + self.PUNCH_REACH
        fist_rect = pygame.Rect(
            fist_x,
            arm_y - 3,
            self.PUNCH_FIST_WIDTH,
            self.PUNCH_HEIGHT,
        )
        arm_outline = [
            (shoulder_x, arm_y - 2), (self.width + 1, arm_y - 3),
            (elbow_x, arm_y - 2), (wrist_x, arm_y - 2),
            (fist_x + 1, arm_y - 3), (canvas_width, arm_y - 2),
            (canvas_width, arm_y + 2), (fist_x + 1, arm_y + 3),
            (wrist_x, arm_y + 2), (elbow_x, arm_y + 2),
            (self.width + 1, arm_y + 3), (shoulder_x, arm_y + 2),
        ]
        pygame.draw.polygon(self.image, outline, arm_outline)
        pygame.draw.polygon(
            self.image,
            sleeve,
            [(shoulder_x, arm_y - 1), (self.width + 1, arm_y - 2),
             (elbow_x, arm_y - 1), (elbow_x, arm_y + 1),
             (self.width + 1, arm_y + 2), (shoulder_x, arm_y + 1)],
        )
        pygame.draw.polygon(
            self.image,
            skin,
            [(elbow_x - 1, arm_y - 1), (wrist_x - 1, arm_y - 1),
             (fist_x + 1, arm_y - 2), (fist_x + 3, arm_y - 1),
             (fist_x + 3, arm_y + 1), (fist_x + 1, arm_y + 2),
             (wrist_x - 1, arm_y + 1), (elbow_x - 1, arm_y + 1)],
        )
        pygame.draw.rect(self.image, wristband, (wrist_x, arm_y - 3, 3, 7))
        pygame.draw.rect(self.image, skin, fist_rect)
        pygame.draw.rect(self.image, outline, fist_rect, 1)
        pygame.draw.line(
            self.image,
            outline,
            (fist_rect.left + 2, arm_y - 1),
            (fist_rect.right - 2, arm_y - 1),
        )
        pygame.draw.line(
            self.image,
            outline,
            (fist_rect.left + 2, arm_y + 1),
            (fist_rect.right - 2, arm_y + 2),
        )

        self.image.blit(base, (0, 0))
        if self.facing == -1:
            self.image = pygame.transform.flip(self.image, True, False)
            self.image_offset_x = -self.PUNCH_EXTENSION
