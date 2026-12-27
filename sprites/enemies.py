import pygame
import math
import settings
from sprites.projectile import EnemyProjectile
from sprites.sprite_loader import load_actor_walk_cycle, select_actor_image


def _load_sprite_directions(sprite, size):
    return (
        load_actor_walk_cycle(sprite[0], sprite[1], size, sprite[2])
        if sprite
        else None
    )

# ---------------------------------------------------------------------------
# Base enemy
# ---------------------------------------------------------------------------
class Enemy(pygame.sprite.Sprite):
    WIDTH  = 28
    HEIGHT = 44
    SPRITE = None
    SPRITE_FACING = 1

    def __init__(self, x, y, hp, speed, damage, color_body, color_head):
        super().__init__()
        self._sprite_directions = _load_sprite_directions(
            self.SPRITE, (self.WIDTH, self.HEIGHT)
        )
        self.image      = self._sprite_directions[0][0] if self._sprite_directions else pygame.Surface(
            (self.WIDTH, self.HEIGHT), pygame.SRCALPHA
        )
        self.rect       = self.image.get_rect(bottomleft=(x, y + self.HEIGHT))
        self.vel        = pygame.math.Vector2(speed, 0)
        self.on_ground  = False
        self.facing     = self.SPRITE_FACING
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
        if player and player.rect.centerx != self.rect.centerx:
            self.facing = 1 if player.rect.centerx > self.rect.centerx else -1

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
        if self._sprite_directions:
            self.image = select_actor_image(
                self._sprite_directions,
                self.facing,
                self.SPRITE_FACING,
                abs(self.vel.x) > 0.1,
                self._tick,
                self.flash_timer > 0,
            )
            return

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
    SPRITE = ("celljr.png", (18, 88, 34, 48), 42)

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
    SPRITE = ("friezaforce.png", (20, 40, 38, 50), 24)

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
    SPRITE = ("sayan.png", (0, 100, 48, 60), None)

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
# Shared Boss base (Cell, Frieza, Beerus all inherit this)
# ---------------------------------------------------------------------------
class BossBase(pygame.sprite.Sprite):
    WIDTH  = 56
    HEIGHT = 80
    SPRITE = None
    SPRITE_FACING = 1

    def __init__(self, x, y, hp, speed_p1, speed_p2,
                 shoot_rate_p1, shoot_rate_p2,
                 proj_speed, proj_damage, proj_color,
                 contact_damage, phase2_threshold):
        super().__init__()
        self._sprite_directions = _load_sprite_directions(
            self.SPRITE, (self.WIDTH, self.HEIGHT)
        )
        self.image   = self._sprite_directions[0][0] if self._sprite_directions else pygame.Surface(
            (self.WIDTH, self.HEIGHT), pygame.SRCALPHA
        )
        self.rect    = self.image.get_rect(bottomleft=(x, y + self.HEIGHT))
        self.vel     = pygame.math.Vector2(speed_p1, 0)
        self.on_ground = False
        self.facing  = self.SPRITE_FACING

        self.hp      = hp
        self.max_hp  = hp
        self.damage  = contact_damage

        self._speed_p1       = speed_p1
        self._speed_p2       = speed_p2
        self._shoot_rate_p1  = shoot_rate_p1
        self._shoot_rate_p2  = shoot_rate_p2
        self._proj_speed     = proj_speed
        self._proj_damage    = proj_damage
        self._proj_color     = proj_color
        self._phase2_thresh  = phase2_threshold

        self.phase       = 1
        self.shoot_timer = shoot_rate_p1
        self.projectiles = None
        self.flash_timer = 0
        self.knock_timer = 0
        self._tick       = 0

    def _facing(self):
        return 1 if self.vel.x >= 0 else -1

    @property
    def speed(self):
        return self._speed_p1 if self.phase == 1 else self._speed_p2

    def update(self, dt, platforms, player=None):
        if self.hp <= self.max_hp * self._phase2_thresh and self.phase == 1:
            self.phase = 2

        if player and player.rect.centerx != self.rect.centerx:
            self.facing = 1 if player.rect.centerx > self.rect.centerx else -1

        if self.knock_timer > 0:
            self.knock_timer -= 1
        else:
            self._ai(platforms, player)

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
        if self.on_ground:
            edge_check = pygame.Rect(
                self.rect.left + (self.rect.width if self._facing() > 0 else -4),
                self.rect.bottom, 4, 4)
            has_ground = any(edge_check.colliderect(t.rect) for t in platforms)
            if not has_ground:
                self.vel.x = -self.vel.x

        self.shoot_timer -= 1
        rate = self._shoot_rate_p1 if self.phase == 1 else self._shoot_rate_p2
        if self.shoot_timer <= 0 and player and self.projectiles is not None:
            self.shoot_timer = rate
            self._fire_at_player(player)

    def _fire_at_player(self, player):
        dx  = player.rect.centerx - self.rect.centerx
        spd = self._proj_speed * (1 if dx > 0 else -1)
        shots = 1 if self.phase == 1 else 3
        for i in range(shots):
            vy = (i - 1) * 2 if shots > 1 else 0
            proj = EnemyProjectile(
                self.rect.centerx, self.rect.centery - 10,
                vel_x=spd, vel_y=vy,
                color=self._proj_color,
                damage=self._proj_damage,
            )
            self.projectiles.add(proj)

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

    def _draw(self):
        """Subclasses override this."""
        pass

    def _draw_sprite(self) -> bool:
        if not self._sprite_directions:
            return False
        self.image = select_actor_image(
            self._sprite_directions,
            self.facing,
            self.SPRITE_FACING,
            abs(self.vel.x) > 0.1,
            self._tick,
            self.flash_timer > 0,
        )
        return True


