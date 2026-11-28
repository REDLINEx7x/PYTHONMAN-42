import pygame


class BaseScreen:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
