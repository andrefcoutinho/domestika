import pygame
import math
import settings
from sprites.projectile import EnemyProjectile

# ---------------------------------------------------------------------------
# Base enemy
# ---------------------------------------------------------------------------
class Enemy(pygame.sprite.Sprite):
    WIDTH  = 28
    HEIGHT = 44

    def __init__(self, x, y, hp, speed, damage, color_body, color_head):
        super().__init__()
        self.image      = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        self.rect       = self.image.get_rect(bottomleft=(x, y + self.HEIGHT))
        self.vel        = pygame.math.Vector2(speed, 0)
        self.on_ground  = False
        self.hp         = hp
        self.max_hp     = hp
        self.speed      = speed
        self.damage     = damage
        self.color_body = color_body
        self.color_head = color_head

        self.knock_timer    = 0
        self.flash_timer    = 0
        self.projectiles    = None   # group injected by Gameplay
        self._tick          = 0

    # --- Physics ----------------------------------------------------------
    def update(self, dt, platforms, player=None):
        if self.knock_timer > 0:
            self.knock_timer -= 1
        else:
            self._ai(platforms, player)

        # Gravity
        self.vel.y += settings.GRAVITY * 0.9
        if self.vel.y > settings.MAX_FALL_SPEED:
            self.vel.y = settings.MAX_FALL_SPEED

        self.rect.x += int(self.vel.x)
        self._collide_x(platforms)
        self.rect.y += int(self.vel.y)
        self._collide_y(platforms)

        if self.flash_timer > 0:
            self.flash_timer -= 1

        self._tick += 1
        self._draw()

    def _ai(self, platforms, player):
        """Default: patrol, reverse at edges/walls."""
        pass   # overridden per enemy type

    def _collide_x(self, platforms):
        hits = pygame.sprite.spritecollide(self, platforms, False)
        for tile in hits:
            if self.vel.x > 0:
                self.rect.right = tile.rect.left
                self.vel.x      = -self.speed
            elif self.vel.x < 0:
                self.rect.left  = tile.rect.right
                self.vel.x      =  self.speed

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

    # --- Damage -----------------------------------------------------------
    def take_damage(self, amount: int):
        self.hp          -= amount
        self.flash_timer  = 8
        self.knock_timer  = settings.ENEMY_KNOCK_DURATION
        # Knockback away from center of screen (simple)
        self.vel.x = -self.vel.x
        if self.hp <= 0:
            self.hp = 0
            self.kill()
            return True   # died
        return False

    # --- Drawing ----------------------------------------------------------
    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        flash = self.flash_timer > 0
        body  = (255, 255, 255) if flash else self.color_body
        head  = (255, 255, 255) if flash else self.color_head
        self._render(body, head)

    def _render(self, body, head):
        """Override per subclass for distinct looks."""
        W, H = self.WIDTH, self.HEIGHT
        pygame.draw.rect(self.image, body, (4, H//2-4, W-8, H//2))
        pygame.draw.circle(self.image, head, (W//2, H//2-10), 11)

    def _facing(self):
        return 1 if self.vel.x >= 0 else -1


# ---------------------------------------------------------------------------
# Level 1: Soldier (Earth military enemy)
# ---------------------------------------------------------------------------
class SoldierEnemy(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y,
            hp=settings.SOLDIER_HP,
            speed=settings.SOLDIER_SPEED,
            damage=settings.SOLDIER_DAMAGE,
            color_body=(90, 90, 90),
            color_head=(200, 170, 140))

    def _ai(self, platforms, player):
        self.vel.x = self.speed * self._facing()
        # Reverse at platform edges
        if self.on_ground:
            edge_check = pygame.Rect(
                self.rect.left + (self.rect.width if self._facing() > 0 else -4),
                self.rect.bottom, 4, 4)
            has_ground = any(edge_check.colliderect(t.rect) for t in platforms)
            if not has_ground:
                self.vel.x = -self.vel.x

    def _render(self, body, head):
        W, H = self.WIDTH, self.HEIGHT
        # Boots
        pygame.draw.rect(self.image, (40, 40, 40), (2, H-10, 10, 10))
        pygame.draw.rect(self.image, (40, 40, 40), (W-12, H-10, 10, 10))
        # Legs
        pygame.draw.rect(self.image, (60, 60, 80), (3, H-20, 9, 12))
        pygame.draw.rect(self.image, (60, 60, 80), (W-12, H-20, 9, 12))
        # Body (uniform)
        pygame.draw.rect(self.image, body, (3, H//2-4, W-6, 20))
        # Belt
        pygame.draw.rect(self.image, (20, 20, 20), (3, H//2+12, W-6, 4))
        # Arms
        pygame.draw.rect(self.image, body, (0, H//2-2, 6, 14))
        pygame.draw.rect(self.image, body, (W-6, H//2-2, 6, 14))
        # Head
        pygame.draw.circle(self.image, head, (W//2, H//2-14), 11)
        # Helmet
        pygame.draw.arc(self.image, (50, 50, 70),
                        pygame.Rect(W//2-11, H//2-26, 22, 18), 0, math.pi, 5)
        # Eyes
        pygame.draw.circle(self.image, (30, 30, 30), (W//2-4, H//2-15), 2)
        pygame.draw.circle(self.image, (30, 30, 30), (W//2+4, H//2-15), 2)


# ---------------------------------------------------------------------------
# Level 2: Namekian Warrior
# ---------------------------------------------------------------------------
class NamekianEnemy(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y,
            hp=settings.NAMEKIAN_HP,
            speed=settings.NAMEKIAN_SPEED,
            damage=settings.NAMEKIAN_DAMAGE,
            color_body=(30, 160, 60),
            color_head=(20, 130, 50))

    def _ai(self, platforms, player):
        self.vel.x = self.speed * self._facing()
        if self.on_ground:
            edge_check = pygame.Rect(
                self.rect.left + (self.rect.width if self._facing() > 0 else -4),
                self.rect.bottom, 4, 4)
            has_ground = any(edge_check.colliderect(t.rect) for t in platforms)
            if not has_ground:
                self.vel.x = -self.vel.x

    def _render(self, body, head):
        W, H = self.WIDTH, self.HEIGHT
        # Feet
        pygame.draw.rect(self.image, (20, 100, 40), (2, H-10, 10, 10))
        pygame.draw.rect(self.image, (20, 100, 40), (W-12, H-10, 10, 10))
        # Legs
        pygame.draw.rect(self.image, body, (3, H-20, 9, 12))
        pygame.draw.rect(self.image, body, (W-12, H-20, 9, 12))
        # Torso + gi (white)
        pygame.draw.rect(self.image, (220, 220, 220), (3, H//2-4, W-6, 20))
        pygame.draw.rect(self.image, body, (3, H//2-4, 8, 20))    # green shoulder
        pygame.draw.rect(self.image, body, (W-11, H//2-4, 8, 20))
        # Arms
        pygame.draw.rect(self.image, body, (0, H//2-2, 6, 14))
        pygame.draw.rect(self.image, body, (W-6, H//2-2, 6, 14))
        # Head
        pygame.draw.circle(self.image, head, (W//2, H//2-14), 11)
        # Antennae
        pygame.draw.line(self.image, (10, 90, 30),
                         (W//2-5, H//2-24), (W//2-10, H//2-36), 3)
        pygame.draw.line(self.image, (10, 90, 30),
                         (W//2+5, H//2-24), (W//2+10, H//2-36), 3)
        # Eyes (red)
        pygame.draw.circle(self.image, (220, 30, 30), (W//2-4, H//2-15), 2)
        pygame.draw.circle(self.image, (220, 30, 30), (W//2+4, H//2-15), 2)


# ---------------------------------------------------------------------------
# Level 3: Alien Soldier (fires projectiles)
# ---------------------------------------------------------------------------
class AlienEnemy(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y,
            hp=settings.ALIEN_HP,
            speed=settings.ALIEN_SPEED,
            damage=settings.ALIEN_DAMAGE,
            color_body=(80, 100, 130),
            color_head=(60, 80, 110))
        self.shoot_timer = settings.ALIEN_SHOOT_RATE // 2  # stagger first shot

    def _ai(self, platforms, player):
        self.vel.x = self.speed * self._facing()
        if self.on_ground:
            edge_check = pygame.Rect(
                self.rect.left + (self.rect.width if self._facing() > 0 else -4),
                self.rect.bottom, 4, 4)
            has_ground = any(edge_check.colliderect(t.rect) for t in platforms)
            if not has_ground:
                self.vel.x = -self.vel.x

        # Shoot at player
        self.shoot_timer -= 1
        if self.shoot_timer <= 0 and player and self.projectiles is not None:
            self.shoot_timer = settings.ALIEN_SHOOT_RATE
            self._fire_at_player(player)

    def _fire_at_player(self, player):
        dx = player.rect.centerx - self.rect.centerx
        speed = settings.ALIEN_PROJ_SPEED * (1 if dx > 0 else -1)
        proj = EnemyProjectile(
            self.rect.centerx, self.rect.centery,
            vel_x=speed, vel_y=0,
            color=settings.ALIEN_PROJ_COLOR,
            damage=settings.ALIEN_PROJ_DAMAGE,
        )
        self.projectiles.add(proj)

    def _render(self, body, head):
        W, H = self.WIDTH, self.HEIGHT
        # Legs
        pygame.draw.rect(self.image, (50, 60, 90), (3, H-20, 9, 20))
        pygame.draw.rect(self.image, (50, 60, 90), (W-12, H-20, 9, 20))
        # Armor plates
        pygame.draw.rect(self.image, body, (2, H//2-4, W-4, 22))
        pygame.draw.rect(self.image, (100, 130, 160), (5, H//2-2, W-10, 8))  # chest plate
        # Arms
        pygame.draw.rect(self.image, body, (0, H//2-2, 6, 14))
        pygame.draw.rect(self.image, body, (W-6, H//2-2, 6, 14))
        # Head (dome-shaped)
        pygame.draw.circle(self.image, head, (W//2, H//2-14), 12)
        # Visor (glowing cyan)
        pygame.draw.ellipse(self.image, (0, 220, 220),
                            pygame.Rect(W//2-8, H//2-20, 16, 8))
        # Shoulder guns
        pygame.draw.rect(self.image, (40, 40, 60), (-4, H//2-6, 7, 5))
        pygame.draw.rect(self.image, (40, 40, 60), (W-3, H//2-6, 7, 5))


# ---------------------------------------------------------------------------
# Boss: Frieza-style
# ---------------------------------------------------------------------------
class FriezaBoss(pygame.sprite.Sprite):
    WIDTH  = 56
    HEIGHT = 80

    def __init__(self, x, y):
        super().__init__()
        self.image   = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        self.rect    = self.image.get_rect(bottomleft=(x, y + self.HEIGHT))
        self.vel     = pygame.math.Vector2(settings.FRIEZA_SPEED_P1, 0)
        self.on_ground = False

        self.hp      = settings.FRIEZA_HP
        self.max_hp  = settings.FRIEZA_HP
        self.damage  = settings.FRIEZA_CONTACT_DAMAGE

        self.phase       = 1
        self.shoot_timer = settings.FRIEZA_SHOOT_RATE_P1
        self.projectiles = None   # injected by Gameplay
        self.flash_timer = 0
        self.knock_timer = 0
        self._tick       = 0

    # --- Helpers ----------------------------------------------------------
    def _facing(self):
        return 1 if self.vel.x >= 0 else -1

    @property
    def speed(self):
        return (settings.FRIEZA_SPEED_P1
                if self.phase == 1 else settings.FRIEZA_SPEED_P2)

    # --- Update -----------------------------------------------------------
    def update(self, dt, platforms, player=None):
        # Phase transition
        if self.hp <= self.max_hp * settings.FRIEZA_PHASE2_HP_THRESHOLD and self.phase == 1:
            self.phase = 2

        if self.knock_timer > 0:
            self.knock_timer -= 1
        else:
            self._ai(platforms, player)

        # Gravity
        self.vel.y += settings.GRAVITY * 0.8
        if self.vel.y > settings.MAX_FALL_SPEED:
            self.vel.y = settings.MAX_FALL_SPEED

        self.rect.x += int(self.vel.x)
        self._collide_x(platforms)
        self.rect.y += int(self.vel.y)
        self._collide_y(platforms)

        if self.flash_timer > 0:
            self.flash_timer -= 1

        self._tick += 1
        self._draw()

    def _ai(self, platforms, player):
        self.vel.x = self.speed * self._facing()

        # Reverse at edges / walls
        if self.on_ground:
            edge_check = pygame.Rect(
                self.rect.left + (self.rect.width if self._facing() > 0 else -4),
                self.rect.bottom, 4, 4)
            has_ground = any(edge_check.colliderect(t.rect) for t in platforms)
            if not has_ground:
                self.vel.x = -self.vel.x

        # Shoot
        self.shoot_timer -= 1
        rate = (settings.FRIEZA_SHOOT_RATE_P1
                if self.phase == 1 else settings.FRIEZA_SHOOT_RATE_P2)
        if self.shoot_timer <= 0 and player and self.projectiles is not None:
            self.shoot_timer = rate
            self._fire_at_player(player)

    def _fire_at_player(self, player):
        dx  = player.rect.centerx - self.rect.centerx
        spd = settings.FRIEZA_PROJ_SPEED * (1 if dx > 0 else -1)
        shots = 1 if self.phase == 1 else 3
        for i in range(shots):
            vy = (i - 1) * 2 if shots > 1 else 0
            proj = EnemyProjectile(
                self.rect.centerx, self.rect.centery - 10,
                vel_x=spd, vel_y=vy,
                color=settings.FRIEZA_PROJ_COLOR,
                damage=settings.FRIEZA_PROJ_DAMAGE,
            )
            self.projectiles.add(proj)

    # --- Damage -----------------------------------------------------------
    def take_damage(self, amount: int):
        self.hp          -= amount
        self.flash_timer  = 10
        self.knock_timer  = settings.ENEMY_KNOCK_DURATION
        self.vel.x        = -self.vel.x
        if self.hp <= 0:
            self.hp = 0
            self.kill()
            return True
        return False

    # --- Collisions -------------------------------------------------------
    def _collide_x(self, platforms):
        hits = pygame.sprite.spritecollide(self, platforms, False)
        for tile in hits:
            if self.vel.x > 0:
                self.rect.right = tile.rect.left
                self.vel.x = -self.speed
            elif self.vel.x < 0:
                self.rect.left  = tile.rect.right
                self.vel.x      =  self.speed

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

    # --- Draw -------------------------------------------------------------
    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        flash = self.flash_timer > 0
        W, H  = self.WIDTH, self.HEIGHT

        base_white  = (255, 255, 255) if flash else (230, 230, 240)
        base_purple = (255, 255, 255) if flash else (160, 60, 200)
        base_dark   = (255, 255, 255) if flash else (100, 30, 140)

        # Feet
        pygame.draw.rect(self.image, base_dark,  (4,  H-14, 18, 14))
        pygame.draw.rect(self.image, base_dark,  (W-22, H-14, 18, 14))
        # Tail (phase 2 only)
        if self.phase == 2:
            tail_x = W - 2 if self._facing() > 0 else -10
            pygame.draw.arc(self.image, base_purple,
                            pygame.Rect(tail_x, H//2, 12, 30), 0, math.pi, 4)

        # Legs
        pygame.draw.rect(self.image, base_white, (5,  H-28, 16, 16))
        pygame.draw.rect(self.image, base_white, (W-21, H-28, 16, 16))
        # Hip armor
        pygame.draw.rect(self.image, base_purple, (2, H-34, W-4, 10))
        # Torso
        pygame.draw.rect(self.image, base_white,  (6, H//2-10, W-12, 30))
        # Chest gem
        gem_color = (0, 220, 255) if not flash else (255, 255, 255)
        pygame.draw.circle(self.image, gem_color, (W//2, H//2+2), 6)
        # Shoulder armor
        pygame.draw.ellipse(self.image, base_purple, (0,  H//2-14, 16, 14))
        pygame.draw.ellipse(self.image, base_purple, (W-16, H//2-14, 16, 14))
        # Arms
        pygame.draw.rect(self.image, base_white, (0,  H//2-8, 10, 22))
        pygame.draw.rect(self.image, base_white, (W-10, H//2-8, 10, 22))
        # Hands
        pygame.draw.circle(self.image, (220, 180, 160) if not flash else (255,255,255),
                           (5, H//2+16), 6)
        pygame.draw.circle(self.image, (220, 180, 160) if not flash else (255,255,255),
                           (W-5, H//2+16), 6)

        # Neck
        pygame.draw.rect(self.image, base_white, (W//2-5, H//2-18, 10, 10))
        # Head (dome)
        pygame.draw.circle(self.image, base_white, (W//2, H//2-28), 18)
        # Crown horns
        pygame.draw.polygon(self.image, base_dark,
                            [(W//2-14, H//2-42),(W//2-8, H//2-24),(W//2-18, H//2-24)])
        pygame.draw.polygon(self.image, base_dark,
                            [(W//2+14, H//2-42),(W//2+8, H//2-24),(W//2+18, H//2-24)])
        # Phase 2: extra side horns
        if self.phase == 2:
            pygame.draw.polygon(self.image, base_purple,
                                [(W//2-24, H//2-28),(W//2-14, H//2-16),(W//2-14, H//2-36)])
            pygame.draw.polygon(self.image, base_purple,
                                [(W//2+24, H//2-28),(W//2+14, H//2-16),(W//2+14, H//2-36)])
        # Eyes
        eye_color = (220, 30, 30) if not flash else (255,255,255)
        pygame.draw.circle(self.image, eye_color, (W//2-7, H//2-30), 4)
        pygame.draw.circle(self.image, eye_color, (W//2+7, H//2-30), 4)
        # Pupils
        pygame.draw.circle(self.image, (10,10,10), (W//2-6, H//2-30), 2)
        pygame.draw.circle(self.image, (10,10,10), (W//2+8, H//2-30), 2)

        # Aura lines (phase 2)
        if self.phase == 2:
            import random
            for _ in range(4):
                ax = random.randint(0, W)
                pygame.draw.line(self.image, (*base_purple, 100),
                                 (ax, H//2-10), (ax + random.randint(-10, 10), H//2-50), 2)
