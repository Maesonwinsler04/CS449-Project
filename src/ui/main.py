"""Peg Solitaire game window.

Grown from the Sprint 0 GUI demo. This file only draws the board and
turns clicks into moves. Every is in board.py, so none of the
game logic is in here.
"""

import os
import sys

from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

# Let this file find board.py over in src/game.
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src", "game"))

from board import HexagonBoard, create_board


class BoardWidget(QWidget):
    """Draws the board and turns a click into a (row, col)."""

    CELL = 44       # pixels from the middle of one hole to the next
    RADIUS = 16     # radius of a drawn peg or hole

    def __init__(self, click_handler):
        """Set up an empty board area.

        Args:
            click_handler: Function called with (row, col) on a click.
        """
        super().__init__()
        self.board = None
        self.selected = None
        self.click_handler = click_handler

    def show_board(self, board):
        """Point this widget at a board and redraw it.

        Args:
            board (Board): The board to draw.
        """
        self.board = board
        self.selected = None

        width = (board.size + 1) * self.CELL
        if isinstance(board, HexagonBoard):
            width += board.size * self.CELL // 2
        self.setMinimumSize(width, (board.size + 1) * self.CELL)
        self.update()

    def cell_position(self, row, col):
        """Return the screen (x, y) of the middle of a hole.

        Args:
            row (int): Row index of the cell.
            col (int): Column index of the cell.

        Returns:
            tuple: The (x, y) pixel position of the cell's middle.
        """
        x = col * self.CELL + self.CELL
        y = row * self.CELL + self.CELL
        if isinstance(self.board, HexagonBoard):
            # The hexagon is stored slanted, so shift each row across
            # to straighten it back into a hexagon on screen.
            x += row * self.CELL // 2
        return x, y

    def paintEvent(self, event):
        """Draw every hole. Qt calls this whenever the widget redraws."""
        if self.board is None:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor(90, 90, 90), 1))

        for row in range(self.board.size):
            for col in range(self.board.size):
                cell = self.board.get_cell(row, col)
                if cell == self.board.OFF_BOARD:
                    continue

                if (row, col) == self.selected:
                    painter.setBrush(QColor(240, 170, 40))
                elif cell == self.board.PEG:
                    painter.setBrush(QColor(60, 110, 200))
                else:
                    painter.setBrush(QColor(230, 230, 230))

                x, y = self.cell_position(row, col)
                painter.drawEllipse(
                    x - self.RADIUS, y - self.RADIUS,
                    self.RADIUS * 2, self.RADIUS * 2,
                )

    def mousePressEvent(self, event):
        """Work out which hole was clicked and pass it to the window."""
        if self.board is None:
            return

        click_x = event.position().x()
        click_y = event.position().y()

        for row in range(self.board.size):
            for col in range(self.board.size):
                if self.board.get_cell(row, col) == self.board.OFF_BOARD:
                    continue
                x, y = self.cell_position(row, col)
                if (abs(click_x - x) <= self.RADIUS
                        and abs(click_y - y) <= self.RADIUS):
                    self.click_handler(row, col)
                    return


class SolitaireWindow(QWidget):
    """Main window for the solitaire game."""

    def __init__(self):
        """Build the window and start a game."""
        super().__init__()
        self.setWindowTitle("Peg Solitaire - CS 449")

        main_layout = QVBoxLayout()

        # the text
        main_layout.addWidget(QLabel("Welcome to Peg Solitaire!"))

        # a line
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        main_layout.addWidget(line)

        # more text
        main_layout.addWidget(QLabel("Select your options below:"))

        # radio buttons for the board type
        self.english_mode_radio = QRadioButton("English")
        self.hexagonal_mode_radio = QRadioButton("Hexagon")
        self.diamond_mode_radio = QRadioButton("Diamond")
        self.english_mode_radio.setChecked(True)  # default selection

        type_row = QHBoxLayout()
        type_row.addWidget(self.english_mode_radio)
        type_row.addWidget(self.hexagonal_mode_radio)
        type_row.addWidget(self.diamond_mode_radio)
        type_row.addStretch()
        main_layout.addLayout(type_row)

        # board size and the button that starts a game.
        # Only odd sizes: an even grid has no single middle cell.
        self.size_spin = QSpinBox()
        self.size_spin.setRange(5, 11)
        self.size_spin.setSingleStep(2)
        self.size_spin.setValue(7)

        self.new_game_button = QPushButton("New Game")
        self.new_game_button.clicked.connect(self.start_new_game)

        size_row = QHBoxLayout()
        size_row.addWidget(QLabel("Board size:"))
        size_row.addWidget(self.size_spin)
        size_row.addWidget(self.new_game_button)
        size_row.addStretch()
        main_layout.addLayout(size_row)

        # another line
        line2 = QFrame()
        line2.setFrameShape(QFrame.Shape.HLine)
        main_layout.addWidget(line2)

        # the board itself
        self.board_widget = BoardWidget(self.cell_clicked)
        main_layout.addWidget(self.board_widget)

        # the line that reports how the game is going
        self.status_label = QLabel("")
        main_layout.addWidget(self.status_label)

        self.setLayout(main_layout)

        self.board = None
        self.start_new_game()

    def selected_board_type(self):
        """Return the board type name the radio buttons are showing.

        Returns:
            str: "English", "Hexagon" or "Diamond".
        """
        if self.hexagonal_mode_radio.isChecked():
            return "Hexagon"
        if self.diamond_mode_radio.isChecked():
            return "Diamond"
        return "English"

    def start_new_game(self):
        """Build a fresh board from the current settings."""
        size = self.size_spin.value()
        if size % 2 == 0:
            # The spinner steps by two, but a typed-in value can still
            # be even. Nudge it to the next odd size rather than crash.
            size += 1
            self.size_spin.setValue(size)

        self.board = create_board(self.selected_board_type(), size)
        self.board_widget.show_board(self.board)
        self.update_status()
        self.adjustSize()

    def cell_clicked(self, row, col):
        """Handle a click: pick up a peg, then pick where it lands.

        Args:
            row (int): Row of the hole that was clicked.
            col (int): Column of the hole that was clicked.
        """
        if self.board.is_over():
            return

        selected = self.board_widget.selected

        if selected is None:
            # First click picks up a peg.
            if self.board.get_cell(row, col) == self.board.PEG:
                self.board_widget.selected = (row, col)
        elif selected == (row, col):
            # Clicking the same peg twice puts it back down.
            self.board_widget.selected = None
        else:
            # Second click is where the peg should land.
            moved = self.board.make_move(
                selected[0], selected[1], row, col
            )
            if moved:
                self.board_widget.selected = None
            else:
                self.status_label.setText("That move is not allowed.")
                self.board_widget.update()
                return

        self.board_widget.update()
        self.update_status()

    def update_status(self):
        """Show the peg count, or the result once the game ends."""
        pegs = self.board.count_pegs()
        if self.board.is_over():
            word = "peg" if pegs == 1 else "pegs"
            self.status_label.setText(
                "Game over. %d %s left. %s!" % (pegs, word, self.board.rating())
            )
        else:
            self.status_label.setText("Pegs left: %d" % pegs)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SolitaireWindow()
    window.show()
    sys.exit(app.exec())
