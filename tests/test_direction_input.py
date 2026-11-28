"""Exercise the real shell event loop without a window or game assets."""
import unittest
from unittest.mock import Mock, call, patch

import pygame

from engine.models import Direction, GameState
from shell.renderer import Renderer


def down(key, **attributes):
    return pygame.event.Event(pygame.KEYDOWN, key=key, **attributes)


def up(key):
    return pygame.event.Event(pygame.KEYUP, key=key)


class DirectionInputTests(unittest.TestCase):
    def run_events(self, *frames):
        renderer = Renderer.__new__(Renderer)
        renderer.current_screen = "playing"
        renderer.is_paused = False
        renderer.engine = Mock(state=GameState.PLAYING)
        renderer.clock = Mock()
        renderer.clock.tick.return_value = 16
        renderer.draw_background = Mock()
        renderer.draw_game = Mock()
        batches = [*frames, [pygame.event.Event(pygame.QUIT)]]
        with (
            patch.object(pygame.event, "get", side_effect=batches),
            patch.object(pygame.display, "update"),
            patch.object(pygame, "quit"),
        ):
            renderer.run()
        return renderer.engine.set_direction.call_args_list

    def test_each_direction_once(self):
        self.assertEqual(
            self.run_events([down(pygame.K_UP), down(pygame.K_DOWN),
                             down(pygame.K_LEFT), down(pygame.K_RIGHT)]),
            [call(Direction.NORTH), call(Direction.SOUTH),
             call(Direction.WEST), call(Direction.EAST)],
        )

    def test_overlap_and_repeats_across_frames(self):
        self.assertEqual(
            self.run_events(
                [down(pygame.K_RIGHT)],
                [down(pygame.K_DOWN), down(pygame.K_RIGHT)],
                [down(pygame.K_DOWN), down(pygame.K_RIGHT, repeat=True)],
                [up(pygame.K_DOWN), up(pygame.K_RIGHT)],
            ),
            [call(Direction.EAST), call(Direction.SOUTH)],
        )

    def test_release_allows_another_press_without_sending_direction(self):
        self.assertEqual(
            self.run_events([down(pygame.K_w)], [up(pygame.K_w)],
                            [down(pygame.K_w)]),
            [call(Direction.NORTH), call(Direction.NORTH)],
        )

    def test_repeat_flag_without_original_press_is_ignored(self):
        self.assertEqual(self.run_events([down(pygame.K_a, repeat=True)]), [])

    def test_focus_loss_clears_keys_when_release_is_missing(self):
        self.assertEqual(
            self.run_events([down(pygame.K_d)],
                            [pygame.event.Event(pygame.WINDOWFOCUSLOST)],
                            [down(pygame.K_d)]),
            [call(Direction.EAST), call(Direction.EAST)],
        )

    def test_press_while_paused_does_not_reappear_as_repeat(self):
        self.assertEqual(
            self.run_events([down(pygame.K_p), down(pygame.K_s)],
                            [up(pygame.K_p), down(pygame.K_p)],
                            [down(pygame.K_s)],
                            [up(pygame.K_s), down(pygame.K_s)]),
            [call(Direction.SOUTH)],
        )


if __name__ == "__main__":
    unittest.main()
