"""Implementation of a Tic-Tac-Toe game for Rhino, using the Minimax Algorithm."""

import random
from itertools import product

import rhinoscriptsyntax as rs

PLAYER_O = "O"
PLAYER_X = "X"
MINIMAX_DEPTH = 10
CELL_SIZE = 10


class TicTacToe:
    def __init__(self):
        self.board = [["-", "-", "-"], ["-", "-", "-"], ["-", "-", "-"]]
        self.player_symbol = PLAYER_O
        self.ai_symbol = PLAYER_X
        self.is_player_move = True
        self.board_location_point = (0, 0, 0)

    def _calculate_grid(
        self, i: int, j: int, size: float = CELL_SIZE
    ) -> tuple[tuple[float, float], tuple[float, float]]:
        x1 = self.board_location_point[0] + i * size
        y1 = self.board_location_point[1] + j * size
        x2 = self.board_location_point[0] + (i + 1) * size
        y2 = self.board_location_point[1] + (j + 1) * size
        return ((x1, y1), (x2, y2))

    def _get_possible_moves(self) -> list[tuple[int, int]]:
        """Generating a list of possible moves"""
        return [
            (i, j)
            for i, j in product(range(3), repeat=2)
            if self.board[i][j] == "-"
        ]

    def is_victory(self):
        """Victory check"""
        # Check rows and columns
        for i in range(3):
            if (
                self.board[i][0] == self.board[i][1] == self.board[i][2] != "-"
            ) or (
                self.board[0][i] == self.board[1][i] == self.board[2][i] != "-"
            ):
                return True
        # Check diagonals
        return (
            self.board[0][0] == self.board[1][1] == self.board[2][2] != "-"
        ) or (self.board[0][2] == self.board[1][1] == self.board[2][0] != "-")

    def is_tie(self):
        """Tie check"""
        return not any("-" in row for row in self.board)

    def next_player(self, previous_player):
        """Switches to the next player"""
        return PLAYER_O if previous_player == PLAYER_X else PLAYER_X

    def enter_move(self):
        """Apply the move"""
        if self.is_player_move:
            i, j = self.player_move()
        else:
            i, j = self.ai_move()
        p1, p2 = self._calculate_grid(i, j)
        point = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, 0)

        symbol = self.player_symbol if self.is_player_move else self.ai_symbol
        self.board[i][j] = symbol
        self.draw_x(point) if symbol == PLAYER_X else self.draw_o(point)

        self.is_player_move = not self.is_player_move

    def create_board(self, size=CELL_SIZE):
        """Drawing a game board"""
        board_location_point = rs.GetPoint("Set board starter point")
        if board_location_point:
            self.board_location_point = board_location_point
        point = self.board_location_point
        rectangles = [
            rs.AddRectangle(
                (point[0], point[1] + size - size * 0.025, 0),
                size * 3,
                size * 0.05,
            ),
            rs.AddRectangle(
                (point[0], point[1] + 2 * size - size * 0.025, 0),
                size * 3,
                size * 0.05,
            ),
            rs.AddRectangle(
                (point[0] + size - size * 0.025, point[1], 0),
                size * 0.05,
                size * 3,
            ),
            rs.AddRectangle(
                (point[0] + 2 * size - size * 0.025, point[1], 0),
                size * 0.05,
                size * 3,
            ),
        ]
        rs.CurveBooleanUnion(rectangles)
        rs.DeleteObjects(rectangles)

    def draw_o(self, point, size=CELL_SIZE):
        """Drawing O"""
        rs.AddCircle(point, size * (0.7 / 2))
        rs.AddCircle(point, size * (0.7 / 2 - 0.05))

    def draw_x(self, point, size=CELL_SIZE):
        """Drawing X"""
        x = point[0] - size * 0.025
        y = point[1] - (size * 0.75) / 2
        r = rs.AddRectangle((x, y, 0), size * 0.05, size * 0.75)
        rectangles = [
            rs.RotateObject(r, point, 45, copy=True),
            rs.RotateObject(r, point, -45, copy=True),
        ]
        rs.DeleteObject(r)
        rs.CurveBooleanUnion(rectangles)
        rs.DeleteObjects(rectangles)

    def get_player_symbol(self):
        """Character selection for the player"""
        if (
            rs.ListBox(
                [PLAYER_O, PLAYER_X],
                message="Choose your symbol",
                default=PLAYER_O,
            )
            == PLAYER_O
        ):
            self.player_symbol, self.ai_symbol = (PLAYER_O, PLAYER_X)
        else:
            self.player_symbol, self.ai_symbol = (PLAYER_X, PLAYER_O)

    def player_move(self):
        """Player move"""
        while True:
            point = rs.GetPoint(f"{self.player_symbol} turn")
            p_x, p_y, _ = point
            for i, j in self._get_possible_moves():
                g = self._calculate_grid(i, j)
                if g[0][0] <= p_x <= g[1][0] and g[0][1] <= p_y <= g[1][1]:
                    return (i, j)

    def ai_move(self):
        """Best move for AI"""
        best_score = -1000
        best_move = None
        for i, j in self._get_possible_moves():
            self.board[i][j] = self.ai_symbol
            score = self.minimax(self.ai_symbol)
            self.board[i][j] = "-"
            if score > best_score:
                best_score = score
                best_move = (i, j)
        return best_move

    def minimax(self, player, depth=0, maximizing=False):
        """Minimax Algorithm"""
        if self.is_victory():
            if maximizing:
                return -10
            else:
                return 10
        elif self.is_tie():
            return 0
        if depth == MINIMAX_DEPTH:
            return 0
        best_score = -1000 if maximizing else 1000
        for i, j in self._get_possible_moves():
            self.board[i][j] = self.next_player(player)
            score = self.minimax(
                self.next_player(player), depth + 1, not maximizing
            )
            self.board[i][j] = "-"
            best_score = (
                max(best_score, score) if maximizing else min(best_score, score)
            )
        return best_score

    def start(self):
        """Starts the game"""
        self.create_board()
        self.get_player_symbol()

        # Who will start the game?
        self.is_player_move = random.randint(0, 1)

        # Game loop
        while True:
            self.enter_move()
            if self.is_victory():
                message = f"{self.player_symbol if not self.is_player_move else self.ai_symbol} wins!"
                rs.MessageBox(message, buttons=0, title="Tic Tac Toe")
                return
            elif self.is_tie():
                rs.MessageBox("Tie!", buttons=0, title="Tic Tac Toe")
                return


if __name__ == "__main__":
    tic_tac_toe = TicTacToe()
    tic_tac_toe.start()
