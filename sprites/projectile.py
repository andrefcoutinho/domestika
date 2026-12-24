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
    """Generic enemy projectile (alien or Frieza)."""

    def __init__(self, x, y, vel_x, vel_y=0,
                 color=settings.ALIEN_PROJ_COLOR,
                 damage=settings.ALIEN_PROJ_DAMAGE):
        super().__init__()
        self.image  = pygame.Surface((14, 14), pygame.SRCALPHA)
        self.rect   = self.image.get_rect(center=(x, y))
        self.vel_x  = vel_x
        self.vel_y  = vel_y
        self.damage = damage
        self.color  = color
        self._tick  = 0
        self._draw()

    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        # Pulsing diamond shape
        pulse = int(2 * math.sin(self._tick * 0.3))
        cx, cy = 7, 7
        r = 5 + pulse
        points = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        pygame.draw.polygon(self.image, self.color, points)
        pygame.draw.polygon(self.image, (255, 255, 255), points, 1)

    def update(self, dt=0, platforms=None):
        self.rect.x += int(self.vel_x)
        self.rect.y += int(self.vel_y)
        self._tick  += 1
        self._draw()

        if platforms and pygame.sprite.spritecollideany(self, platforms):
            self.kill()

        if (self.rect.right < 0 or self.rect.left > 20000 or
                self.rect.bottom < 0 or self.rect.top > 10000):
            self.kill()
