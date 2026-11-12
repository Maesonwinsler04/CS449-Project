"""Unit tests for the two game modes.

Covers user story 2 (choose the game mode), story 3 (start a new game
of the chosen size and mode), story 6 (make a move in an automated
game), story 7 (an automated game is over) and story 8 (randomize the
state of the board during a manual game).

Stories 4 and 5, the manual game's moves and ending, are covered in
test_moves.py against the Board those modes share.
"""

import os
import random
import sys
import unittest

# Let this file find board.py and game.py over in src/game.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src", "game"))

from board import EnglishBoard, HexagonBoard
from game import AutomatedGame, Game, ManualGame, create_game


class GameModeTest(unittest.TestCase):
    """User story 2: choosing the game mode."""

    def test_ac_2_1_both_modes_can_be_created(self):
        """AC 2.1 Each mode name builds that kind of game."""
        self.assertIsInstance(create_game("Manual"), ManualGame)
        self.assertIsInstance(create_game("Automated"), AutomatedGame)

    def test_ac_2_2_each_mode_reports_its_own_name(self):
        """AC 2.2 A game can say which mode it is."""
        self.assertEqual(ManualGame().mode_name(), "Manual")
        self.assertEqual(AutomatedGame().mode_name(), "Automated")

    def test_ac_2_3_unknown_mode_is_rejected(self):
        """AC 2.3 An invalid mode name does not build a game."""
        with self.assertRaises(ValueError):
            create_game("Telepathic")

    def test_ac_2_4_both_modes_share_one_base_class(self):
        """AC 2.4 Both modes are Games and share its behaviour."""
        for game in (ManualGame(), AutomatedGame()):
            self.assertIsInstance(game, Game)

    def test_ac_2_5_the_base_class_cannot_be_played_on_its_own(self):
        """AC 2.5 Game has no way of its own to choose a move."""
        with self.assertRaises(NotImplementedError):
            Game().choose_move()


class NewGameTest(unittest.TestCase):
    """User story 3: start a new game of the chosen size and mode."""

    def test_ac_3_1_game_uses_the_chosen_board_type_and_size(self):
        """AC 3.1 The settings picked are the board that gets built."""
        game = create_game("Manual", "Hexagon", 5)
        self.assertIsInstance(game.board, HexagonBoard)
        self.assertEqual(game.board.size, 5)

    def test_ac_3_2_a_new_game_starts_with_no_moves_played(self):
        """AC 3.2 A fresh game has a full board and no moves yet."""
        game = create_game("Manual", "English", 7)
        self.assertEqual(game.move_count, 0)
        self.assertEqual(game.pegs_left(), 32)
        self.assertFalse(game.is_over())

    def test_ac_3_3_every_board_type_works_in_either_mode(self):
        """AC 3.3 Board type and game mode are independent choices."""
        for mode in ("Manual", "Automated"):
            for board_type, size, pegs in (
                    ("English", 7, 32), ("Hexagon", 5, 18), ("Diamond", 9, 40)):
                game = create_game(mode, board_type, size)
                self.assertEqual(game.pegs_left(), pegs)
                self.assertEqual(game.mode_name(), mode)


class ManualModeTest(unittest.TestCase):
    """User stories 4 and 5, seen through the manual game."""

    def setUp(self):
        """Start each test from a fresh manual English game."""
        self.game = ManualGame("English", 7)

    def test_ac_4_11_a_legal_move_is_played(self):
        """AC 4.11 The player's legal move is applied."""
        self.assertTrue(self.game.play(1, 3, 3, 3))
        self.assertEqual(self.game.pegs_left(), 31)
        self.assertEqual(self.game.move_count, 1)

    def test_ac_4_12_an_illegal_move_is_refused(self):
        """AC 4.12 An illegal move changes nothing and is not counted."""
        self.assertFalse(self.game.play(2, 3, 3, 3))
        self.assertEqual(self.game.pegs_left(), 32)
        self.assertEqual(self.game.move_count, 0)

    def test_ac_4_13_nothing_happens_without_a_chosen_move(self):
        """AC 4.13 A manual game waits for the player to pick."""
        self.assertFalse(self.game.play_one_move())
        self.assertEqual(self.game.move_count, 0)

    def test_ac_5_8_a_manual_game_reaches_an_end(self):
        """AC 5.8 Playing legal moves ends the game with a rating."""
        random.seed(1)
        while not self.game.is_over():
            self.game.play(*random.choice(self.game.legal_moves()))
        self.assertTrue(self.game.is_over())
        self.assertIn(self.game.rating(),
                      ("Outstanding", "Very Good", "Good", "Average"))

    def test_ac_5_9_no_moves_are_accepted_after_the_end(self):
        """AC 5.9 Once over, the manual game refuses further moves."""
        random.seed(1)
        while not self.game.is_over():
            self.game.play(*random.choice(self.game.legal_moves()))
        moves_at_end = self.game.move_count
        self.assertFalse(self.game.play(1, 3, 3, 3))
        self.assertEqual(self.game.move_count, moves_at_end)


