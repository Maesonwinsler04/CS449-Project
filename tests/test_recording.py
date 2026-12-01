"""Unit tests for recording a game and replaying it.

Covers user story 20 (record a game to a text file), story 21 (replay a
game from a text file), story 22 (record and replay a game that uses
randomize) and story 23 (record and replay an automated game).
"""

import os
import random
import shutil
import sys
import tempfile
import unittest

# Let this file find the game code over in src/game.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src", "game"))

from game import AutomatedGame, ManualGame, ReplayGame
from recording import GameRecorder, load_recording, parse_recording


def board_state(game):
    """Return a copy of a game's board, for comparing two games."""
    return [row[:] for row in game.board.grid]


def play_out(game, shuffle_every=0):
    """Play a game to the end with random legal moves.

    Args:
        game (Game): The game to play.
        shuffle_every (int): Shuffle after this many moves, 0 for never.
    """
    moves = 0
    while not game.is_over():
        game.play(*random.choice(game.legal_moves()))
        moves += 1
        if shuffle_every and moves % shuffle_every == 0 and not game.is_over():
            game.randomize()


class RecordingFileTest(unittest.TestCase):
    """User story 20: a game is written to a text file."""

    def setUp(self):
        """Give each test a folder of its own to write into."""
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up the folder."""
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_ac_20_1_a_recording_starts_with_the_game_settings(self):
        """AC 20.1 The file says which board and mode were played."""
        recorder = GameRecorder("Hexagon", 5, "Manual")
        lines = recorder.to_lines()
        self.assertEqual(lines[0], "BOARD Hexagon 5")
        self.assertEqual(lines[1], "MODE Manual")

    def test_ac_20_2_each_move_is_written_as_a_line(self):
        """AC 20.2 Every jump played is one MOVE line in the file."""
        recorder = GameRecorder("English", 7, "Manual")
        recorder.record_move(1, 3, 3, 3)
        recorder.record_move(3, 1, 3, 3)
        lines = recorder.to_lines()
        self.assertEqual(lines[2], "MOVE 1 3 3 3")
        self.assertEqual(lines[3], "MOVE 3 1 3 3")

    def test_ac_20_3_recording_is_off_until_it_is_turned_on(self):
        """AC 20.3 A game is only recorded when the player asks."""
        game = ManualGame("English", 7)
        self.assertFalse(game.is_recording())
        game.start_recording()
        self.assertTrue(game.is_recording())

    def test_ac_20_4_a_game_that_is_not_recording_cannot_be_saved(self):
        """AC 20.4 Saving without recording is refused, not silent."""
        game = ManualGame("English", 7)
        with self.assertRaises(ValueError):
            game.save_recording(os.path.join(self.folder, "nothing.txt"))

    def test_ac_20_5_playing_a_recorded_game_fills_the_file(self):
        """AC 20.5 Moves played in a recorded game reach the file."""
        random.seed(20)
        game = ManualGame("English", 7)
        game.start_recording()
        play_out(game)

        path = os.path.join(self.folder, "game.txt")
        game.save_recording(path)
        self.assertTrue(os.path.exists(path))

        _, _, _, events = load_recording(path)
        self.assertEqual(len(events), game.move_count)

    def test_ac_20_6_a_saved_file_reads_back_the_same(self):
        """AC 20.6 What is written is what is read back."""
        random.seed(21)
        game = ManualGame("Diamond", 9)
        game.start_recording()
        play_out(game)

        path = os.path.join(self.folder, "diamond.txt")
        game.save_recording(path)

        board_type, size, mode, _ = load_recording(path)
        self.assertEqual(board_type, "Diamond")
        self.assertEqual(size, 9)
        self.assertEqual(mode, "Manual")


class BadRecordingTest(unittest.TestCase):
    """User story 21: a file that is not a recording is refused."""

    def test_ac_21_1_an_empty_file_is_refused(self):
        """AC 21.1 A file with no header is refused."""
        with self.assertRaises(ValueError):
            parse_recording([])

    def test_ac_21_2_a_bad_first_line_is_refused(self):
        """AC 21.2 The file has to start with a BOARD line."""
        with self.assertRaises(ValueError):
            parse_recording(["hello there", "MODE Manual"])

    def test_ac_21_3_a_bad_second_line_is_refused(self):
        """AC 21.3 The second line has to be a MODE line."""
        with self.assertRaises(ValueError):
            parse_recording(["BOARD English 7", "nonsense"])

    def test_ac_21_4_an_unknown_event_line_is_refused(self):
        """AC 21.4 Every later line has to be a MOVE or a RANDOM."""
        with self.assertRaises(ValueError):
            parse_recording(["BOARD English 7", "MODE Manual", "JUMP 1 2"])

    def test_ac_21_5_a_short_move_line_is_refused(self):
        """AC 21.5 A MOVE line needs all four numbers."""
        with self.assertRaises(ValueError):
            parse_recording(["BOARD English 7", "MODE Manual", "MOVE 1 3"])


class ReplayManualTest(unittest.TestCase):
    """User story 21: a recorded manual game is replayed."""

    def setUp(self):
        """Record a full manual game with no shuffling."""
        self.folder = tempfile.mkdtemp()
        random.seed(22)
        self.original = ManualGame("English", 7)
        self.original.start_recording()
        play_out(self.original)
        self.path = os.path.join(self.folder, "manual.txt")
        self.original.save_recording(self.path)

    def tearDown(self):
        """Clean up the folder."""
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_ac_21_6_a_replay_starts_from_a_fresh_board(self):
        """AC 21.6 A replay begins at the start, not the end."""
        replay = ReplayGame(self.path)
        self.assertEqual(replay.move_count, 0)
        self.assertEqual(replay.pegs_left(), 32)

    def test_ac_21_7_a_replay_knows_which_mode_was_recorded(self):
        """AC 21.7 The replay reports the mode from the file."""
        replay = ReplayGame(self.path)
        self.assertEqual(replay.recorded_mode_name(), "Manual")
        self.assertEqual(replay.mode_name(), "Replay")

    def test_ac_21_8_a_replay_plays_every_recorded_move(self):
        """AC 21.8 The replay runs the same number of moves."""
        replay = ReplayGame(self.path)
        replay.play_until_over()
        self.assertEqual(replay.move_count, self.original.move_count)

    def test_ac_21_9_a_replay_ends_on_the_same_board(self):
        """AC 21.9 The replay finishes exactly where the game did."""
        replay = ReplayGame(self.path)
        replay.play_until_over()
        self.assertEqual(board_state(replay), board_state(self.original))

    def test_ac_21_10_a_replay_ends_with_the_same_rating(self):
        """AC 21.10 The result of a replay matches the real game."""
        replay = ReplayGame(self.path)
        replay.play_until_over()
        self.assertEqual(replay.pegs_left(), self.original.pegs_left())
        self.assertEqual(replay.rating(), self.original.rating())

    def test_ac_21_11_a_finished_replay_does_nothing_more(self):
        """AC 21.11 Once the recording runs out, the replay stops."""
        replay = ReplayGame(self.path)
        replay.play_until_over()
        self.assertTrue(replay.is_finished())
        self.assertFalse(replay.play_one_move())


class ReplayRandomizedTest(unittest.TestCase):
    """User story 22: a game using randomize is recorded and replayed."""

    def setUp(self):
        """Record a manual game that shuffles every few moves."""
        self.folder = tempfile.mkdtemp()
        random.seed(23)
        self.original = ManualGame("English", 7)
        self.original.start_recording()
        play_out(self.original, shuffle_every=4)
        self.path = os.path.join(self.folder, "shuffled.txt")
        self.original.save_recording(self.path)

    def tearDown(self):
        """Clean up the folder."""
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_ac_22_1_shuffles_are_recorded(self):
        """AC 22.1 Each shuffle shows up in the file."""
        _, _, _, events = load_recording(self.path)
        shuffles = [e for e in events if e[0] == "RANDOM"]
        self.assertGreater(len(shuffles), 0)

    def test_ac_22_2_a_shuffle_records_where_the_pegs_landed(self):
        """AC 22.2 A RANDOM line lists peg positions, not just a flag."""
        _, _, _, events = load_recording(self.path)
        first = next(e for e in events if e[0] == "RANDOM")
        self.assertGreater(len(first[1]), 0)
        for row, col in first[1]:
            self.assertIsInstance(row, int)
            self.assertIsInstance(col, int)

    def test_ac_22_3_a_shuffled_game_replays_to_the_same_board(self):
        """AC 22.3 Replaying reproduces the shuffles exactly."""
        replay = ReplayGame(self.path)
        replay.play_until_over()
        self.assertEqual(board_state(replay), board_state(self.original))

    def test_ac_22_4_a_shuffled_game_replays_to_the_same_rating(self):
        """AC 22.4 The replayed result matches the original."""
        replay = ReplayGame(self.path)
        replay.play_until_over()
        self.assertEqual(replay.rating(), self.original.rating())

    def test_ac_22_5_replaying_twice_gives_the_same_answer(self):
        """AC 22.5 A replay is repeatable, not random."""
        first = ReplayGame(self.path)
        first.play_until_over()
        second = ReplayGame(self.path)
        second.play_until_over()
        self.assertEqual(board_state(first), board_state(second))


class ReplayAutomatedTest(unittest.TestCase):
    """User story 23: an automated game is recorded and replayed."""

    def setUp(self):
        """Record a full automated game."""
        self.folder = tempfile.mkdtemp()
        random.seed(24)
        self.original = AutomatedGame("Hexagon", 5)
        self.original.start_recording()
        self.original.play_until_over()
        self.path = os.path.join(self.folder, "auto.txt")
        self.original.save_recording(self.path)

    def tearDown(self):
        """Clean up the folder."""
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_ac_23_1_an_automated_game_records_its_moves(self):
        """AC 23.1 The computer's moves are written down too."""
        _, _, mode, events = load_recording(self.path)
        self.assertEqual(mode, "Automated")
        self.assertEqual(len(events), self.original.move_count)

    def test_ac_23_2_an_automated_game_replays_to_the_same_board(self):
        """AC 23.2 The replay lands on the same board."""
        replay = ReplayGame(self.path)
        replay.play_until_over()
        self.assertEqual(board_state(replay), board_state(self.original))

    def test_ac_23_3_a_replay_does_not_pick_its_own_moves(self):
        """AC 23.3 A replay follows the file, not a fresh random pick."""
        first = ReplayGame(self.path)
        first.play_until_over()
        second = ReplayGame(self.path)
        second.play_until_over()
        self.assertEqual(board_state(first), board_state(second))

    def test_ac_23_4_every_board_type_records_and_replays(self):
        """AC 23.4 Record and replay work on all three board types."""
        random.seed(25)
        for board_type, size in (("English", 7), ("Hexagon", 5),
                                 ("Diamond", 9)):
            game = AutomatedGame(board_type, size)
            game.start_recording()
            game.play_until_over()
            path = os.path.join(self.folder, board_type + ".txt")
            game.save_recording(path)

            replay = ReplayGame(path)
            replay.play_until_over()
            self.assertEqual(board_state(replay), board_state(game),
                             board_type + " did not replay the same")


if __name__ == "__main__":
    unittest.main()
