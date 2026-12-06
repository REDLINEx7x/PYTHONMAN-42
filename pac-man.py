"""Pac-Man application entry point."""

import sys

import pygame
from engine.errors import EngineError
from shell.config import ConfigLoader
from shell.renderer import Renderer


def main() -> None:
    """Load the requested configuration, run the UI, and release Pygame."""
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py config.json or make run")
        return
    try:
        config = ConfigLoader.load_config(sys.argv[1])
    except ValueError as error:
        print(f"Error: {error}")
        return

    try:
        try:
            renderer = Renderer(config)
        except (OSError, pygame.error) as error:
            print(
                f"Error: Cannot initialize the display or load game assets: "
                f"{error}",
                file=sys.stderr,
            )
            return
        renderer.run()
    except EngineError as error:
        print(f"Error: Cannot continue the game: {error}", file=sys.stderr)
    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
