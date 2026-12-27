import pygame
import settings
from states.base_state import BaseState
from ui.button import Button
from sprites.sprite_loader import load_goku_sprite

class MainMenu(BaseState):
    def enter(self, **kwargs):
        cx = settings.WIDTH // 2

        self.font_title  = pygame.font.SysFont("arial", 54, bold=True)
        self.font_sub    = pygame.font.SysFont("arial", 22)

        self.btn_play = Button(cx, 320, text="PLAY")
        self.btn_quit = Button(cx, 390, text="QUIT")
        self.goku_image = load_goku_sprite((80, 120))

        # animated ki-blast aura: list of (x, y, radius, alpha) particles
        self._aura_tick = 0

    def handle_events(self, events):
        for event in events:
            if self.btn_play.handle_event(event):
                self.game.change_state("gameplay", level=1)
            if self.btn_quit.handle_event(event):
                self.game.running = False

    def update(self, dt):
        self._aura_tick += 1

    def draw(self, screen):
        # Background gradient (top → bottom)
        for y in range(settings.HEIGHT):
            ratio = y / settings.HEIGHT
            r = int(10  + ratio * 20)
            g = int(5   + ratio * 10)
            b = int(40  + ratio * 60)
            pygame.draw.line(screen, (r, g, b), (0, y), (settings.WIDTH, y))

        # Pulsing aura rings
        cx, cy = settings.WIDTH // 2, 200
        for i in range(3):
            phase  = (self._aura_tick * 2 + i * 30) % 360
            import math
            radius = 60 + int(20 * math.sin(math.radians(phase)))
            alpha_surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
            pygame.draw.circle(alpha_surf, (255, 200, 0, 40), (radius, radius), radius)
            screen.blit(alpha_surf, (cx - radius, cy - radius))

        screen.blit(self.goku_image, self.goku_image.get_rect(midbottom=(cx, 260)))

        # Title
        title = self.font_title.render("DRAGON BALL", True, (255, 220, 0))
        sub   = self.font_title.render("PLATFORMER",  True, (255, 100, 0))
        screen.blit(title, title.get_rect(centerx=cx, y=20))
        screen.blit(sub,   sub.get_rect(centerx=cx,   y=76))

        # Buttons
        self.btn_play.draw(screen)
        self.btn_quit.draw(screen)

        # Controls hint
        hint = self.font_sub.render(
            "Arrow keys: move   Space: jump   Z: ki blast   X: melee",
            True, (180, 180, 180)
        )
        screen.blit(hint, hint.get_rect(centerx=cx, y=settings.HEIGHT - 36))
