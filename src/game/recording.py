"""Saving a game to a text file and loading it back.

A recording is a plain text file. The first two lines say what kind of
game it was, then one line per thing that happened, in order:

    BOARD English 7
    MODE Manual
    MOVE 1 3 3 3
    RANDOM 0,2 0,3 1,2 2,4 3,3
    MOVE 2 2 2 4

A MOVE line holds the two cells of a jump: where the peg started and
where it landed.

A RANDOM line holds where every peg ended up after a shuffle, not the
fact that a shuffle happened. Shuffling picks new positions at random,
so running it again during a replay would give a different board and
every move after it would stop being legal. Writing down the result
instead means a replay always comes out the same.

No GUI code belongs in this file.
"""


MOVE = "MOVE"
RANDOM = "RANDOM"


class GameRecorder:
    """Collects what happens in a game so it can be saved to a file."""

    def __init__(self, board_type, size, mode):
        """Start a recording of a new game.

        Args:
            board_type (str): "English", "Hexagon" or "Diamond".
            size (int): The board size.
            mode (str): "Manual" or "Automated".
        """
        self.board_type = board_type
        self.size = size
        self.mode = mode
        self.events = []

    def record_move(self, from_row, from_col, to_row, to_col):
        """Write down a jump that was played.

        Args:
            from_row (int): Row the peg started on.
            from_col (int): Column the peg started on.
            to_row (int): Row the peg landed on.
            to_col (int): Column the peg landed on.
        """
        self.events.append((MOVE, (from_row, from_col, to_row, to_col)))

    def record_randomize(self, board):
        """Write down where the pegs ended up after a shuffle.

        Args:
            board (Board): The board as it looks after shuffling.
        """
        pegs = [(r, c) for (r, c) in board.holes()
                if board.get_cell(r, c) == board.PEG]
        self.events.append((RANDOM, pegs))

    def move_count(self):
        """Return how many moves have been recorded."""
        return sum(1 for kind, _ in self.events if kind == MOVE)

    def to_lines(self):
        """Return the recording as a list of text lines.

        Returns:
            list: One string per line of the file.
        """
        lines = [
            "BOARD %s %d" % (self.board_type, self.size),
            "MODE %s" % self.mode,
        ]
        for kind, value in self.events:
            if kind == MOVE:
                lines.append("MOVE %d %d %d %d" % value)
            else:
                pegs = " ".join("%d,%d" % (r, c) for (r, c) in value)
                lines.append("RANDOM " + pegs)
        return lines

    def save(self, path):
        """Write the recording out to a text file.

        Args:
            path (str): Where to save the file.
        """
        with open(path, "w") as out:
            out.write("\n".join(self.to_lines()) + "\n")


def parse_recording(lines):
    """Turn recorded lines back into a game setup and a list of events.

    Args:
        lines (list): The lines of a recording file.

    Returns:
        tuple: (board_type, size, mode, events), where each event is
        ("MOVE", (from_row, from_col, to_row, to_col)) or
        ("RANDOM", [(row, col), ...]).

    Raises:
        ValueError: If the file does not start with a BOARD line and a
            MODE line, or if a later line is not understood.
    """
    cleaned = [line.strip() for line in lines if line.strip()]

    if len(cleaned) < 2:
        raise ValueError("A recording needs a BOARD line and a MODE line")

    board_parts = cleaned[0].split()
    if len(board_parts) != 3 or board_parts[0] != "BOARD":
        raise ValueError("First line should look like 'BOARD English 7', "
                         "got '%s'" % cleaned[0])
    board_type = board_parts[1]
    try:
        size = int(board_parts[2])
    except ValueError:
        raise ValueError("Board size should be a number, got '%s'"
                         % board_parts[2])

    mode_parts = cleaned[1].split()
    if len(mode_parts) != 2 or mode_parts[0] != "MODE":
        raise ValueError("Second line should look like 'MODE Manual', "
                         "got '%s'" % cleaned[1])
    mode = mode_parts[1]

    events = []
    for line in cleaned[2:]:
        parts = line.split()
        if parts[0] == MOVE:
            if len(parts) != 5:
                raise ValueError("A MOVE line needs four numbers, got '%s'"
                                 % line)
            events.append((MOVE, tuple(int(n) for n in parts[1:])))
        elif parts[0] == RANDOM:
            pegs = []
            for pair in parts[1:]:
                row, _, col = pair.partition(",")
                pegs.append((int(row), int(col)))
            events.append((RANDOM, pegs))
        else:
            raise ValueError("Line should start with MOVE or RANDOM, "
                             "got '%s'" % line)

    return board_type, size, mode, events


def load_recording(path):
    """Read a recording file from disk.

    Args:
        path (str): The file to read.

    Returns:
        tuple: (board_type, size, mode, events), as parse_recording
        returns them.
    """
    with open(path) as source:
        return parse_recording(source.readlines())
