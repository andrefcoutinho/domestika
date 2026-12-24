import pygame
import settings
from states.base_state import BaseState
from ui.button import Button

class Pause(BaseState):
    def enter(self, gameplay_state=None, **kwargs):
        """
        gameplay_state: the Gameplay instance to resume into.
        We keep it alive and just switch back to it directly.
        """
        self._gameplay = gameplay_state
        cx = settings.WIDTH // 2
        self.btn_resume = Button(cx, 300, text="RESUME")
        self.btn_menu   = Button(cx, 370, text="MAIN MENU")
        self.font_title = pygame.font.SysFont("arial", settings.UI_FONT_SIZE_LARGE, bold=True)
        # Grab a screenshot of what gameplay looked like, to show behind overlay
        self._snapshot = pygame.display.get_surface().copy()

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self._resume()
            if self.btn_resume.handle_event(event):
                self._resume()
            if self.btn_menu.handle_event(event):
                self.game.change_state("main_menu")

    def _resume(self):
        if self._gameplay:
            # Switch back to the live gameplay state without calling enter() again
            if self.game.active_state:
                self.game.active_state.exit()
            self.game.active_state = self._gameplay
        else:
            self.game.change_state("gameplay")

    def update(self, dt):
        pass

    def draw(self, screen):
        # Show frozen gameplay frame behind the overlay
        if self._snapshot:
            screen.blit(self._snapshot, (0, 0))

        overlay = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        label = self.font_title.render("PAUSED", True, settings.WHITE)
        screen.blit(label, label.get_rect(centerx=settings.WIDTH//2, y=200))

        self.btn_resume.draw(screen)
        self.btn_menu.draw(screen)
