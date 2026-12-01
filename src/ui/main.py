"""Peg Solitaire game window.

Grown from the Sprint 0 GUI demo. This file only draws the board and
turns clicks into moves. Every rule lives in board.py and game.py, so
none of the game logic is in here.
"""

import os
import sys

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

# Let this file find board.py and game.py over in src/game.
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src", "game"))

from board import HexagonBoard
from game import ReplayGame, create_game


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

    AUTO_DELAY_MS = 500     # pause between the computer's moves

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

        # Qt groups radio buttons by parent widget, so without this the
        # board type buttons and the game mode buttons below would all
        # share one group and switch each other off.
        self.type_group = QButtonGroup(self)
        self.type_group.addButton(self.english_mode_radio)
        self.type_group.addButton(self.hexagonal_mode_radio)
        self.type_group.addButton(self.diamond_mode_radio)

        type_row = QHBoxLayout()
        type_row.addWidget(QLabel("Board type:"))
        type_row.addWidget(self.english_mode_radio)
        type_row.addWidget(self.hexagonal_mode_radio)
        type_row.addWidget(self.diamond_mode_radio)
        type_row.addStretch()
        main_layout.addLayout(type_row)

        # radio buttons for the game mode
        self.manual_game_radio = QRadioButton("Manual")
        self.automated_game_radio = QRadioButton("Automated")
        self.manual_game_radio.setChecked(True)  # default selection

        self.mode_group = QButtonGroup(self)
        self.mode_group.addButton(self.manual_game_radio)
        self.mode_group.addButton(self.automated_game_radio)

        mode_row = QHBoxLayout()
        mode_row.addWidget(QLabel("Game mode:"))
        mode_row.addWidget(self.manual_game_radio)
        mode_row.addWidget(self.automated_game_radio)
        mode_row.addStretch()
        main_layout.addLayout(mode_row)

        # board size and the buttons.
        # Only odd sizes: an even grid has no single middle cell.
        self.size_spin = QSpinBox()
        self.size_spin.setRange(5, 11)
        self.size_spin.setSingleStep(2)
        self.size_spin.setValue(7)

        self.record_game_checkbox = QCheckBox("Record game")

        self.new_game_button = QPushButton("New Game")
        self.new_game_button.clicked.connect(self.start_new_game)

        self.randomize_button = QPushButton("Randomize")
        self.randomize_button.clicked.connect(self.randomize_board)

        self.save_button = QPushButton("Save Recording")
        self.save_button.clicked.connect(self.save_recording)

        self.replay_button = QPushButton("Replay")
        self.replay_button.clicked.connect(self.start_replay)

        size_row = QHBoxLayout()
        size_row.addWidget(QLabel("Board size:"))
        size_row.addWidget(self.size_spin)
        size_row.addWidget(self.record_game_checkbox)
        size_row.addWidget(self.new_game_button)
        size_row.addWidget(self.randomize_button)
        size_row.addWidget(self.save_button)
        size_row.addWidget(self.replay_button)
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

        # the timer that plays the computer's moves one at a time
        self.auto_timer = QTimer(self)
        self.auto_timer.setInterval(self.AUTO_DELAY_MS)
        self.auto_timer.timeout.connect(self.play_automated_move)

        self.game = None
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

    def selected_game_mode(self):
        """Return the game mode the radio buttons are showing.

        Returns:
            str: "Manual" or "Automated".
        """
        if self.automated_game_radio.isChecked():
            return "Automated"
        return "Manual"

    def start_new_game(self):
        """Build a fresh game from the current settings."""
        self.auto_timer.stop()

        size = self.size_spin.value()
        if size % 2 == 0:
            # The spinner steps by two, but a typed-in value can still
            # be even. Nudge it to the next odd size rather than crash.
            size += 1
            self.size_spin.setValue(size)

        self.game = create_game(
            self.selected_game_mode(), self.selected_board_type(), size
        )
        if self.record_game_checkbox.isChecked():
            self.game.start_recording()

        self.board_widget.show_board(self.game.board)
        self.update_status()
        self.adjustSize()

        # An automated game plays itself, so start the timer off.
        if self.selected_game_mode() == "Automated":
            self.auto_timer.start()

    def play_automated_move(self):
        """Play one step, then stop at the end of the game or replay."""
        self.game.play_one_move()
        self.board_widget.update()
        self.update_status()

        if isinstance(self.game, ReplayGame):
            if self.game.is_finished():
                self.auto_timer.stop()
        elif self.game.is_over():
            self.auto_timer.stop()

    def save_recording(self):
        """Write the current game's recording out to a text file."""
        if not self.game.is_recording():
            QMessageBox.information(
                self, "Nothing recorded",
                "Tick Record game before pressing New Game, then play.",
            )
            return

        path, _ = QFileDialog.getSaveFileName(
            self, "Save recording", "game_recording.txt", "Text files (*.txt)"
        )
        if not path:
            return

        self.game.save_recording(path)
        self.status_label.setText("Recording saved to " + path)

    def start_replay(self):
        """Load a recording and play it back on screen."""
        self.auto_timer.stop()

        path, _ = QFileDialog.getOpenFileName(
            self, "Open recording", "", "Text files (*.txt)"
        )
        if not path:
            return

        try:
            self.game = ReplayGame(path)
        except (OSError, ValueError) as problem:
            QMessageBox.warning(
                self, "Could not replay that file", str(problem)
            )
            return

        self.board_widget.show_board(self.game.board)
        self.update_status()
        self.adjustSize()
        self.auto_timer.start()

    def randomize_board(self):
        """Shuffle the pegs on the board into random holes."""
        self.game.randomize()
        self.board_widget.selected = None
        self.board_widget.update()
        self.update_status()

    def cell_clicked(self, row, col):
        """Handle a click: pick up a peg, then pick where it lands.

        Clicks are ignored in an automated game, because the computer
        is choosing the moves there.

        Args:
            row (int): Row of the hole that was clicked.
            col (int): Column of the hole that was clicked.
        """
        if self.game.mode_name() != "Manual" or self.game.is_over():
            return
        if self.auto_timer.isActive():
            return

        board = self.game.board
        selected = self.board_widget.selected

        if selected is None:
            # First click picks up a peg.
            if board.get_cell(row, col) == board.PEG:
                self.board_widget.selected = (row, col)
        elif selected == (row, col):
            # Clicking the same peg twice puts it back down.
            self.board_widget.selected = None
        else:
            # Second click is where the peg should land.
            moved = self.game.play(selected[0], selected[1], row, col)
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
        self.status_label.setText(self.game.status_text())


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SolitaireWindow()
    window.show()
    sys.exit(app.exec())
