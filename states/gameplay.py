import pygame
import math
import settings
from states.base_state import BaseState
from level.loader import load_level
from level.camera import Camera
from sprites.player import Player
from sprites.projectile import KiBlast
from sprites.enemies import SoldierEnemy, NamekianEnemy, AlienEnemy, CellBoss, FriezaBoss, BeerusBoss
from ui.hud import HUD

# Enemy factory per level
ENEMY_CLASSES = {
    1: SoldierEnemy,
    2: NamekianEnemy,
    3: AlienEnemy,
}

# Boss per level
BOSS_CLASSES = {
    1: CellBoss,
    2: FriezaBoss,
    3: BeerusBoss,
}

# Boss name for the HUD bar label
BOSS_NAMES = {
    1: "CELL",
    2: "FRIEZA",
    3: "BEERUS",
}

# ---------------------------------------------------------------------------
# Goal sprites — one per level
# ---------------------------------------------------------------------------
class SaiyanPodGoal(pygame.sprite.Sprite):
    """Level 1 goal: Saiyan escape pod the player walks into to trigger boss."""
    W, H = 100, 80

    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(bottomleft=(x, y + self.H))
        self._tick = 0
        self._draw()

    def update(self, dt=0, **kwargs):
        self._tick += 1
        self._draw()

    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        W, H = self.W, self.H
        # Hover bob
        bob = int(3 * math.sin(math.radians(self._tick * 3)))

        # Engine glow (animated)
        for i in range(3):
            gx = 6 - i * 5
            gy = H // 2 + 10 + bob + i * 3
            alpha = 200 - i * 50
            gs = pygame.Surface((18, 18), pygame.SRCALPHA)
            pygame.draw.circle(gs, (255, 140 - i * 30, 0, alpha), (9, 9), 9 - i * 2)
            self.image.blit(gs, (gx - 9, gy - 9))

        # Main body — white ellipse
        pygame.draw.ellipse(self.image, (220, 220, 230), (8, 8 + bob, W - 16, H - 20))
        pygame.draw.ellipse(self.image, (180, 180, 195), (12, 12 + bob, W - 24, H - 28))
        # Highlight
        pygame.draw.ellipse(self.image, (240, 240, 250), (14, 10 + bob, 36, 22))
        # Hull seam
        pygame.draw.line(self.image, (140, 140, 155),
                         (8, H // 2 + bob), (W - 8, H // 2 + bob), 2)
        # Viewport
        pygame.draw.ellipse(self.image, (20, 30, 60),
                            (W // 2 - 20, 14 + bob, 40, 30))
        pygame.draw.ellipse(self.image, (40, 90, 160),
                            (W // 2 - 16, 18 + bob, 32, 22))
        # Window reflection
        pygame.draw.ellipse(self.image, (120, 180, 230),
                            (W // 2 - 10, 20 + bob, 12, 8))
        # Pulsing outline glow
        pulse = int(3 * math.sin(math.radians(self._tick * 4)))
        glow_surf = pygame.Surface((W + 20, H + 20), pygame.SRCALPHA)
        pygame.draw.ellipse(glow_surf, (200, 220, 255, 40 + pulse * 5),
                            (4, 4, W + 12, H + 12))
        self.image.blit(glow_surf, (-10, -10))


class TimeMachineGoal(pygame.sprite.Sprite):
    """Level 2 goal: Bulma's time machine."""
    W, H = 110, 80

    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(bottomleft=(x, y + self.H))
        self._tick = 0
        self._draw()

    def update(self, dt=0, **kwargs):
        self._tick += 1
        self._draw()

    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        W, H = self.W, self.H
        bob = int(3 * math.sin(math.radians(self._tick * 3)))

        # Exhaust glow (left side)
        for i in range(3):
            gx = 4 - i * 5
            gy = H // 2 + 16 + bob
            gs = pygame.Surface((16, 16), pygame.SRCALPHA)
            pygame.draw.circle(gs, (100, 180, 255, 180 - i * 50), (8, 8), 8 - i * 2)
            self.image.blit(gs, (gx - 8, gy - 8))

        # Main capsule body
        pygame.draw.ellipse(self.image, (200, 220, 60),
                            (10, 18 + bob, W - 20, H - 30))
        pygame.draw.ellipse(self.image, (160, 190, 40),
                            (14, 22 + bob, W - 28, H - 38))
        # Highlight
        pygame.draw.ellipse(self.image, (230, 245, 120),
                            (16, 20 + bob, 36, 20))
        # Cockpit dome
        pygame.draw.ellipse(self.image, (20, 50, 80),
                            (W // 2 - 24, 2 + bob, 48, 34))
        pygame.draw.ellipse(self.image, (40, 110, 180),
                            (W // 2 - 20, 6 + bob, 40, 26))
        # Window shine
        pygame.draw.ellipse(self.image, (130, 190, 240),
                            (W // 2 - 14, 8 + bob, 14, 10))
        # Rotor hub + blades
        cx_r, cy_r = W // 2, 2 + bob
        pygame.draw.circle(self.image, (90, 90, 100), (cx_r, cy_r), 7)
        for i in range(6):
            ang = math.radians(i * 60 + self._tick * 4)
            rx2 = cx_r + int(22 * math.cos(ang))
            ry2 = cy_r + int(22 * math.sin(ang))
            pygame.draw.line(self.image, (70, 70, 80), (cx_r, cy_r), (rx2, ry2), 3)
        # Capsule Corp logo
        pygame.draw.circle(self.image, (200, 50, 50),
                           (W - 20, H // 2 + 10 + bob), 9)
        pygame.draw.circle(self.image, (255, 255, 255),
                           (W - 20, H // 2 + 10 + bob), 5)
        # Pulsing glow
        pulse = int(3 * math.sin(math.radians(self._tick * 4)))
        glow_surf = pygame.Surface((W + 20, H + 20), pygame.SRCALPHA)
        pygame.draw.ellipse(glow_surf, (180, 230, 100, 35 + pulse * 5),
                            (4, 4, W + 12, H + 12))
        self.image.blit(glow_surf, (-10, -10))


class StarPortalGoal(pygame.sprite.Sprite):
    """Level 3 goal: glowing star portal (original design)."""
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((32, 48), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(bottomleft=(x, y + 48))
        self._tick = 0
        self._draw()

    def update(self, dt=0, **kwargs):
        self._tick += 1
        self._draw()

    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        cx, cy = 16, 24
        for i in range(3):
            phase  = (self._tick * 3 + i * 40) % 360
            radius = 10 + int(5 * math.sin(math.radians(phase)))
            alpha  = 180 + int(60 * math.sin(math.radians(phase)))
            s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (0, 200, 255, alpha), (radius, radius), radius)
            self.image.blit(s, (cx - radius, cy - radius))
        pygame.draw.circle(self.image, (100, 230, 255), (cx, cy), 7)
        pygame.draw.circle(self.image, (255, 255, 255), (cx, cy), 3)


# Goal class per level
GOAL_CLASSES = {
    1: SaiyanPodGoal,
    2: TimeMachineGoal,
    3: StarPortalGoal,
}


# ---------------------------------------------------------------------------
# Cutscene transition — Saiyan pod (1→2), Bulma's time machine (2→3),
# plain fade for entering level 1 or after death.
# ---------------------------------------------------------------------------
class LevelTransition:
    # Phases: "fade_in" → "vehicle" → "fade_out" → done
    PHASE_FADE_IN  = "fade_in"
    PHASE_VEHICLE  = "vehicle"
    PHASE_FADE_OUT = "fade_out"

    FADE_FRAMES    = 30
    VEHICLE_FRAMES = 100

    def __init__(self):
        self.active  = False
        self.level   = 1
        self._font   = None
        self._phase  = self.PHASE_FADE_IN
        self._timer  = 0
        self._vx     = 0   # vehicle x position
        self._show_vehicle = False

    def start(self, level_num: int, show_vehicle: bool = False):
        self.active  = True
        self.level   = level_num
        self._phase  = self.PHASE_FADE_IN
        self._timer  = self.FADE_FRAMES
        self._show_vehicle = show_vehicle
        self._vx     = -120   # start off-screen left
        self._font   = pygame.font.SysFont("arial", settings.UI_FONT_SIZE_LARGE, bold=True)
        self._font_sm = pygame.font.SysFont("arial", settings.UI_FONT_SIZE_SMALL)

    def update(self) -> bool:
        if not self.active:
            return False
        self._timer -= 1
        if self._timer <= 0:
            if self._phase == self.PHASE_FADE_IN:
                if self._show_vehicle:
                    self._phase = self.PHASE_VEHICLE
                    self._timer = self.VEHICLE_FRAMES
                else:
                    self._phase = self.PHASE_FADE_OUT
                    self._timer = self.FADE_FRAMES
            elif self._phase == self.PHASE_VEHICLE:
                self._phase = self.PHASE_FADE_OUT
                self._timer = self.FADE_FRAMES
            else:
                self.active = False
        # Scroll vehicle across screen during vehicle phase
        if self._phase == self.PHASE_VEHICLE:
            self._vx += (settings.WIDTH + 240) / self.VEHICLE_FRAMES
        return self.active

    def draw(self, surface):
        if not self.active:
            return
        W, H = settings.WIDTH, settings.HEIGHT
        cx   = W // 2

        if self._phase == self.PHASE_FADE_IN:
            alpha = int(255 * (1 - self._timer / self.FADE_FRAMES))
        elif self._phase == self.PHASE_FADE_OUT:
            alpha = int(255 * (self._timer / self.FADE_FRAMES))
        else:
            alpha = 255

        overlay = pygame.Surface((W, H))
        overlay.fill(settings.BLACK)
        overlay.set_alpha(alpha)
        surface.blit(overlay, (0, 0))

        if alpha < 60:
            return   # too transparent to see anything, skip text/vehicle

        # Level title text
        theme = settings.LEVEL_THEMES.get(self.level, {})
        name  = theme.get("name", f"LEVEL {self.level}")
        label = self._font.render(f"LEVEL {self.level}  —  {name}", True, settings.WHITE)
        surface.blit(label, label.get_rect(center=(cx, H // 2)))

        # Vehicle during vehicle phase
        if self._phase == self.PHASE_VEHICLE:
            vy = H // 2 - 80
            vx = int(self._vx)
            if self.level == 2:
                self._draw_saiyan_pod(surface, vx, vy)
                sub = self._font_sm.render("Heading to Namek…", True, (180, 180, 220))
            else:
                self._draw_time_machine(surface, vx, vy)
                sub = self._font_sm.render("Bulma's time machine — destination: Space", True, (180, 220, 180))
            surface.blit(sub, sub.get_rect(centerx=cx, y=H // 2 + 40))

    # --- Vehicle drawers --------------------------------------------------
    @staticmethod
    def _draw_saiyan_pod(surface, x, y):
        """Saiyan escape pod: a rounded white/grey sphere-ish capsule with a viewport."""
        # Main body — white sphere-capsule
        pygame.draw.ellipse(surface, (220, 220, 230), (x, y, 100, 80))
        # Shading
        pygame.draw.ellipse(surface, (180, 180, 190), (x+4, y+4, 92, 72))
        pygame.draw.ellipse(surface, (220, 220, 230), (x+6, y+6, 60, 40))  # highlight
        # Viewport (dome window, dark glass)
        pygame.draw.ellipse(surface, (20, 30, 60),   (x+28, y+16, 44, 36))
        pygame.draw.ellipse(surface, (40, 80, 140),  (x+32, y+20, 36, 28))
        # Window reflection
        pygame.draw.ellipse(surface, (100, 160, 220, 120), (x+34, y+22, 14, 10))
        # Hull seam
        pygame.draw.line(surface, (140, 140, 150), (x, y+40), (x+100, y+40), 2)
        # Engine glow at the back (left side since flying right)
        for i in range(3):
            gx = x - 10 - i * 6
            gy = y + 28 + i * 4
            pygame.draw.circle(surface, (255, 140-i*30, 0), (gx, gy), 8 - i*2)

    @staticmethod
    def _draw_time_machine(surface, x, y):
        """Bulma's time machine: yellow/green capsule corp capsule with rotor."""
        # Main capsule body
        pygame.draw.ellipse(surface, (200, 220, 60),  (x+10, y+10, 90, 60))
        pygame.draw.ellipse(surface, (160, 190, 40),  (x+14, y+14, 82, 52))
        pygame.draw.ellipse(surface, (230, 240, 120), (x+16, y+16, 40, 28))  # highlight
        # Cockpit dome
        pygame.draw.ellipse(surface, (20, 50, 80),    (x+30, y, 50, 36))
        pygame.draw.ellipse(surface, (40, 100, 160),  (x+34, y+4, 42, 28))
        # Window shine
        pygame.draw.ellipse(surface, (120, 180, 240), (x+36, y+6, 16, 10))
        # Rotor on top
        for angle_deg in [0, 60, 120, 180, 240, 300]:
            ang = math.radians(angle_deg)
            rx1 = x + 55 + int(8  * math.cos(ang))
            ry1 = y - 10 + int(8  * math.sin(ang))
            rx2 = x + 55 + int(26 * math.cos(ang))
            ry2 = y - 10 + int(26 * math.sin(ang))
            pygame.draw.line(surface, (80, 80, 80), (rx1, ry1), (rx2, ry2), 3)
        pygame.draw.circle(surface, (100, 100, 110), (x+55, y-10), 8)
        # Capsule Corp logo circle
        pygame.draw.circle(surface, (200, 50, 50), (x+76, y+36), 10)
        pygame.draw.circle(surface, (255, 255, 255), (x+76, y+36), 6)
        # Engine exhaust (right side — coming from the back)
        for i in range(3):
            pygame.draw.circle(surface, (100, 180, 255), (x - 6 - i*6, y+36), 7-i*2)



# ---------------------------------------------------------------------------
# Main Gameplay state
# ---------------------------------------------------------------------------
class Gameplay(BaseState):

    def enter(self, level=1, player=None, **kwargs):
        self.level_num  = level
        self.boss_active = False
        self.boss        = None
        self.won         = False

        # Sprite groups
        self.all_sprites   = pygame.sprite.Group()
        self.platforms     = pygame.sprite.Group()
        self.enemies       = pygame.sprite.Group()
        self.player_projs  = pygame.sprite.Group()
        self.enemy_projs   = pygame.sprite.Group()
        self.goals         = pygame.sprite.Group()

        # Load map
        data = load_level(self.level_num, self.platforms, self.all_sprites)
        self.map_width  = data["map_width"]
        self.map_height = data["map_height"]

        # Camera
        self.camera = Camera(self.map_width, self.map_height)

        # Player — reuse across levels if passed in, else create fresh
        px, py = data["player_spawn"]
        if player:
            self.player      = player
            self.player.rect.topleft = (px, py)
            self.player.vel  = pygame.math.Vector2(0, 0)
            self.player.on_ground = False
        else:
            self.player = Player(px, py)
        self.all_sprites.add(self.player)

        # Enemies
        EnemyCls = ENEMY_CLASSES.get(self.level_num, SoldierEnemy)
        for ex, ey in data["enemy_spawns"]:
            e = EnemyCls(ex, ey)
            e.projectiles = self.enemy_projs
            self.enemies.add(e)
            self.all_sprites.add(e)

        # Boss spawn point stored for later (level 3)
        self._boss_spawn = data.get("boss_spawn")

        # Goal object — class varies per level
        # Level 3 has no 'G' tile, only a 'B' boss spawn; use that position for the goal.
        gpos = data["goal_pos"] or (self._boss_spawn if self.level_num == 3 else None)
        if gpos:
            GoalCls = GOAL_CLASSES[self.level_num]
            g = GoalCls(*gpos)
            self.goals.add(g)
            self.all_sprites.add(g)

        # HUD
        self.hud = HUD()

        # Transition — show vehicle cutscene when entering levels 2 or 3
        self.transition = LevelTransition()
        self.transition.start(self.level_num, show_vehicle=(self.level_num in (2, 3)))

        # Pause flag
        self._paused = False

    def exit(self):
        pass

    # ------------------------------------------------------------------
    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.game.change_state("pause", gameplay_state=self)

    # ------------------------------------------------------------------
    def update(self, dt):
        # Let transition play out before gameplay starts
        if self.transition.update():
            return

        keys = pygame.key.get_pressed()
        fire_ki, do_melee = self.player.handle_input(keys)

        # Spawn ki blast
        if fire_ki:
            bx = (self.player.rect.right if self.player.facing == 1
                  else self.player.rect.left)
            by = self.player.rect.centery - 4
            blast = KiBlast(bx, by, self.player.facing)
            self.player_projs.add(blast)
            self.all_sprites.add(blast)

        # Update player
        self.player.update(dt, self.platforms)

        # Fell off map → take damage / respawn
        # Trigger as soon as the player drops below the visible screen
        if self.player.rect.top > settings.HEIGHT + 32:
            self.player.take_damage(settings.PLAYER_MAX_HP)
            if not self.player.dead:
                px, py = self._get_player_spawn()
                self.player.rect.topleft = (px, py)
                self.player.vel         = pygame.math.Vector2(0, 0)
                self.player.jumps_left  = 2

        # Player dead → game over
        if self.player.dead:
            self.game.change_state("game_over", score=self.player.score)
            return

        # Update enemies
        for e in list(self.enemies):
            e.update(dt, self.platforms, self.player)

        # Update boss
        if self.boss:
            self.boss.update(dt, self.platforms, self.player)

        # Update projectiles
        for proj in list(self.player_projs):
            proj.update(dt, self.platforms)
        for proj in list(self.enemy_projs):
            proj.update(dt, self.platforms)

        # Update goals
        self.goals.update(dt)

        # --- Collisions ---
        self._check_ki_blast_hits()
        self._check_melee_hits(do_melee)
        self._check_enemy_contact()
        self._check_enemy_proj_hits()
        self._check_goal_reached()

        # Camera
        self.camera.update(self.player)

        # Fallback: boss died without being caught by collision checks
        if self.boss_active and self.boss is not None and not self.boss.alive():
            self._on_boss_defeated()
            return

    # ------------------------------------------------------------------
    def draw(self, screen):
        theme = settings.LEVEL_THEMES[self.level_num]
        screen.fill(theme["sky"])

        # Draw stars/decorations for Space level
        if self.level_num == 3:
            self._draw_stars(screen)

        # Draw all sprites with camera offset
        for sprite in self.all_sprites:
            draw_rect = self.camera.apply(sprite)
            if sprite is self.player:
                draw_rect.x += self.player.image_offset_x
            screen.blit(sprite.image, draw_rect)

        # Draw enemy projectile trails (drawn before the sprite so trail is behind)
        for proj in self.enemy_projs:
            if hasattr(proj, 'draw_trail'):
                proj.draw_trail(screen, self.camera.offset)

        # Draw boss if active
        if self.boss and self.boss.alive():
            draw_rect = self.camera.apply(self.boss)
            screen.blit(self.boss.image, draw_rect)

        # Draw melee hitbox debug (optional — hidden in release)
        # if self.player.melee_active: ...

        # HUD (always on top)
        boss_ref  = self.boss if (self.boss and self.boss.alive()) else None
        boss_name = BOSS_NAMES.get(self.level_num, "BOSS")
        self.hud.draw(screen, self.player, self.level_num, boss=boss_ref, boss_name=boss_name)

        # Transition overlay
        self.transition.draw(screen)

    # ------------------------------------------------------------------
    # Collision checks
    # ------------------------------------------------------------------
    def _check_ki_blast_hits(self):
        for proj in list(self.player_projs):
            # Hit regular enemies
            hit_enemies = pygame.sprite.spritecollide(proj, self.enemies, False)
            for e in hit_enemies:
                died = e.take_damage(proj.damage)
                if died:
                    self.player.score += settings.SCORE_ENEMY_KILL
                proj.kill()
                break
            # Hit boss
            if self.boss and self.boss.alive():
                if proj.rect.colliderect(self.boss.rect):
                    died = self.boss.take_damage(proj.damage)
                    if died:
                        self._on_boss_defeated()
                        return
                    proj.kill()

    def _check_melee_hits(self, do_melee):
        if not self.player.melee_active:
            return
        melee_rect = self.player.get_melee_rect()
        for e in list(self.enemies):
            if (
                e not in self.player.melee_hit_targets
                and melee_rect.colliderect(e.rect)
            ):
                self.player.melee_hit_targets.add(e)
                died = e.take_damage(settings.MELEE_DAMAGE)
                if died:
                    self.player.score += settings.SCORE_ENEMY_KILL
        if self.boss and self.boss.alive():
            if (
                self.boss not in self.player.melee_hit_targets
                and melee_rect.colliderect(self.boss.rect)
            ):
                self.player.melee_hit_targets.add(self.boss)
                died = self.boss.take_damage(settings.MELEE_DAMAGE)
                if died:
                    self._on_boss_defeated()

    def _check_enemy_contact(self):
        hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
        for e in hits:
            self.player.take_damage(e.damage)
        if self.boss and self.boss.alive():
            if self.player.rect.colliderect(self.boss.rect):
                self.player.take_damage(self.boss.damage)

    def _check_enemy_proj_hits(self):
        for proj in list(self.enemy_projs):
            if proj.rect.colliderect(self.player.rect):
                self.player.take_damage(proj.damage)
                proj.kill()

    def _check_goal_reached(self):
        if self.boss_active:
            return
        hits = pygame.sprite.spritecollide(self.player, self.goals, False)
        if hits:
            # Every level: remove the goal and spawn the boss.
            # Advancing to the next level (or victory) happens when the boss dies.
            for g in self.goals:
                g.kill()
            self.goals.empty()
            self._spawn_boss()

    def _on_boss_defeated(self):
        """Called whenever the active boss dies."""
        self.player.score += settings.SCORE_BOSS_KILL
        if self.level_num < 3:
            self.game.change_state("gameplay",
                                   level=self.level_num + 1,
                                   player=self.player)
        else:
            self.game.change_state("victory", score=self.player.score)

    def _spawn_boss(self):
        self.boss_active = True
        bx, by = self._boss_spawn if self._boss_spawn else (
            self.player.rect.x + 300, self.player.rect.y)
        BossCls  = BOSS_CLASSES.get(self.level_num, FriezaBoss)
        self.boss = BossCls(bx, by)
        self.boss.projectiles = self.enemy_projs
        self.all_sprites.add(self.boss)

    def _get_player_spawn(self):
        from level.maps import MAPS
        tile_map = MAPS[self.level_num]
        T = settings.TILE_SIZE
        for row_idx, row in enumerate(tile_map):
            for col_idx, ch in enumerate(row):
                if ch == 'P':
                    return col_idx * T, row_idx * T
        return 100, 300

    def _draw_stars(self, screen):
        import random
        rng = random.Random(42)
        for _ in range(120):
            sx = rng.randint(0, settings.WIDTH)
            sy = rng.randint(0, settings.HEIGHT)
            r  = rng.randint(1, 2)
            brightness = rng.randint(150, 255)
            pygame.draw.circle(screen, (brightness, brightness, brightness), (sx, sy), r)
