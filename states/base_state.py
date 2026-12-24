class BaseState:
    """Abstract base for all game states."""

    def __init__(self, game):
        self.game = game

    def enter(self, **kwargs):
        """Called once when this state becomes active."""

    def exit(self):
        """Called once just before this state is deactivated."""

    def handle_events(self, events):
        """Process pygame events."""

    def update(self, dt: int):
        """Update logic. dt is milliseconds since last frame."""

    def draw(self, screen):
        """Render everything to screen."""
