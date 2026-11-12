"""Unit tests for the Board classes.

Covers user story 1 (choose board size and type) and user story 2
(start a new game of the chosen board size and type).
"""

import os
import sys
import unittest

# Let this file find board.py over in src/game.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src", "game"))

from board import Board, EnglishBoard, DiamondBoard, HexagonBoard, create_board


class EnglishBoardTest(unittest.TestCase):
    """Tests the initial state of an English board."""

    def setUp(self):
        """Create a new board for each test."""
        self.board = EnglishBoard(7)

    def test_center_is_empty(self):
        """The center cell should be a hole."""
        self.assertEqual(self.board.get_cell(3, 3), Board.HOLE)

    def test_corners_are_off_board(self):
        """Corner cells should be off the board."""
        self.assertEqual(self.board.get_cell(0, 0), Board.OFF_BOARD)

    def test_count_pegs(self):
        """The initial board should have 32 pegs."""
        self.assertEqual(self.board.count_pegs(), 32)

    def test_arm_cell_has_a_peg(self):
        """A cell in the arm of the board should have a peg."""
        self.assertEqual(self.board.get_cell(0, 3), Board.PEG)

    def test_other_sizes_work(self):
        """A smaller board should have fewer pegs than a bigger one."""
        self.assertLess(EnglishBoard(5).count_pegs(), EnglishBoard(9).count_pegs())


class BoardTypesTest(unittest.TestCase):
    """Tests choosing between the three board types."""

    def test_all_three_board_types(self):
        """Each board type builds with its standard hole count."""
        self.assertEqual(EnglishBoard(7).count_pegs(), 32)
        self.assertEqual(DiamondBoard(9).count_pegs(), 40)
        self.assertEqual(HexagonBoard(5).count_pegs(), 18)

    def test_board_type_name_builds_that_board(self):
        """Choosing a type by name builds that kind of board."""
        self.assertIsInstance(create_board("English", 7), EnglishBoard)
        self.assertIsInstance(create_board("Hexagon", 5), HexagonBoard)
        self.assertIsInstance(create_board("Diamond", 9), DiamondBoard)

    def test_unknown_board_type_is_rejected(self):
        """An invalid board type does not build a board."""
        with self.assertRaises(ValueError):
            create_board("Triangle", 7)

    def test_invalid_size_is_rejected(self):
        """An even size, or one below 5, is rejected."""
        with self.assertRaises(ValueError):
            EnglishBoard(10)
        with self.assertRaises(ValueError):
            EnglishBoard(3)


class BoardAccessTest(unittest.TestCase):
    """Tests the methods outside code uses to read and change cells."""

    def setUp(self):
        """Create a new board for each test."""
        self.board = EnglishBoard(7)

    def test_holes_lists_every_playable_cell(self):
        """holes() returns the board's shape and nothing else."""
        holes = self.board.holes()
        self.assertEqual(len(holes), 33)
        self.assertIn((0, 3), holes)        # top of the cross
        self.assertNotIn((0, 0), holes)     # cut corner

    def test_set_cell_changes_a_hole(self):
        """A valid change goes through."""
        self.board.set_cell(0, 3, Board.HOLE)
        self.assertEqual(self.board.get_cell(0, 3), Board.HOLE)

    def test_set_cell_refuses_a_cell_off_the_board(self):
        """The board will not let outside code invent a new hole."""
        with self.assertRaises(ValueError):
            self.board.set_cell(0, 0, Board.PEG)      # cut corner
        with self.assertRaises(ValueError):
            self.board.set_cell(99, 99, Board.PEG)    # off the grid

    def test_set_cell_refuses_a_value_that_is_not_a_peg_or_hole(self):
        """The board checks the value before storing it."""
        with self.assertRaises(ValueError):
            self.board.set_cell(0, 3, "banana")


if __name__ == "__main__":
    unittest.main()
