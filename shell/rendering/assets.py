import pygame
from pathlib import Path
from shell.resources import resource_path


class Assets:
    """Load directional player frames and ghost and menu images."""

    def __init__(self) -> None:
        """
        Load bundled images and convert sprites for the initialized
        display.
        """
        sprite_path = Path(resource_path("assets/sprites"))

        self.pacman_sprites: dict[str, list[pygame.Surface]] = {}
        for direction_key, folder in (
            ("right", "right"),
            ("left", "left"),
            ("up", "up"),
            ("down", "down"),
        ):
            d = sprite_path / folder
            open_name = f"pacman_{folder}.png"
            self.pacman_sprites[direction_key] = [
                pygame.image.load(str(d / open_name)).convert_alpha(),
                pygame.image.load(str(d / "half_open.png")).convert_alpha(),
                pygame.image.load(str(d / "closed.png")).convert_alpha(),
                pygame.image.load(str(d / "half_open.png")).convert_alpha(),
            ]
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
        self.frightened_sprite = pygame.image.load(
            str(sprite_path / "ghost_frightened.png")
        ).convert_alpha()

        self.eaten_sprite = pygame.image.load(
            str(sprite_path / "ghost_eaten.png")
        ).convert_alpha()

        self.main_menu_image = pygame.image.load(
            str(sprite_path / "main_menu.png")
        ).convert_alpha()
