"""Game modes for Peg Solitaire.

Game is the base class. It holds a board and does everything the two
modes share: counting moves, applying a move, randomising the board,
and reporting the result.

ManualGame and AutomatedGame each override one thing, choose_move,
because the only real difference between the two modes is who decides
which move to play next.

No GUI code belongs in this file.
"""

import random

from board import create_board


class Game:
    """A game of Peg Solitaire being played on a board."""

    def __init__(self, board_type="English", size=7):
        """Start a game on a new board.

        Args:
            board_type (str): "English", "Hexagon" or "Diamond".
            size (int): An odd board size of at least 5.
        """
        self.board = create_board(board_type, size)
        self.move_count = 0

    # --- what the two modes have in common ---

    def mode_name(self):
        """Subclasses say which mode they are.

        Returns:
            str: "Manual" or "Automated".
        """
        raise NotImplementedError

    def choose_move(self):
        """Subclasses say which move to play next.

        Returns:
            tuple: (from_row, from_col, to_row, to_col), or None when
            there is no move to play.
        """
        raise NotImplementedError

    def play_one_move(self):
        """Play whatever move this mode chooses next.

        This is the same for both modes. Only choose_move differs.

        Returns:
            bool: True if a move was played, False otherwise.
        """
        if self.is_over():
            return False

        move = self.choose_move()
        if move is None:
            return False

        if not self.board.make_move(*move):
            return False

        self.move_count += 1
        return True

    def legal_moves(self):
        """Return every move that could be played right now.

        Returns:
            list: (from_row, from_col, to_row, to_col) tuples.
        """
        return self.board.legal_moves()

    def pegs_left(self):
        """Return how many pegs are still on the board."""
        return self.board.count_pegs()

    def is_over(self):
        """Return True if this game has finished."""
        return self.board.is_over()

    def rating(self):
        """Return the result word, or None while the game is going."""
        return self.board.rating()

    def randomize(self, attempts=20):
        """Scatter the pegs now on the board into random holes.

        The number of pegs does not change, only where they sit. The
        board is reshuffled a few times if needed so the player is not
        left with no legal move straight away.

        Args:
            attempts (int): How many shuffles to try before settling.
        """
        holes = self.board.holes()
        peg_count = self.board.count_pegs()

        for _ in range(attempts):
            for row, col in holes:
                self.board.set_cell(row, col, self.board.HOLE)
            for row, col in random.sample(holes, peg_count):
                self.board.set_cell(row, col, self.board.PEG)
            if self.board.has_legal_move():
                break

    def status_text(self):
        """Return a line the GUI can show without knowing the rules.

        Returns:
            str: The peg count, or the result once the game is over.
        """
        pegs = self.pegs_left()
        if self.is_over():
            word = "peg" if pegs == 1 else "pegs"
            return "Game over. %d %s left. %s!" % (pegs, word, self.rating())
        return "%s game. Pegs left: %d" % (self.mode_name(), pegs)


class ManualGame(Game):
    """A game where the player picks every move."""

    def __init__(self, board_type="English", size=7):
        """Start a manual game with no move picked yet."""
        super().__init__(board_type, size)
        self.chosen_move = None

    def mode_name(self):
        """Return the name of this mode."""
        return "Manual"

    def choose_move(self):
        """Return the move the player picked, then forget it.

        Returns:
            tuple: The player's move, or None if they have not picked.
        """
        move = self.chosen_move
        self.chosen_move = None
        return move

    def play(self, from_row, from_col, to_row, to_col):
        """Try to play the move the player picked.

        Args:
            from_row (int): Row of the peg being moved.
            from_col (int): Column of the peg being moved.
            to_row (int): Row the peg should land on.
            to_col (int): Column the peg should land on.

        Returns:
            bool: True if the move was legal and happened.
        """
        self.chosen_move = (from_row, from_col, to_row, to_col)
        return self.play_one_move()


class AutomatedGame(Game):
    """A game where the computer picks a random legal move."""

    def mode_name(self):
        """Return the name of this mode."""
        return "Automated"

    def choose_move(self):
        """Pick one of the legal moves at random.

        The move is chosen from the moves that are actually legal right
        now, so the computer never plays a fixed sequence.

        Returns:
            tuple: A legal move, or None when the board is stuck.
        """
        moves = self.legal_moves()
        if not moves:
            return None
        return random.choice(moves)

    def play_until_over(self, move_limit=1000):
        """Keep playing until the game ends.

        Args:
            move_limit (int): A safety stop so this cannot loop forever.

        Returns:
            int: How many moves were played.
        """
        played = 0
        while played < move_limit and self.play_one_move():
            played += 1
        return played


GAME_MODES = ("Manual", "Automated")


def create_game(mode, board_type="English", size=7):
    """Make a game of the named mode.

    Args:
        mode (str): "Manual" or "Automated".
        board_type (str): "English", "Hexagon" or "Diamond".
        size (int): An odd board size of at least 5.

    Returns:
        Game: A new ManualGame or AutomatedGame.

    Raises:
        ValueError: If the mode is not one of the two names.
    """
    if mode == "Manual":
        return ManualGame(board_type, size)
    if mode == "Automated":
        return AutomatedGame(board_type, size)
    raise ValueError("Unknown game mode: " + str(mode))
