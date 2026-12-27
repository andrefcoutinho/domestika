import pygame
import math
import settings

class KiBlast(pygame.sprite.Sprite):
    """Player's ki blast — travels horizontally, damages enemies."""

    def __init__(self, x, y, direction: int, damage=settings.KI_BLAST_DAMAGE):
        super().__init__()
        r = settings.KI_BLAST_RADIUS
        self.image    = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        self.rect     = self.image.get_rect(center=(x, y))
        self.vel_x    = settings.KI_BLAST_SPEED * direction
        self.damage   = damage
        self.lifetime = settings.KI_BLAST_LIFETIME
        self._tick    = 0
        self._r       = r
        self._owner   = "player"
        self._draw()

    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        r = self._r
        # Pulsing glow
        pulse = int(3 * math.sin(self._tick * 0.4))
        # Outer glow
        pygame.draw.circle(self.image, (*settings.KI_BLAST_COLOR, 80), (r, r), r + pulse)
        # Core
        pygame.draw.circle(self.image, settings.KI_BLAST_COLOR, (r, r), max(r - 2, 3))
        # White center
        pygame.draw.circle(self.image, (255, 255, 255), (r, r), max(r - 5, 1))

    def update(self, dt=0, platforms=None):
        self.rect.x  += int(self.vel_x)
        self.lifetime -= 1
        self._tick    += 1
        self._draw()

        if self.lifetime <= 0:
            self.kill()
            return

        # Despawn on tile collision
        if platforms and pygame.sprite.spritecollideany(self, platforms):
            self.kill()

        # Off screen
        if self.rect.right < 0 or self.rect.left > 20000:
            self.kill()


class EnemyProjectile(pygame.sprite.Sprite):
    """Generic enemy projectile (alien or boss).
    Large enough to see clearly on any background, with a white core and trail."""

    SIZE = 22   # canvas size; actual visible ball is smaller

    def __init__(self, x, y, vel_x, vel_y=0,
                 color=settings.ALIEN_PROJ_COLOR,
                 damage=settings.ALIEN_PROJ_DAMAGE):
        super().__init__()
        self.image  = pygame.Surface((self.SIZE, self.SIZE), pygame.SRCALPHA)
        self.rect   = self.image.get_rect(center=(x, y))
        self.vel_x  = vel_x
        self.vel_y  = vel_y
        self.damage = damage
        self.color  = color
        self._tick  = 0
        # Trail: list of recent center positions for the streak
        self._trail = []
        self._draw()

    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        S   = self.SIZE
        cx  = S // 2
        cy  = S // 2

        pulse = int(2 * math.sin(self._tick * 0.4))
        r_outer = 7 + pulse
        r_core  = 4
        r_white = 2

        # Outer glow halo
        halo = pygame.Surface((S, S), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*self.color, 80), (cx, cy), r_outer + 2)
        self.image.blit(halo, (0, 0))

        # Coloured body
        pygame.draw.circle(self.image, self.color, (cx, cy), r_outer)

        # Bright inner ring (makes it pop on any background)
        bright = tuple(min(c + 80, 255) for c in self.color)
        pygame.draw.circle(self.image, bright, (cx, cy), r_core)

        # White hot core — always visible
        pygame.draw.circle(self.image, (255, 255, 255), (cx, cy), r_white)

    def update(self, dt=0, platforms=None):
        # Store trail
        self._trail.append(self.rect.center)
        if len(self._trail) > 6:
            self._trail.pop(0)

        self.rect.x += int(self.vel_x)
        self.rect.y += int(self.vel_y)
        self._tick  += 1
        self._draw()

        if platforms and pygame.sprite.spritecollideany(self, platforms):
            self.kill()

        if (self.rect.right < 0 or self.rect.left > 20000 or
                self.rect.bottom < 0 or self.rect.top > 10000):
            self.kill()

    def draw_trail(self, surface, offset):
        """Call this from Gameplay.draw() to render the motion trail."""
        for i, pos in enumerate(self._trail):
            alpha  = int(160 * (i + 1) / len(self._trail))
            radius = max(1, 3 * (i + 1) // len(self._trail) + 1)
            sx     = pos[0] + int(offset.x)
            sy     = pos[1] + int(offset.y)
            trail_surf = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (*self.color, alpha),
                               (radius + 1, radius + 1), radius)
            surface.blit(trail_surf, (sx - radius - 1, sy - radius - 1))
