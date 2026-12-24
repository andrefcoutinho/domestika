import pygame
import math
import settings
from states.base_state import BaseState
from level.loader import load_level
from level.camera import Camera
from sprites.player import Player
from sprites.projectile import KiBlast
from sprites.enemies import SoldierEnemy, NamekianEnemy, AlienEnemy, FriezaBoss
from ui.hud import HUD

# Enemy factory per level
ENEMY_CLASSES = {
    1: SoldierEnemy,
    2: NamekianEnemy,
    3: AlienEnemy,
}

# ---------------------------------------------------------------------------
# Goal / portal sprite
# ---------------------------------------------------------------------------
class GoalPortal(pygame.sprite.Sprite):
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
            s = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 220, 50, alpha), (radius, radius), radius)
            self.image.blit(s, (cx - radius, cy - radius))
        # Star shape
        pygame.draw.circle(self.image, (255, 255, 100), (cx, cy), 7)
        pygame.draw.circle(self.image, (255, 255, 255), (cx, cy), 3)


# ---------------------------------------------------------------------------
# Transition overlay (black fade with level title)
# ---------------------------------------------------------------------------
class LevelTransition:
    def __init__(self):
        self.active   = False
        self.timer    = 0
        self.level    = 1
        self._font    = None

    def start(self, level_num: int):
        self.active = True
        self.timer  = settings.TRANSITION_DURATION
        self.level  = level_num
        self._font  = pygame.font.SysFont("arial", settings.UI_FONT_SIZE_LARGE, bold=True)

    def update(self) -> bool:
        """Returns True while still running."""
        if not self.active:
            return False
        self.timer -= 1
        if self.timer <= 0:
            self.active = False
        return self.active

    def draw(self, surface):
        if not self.active:
            return
        ratio    = self.timer / settings.TRANSITION_DURATION
        # Fade in then out: alpha peaks at 0.5
        alpha    = int(255 * (1 - abs(ratio - 0.5) * 2))
        overlay  = pygame.Surface((settings.WIDTH, settings.HEIGHT))
        overlay.fill(settings.BLACK)
        overlay.set_alpha(alpha)
        surface.blit(overlay, (0, 0))

        theme = settings.LEVEL_THEMES.get(self.level, {})
        name  = theme.get("name", f"LEVEL {self.level}")
        label = self._font.render(f"LEVEL {self.level}  —  {name}", True, settings.WHITE)
        surface.blit(label, label.get_rect(center=(settings.WIDTH//2, settings.HEIGHT//2)))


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

        # Goal portal
        # On level 3 the 'B' tile marks where the boss fight begins —
        # place a goal portal there so the player has something to walk into.
        gpos = data["goal_pos"] or (self._boss_spawn if self.level_num == 3 else None)
        if gpos:
            g = GoalPortal(*gpos)
            self.goals.add(g)
            self.all_sprites.add(g)

        # HUD
        self.hud = HUD()

        # Transition
        self.transition = LevelTransition()
        self.transition.start(self.level_num)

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
                self.player.vel = pygame.math.Vector2(0, 0)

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

        # Victory: boss dead (handled inside _check_ki_blast_hits and _check_melee_hits)
        # Fallback check in case boss dies from other causes
        if self.boss_active and self.boss is not None and not self.boss.alive():
            self.game.change_state("victory", score=self.player.score)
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
            screen.blit(sprite.image, draw_rect)

        # Draw boss if active
        if self.boss and self.boss.alive():
            draw_rect = self.camera.apply(self.boss)
            screen.blit(self.boss.image, draw_rect)

        # Draw melee hitbox debug (optional — hidden in release)
        # if self.player.melee_active: ...

        # HUD (always on top)
        boss_ref = self.boss if (self.boss and self.boss.alive()) else None
        self.hud.draw(screen, self.player, self.level_num, boss=boss_ref)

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
                        self.player.score += settings.SCORE_BOSS_KILL
                        self.game.change_state("victory", score=self.player.score)
                        return
                    proj.kill()

    def _check_melee_hits(self, do_melee):
        if not (self.player.melee_active):
            return
        melee_rect = self.player.get_melee_rect()
        for e in list(self.enemies):
            if melee_rect.colliderect(e.rect):
                died = e.take_damage(settings.MELEE_DAMAGE)
                if died:
                    self.player.score += settings.SCORE_ENEMY_KILL
        if self.boss and self.boss.alive():
            if melee_rect.colliderect(self.boss.rect):
                died = self.boss.take_damage(settings.MELEE_DAMAGE)
                if died:
                    self.player.score += settings.SCORE_BOSS_KILL
                    self.game.change_state("victory", score=self.player.score)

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
            if self.level_num < 3:
                # Advance to next level, carry player state
                self.game.change_state("gameplay",
                                       level=self.level_num + 1,
                                       player=self.player)
            else:
                # Level 3: remove goal and spawn boss
                for g in self.goals:
                    g.kill()
                self.goals.empty()
                self._spawn_boss()

    def _spawn_boss(self):
        self.boss_active = True
        bx, by = self._boss_spawn if self._boss_spawn else (
            self.player.rect.x + 300, self.player.rect.y)
        self.boss = FriezaBoss(bx, by)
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
