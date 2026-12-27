import pygame
import settings
from states.base_state import BaseState
from ui.button import Button
from sprites.sprite_loader import load_goku_sprite

class GameOver(BaseState):
    def enter(self, score=0, **kwargs):
        self.score      = score
        cx              = settings.WIDTH // 2
        self.btn_retry  = Button(cx, 360, text="RETRY")
        self.btn_menu   = Button(cx, 430, text="MAIN MENU")
        self.font_big   = pygame.font.SysFont("arial", 72, bold=True)
        self.font_score = pygame.font.SysFont("arial", settings.UI_FONT_SIZE_MEDIUM, bold=True)
        self._tick      = 0
        self.goku_image = load_goku_sprite((76, 112))

    def handle_events(self, events):
        for event in events:
            if self.btn_retry.handle_event(event):
                self.game.change_state("gameplay", level=1)
            if self.btn_menu.handle_event(event):
                self.game.change_state("main_menu")

    def update(self, dt):
        self._tick += 1

    def draw(self, screen):
        import math
        # Pulsing red background
        pulse = int(20 * math.sin(self._tick * 0.05))
        screen.fill((80 + pulse, 10, 10))

        # Flicker the GAME OVER text
        if self._tick % 60 < 50:
            go_label = self.font_big.render("GAME OVER", True, (255, 60, 60))
            screen.blit(go_label, go_label.get_rect(centerx=settings.WIDTH//2, y=160))

        score_label = self.font_score.render(f"SCORE: {self.score:06d}", True, settings.WHITE)
        screen.blit(score_label, score_label.get_rect(centerx=settings.WIDTH//2, y=280))

        screen.blit(self.goku_image, self.goku_image.get_rect(center=(settings.WIDTH - 95, 230)))
        self.btn_retry.draw(screen)
        self.btn_menu.draw(screen)
