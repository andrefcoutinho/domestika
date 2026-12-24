import pygame
import settings

class Camera:
    """Tracks the player horizontally (and vertically if needed).
    Call apply(sprite) to get the draw rect offset for that sprite."""

    def __init__(self, map_width: int, map_height: int):
        self.offset     = pygame.math.Vector2(0, 0)
        self.map_width  = map_width
        self.map_height = map_height

    def update(self, target: pygame.sprite.Sprite):
        # Center the camera on the target horizontally
        x = -target.rect.centerx + settings.WIDTH // 2
        # Clamp so we never show past the map edges
        x = min(0, x)
        x = max(-(self.map_width - settings.WIDTH), x)

        # Vertical: keep it fixed (HUD_HEIGHT offset accounted for in level design)
        y = 0

        self.offset.x = x
        self.offset.y = y

    def apply(self, sprite: pygame.sprite.Sprite) -> pygame.Rect:
        """Return the screen-space rect for rendering (does not modify sprite.rect)."""
        return sprite.rect.move(self.offset)

    def apply_rect(self, rect: pygame.Rect) -> pygame.Rect:
        return rect.move(self.offset)
