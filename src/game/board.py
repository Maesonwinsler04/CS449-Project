"""Peg solitaire board representations.

This module provides a Board base class and one subclass per board
type. Board holds everything that is the same for every board. Each
subclass decides which cells are playable and where the center is.

No GUI code belongs in this file.
"""


# Which ways a peg may jump, as (row step, col step).
STRAIGHT = [(-1, 0), (1, 0), (0, -1), (0, 1)]
DIAGONAL = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
HEX_SIDES = [(0, 1), (0, -1), (1, 0), (-1, 0), (-1, 1), (1, -1)]


class Board:
    """Base class for a peg solitaire board.

    Cells on the board can be one of the constants ``PEG``, ``HOLE``,
    or ``OFF_BOARD``. Subclasses must implement ``is_playable`` and
    ``center`` to describe their shape, and may override ``directions``
    if their pegs jump a different way.

    Attributes:
        PEG (str): Constant representing a peg.
        HOLE (str): Constant representing an empty hole.
        OFF_BOARD (str): Constant representing off-board cells.
        size (int): Board size, passed in when the board is created.
        grid (list): A size x size list of lists holding cell values.
    """

    PEG = "peg"
    HOLE = "hole"
    OFF_BOARD = "off_board"

    def __init__(self, size):
        """Initialize a new board.

        The grid is a list of lists, ``size`` x ``size``. Every playable
        cell starts as ``PEG`` except the center cell, which starts as
        ``HOLE``. Cells that are not part of this board's shape are
        marked ``OFF_BOARD``.

        Args:
            size (int): How many rows and columns the grid has. Must be
                an odd number of at least 5, because an even grid has no
                single middle cell to leave empty.

        Raises:
            ValueError: If the size is even or smaller than 5.
        """
        if size < 5 or size % 2 == 0:
            raise ValueError(
                "Board size must be an odd number of at least 5, got "
                + str(size)
            )

        self.size = size
        self.grid = []
        for row in range(self.size):
            current_row = []
            for col in range(self.size):
                if not self.is_playable(row, col):
                    current_row.append(self.OFF_BOARD)
                elif (row, col) == self.center():
                    current_row.append(self.HOLE)
                else:
                    current_row.append(self.PEG)
            self.grid.append(current_row)

    def is_playable(self, row, col):
        """Return True if this cell is a real hole on the board.

        Subclasses must override this. It is called while the grid is
        being built, so it may only use ``self.size``.

        Args:
            row (int): Row index of the cell.
            col (int): Column index of the cell.

        Returns:
            bool: True if the cell is part of this board's shape.
        """
        raise NotImplementedError

    def center(self):
        """Return the cell that starts out empty.

        Subclasses must override this.

        Returns:
            tuple: The (row, col) of the center hole.
        """
        raise NotImplementedError

    def directions(self):
        """Return the ways a peg may jump on this board.

        Straight and diagonal is the normal case, so most board types
        inherit this. A board whose pegs jump differently overrides it.

        Returns:
            list: (row step, col step) pairs, one per allowed direction.
        """
        return STRAIGHT + DIAGONAL

    def get_cell(self, row, col):
        """Return the value of a cell.

        Coordinates outside the grid are treated as off-board rather
        than raising an error, so callers can safely probe cells beyond
        the board's edges.

        Args:
            row (int): Row index of the cell.
            col (int): Column index of the cell.

        Returns:
            str: One of ``PEG``, ``HOLE``, or ``OFF_BOARD``. Returns
            ``OFF_BOARD`` when ``row`` or ``col`` is out of range.
        """
        if row < 0 or row >= self.size or col < 0 or col >= self.size:
            return self.OFF_BOARD
        return self.grid[row][col]

    def set_cell(self, row, col, value):
        """Put a peg or a hole in a cell.

        This is the only way code outside the board should change what
        is in a cell, so the board can check the change first.

        Args:
            row (int): Row index of the cell.
            col (int): Column index of the cell.
            value (str): Either ``PEG`` or ``HOLE``.

        Raises:
            ValueError: If the value is not a peg or a hole, or the
                cell is not a playable hole on this board.
        """
        if value not in (self.PEG, self.HOLE):
            raise ValueError(
                "A cell can only hold a peg or a hole, got " + str(value)
            )
        if self.get_cell(row, col) == self.OFF_BOARD:
            raise ValueError(
                "(%d, %d) is not a hole on this board" % (row, col)
            )
        self.grid[row][col] = value

    def holes(self):
        """Return every playable hole on this board.

        Returns:
            list: (row, col) pairs for every cell that is part of the
            board's shape, whether it holds a peg or not.
        """
        cells = []
        for row in range(self.size):
            for col in range(self.size):
                if self.get_cell(row, col) != self.OFF_BOARD:
                    cells.append((row, col))
        return cells

    def is_legal_move(self, from_row, from_col, to_row, to_col):
        """Return True if this jump is allowed.

        Args:
            from_row (int): Row of the peg being moved.
            from_col (int): Column of the peg being moved.
            to_row (int): Row the peg should land on.
            to_col (int): Column the peg should land on.

        Returns:
            bool: True when all four rules of a jump are satisfied.
        """
        # There has to be a peg to move.
        if self.get_cell(from_row, from_col) != self.PEG:
            return False

        # The target has to be an empty hole.
        if self.get_cell(to_row, to_col) != self.HOLE:
            return False

        # There has to be a peg in the middle to jump over.
        middle_row = (from_row + to_row) // 2
        middle_col = (from_col + to_col) // 2
        if self.get_cell(middle_row, middle_col) != self.PEG:
            return False

        # The target has to be two steps away in one of our directions.
        row_distance = to_row - from_row
        col_distance = to_col - from_col
        for row_step, col_step in self.directions():
            if row_distance == 2 * row_step and col_distance == 2 * col_step:
                return True
        return False

    def make_move(self, from_row, from_col, to_row, to_col):
        """Apply a jump to the board.

        An illegal move leaves the board untouched.

        Args:
            from_row (int): Row of the peg being moved.
            from_col (int): Column of the peg being moved.
            to_row (int): Row the peg should land on.
            to_col (int): Column the peg should land on.

        Returns:
            bool: True if the move happened, False if it was illegal.
        """
        if not self.is_legal_move(from_row, from_col, to_row, to_col):
            return False

        middle_row = (from_row + to_row) // 2
        middle_col = (from_col + to_col) // 2

        self.grid[from_row][from_col] = self.HOLE
        self.grid[middle_row][middle_col] = self.HOLE
        self.grid[to_row][to_col] = self.PEG
        return True

    def legal_moves(self):
        """Return every move that could be made right now.

        Returns:
            list: (from_row, from_col, to_row, to_col) tuples, one per
            legal move. Empty when the board is stuck.
        """
        moves = []
        for row in range(self.size):
            for col in range(self.size):
                for row_step, col_step in self.directions():
                    to_row = row + 2 * row_step
                    to_col = col + 2 * col_step
                    if self.is_legal_move(row, col, to_row, to_col):
                        moves.append((row, col, to_row, to_col))
        return moves

    def has_legal_move(self):
        """Return True if any legal move is left on the board.

        Returns:
            bool: True as soon as one legal move is found.
        """
        for row in range(self.size):
            for col in range(self.size):
                for row_step, col_step in self.directions():
                    to_row = row + 2 * row_step
                    to_col = col + 2 * col_step
                    if self.is_legal_move(row, col, to_row, to_col):
                        return True
        return False

    def is_over(self):
        """Return True if the game has finished.

        Play ends when one peg is left, or when no legal move remains.

        Returns:
            bool: True when the game is over.
        """
        if self.count_pegs() <= 1:
            return True
        return not self.has_legal_move()

    def rating(self):
        """Return the result word for a finished game.

        Returns:
            str: Outstanding, Very Good, Good or Average. Returns None
            while the game is still going.
        """
        if not self.is_over():
            return None

        pegs = self.count_pegs()
        if pegs == 1:
            return "Outstanding"
        if pegs == 2:
            return "Very Good"
        if pegs == 3:
            return "Good"
        return "Average"

    def count_pegs(self):
        """Count pegs currently on the board.

        Returns:
            int: Number of cells equal to ``PEG``.
        """
        count = 0
        for row in self.grid:
            for cell in row:
                if cell == self.PEG:
                    count += 1
        return count


