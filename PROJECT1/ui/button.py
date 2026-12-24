import pygame
import settings

class Button:
    def __init__(self, x, y, width=settings.BUTTON_WIDTH, height=settings.BUTTON_HEIGHT,
                 text="", font=None):
        self.rect   = pygame.Rect(0, 0, width, height)
        self.rect.centerx = x
        self.rect.centery = y
        self.text   = text
        self.font   = font or pygame.font.SysFont("arial", settings.UI_FONT_SIZE_SMALL, bold=True)
        self.hovered = False

    def handle_event(self, event) -> bool:
        """Return True if this button was clicked."""
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, surface):
        color  = settings.BUTTON_HOVER_COLOR if self.hovered else settings.BUTTON_COLOR
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, settings.BUTTON_BORDER_COLOR, self.rect, width=2, border_radius=8)
        label = self.font.render(self.text, True, settings.BUTTON_TEXT_COLOR)
        lrect = label.get_rect(center=self.rect.center)
        surface.blit(label, lrect)
