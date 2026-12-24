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

        # Jump
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP]) and self.on_ground:
            self.vel.y    = settings.PLAYER_JUMP_FORCE
            self.on_ground = False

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
        """Returns the hitbox rect in world space for the current melee attack."""
        if self.facing == 1:
            return pygame.Rect(self.rect.right, self.rect.top + 8,
                               settings.MELEE_RANGE, self.height - 16)
        else:
            return pygame.Rect(self.rect.left - settings.MELEE_RANGE, self.rect.top + 8,
                               settings.MELEE_RANGE, self.height - 16)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def _draw_self(self):
        self.image.fill((0, 0, 0, 0))

        if not self._blink:
            return   # blink off during invincibility

        flip = self.facing == -1
        surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        W, H = self.width, self.height

        # --- Legs ---
        leg_color = (230, 110, 0)
        pygame.draw.rect(surf, leg_color, (3,  H-20, 10, 20))
        pygame.draw.rect(surf, leg_color, (W-13, H-20, 10, 20))

        # Boots
        boot_color = (20, 20, 180)
        pygame.draw.rect(surf, boot_color, (1,  H-10, 12, 10))
        pygame.draw.rect(surf, boot_color, (W-13, H-10, 12, 10))

        # Walk animation: bob legs
        if self.anim_state == self.RUN:
            import math
            bob = int(4 * math.sin(pygame.time.get_ticks() * 0.015))
            pygame.draw.rect(surf, leg_color, (3,  H-20+bob, 10, 20-bob))
            pygame.draw.rect(surf, leg_color, (W-13, H-20-bob, 10, 20+bob))

        # --- Body (gi) ---
        gi_color = (230, 110, 0)
        pygame.draw.rect(surf, gi_color, (3, H//2-6, W-6, 22))

        # Belt
        pygame.draw.rect(surf, (100, 60, 0), (3, H//2+12, W-6, 5))

        # --- Arms ---
        arm_y    = H//2 - 4
        arm_color = gi_color
        if self.anim_state == self.ATTACK:
            # Extend front arm forward
            if not flip:
                pygame.draw.rect(surf, arm_color, (W-4, arm_y, 14, 8))  # extended right
                pygame.draw.rect(surf, arm_color, (0,   arm_y, 8,  18)) # back arm
            else:
                pygame.draw.rect(surf, arm_color, (-10, arm_y, 14, 8))  # extended left
                pygame.draw.rect(surf, arm_color, (W-8, arm_y, 8,  18)) # back arm
        else:
            pygame.draw.rect(surf, arm_color, (0,   arm_y, 8, 18))
            pygame.draw.rect(surf, arm_color, (W-8, arm_y, 8, 18))

        # --- Head ---
        head_cx, head_cy = W//2, H//2 - 16
        pygame.draw.circle(surf, (255, 220, 170), (head_cx, head_cy), 13)

        # Eyes
        eye_offset = 3 if not flip else -3
        pygame.draw.circle(surf, (30, 30, 30), (head_cx - eye_offset - 2, head_cy - 2), 2)
        pygame.draw.circle(surf, (30, 30, 30), (head_cx + eye_offset - 2, head_cy - 2), 2)

        # Mouth
        pygame.draw.arc(surf, (160, 80, 60),
                        pygame.Rect(head_cx-5, head_cy+2, 10, 7),
                        3.5, 6.0, 2)

        # --- Spiky hair ---
        hair_positions = [(-10,-14),(-5,-18),(0,-20),(5,-18),(10,-14),
                          (-13,-8),(13,-8)]
        for dx, dy in hair_positions:
            pygame.draw.circle(surf, (20, 20, 20),
                               (head_cx + dx, head_cy + dy), 7)

        # Ki blast charge glow when attacking
        if self.anim_state == self.ATTACK and not flip:
            glow = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 230, 50, 160), (10, 10), 10)
            surf.blit(glow, (W - 6, arm_y - 6))

        # Flip if facing left
        if flip:
            surf = pygame.transform.flip(surf, True, False)

        self.image.blit(surf, (0, 0))
