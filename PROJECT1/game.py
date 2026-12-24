import pygame
import settings

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
        self.clock  = pygame.time.Clock()
        self.running = True
        self.states  = {}          # populated after all state modules are ready
        self.active_state = None

    # ------------------------------------------------------------------
    def register_states(self, states: dict, start: str):
        self.states = states
        self.change_state(start)

    def change_state(self, name: str, **kwargs):
        if self.active_state:
            self.active_state.exit()
        self.active_state = self.states[name]
        self.active_state.enter(**kwargs)

    # ------------------------------------------------------------------
    def run(self):
        # Import here to avoid circular imports at module level
        from states.main_menu import MainMenu
        from states.gameplay  import Gameplay
        from states.game_over import GameOver
        from states.victory   import Victory
        from states.pause     import Pause

        self.register_states(
            {
                "main_menu": MainMenu(self),
                "gameplay":  Gameplay(self),
                "game_over": GameOver(self),
                "victory":   Victory(self),
                "pause":     Pause(self),
            },
            start="main_menu",
        )

        while self.running:
            dt = self.clock.tick(settings.FPS)   # milliseconds

            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False

            if self.active_state:
                self.active_state.handle_events(events)
                self.active_state.update(dt)
                self.active_state.draw(self.screen)

            pygame.display.flip()
