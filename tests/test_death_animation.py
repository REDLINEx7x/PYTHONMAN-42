"""Headless regression tests for collision animation movement."""

import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pygame

from engine.creatures import GhostState
from engine.models import Cell, Direction, GameState
from engine.snapshot import GameSnapshot
from shell.rendering.animation import DeathAnimation, MovementAnimation
from shell.rendering.game_renderer import GameRenderer
from shell.rendering.creature_renderer import CreatureRenderer


class DeathAnimationTests(unittest.TestCase):
    def test_frozen_ghost_dissolves_player_only_at_pixel_contact(self) -> None:
        sprites = Path(__file__).resolve().parents[1] / 'assets' / 'sprites'
        assets = SimpleNamespace(
            pacman_sprite=pygame.image.load(str(sprites / 'pacman.png')),
            pacman_closed_sprite=pygame.image.load(
                str(sprites / 'pacman_closed.png')),
            ghost_sprites=[pygame.image.load(str(sprites / 'ghost_red.png'))],
        )
        for ghost_previous in (Cell(1, 3), Cell(0, 2)):
            with self.subTest(ghost_previous=ghost_previous):
                renderer = GameRenderer.__new__(GameRenderer)
                renderer.animation = MovementAnimation()
                renderer.layout = SimpleNamespace(
                    cell_width=32, cell_height=32, offset_x=0, offset_y=0)
                renderer.creature_renderer = CreatureRenderer(
                    pygame.Surface((160, 160)), renderer.layout,
                    assets, renderer.animation)
                renderer.death_animation = (
                    renderer.creature_renderer.death_animation)
                renderer.ghost_starts = []
                renderer.ghost_targets = []
                renderer.death_ghost_positions = []
                renderer.collision_indices = []
                previous = GameSnapshot(
                    state=GameState.PLAYING, score=0, lives=3, level=1,
                    level_timeout=90, pacu_position=Cell(1, 1),
                    pacu_previous_position=Cell(1, 0),
                    pacu_direction=Direction.EAST, player_step_progress=0.9,
                    ghosts=[(Cell(1, 2), ghost_previous, GhostState.CHASE)],
                    ghost_step_progress=0.05, ghost_interval=0.2,
                    edible_interval=0.4, pacgums=frozenset(),
                    supergums=frozenset(), edible_timer=0, freeze=True,
                )
                death = replace(previous, pacu_position=Cell(1, 2),
                                pacu_previous_position=Cell(1, 1),
                                player_step_progress=0)
                with patch('pygame.time.get_ticks', return_value=0):
                    renderer.start_death_animation(
                        previous, death, Direction.EAST)
                frozen_position = renderer.ghost_starts[0]
                with patch('pygame.time.get_ticks', return_value=200):
                    renderer.update_death_animation()
                # The cell center is still too far away: continue toward
                # the stationary ghost instead of forcing the dissolve.
                self.assertEqual(renderer.death_position, (1.0, 2.0))
                self.assertFalse(renderer.has_visual_contact(200))
                self.assertTrue(renderer.death_animation.is_contact_phase())
                with patch('pygame.time.get_ticks', return_value=400):
                    renderer.update_death_animation()
                self.assertTrue(renderer.death_animation.is_dissolving())
                self.assertTrue(renderer.has_visual_contact(400))
                self.assertEqual(
                    renderer.death_ghost_positions, [frozen_position])

    def test_contact_animation_respects_ghost_freeze(self) -> None:
        for frozen in (True, False):
            with self.subTest(frozen=frozen):
                # Exercise the renderer without opening a window or loading
                # assets; pixel contact is delayed to inspect the full path.
                renderer = GameRenderer.__new__(GameRenderer)
                renderer.animation = MovementAnimation()
                renderer.death_animation = DeathAnimation()
                renderer.creature_renderer = Mock()
                renderer.creature_renderer.has_pixel_contact = Mock(
                    return_value=False)
                renderer.layout = SimpleNamespace(
                    cell_width=32, cell_height=32)
                renderer.ghost_starts = []
                renderer.ghost_targets = []
                renderer.death_ghost_positions = []
                renderer.collision_indices = []
                previous = GameSnapshot(
                    state=GameState.PLAYING, score=0, lives=3, level=1,
                    level_timeout=90, pacu_position=Cell(1, 1),
                    pacu_previous_position=Cell(1, 0),
                    pacu_direction=Direction.EAST, player_step_progress=0.9,
                    ghosts=[(Cell(1, 2), Cell(1, 3), GhostState.CHASE)],
                    ghost_step_progress=0.4, ghost_interval=0.2,
                    edible_interval=0.4, pacgums=frozenset(),
                    supergums=frozenset(), edible_timer=0, freeze=frozen,
                )
                death = replace(previous, pacu_position=Cell(1, 2),
                                pacu_previous_position=Cell(1, 1),
                                player_step_progress=0)
                with patch('pygame.time.get_ticks', return_value=0):
                    renderer.start_death_animation(
                        previous, death, Direction.EAST)
                self.assertTrue(renderer.death_animation.is_contact_phase())
                start = renderer.ghost_starts[0]
                self.assertEqual(start, (1.0, 2.6))
                for progress in (0.0, 0.25, 0.5, 1.0):
                    renderer.set_contact_positions(progress)
                    expected_col = 2.6 if frozen else 2.6 - 0.6 * progress
                    self.assertAlmostEqual(
                        renderer.death_ghost_positions[0][1], expected_col)
                self.assertEqual(renderer.death_position, (1.0, 2.0))
                renderer.start_dissolving(now=0)
                self.assertTrue(renderer.death_animation.is_dissolving())
                self.assertAlmostEqual(
                    renderer.death_ghost_positions[0][1],
                    2.6 if frozen else 2.0)
