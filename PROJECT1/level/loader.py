import pygame
import settings
from level.maps import MAPS
from sprites.tile import Tile

def load_level(level_num: int, platforms_group: pygame.sprite.Group, all_sprites: pygame.sprite.Group):
    """
    Parse the tile map for level_num.
    Populates platforms_group and all_sprites with Tile objects.
    Returns a dict:
        {
            "player_spawn": (x, y),
            "enemy_spawns": [(x, y), ...],
            "goal_pos":     (x, y) or None,
            "boss_spawn":   (x, y) or None,
            "map_width":    int   (pixels),
            "map_height":   int   (pixels),
        }
    """
    tile_map = MAPS[level_num]
    theme    = settings.LEVEL_THEMES[level_num]
    T        = settings.TILE_SIZE

    player_spawn  = (100, 300)
    enemy_spawns  = []
    goal_pos      = None
    boss_spawn    = None

    rows = len(tile_map)
    cols = max(len(row) for row in tile_map)

    for row_idx, row in enumerate(tile_map):
        for col_idx, char in enumerate(row):
            x = col_idx * T
            y = row_idx * T

            if char == '#':
                # Determine if this tile has air above it → "top" tile
                above_char = '.'
                if row_idx > 0 and col_idx < len(tile_map[row_idx - 1]):
                    above_char = tile_map[row_idx - 1][col_idx]
                tile_type = "top" if above_char != '#' else "body"
                tile = Tile(x, y, tile_type, theme)
                platforms_group.add(tile)
                all_sprites.add(tile)

            elif char == 'P':
                player_spawn = (x, y)
            elif char == 'E':
                enemy_spawns.append((x, y))
            elif char == 'G':
                goal_pos = (x, y)
            elif char == 'B':
                boss_spawn = (x, y)

    return {
        "player_spawn": player_spawn,
        "enemy_spawns": enemy_spawns,
        "goal_pos":     goal_pos,
        "boss_spawn":   boss_spawn,
        "map_width":    cols * T,
        "map_height":   rows * T,
    }
