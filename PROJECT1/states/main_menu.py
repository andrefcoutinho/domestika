import pygame
import settings
from states.base_state import BaseState
from ui.button import Button

class MainMenu(BaseState):
    def enter(self, **kwargs):
        cx = settings.WIDTH // 2

        self.font_title  = pygame.font.SysFont("arial", 54, bold=True)
        self.font_sub    = pygame.font.SysFont("arial", 22)

        self.btn_play = Button(cx, 320, text="PLAY")
        self.btn_quit = Button(cx, 390, text="QUIT")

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
        cx, cy = settings.WIDTH // 2, 160
        for i in range(3):
            phase  = (self._aura_tick * 2 + i * 30) % 360
            import math
            radius = 60 + int(20 * math.sin(math.radians(phase)))
            alpha_surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
            pygame.draw.circle(alpha_surf, (255, 200, 0, 40), (radius, radius), radius)
            screen.blit(alpha_surf, (cx - radius, cy - radius))

        # Draw simple Goku figure on the menu
        self._draw_goku(screen, cx, cy)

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

    # ------------------------------------------------------------------
    def _draw_goku(self, surface, cx, cy):
        """Draw a simple Goku-style figure for the menu screen."""
        # Body (orange gi)
        pygame.draw.rect(surface, (230, 110, 0),  (cx-14, cy-10, 28, 36))
        # Belt
        pygame.draw.rect(surface, (100, 60, 0),   (cx-14, cy+16, 28, 6))
        # Legs
        pygame.draw.rect(surface, (230, 110, 0),  (cx-13, cy+22, 11, 22))
        pygame.draw.rect(surface, (230, 110, 0),  (cx+2,  cy+22, 11, 22))
        # Boots
        pygame.draw.rect(surface, (20, 20, 180),  (cx-14, cy+40, 13, 8))
        pygame.draw.rect(surface, (20, 20, 180),  (cx+1,  cy+40, 13, 8))
        # Arms
        pygame.draw.rect(surface, (230, 110, 0),  (cx-26, cy-8,  12, 28))
        pygame.draw.rect(surface, (230, 110, 0),  (cx+14, cy-8,  12, 28))
        # Head
        pygame.draw.circle(surface, (255, 220, 170), (cx, cy-22), 16)
        # Eyes
        pygame.draw.circle(surface, (30, 30, 30),  (cx-5, cy-24), 3)
        pygame.draw.circle(surface, (30, 30, 30),  (cx+5, cy-24), 3)
        # Spiky hair (black)
        for dx, dy in [(-12,-36),(-6,-40),(0,-42),(6,-40),(12,-36),
                       (-16,-28),(16,-28),(-8,-38),(8,-38)]:
            pygame.draw.circle(surface, (20, 20, 20), (cx+dx, cy+dy), 7)
        # Smirk
        pygame.draw.arc(surface, (160, 80, 60),
                        pygame.Rect(cx-6, cy-16, 12, 8), 3.5, 6.0, 2)
