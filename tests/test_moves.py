"""Unit tests for making moves and ending a game.

Covers user story 3 (making a move) and user story 4 (checking the end
of game). Each test name carries the acceptance criterion it checks.
"""

import os
import sys
import unittest

# Let this file find board.py over in src/game.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src", "game"))

from board import EnglishBoard


def stranded_board(peg_count):
    """Build a board with pegs too far apart to jump.

    Args:
        peg_count (int): How many pegs to leave on the board.

    Returns:
        EnglishBoard: A board with no legal move left.
    """
    board = EnglishBoard(7)
    far_apart = [(0, 2), (0, 4), (6, 2), (6, 4), (2, 0), (2, 6), (4, 0)]

    for row in range(board.size):
        for col in range(board.size):
            if board.grid[row][col] == board.PEG:
                board.grid[row][col] = board.HOLE

    for row, col in far_apart[:peg_count]:
        board.grid[row][col] = board.PEG
    return board


class MakeMoveTest(unittest.TestCase):
    """User story 3: making a move."""

    def setUp(self):
        """Start each test from a fresh English board."""
        self.board = EnglishBoard(7)

    def test_ac_3_1_legal_jump_moves_the_peg(self):
        """AC 3.1 A legal jump lands the peg and clears the start."""
        self.assertTrue(self.board.make_move(1, 3, 3, 3))
        self.assertEqual(self.board.get_cell(3, 3), EnglishBoard.PEG)
        self.assertEqual(self.board.get_cell(1, 3), EnglishBoard.HOLE)

    def test_ac_3_2_jumped_peg_is_removed(self):
        """AC 3.2 The peg that was jumped over is taken off."""
        self.board.make_move(1, 3, 3, 3)
        self.assertEqual(self.board.get_cell(2, 3), EnglishBoard.HOLE)

    def test_ac_3_3_each_move_removes_exactly_one_peg(self):
        """AC 3.3 The peg count drops by exactly one per move."""
        before = self.board.count_pegs()
        self.board.make_move(1, 3, 3, 3)
        self.assertEqual(self.board.count_pegs(), before - 1)

    def test_ac_3_4_target_one_step_away_is_refused(self):
        """AC 3.4 Moving into the next hole over is not a jump."""
        self.assertFalse(self.board.make_move(2, 3, 3, 3))

    def test_ac_3_5_jump_over_an_empty_hole_is_refused(self):
        """AC 3.5 There has to be a peg in the middle to jump."""
        self.board.make_move(1, 3, 3, 3)      # this empties (2, 3)
        self.assertFalse(self.board.make_move(0, 3, 2, 3))

    def test_ac_3_6_landing_on_a_peg_is_refused(self):
        """AC 3.6 The target hole has to be empty."""
        self.assertFalse(self.board.make_move(0, 2, 2, 2))

    def test_ac_3_7_starting_from_an_empty_hole_is_refused(self):
        """AC 3.7 There has to be a peg to move."""
        self.assertFalse(self.board.make_move(3, 3, 3, 1))

    def test_ac_3_8_moving_off_the_board_is_refused(self):
        """AC 3.8 A target outside the board is not a hole."""
        self.assertFalse(self.board.make_move(3, 2, 3, -1))
        self.assertFalse(self.board.make_move(2, 2, 0, 0))

    def test_ac_3_9_refused_move_leaves_the_board_alone(self):
        """AC 3.9 An illegal move changes nothing on the board."""
        before = [row[:] for row in self.board.grid]
        self.board.make_move(2, 3, 3, 3)
        self.assertEqual(self.board.grid, before)

    def test_ac_3_10_a_fresh_board_has_moves_available(self):
        """AC 3.10 A new game starts with at least one legal move."""
        self.assertTrue(self.board.has_legal_move())


class EndOfGameTest(unittest.TestCase):
    """User story 4: checking the end of game."""

    def test_ac_4_1_one_peg_left_is_outstanding(self):
        """AC 4.1 Finishing with one peg rates Outstanding."""
        board = stranded_board(1)
        self.assertTrue(board.is_over())
        self.assertEqual(board.rating(), "Outstanding")

    def test_ac_4_2_two_pegs_stuck_is_very_good(self):
        """AC 4.2 Two pegs and no moves left rates Very Good."""
        board = stranded_board(2)
        self.assertTrue(board.is_over())
        self.assertEqual(board.rating(), "Very Good")

    def test_ac_4_3_three_pegs_stuck_is_good(self):
        """AC 4.3 Three pegs and no moves left rates Good."""
        board = stranded_board(3)
        self.assertTrue(board.is_over())
        self.assertEqual(board.rating(), "Good")

    def test_ac_4_4_four_or_more_pegs_stuck_is_average(self):
        """AC 4.4 Four or more pegs and no moves left rates Average."""
        self.assertEqual(stranded_board(4).rating(), "Average")
        self.assertEqual(stranded_board(7).rating(), "Average")

    def test_ac_4_5_game_is_not_over_while_moves_remain(self):
        """AC 4.5 A fresh board is not over and has no rating yet."""
        board = EnglishBoard(7)
        self.assertFalse(board.is_over())
        self.assertIsNone(board.rating())

    def test_ac_4_6_no_moves_allowed_after_the_game_ends(self):
        """AC 4.6 Once the game is over, moves are refused."""
        board = stranded_board(2)
        before = [row[:] for row in board.grid]
        self.assertFalse(board.make_move(0, 2, 0, 4))
        self.assertEqual(board.grid, before)

    def test_ac_4_7_end_is_detected_as_soon_as_moves_run_out(self):
        """AC 4.7 The board reports the end without being asked twice."""
        board = stranded_board(5)
        self.assertFalse(board.has_legal_move())
        self.assertTrue(board.is_over())


if __name__ == "__main__":
    unittest.main()
