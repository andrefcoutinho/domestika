import pygame
import settings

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
        self.image  = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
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
        self.ki_blast_cooldown = 0
        self.melee_cooldown    = 0

        # Visual blink for invincibility
        self._blink = True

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
        reach  = self.PUNCH_REACH + 10   # fist width included
        height = 16                       # fist vertical size
        y      = self.rect.top + self.height // 2 - 4   # arm_y in world space
        if self.facing == 1:
            return pygame.Rect(self.rect.left + self.width, y, reach, height)
        else:
            return pygame.Rect(self.rect.right - self.width - reach, y, reach, height)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------

    # How far the punch fist extends beyond the body (pixels)
    PUNCH_REACH = 26

    def _draw_self(self):
        import math

        punching = self.anim_state == self.ATTACK and self.melee_active

        # During a punch we need a wider canvas so the arm doesn't get clipped.
        # The extra pixels go on the RIGHT side; we flip afterwards if facing left.
        canvas_w = self.width + (self.PUNCH_REACH if punching else 0)
        canvas_h = self.height

        surf = pygame.Surface((canvas_w, canvas_h), pygame.SRCALPHA)

        # Body origin is always at x=0 on the canvas (arm extends to the right)
        W  = self.width   # body width — used for all body-relative coords
        H  = canvas_h

        if not self._blink:
            if self.image.get_size() != (canvas_w, canvas_h):
                self.image = pygame.Surface((canvas_w, canvas_h), pygame.SRCALPHA)
            self.image.fill((0, 0, 0, 0))
            return

        gi_color   = (230, 110, 0)
        boot_color = (20, 20, 180)
        skin_color = (255, 220, 170)
        arm_y      = H // 2 - 4

        # --- Legs ---
        pygame.draw.rect(surf, gi_color,   (3,     H-20, 10, 20))
        pygame.draw.rect(surf, gi_color,   (W-13,  H-20, 10, 20))
        pygame.draw.rect(surf, boot_color, (1,     H-10, 12, 10))
        pygame.draw.rect(surf, boot_color, (W-13,  H-10, 12, 10))

        # Walk leg bob
        if self.anim_state == self.RUN:
            bob = int(4 * math.sin(pygame.time.get_ticks() * 0.015))
            pygame.draw.rect(surf, gi_color, (3,    H-20+bob,  10, 20-bob))
            pygame.draw.rect(surf, gi_color, (W-13, H-20-bob,  10, 20+bob))

        # --- Body ---
        pygame.draw.rect(surf, gi_color,      (3, H//2-6, W-6, 22))
        pygame.draw.rect(surf, (100, 60, 0),  (3, H//2+12, W-6, 5))   # belt

        # --- Arms ---
        if punching:
            # Back arm (left side of body, stays put)
            pygame.draw.rect(surf, gi_color, (0, arm_y, 8, 18))
            # Punching arm: upper arm + forearm extending right
            pygame.draw.rect(surf, gi_color, (W - 8, arm_y,     8,  10))  # upper arm
            pygame.draw.rect(surf, gi_color, (W - 2, arm_y + 2, self.PUNCH_REACH + 2, 8))  # forearm
            # Fist
            fist_x = W - 2 + self.PUNCH_REACH
            fist_y = arm_y + 1
            pygame.draw.rect(surf, skin_color, (fist_x, fist_y, 10, 10))
            # Knuckle lines
            for i in range(3):
                pygame.draw.line(surf, (180, 120, 90),
                                 (fist_x + 2 + i*3, fist_y + 1),
                                 (fist_x + 2 + i*3, fist_y + 9), 1)
        elif self.anim_state == self.ATTACK:
            # Ki blast pose: back arm down, front arm extended straight
            pygame.draw.rect(surf, gi_color, (0,    arm_y,     8, 18))  # back arm
            pygame.draw.rect(surf, gi_color, (W-8,  arm_y - 2, 8, 10))  # upper
            pygame.draw.rect(surf, gi_color, (W-4,  arm_y - 4, 6, 8))   # forearm angled up
            # Glowing palm
            glow = pygame.Surface((16, 16), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 230, 50, 200), (8, 8), 8)
            surf.blit(glow, (W - 2, arm_y - 10))
        else:
            pygame.draw.rect(surf, gi_color, (0,   arm_y, 8, 18))
            pygame.draw.rect(surf, gi_color, (W-8, arm_y, 8, 18))

        # --- Head ---
        head_cx, head_cy = W // 2, H // 2 - 16
        pygame.draw.circle(surf, skin_color, (head_cx, head_cy), 13)
        pygame.draw.circle(surf, (30, 30, 30), (head_cx - 5, head_cy - 2), 2)
        pygame.draw.circle(surf, (30, 30, 30), (head_cx + 5, head_cy - 2), 2)
        pygame.draw.arc(surf, (160, 80, 60),
                        pygame.Rect(head_cx-5, head_cy+2, 10, 7), 3.5, 6.0, 2)

        # --- Spiky hair ---
        for dx, dy in [(-10,-14),(-5,-18),(0,-20),(5,-18),(10,-14),(-13,-8),(13,-8)]:
            pygame.draw.circle(surf, (20, 20, 20), (head_cx+dx, head_cy+dy), 7)

        # --- Flip if facing left ---
        # When facing left the punch extends to the LEFT, so we flip the whole canvas.
        if self.facing == -1:
            surf = pygame.transform.flip(surf, True, False)

        # Always keep self.image at canvas_w × canvas_h so the arm is visible,
        # but never change self.rect (physics must stay body-sized at 28×48).
        if self.image.get_size() != (canvas_w, canvas_h):
            self.image = pygame.Surface((canvas_w, canvas_h), pygame.SRCALPHA)

        self.image.fill((0, 0, 0, 0))

        # When facing left, the extra punch pixels are on the left of the canvas
        # after the flip — offset the blit so the body part still aligns with rect.topleft.
        blit_x = self.PUNCH_REACH if (self.facing == -1 and punching) else 0
        self.image.blit(surf, (blit_x, 0))