# ---------------------------------------------------------------------------
# Boss Level 1: Cell
# ---------------------------------------------------------------------------
class CellBoss(BossBase):
    SPRITE = ("cell.png", (114, 140, 38, 66), 20)
    SPRITE_FACING = -1

    def __init__(self, x, y):
        super().__init__(x, y,
            hp=settings.CELL_HP,
            speed_p1=settings.CELL_SPEED_P1,
            speed_p2=settings.CELL_SPEED_P2,
            shoot_rate_p1=settings.CELL_SHOOT_RATE_P1,
            shoot_rate_p2=settings.CELL_SHOOT_RATE_P2,
            proj_speed=settings.CELL_PROJ_SPEED,
            proj_damage=settings.CELL_PROJ_DAMAGE,
            proj_color=settings.CELL_PROJ_COLOR,
            contact_damage=settings.CELL_CONTACT_DAMAGE,
            phase2_threshold=settings.CELL_PHASE2_HP_THRESHOLD,
        )

    def _draw(self):
        if self._draw_sprite():
            return

        self.image.fill((0, 0, 0, 0))
        flash = self.flash_timer > 0
        W, H  = self.WIDTH, self.HEIGHT

        green  = (255, 255, 255) if flash else (60,  180,  60)
        dark   = (255, 255, 255) if flash else (20,  100,  20)
        spots  = (255, 255, 255) if flash else (0,   140,  40)
        skin   = (255, 255, 255) if flash else (200, 230, 160)

        # Feet / tail base
        pygame.draw.rect(self.image, dark,  (4,  H-14, 18, 14))
        pygame.draw.rect(self.image, dark,  (W-22, H-14, 18, 14))

        # Phase 2: tail curled behind
        if self.phase == 2:
            pygame.draw.arc(self.image, dark,
                            pygame.Rect(W-10, H//2+5, 14, 28), 0, math.pi, 5)
            # Stinger tip
            pygame.draw.circle(self.image, (220, 230, 60) if not flash else (255,255,255),
                                (W-3, H//2+5), 5)

        # Legs
        pygame.draw.rect(self.image, green, (5,  H-28, 16, 16))
        pygame.draw.rect(self.image, green, (W-21, H-28, 16, 16))
        # Hip armor
        pygame.draw.rect(self.image, dark, (2, H-34, W-4, 8))

        # Torso — Cell's distinctive black/green pattern
        pygame.draw.rect(self.image, green, (5, H//2-12, W-10, 32))
        # Black stripes on torso
        for sy in range(H//2-10, H//2+18, 8):
            pygame.draw.line(self.image, dark, (5, sy), (W-5, sy), 2)
        # Purple spot pattern
        for sx, sy in [(10, H//2-6), (W-16, H//2-6), (W//2-4, H//2+4)]:
            pygame.draw.circle(self.image, spots, (sx, sy), 4)

        # Shoulder spikes
        pygame.draw.polygon(self.image, dark,
                            [(0, H//2-16), (8, H//2-10), (0, H//2-4)])
        pygame.draw.polygon(self.image, dark,
                            [(W, H//2-16), (W-8, H//2-10), (W, H//2-4)])

        # Arms
        pygame.draw.rect(self.image, green, (0,   H//2-10, 10, 24))
        pygame.draw.rect(self.image, green, (W-10, H//2-10, 10, 24))

        # Neck
        pygame.draw.rect(self.image, green, (W//2-5, H//2-18, 10, 8))

        # Head — insectoid shape
        pygame.draw.ellipse(self.image, green, (W//2-16, H//2-38, 32, 26))
        # Black stripes on head
        for i in range(3):
            x0 = W//2 - 14 + i * 10
            pygame.draw.line(self.image, dark, (x0, H//2-38), (x0+4, H//2-14), 2)

        # Eyes (compound, insect)
        eye_col = (200, 230, 50) if not flash else (255, 255, 255)
        pygame.draw.ellipse(self.image, eye_col,
                            pygame.Rect(W//2-14, H//2-34, 10, 8))
        pygame.draw.ellipse(self.image, eye_col,
                            pygame.Rect(W//2+4,  H//2-34, 10, 8))
        # Pupils
        pygame.draw.circle(self.image, (10, 10, 10), (W//2-9,  H//2-30), 3)
        pygame.draw.circle(self.image, (10, 10, 10), (W//2+9,  H//2-30), 3)

        # Head crest spikes (phase 2 extra spikes)
        pygame.draw.polygon(self.image, dark,
                            [(W//2, H//2-48), (W//2-6, H//2-36), (W//2+6, H//2-36)])
        if self.phase == 2:
            pygame.draw.polygon(self.image, dark,
                                [(W//2-10, H//2-46), (W//2-14, H//2-34), (W//2-4, H//2-34)])
            pygame.draw.polygon(self.image, dark,
                                [(W//2+10, H//2-46), (W//2+14, H//2-34), (W//2+4, H//2-34)])
            # Aura
            for _ in range(3):
                ax = __import__('random').randint(0, W)
                pygame.draw.line(self.image, (*green, 90),
                                 (ax, H//2-10), (ax + __import__('random').randint(-8,8), H//2-44), 2)


# ---------------------------------------------------------------------------
# Boss Level 2: Frieza
# ---------------------------------------------------------------------------
class FriezaBoss(BossBase):
    SPRITE = ("frieza.png", (0, 0, 50, 65), None)
    SPRITE_FACING = 1

    def __init__(self, x, y):
        super().__init__(x, y,
            hp=settings.FRIEZA_HP,
            speed_p1=settings.FRIEZA_SPEED_P1,
            speed_p2=settings.FRIEZA_SPEED_P2,
            shoot_rate_p1=settings.FRIEZA_SHOOT_RATE_P1,
            shoot_rate_p2=settings.FRIEZA_SHOOT_RATE_P2,
            proj_speed=settings.FRIEZA_PROJ_SPEED,
            proj_damage=settings.FRIEZA_PROJ_DAMAGE,
            proj_color=settings.FRIEZA_PROJ_COLOR,
            contact_damage=settings.FRIEZA_CONTACT_DAMAGE,
            phase2_threshold=settings.FRIEZA_PHASE2_HP_THRESHOLD,
        )

    def _draw(self):
        if self._draw_sprite():
            return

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
        hand_col = (220, 180, 160) if not flash else (255,255,255)
        pygame.draw.circle(self.image, hand_col, (5,  H//2+16), 6)
        pygame.draw.circle(self.image, hand_col, (W-5, H//2+16), 6)

        # Neck
        pygame.draw.rect(self.image, base_white, (W//2-5, H//2-18, 10, 10))
        # Head dome
        pygame.draw.circle(self.image, base_white, (W//2, H//2-28), 18)
        # Crown horns
        pygame.draw.polygon(self.image, base_dark,
                            [(W//2-14, H//2-42),(W//2-8, H//2-24),(W//2-18, H//2-24)])
        pygame.draw.polygon(self.image, base_dark,
                            [(W//2+14, H//2-42),(W//2+8, H//2-24),(W//2+18, H//2-24)])
        if self.phase == 2:
            pygame.draw.polygon(self.image, base_purple,
                                [(W//2-24, H//2-28),(W//2-14, H//2-16),(W//2-14, H//2-36)])
            pygame.draw.polygon(self.image, base_purple,
                                [(W//2+24, H//2-28),(W//2+14, H//2-16),(W//2+14, H//2-36)])
        # Eyes
        eye_color = (220, 30, 30) if not flash else (255,255,255)
        pygame.draw.circle(self.image, eye_color, (W//2-7, H//2-30), 4)
        pygame.draw.circle(self.image, eye_color, (W//2+7, H//2-30), 4)
        pygame.draw.circle(self.image, (10,10,10), (W//2-6, H//2-30), 2)
        pygame.draw.circle(self.image, (10,10,10), (W//2+8, H//2-30), 2)
        if self.phase == 2:
            import random
            for _ in range(4):
                ax = random.randint(0, W)
                pygame.draw.line(self.image, (*base_purple, 100),
                                 (ax, H//2-10), (ax + random.randint(-10, 10), H//2-50), 2)


# ---------------------------------------------------------------------------
# Boss Level 3: Beerus
# ---------------------------------------------------------------------------
class BeerusBoss(BossBase):
    SPRITE = ("beerus.png", (60, 525, 55, 75), 18)

    def __init__(self, x, y):
        super().__init__(x, y,
            hp=settings.BEERUS_HP,
            speed_p1=settings.BEERUS_SPEED_P1,
            speed_p2=settings.BEERUS_SPEED_P2,
            shoot_rate_p1=settings.BEERUS_SHOOT_RATE_P1,
            shoot_rate_p2=settings.BEERUS_SHOOT_RATE_P2,
            proj_speed=settings.BEERUS_PROJ_SPEED,
            proj_damage=settings.BEERUS_PROJ_DAMAGE,
            proj_color=settings.BEERUS_PROJ_COLOR,
            contact_damage=settings.BEERUS_CONTACT_DAMAGE,
            phase2_threshold=settings.BEERUS_PHASE2_HP_THRESHOLD,
        )

    def _draw(self):
        if self._draw_sprite():
            return

        self.image.fill((0, 0, 0, 0))
        flash = self.flash_timer > 0
        W, H  = self.WIDTH, self.HEIGHT

        purple  = (255, 255, 255) if flash else (120,  60, 180)
        gold    = (255, 255, 255) if flash else (220, 170,  20)
        skin    = (255, 255, 255) if flash else (160, 120, 180)
        dark    = (255, 255, 255) if flash else ( 60,  20,  80)
        eyes_c  = (255, 255,   0) if not flash else (255, 255, 255)

        # Phase 2: destruction energy aura (orange halo rings)
        if self.phase == 2:
            import random
            rng = random.Random(self._tick)
            for _ in range(5):
                ax = rng.randint(-4, W+4)
                ay = rng.randint(H//2-30, H+4)
                pygame.draw.circle(self.image,
                    (255, 140+rng.randint(0,60), 0, 80),
                    (ax, ay), rng.randint(4, 12))

        # Feet — cat-like paws
        pygame.draw.ellipse(self.image, skin, (2,   H-14, 20, 14))
        pygame.draw.ellipse(self.image, skin, (W-22, H-14, 20, 14))
        # Claws
        for i in range(3):
            pygame.draw.line(self.image, dark, (5+i*5, H-2), (4+i*5, H+4), 2)
            pygame.draw.line(self.image, dark, (W-18+i*5, H-2), (W-19+i*5, H+4), 2)

        # Legs
        pygame.draw.rect(self.image, skin,   (5,  H-28, 16, 16))
        pygame.draw.rect(self.image, skin,   (W-21, H-28, 16, 16))
        # Hip / robe hem
        pygame.draw.rect(self.image, purple, (2, H-34, W-4, 8))
        pygame.draw.rect(self.image, gold,   (2, H-34, W-4, 3))   # gold trim

        # Torso — Egyptian-style robe
        pygame.draw.rect(self.image, purple, (5, H//2-12, W-10, 32))
        # Gold collar
        pygame.draw.rect(self.image, gold,   (3, H//2-12, W-6, 6))
        # Gold chest ring
        pygame.draw.ellipse(self.image, gold,
                            pygame.Rect(W//2-10, H//2-4, 20, 14))
        # Earring (single gold bead — Beerus detail)
        pygame.draw.circle(self.image, gold, (W-8, H//2-20), 4)

        # Arms — slender
        pygame.draw.rect(self.image, skin, (0,   H//2-10, 9, 24))
        pygame.draw.rect(self.image, skin, (W-9, H//2-10, 9, 24))
        # Hands
        pygame.draw.circle(self.image, skin, (4,   H//2+16), 6)
        pygame.draw.circle(self.image, skin, (W-4, H//2+16), 6)

        # Neck
        pygame.draw.rect(self.image, skin, (W//2-5, H//2-18, 10, 8))

        # Head — cat skull shape (wider top, narrow chin)
        pygame.draw.ellipse(self.image, skin,
                            pygame.Rect(W//2-16, H//2-42, 32, 28))
        # Chin taper
        pygame.draw.polygon(self.image, skin,
                            [(W//2-8, H//2-18), (W//2+8, H//2-18), (W//2, H//2-10)])

        # Ears — large triangular cat ears
        pygame.draw.polygon(self.image, purple,
                            [(W//2-16, H//2-40), (W//2-22, H//2-58), (W//2-6, H//2-40)])
        pygame.draw.polygon(self.image, purple,
                            [(W//2+16, H//2-40), (W//2+22, H//2-58), (W//2+6, H//2-40)])
        # Inner ear
        pygame.draw.polygon(self.image, skin,
                            [(W//2-14, H//2-40), (W//2-19, H//2-54), (W//2-7, H//2-40)])
        pygame.draw.polygon(self.image, skin,
                            [(W//2+14, H//2-40), (W//2+19, H//2-54), (W//2+7, H//2-40)])

        # Markings (Beerus's facial lines)
        pygame.draw.line(self.image, dark, (W//2-12, H//2-30), (W//2-6, H//2-24), 2)
        pygame.draw.line(self.image, dark, (W//2+12, H//2-30), (W//2+6, H//2-24), 2)

        # Eyes — slanted, yellow
        pygame.draw.ellipse(self.image, eyes_c,
                            pygame.Rect(W//2-13, H//2-34, 10, 7))
        pygame.draw.ellipse(self.image, eyes_c,
                            pygame.Rect(W//2+3,  H//2-34, 10, 7))
        # Pupils (vertical slit)
        pygame.draw.rect(self.image, (10,10,10), (W//2-9,  H//2-33, 3, 6))
        pygame.draw.rect(self.image, (10,10,10), (W//2+7,  H//2-33, 3, 6))

        # Smirk
        pygame.draw.arc(self.image, dark,
                        pygame.Rect(W//2-6, H//2-16, 12, 8), 3.5, 6.0, 2)