class EnglishBoard(Board):
    """The classic cross-shaped board.

    A square grid with a square block cut out of each corner. Size 7
    cuts 2x2 corners, which gives the familiar 33-hole cross.
    """

    def is_playable(self, row, col):
        """Return True unless the cell falls in a cut corner.

        Args:
            row (int): Row index of the cell.
            col (int): Column index of the cell.

        Returns:
            bool: False for the four cut corner blocks, True otherwise.
        """
        cut = self.size // 3
        row_in_corner = row < cut or row >= self.size - cut
        col_in_corner = col < cut or col >= self.size - cut
        return not (row_in_corner and col_in_corner)

    def center(self):
        """Return the middle cell of the grid.

        Returns:
            tuple: The (row, col) of the center hole.
        """
        return (self.size // 2, self.size // 2)


class DiamondBoard(Board):
    """A diamond-shaped board.

    Playable cells are the ones within a straight line distance of the
    center, counting only up, down, left and right moves. Size 9 gives
    the standard 41-hole diamond.
    """

    def is_playable(self, row, col):
        """Return True if the cell is inside the diamond.

        Args:
            row (int): Row index of the cell.
            col (int): Column index of the cell.

        Returns:
            bool: True when the cell is within reach of the center.
        """
        mid = self.size // 2
        return abs(row - mid) + abs(col - mid) <= mid

    def center(self):
        """Return the middle cell of the grid.

        Returns:
            tuple: The (row, col) of the center hole.
        """
        return (self.size // 2, self.size // 2)


class HexagonBoard(Board):
    """A hexagon shaped board.

    The hexagon is stored slanted in the square grid: each row sits one
    step further left than the row above it. Drawn with that shift, the
    cells form a hexagon. Size 5 gives the standard 19-hole board.
    """

    def directions(self):
        """A hexagon's six sides are its neighbours.

        Returns:
            list: The six (row step, col step) pairs around a hexagon.
        """
        return HEX_SIDES

    def is_playable(self, row, col):
        """Return True if the cell is inside the hexagon.

        Args:
            row (int): Row index of the cell.
            col (int): Column index of the cell.

        Returns:
            bool: True when the cell is within the hexagon.
        """
        mid = self.size // 2
        return abs((row - mid) + (col - mid)) <= mid

    def center(self):
        """Return the middle cell of the grid.

        Returns:
            tuple: The (row, col) of the center hole.
        """
        return (self.size // 2, self.size // 2)


def create_board(board_type, size):
    """Make a board of the named type.

    Args:
        board_type (str): "English", "Hexagon" or "Diamond".
        size (int): How many rows and columns the grid has.

    Returns:
        Board: A new board of that type.

    Raises:
        ValueError: If the board type is not one of the three names.
    """
    if board_type == "English":
        return EnglishBoard(size)
    if board_type == "Hexagon":
        return HexagonBoard(size)
    if board_type == "Diamond":
        return DiamondBoard(size)
    raise ValueError("Unknown board type: " + str(board_type))
