import pygame


class BaseScreen:
    """Provide the shared destination surface for application screens."""

    def __init__(self, screen: pygame.Surface) -> None:
        """Store the surface on which this screen will draw."""
        self.screen = screen
