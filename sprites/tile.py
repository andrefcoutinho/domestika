import pygame
import settings

class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, tile_type, theme):
        super().__init__()
        self.image = pygame.Surface((settings.TILE_SIZE, settings.TILE_SIZE))

        if tile_type == "top":
            self.image.fill(theme["ground_top"])
            # small highlight stripe
            pygame.draw.rect(self.image, (
                min(theme["ground_top"][0]+40, 255),
                min(theme["ground_top"][1]+40, 255),
                min(theme["ground_top"][2]+40, 255),
            ), (0, 0, settings.TILE_SIZE, 5))
        else:
            self.image.fill(theme["ground_body"])
            # subtle shading lines
            for dy in range(0, settings.TILE_SIZE, 8):
                pygame.draw.line(self.image,
                    (max(theme["ground_body"][0]-15,0),
                     max(theme["ground_body"][1]-15,0),
                     max(theme["ground_body"][2]-15,0)),
                    (0, dy), (settings.TILE_SIZE, dy))

        self.rect = self.image.get_rect(topleft=(x, y))
