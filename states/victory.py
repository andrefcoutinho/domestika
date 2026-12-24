import pygame
import math
import settings
from states.base_state import BaseState
from ui.button import Button

class Victory(BaseState):
    def enter(self, score=0, **kwargs):
        self.score    = score
        cx            = settings.WIDTH // 2
        self.btn_menu = Button(cx, 480, text="MAIN MENU")
        self.font_big = pygame.font.SysFont("arial", 68, bold=True)
        self.font_md  = pygame.font.SysFont("arial", settings.UI_FONT_SIZE_MEDIUM, bold=True)
        self.font_sm  = pygame.font.SysFont("arial", settings.UI_FONT_SIZE_SMALL)
        self._tick    = 0

    def handle_events(self, events):
        for event in events:
            if self.btn_menu.handle_event(event):
                self.game.change_state("main_menu")

    def update(self, dt):
        self._tick += 1

    def draw(self, screen):
        # Animated golden background
        for y in range(settings.HEIGHT):
            ratio = y / settings.HEIGHT
            r = int(20 + ratio * 30)
            g = int(10 + ratio * 20)
            b = int(50 + ratio * 80)
            pygame.draw.line(screen, (r, g, b), (0, y), (settings.WIDTH, y))

        # Radiating aura rings
        cx, cy = settings.WIDTH // 2, 220
        for i in range(5):
            phase  = (self._tick * 2 + i * 36) % 360
            radius = 80 + int(30 * math.sin(math.radians(phase)))
            s = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 220, 0, 25), (radius, radius), radius)
            screen.blit(s, (cx - radius, cy - radius))

        # Draw powering-up Goku
        self._draw_goku_powerup(screen, cx, cy)

        # YOU WIN text
        win_label = self.font_big.render("YOU WIN!", True, (255, 220, 0))
        screen.blit(win_label, win_label.get_rect(centerx=cx, y=50))

        score_label = self.font_md.render(f"FINAL SCORE: {self.score:06d}", True, settings.WHITE)
        screen.blit(score_label, score_label.get_rect(centerx=cx, y=360))

        sub = self.font_sm.render("Earth, Namek, and Space are saved!", True, (180, 180, 220))
        screen.blit(sub, sub.get_rect(centerx=cx, y=400))

        self.btn_menu.draw(screen)

    def _draw_goku_powerup(self, surface, cx, cy):
        """Goku in a super-saiyan power-up pose."""
        # Aura particles
        for i in range(8):
            angle  = (self._tick * 4 + i * 45) % 360
            dist   = 50 + int(20 * math.sin(math.radians(angle * 2)))
            ax     = cx + int(dist * math.cos(math.radians(angle)))
            ay     = cy + int(dist * math.sin(math.radians(angle)))
            r      = 6 + int(4 * math.sin(math.radians(self._tick * 5 + i * 60)))
            s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 240, 100, 180), (r, r), r)
            surface.blit(s, (ax - r, ay - r))

        W, H = 28, 48

        # Legs (spread power pose)
        pygame.draw.rect(surface, (230, 110, 0), (cx-16, cy+6,  12, 20))
        pygame.draw.rect(surface, (230, 110, 0), (cx+4,  cy+6,  12, 20))
        # Boots
        pygame.draw.rect(surface, (20, 20, 180), (cx-18, cy+22, 14, 8))
        pygame.draw.rect(surface, (20, 20, 180), (cx+4,  cy+22, 14, 8))
        # Body
        pygame.draw.rect(surface, (230, 110, 0), (cx-14, cy-10, 28, 20))
        # Belt
        pygame.draw.rect(surface, (100, 60, 0), (cx-14, cy+8, 28, 5))
        # Arms raised
        pygame.draw.rect(surface, (230, 110, 0), (cx-26, cy-26, 12, 20))
        pygame.draw.rect(surface, (230, 110, 0), (cx+14, cy-26, 12, 20))
        # Head
        pygame.draw.circle(surface, (255, 220, 170), (cx, cy-22), 14)
        # Eyes (green — super saiyan)
        pygame.draw.circle(surface, (50, 200, 50), (cx-5, cy-24), 3)
        pygame.draw.circle(surface, (50, 200, 50), (cx+5, cy-24), 3)
        # Golden hair (super saiyan)
        for dx, dy in [(-10,-34),(-5,-38),(0,-40),(5,-38),(10,-34),
                       (-14,-26),(14,-26),(-8,-36),(8,-36)]:
            pygame.draw.circle(surface, (255, 220, 0), (cx+dx, cy+dy), 7)
        # Smirk
        pygame.draw.arc(surface, (160, 80, 60),
                        pygame.Rect(cx-6, cy-16, 12, 8), 3.5, 6.0, 2)