class AutomatedModeTest(unittest.TestCase):
    """User stories 6 and 7: the automated game."""

    def test_ac_6_1_the_computer_plays_a_move_on_its_own(self):
        """AC 6.1 An automated game moves without the player."""
        game = AutomatedGame("English", 7)
        self.assertTrue(game.play_one_move())
        self.assertEqual(game.pegs_left(), 31)
        self.assertEqual(game.move_count, 1)

    def test_ac_6_2_the_computer_only_plays_legal_moves(self):
        """AC 6.2 Every move the computer picks is a legal one."""
        random.seed(3)
        game = AutomatedGame("English", 7)
        while not game.is_over():
            move = game.choose_move()
            self.assertIn(move, game.legal_moves())
            game.board.make_move(*move)

    def test_ac_6_3_the_computer_does_not_play_a_fixed_sequence(self):
        """AC 6.3 Two automated games do not follow the same path."""
        random.seed(7)
        first = AutomatedGame("English", 7)
        first.play_until_over()
        second = AutomatedGame("English", 7)
        second.play_until_over()
        self.assertNotEqual(
            [row[:] for row in first.board.grid],
            [row[:] for row in second.board.grid],
        )

    def test_ac_6_4_each_automated_move_removes_one_peg(self):
        """AC 6.4 The peg count drops by exactly one per move."""
        random.seed(5)
        game = AutomatedGame("Hexagon", 5)
        before = game.pegs_left()
        game.play_one_move()
        self.assertEqual(game.pegs_left(), before - 1)

    def test_ac_7_1_an_automated_game_plays_to_the_end(self):
        """AC 7.1 The computer plays until no moves remain."""
        random.seed(9)
        game = AutomatedGame("English", 7)
        moves = game.play_until_over()
        self.assertTrue(game.is_over())
        self.assertGreater(moves, 0)

    def test_ac_7_2_moves_played_matches_pegs_removed(self):
        """AC 7.2 Nothing is lost or gained while the computer plays."""
        random.seed(2)
        for board_type, size in (("English", 7), ("Hexagon", 5), ("Diamond", 9)):
            game = AutomatedGame(board_type, size)
            start = game.pegs_left()
            moves = game.play_until_over()
            self.assertEqual(game.pegs_left(), start - moves)

    def test_ac_7_3_a_finished_automated_game_has_a_rating(self):
        """AC 7.3 The automated game is rated the same way."""
        random.seed(4)
        game = AutomatedGame("English", 7)
        game.play_until_over()
        self.assertIn(game.rating(),
                      ("Outstanding", "Very Good", "Good", "Average"))

    def test_ac_7_4_a_finished_game_plays_no_further_moves(self):
        """AC 7.4 play_one_move does nothing once the game is over."""
        random.seed(6)
        game = AutomatedGame("English", 7)
        game.play_until_over()
        self.assertFalse(game.play_one_move())


class RandomizeTest(unittest.TestCase):
    """User story 8: randomize the board during a manual game."""

    def setUp(self):
        """Start a manual game and play a few moves first."""
        random.seed(8)
        self.game = ManualGame("English", 7)
        for _ in range(5):
            self.game.play(*random.choice(self.game.legal_moves()))

    def test_ac_8_1_randomize_keeps_the_peg_count(self):
        """AC 8.1 Shuffling moves pegs, it does not add or remove any."""
        before = self.game.pegs_left()
        self.game.randomize()
        self.assertEqual(self.game.pegs_left(), before)

    def test_ac_8_2_randomize_changes_where_the_pegs_are(self):
        """AC 8.2 The board actually looks different afterwards."""
        before = [row[:] for row in self.game.board.grid]
        self.game.randomize()
        self.assertNotEqual(before, self.game.board.grid)

    def test_ac_8_3_randomize_does_not_change_the_board_shape(self):
        """AC 8.3 Holes stay holes; off-board cells stay off-board."""
        board = self.game.board
        before = [(r, c) for r in range(board.size) for c in range(board.size)
                  if board.get_cell(r, c) == board.OFF_BOARD]
        self.game.randomize()
        after = [(r, c) for r in range(board.size) for c in range(board.size)
                 if board.get_cell(r, c) == board.OFF_BOARD]
        self.assertEqual(before, after)

    def test_ac_8_4_randomize_leaves_a_playable_board(self):
        """AC 8.4 The player can keep going after a shuffle."""
        self.game.randomize()
        self.assertTrue(self.game.board.has_legal_move())

    def test_ac_8_5_play_continues_normally_after_a_shuffle(self):
        """AC 8.5 A shuffled board still plays to a proper end."""
        self.game.randomize()
        while not self.game.is_over():
            self.game.play(*random.choice(self.game.legal_moves()))
        self.assertTrue(self.game.is_over())
        self.assertIsNotNone(self.game.rating())


if __name__ == "__main__":
    unittest.main()
