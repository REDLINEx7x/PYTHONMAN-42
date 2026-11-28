import pygame
from pathlib import Path


class Assets:
    def __init__(self) -> None:
        sprite_path = (
            Path(__file__).resolve().parent.parent.parent
            / "assets"
            / "sprites"
        )

        self.pacman_sprite = pygame.image.load(
            str(sprite_path / "pacman.png")
        ).convert_alpha()
        self.ghost_sprites = [
            pygame.image.load(
                str(sprite_path / filename)
            ).convert_alpha()
            for filename in (
                "ghost_red.png",
                "ghost_pink.png",
                "ghost_cyan.png",
                "ghost_orange.png",
            )
        ]
        self.pacman_closed_sprite = pygame.image.load(
            str(sprite_path / "pacman_closed.png")
        ).convert_alpha()
        self.frightened_sprite = pygame.image.load(
            str(sprite_path / "ghost_frightened.png")
        ).convert_alpha()

        self.eaten_sprite = pygame.image.load(
            str(sprite_path / "ghost_eaten.png")
        ).convert_alpha()
