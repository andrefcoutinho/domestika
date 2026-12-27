from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
import sys

import pygame

GOKU_SPRITE_FRAME = (34, 108, 36, 48)
GOKU_WALK_FRAMES = (
    (72, 614, 36, 50),
    (108, 614, 36, 50),
    (144, 614, 36, 50),
    (180, 614, 36, 50),
)
GOKU_BACKGROUND_COLOR = (110, 196, 243)
GOKU_BACKGROUND_TOLERANCE = 110


SpriteDirection = tuple[
    pygame.Surface,
    pygame.Surface,
    tuple[pygame.Surface, ...],
    tuple[pygame.Surface, ...],
]


@lru_cache(maxsize=None)
def load_actor_sprite(
    filename: str,
    frame: tuple[int, int, int, int],
    size: tuple[int, int],
    background_tolerance: int | None,
    background_color: tuple[int, int, int] | None = None,
) -> tuple[pygame.Surface, pygame.Surface]:
    bundle_dir = getattr(sys, "_MEIPASS", None)
    asset_root = Path(bundle_dir) if bundle_dir else Path(__file__).resolve().parent.parent
    sheet = pygame.image.load(str(asset_root / "assets" / filename))
    frame_rect = pygame.Rect(frame)
    if not sheet.get_rect().contains(frame_rect):
        raise ValueError(f"Sprite frame {frame} is outside {filename}")

    sprite = pygame.Surface(frame_rect.size, pygame.SRCALPHA, 32)
    sprite.blit(sheet, (0, 0), frame_rect)

    if background_tolerance is not None:
        if background_color is None:
            _remove_border_background(sprite, background_tolerance)
        else:
            _remove_matching_background(sprite, background_color, background_tolerance)

    bounds = sprite.get_bounding_rect(min_alpha=1)
    if bounds.width == 0 or bounds.height == 0:
        raise ValueError(f"Sprite frame {frame} in {filename} contains no visible pixels")
    sprite = sprite.subsurface(bounds).copy()

    scale = min(size[0] / sprite.get_width(), size[1] / sprite.get_height())
    scaled_size = (
        max(1, round(sprite.get_width() * scale)),
        max(1, round(sprite.get_height() * scale)),
    )
    scaled = pygame.transform.scale(sprite, scaled_size)

    image = pygame.Surface(size, pygame.SRCALPHA, 32)
    image.blit(scaled, ((size[0] - scaled_size[0]) // 2, size[1] - scaled_size[1]))

    flash_image = image.copy()
    flash_image.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_MAX)
    return image, flash_image


@lru_cache(maxsize=None)
def load_actor_walk_cycle(
    filename: str,
    frame: tuple[int, int, int, int],
    size: tuple[int, int],
    background_tolerance: int | None,
    background_color: tuple[int, int, int] | None = None,
    animation_frames: tuple[tuple[int, int, int, int], ...] | None = None,
    animation_region: tuple[int, int, int, int] | None = None,
) -> tuple[SpriteDirection, SpriteDirection]:
    idle, idle_flash = load_actor_sprite(
        filename, frame, size, background_tolerance, background_color
    )
    if animation_frames is None:
        phases = (0, pi / 2, pi, pi * 3 / 2)
        walking = tuple(_animate_legs(idle, phase) for phase in phases)
        walking_flash = tuple(_animate_legs(idle_flash, phase) for phase in phases)
    else:
        if not animation_frames:
            raise ValueError("An animation cycle must contain at least one frame")
        cycle = tuple(
            load_actor_sprite(
                filename, animation_frame, size, background_tolerance, background_color
            )
            for animation_frame in animation_frames
        )
        walking = tuple(images[0] for images in cycle)
        walking_flash = tuple(images[1] for images in cycle)
        if animation_region is not None:
            region = pygame.Rect(animation_region)
            if not idle.get_rect().contains(region):
                raise ValueError(f"Animation region {animation_region} is outside the sprite")
            walking = tuple(_replace_region(idle, frame, region) for frame in walking)
            walking_flash = tuple(
                _replace_region(idle_flash, frame, region) for frame in walking_flash
            )

    normal_direction: SpriteDirection = (idle, idle_flash, walking, walking_flash)
    flipped_direction: SpriteDirection = (
        pygame.transform.flip(idle, True, False),
        pygame.transform.flip(idle_flash, True, False),
        tuple(pygame.transform.flip(image, True, False) for image in walking),
        tuple(pygame.transform.flip(image, True, False) for image in walking_flash),
    )
    return normal_direction, flipped_direction


def _replace_region(
    base: pygame.Surface,
    frame: pygame.Surface,
    region: pygame.Rect,
) -> pygame.Surface:
    result = base.copy()
    result.fill((0, 0, 0, 0), region)
    result.blit(frame, region.topleft, region)
    return result


def load_goku_sprite(size: tuple[int, int]) -> pygame.Surface:
    return load_actor_sprite(
        "goku.png",
        GOKU_SPRITE_FRAME,
        size,
        GOKU_BACKGROUND_TOLERANCE,
        GOKU_BACKGROUND_COLOR,
    )[0]


def select_actor_image(
    directions: tuple[SpriteDirection, SpriteDirection],
    facing: int,
    sprite_facing: int,
    moving: bool,
    tick: int,
    flash: bool = False,
    frame_duration: int = 8,
) -> pygame.Surface:
    idle, idle_flash, walking, walking_flash = directions[
        0 if facing == sprite_facing else 1
    ]
    if moving:
        frames = walking_flash if flash else walking
        return frames[(tick // frame_duration) % len(frames)]
    return idle_flash if flash else idle


def _animate_legs(surface: pygame.Surface, phase: float) -> pygame.Surface:
    width, height = surface.get_size()
    hip_y = round(height * 0.68)
    leg_height = max(1, height - hip_y)
    horizontal_stride = max(2, round(width * 0.1))
    vertical_stride = max(2, round(height * 0.05))
    middle = width // 2

    frame = surface.copy()
    frame.fill((0, 0, 0, 0), pygame.Rect(0, hip_y, width, leg_height))
    for y in range(hip_y, height):
        progress = (y - hip_y + 1) / leg_height
        for x in range(width):
            pixel = surface.get_at((x, y))
            if pixel.a == 0:
                continue

            if abs(x - middle) <= 1:
                offset_x = offset_y = 0
            else:
                leg_phase = phase if x < middle else phase + pi
                offset_x = round(horizontal_stride * sin(leg_phase) * progress)
                offset_y = round(vertical_stride * cos(leg_phase) * progress)

            target_x = x + offset_x
            target_y = y + offset_y
            if 0 <= target_x < width and hip_y <= target_y < height:
                frame.set_at((target_x, target_y), pixel)
    return frame


def _remove_border_background(
    surface: pygame.Surface,
    tolerance: int,
) -> None:
    width, height = surface.get_size()
    sample = surface.get_at((0, 0))
    if sample.a == 0:
        return
    background_color = sample.r, sample.g, sample.b

    pending = []
    for x in range(width):
        pending.extend((x, x + width * (height - 1)))
    for y in range(height):
        pending.extend((y * width, width - 1 + y * width))

    if not pending:
        return

    visited = bytearray(width * height)
    while pending:
        index = pending.pop()
        if visited[index]:
            continue
        visited[index] = 1

        x = index % width
        y = index // width
        color = surface.get_at((x, y))
        if color.a == 0 or max(
            abs(color.r - background_color[0]),
            abs(color.g - background_color[1]),
            abs(color.b - background_color[2]),
        ) > tolerance:
            continue

        surface.set_at((x, y), (color.r, color.g, color.b, 0))
        if x > 0:
            pending.append(index - 1)
        if x + 1 < width:
            pending.append(index + 1)
        if y > 0:
            pending.append(index - width)
        if y + 1 < height:
            pending.append(index + width)


def _remove_matching_background(
    surface: pygame.Surface,
    background_color: tuple[int, int, int],
    tolerance: int,
) -> None:
    width, height = surface.get_size()
    for y in range(height):
        for x in range(width):
            color = surface.get_at((x, y))
            if color.a and max(
                abs(color.r - background_color[0]),
                abs(color.g - background_color[1]),
                abs(color.b - background_color[2]),
            ) <= tolerance:
                surface.set_at((x, y), (color.r, color.g, color.b, 0))
