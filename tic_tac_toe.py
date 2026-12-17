"""Implementation of a Tic-Tac-Toe game for Rhino, using the Minimax Algorithm."""
#! python3

import random
from itertools import product

import rhinoscriptsyntax as rs

PLAYER_O = "O"
PLAYER_X = "X"


class TicTacToe:
    def __init__(
        self,
        cell_size: int = 10,
        minimax_depth: int = 10,
        board_location_point: tuple[float, float, float] = (0, 0, 0),
    ) -> None:
        """Tic-Tac-Toe game.

        Args:
            cell_size: Cell size.
            minimax_depth: Depth of minimax algorithm.
            board_location_point: Board location point.
        """
        # Config
        self._cell_size = cell_size
        self._minimax_depth = minimax_depth
        self._board_location_point = board_location_point

        self._board = [["-", "-", "-"], ["-", "-", "-"], ["-", "-", "-"]]
        self._player_symbol = PLAYER_O
        self._npc_symbol = PLAYER_X
        self._is_player_turn = True
        self._turn_number = 0

    def _calculate_cell_bounds(
        self, i: int, j: int
    ) -> tuple[tuple[float, float], tuple[float, float]]:
        """Calculate the cell bounds based on the coordinates.

        Args:
            i: 'x' coordinate
            j: 'y' coordinate

        Returns:
            Cell bounds.
        """
        x1 = self._board_location_point[0] + i * self._cell_size
        y1 = self._board_location_point[1] + j * self._cell_size
        x2 = self._board_location_point[0] + (i + 1) * self._cell_size
        y2 = self._board_location_point[1] + (j + 1) * self._cell_size
        return ((x1, y1), (x2, y2))

    def _get_possible_moves(self) -> list[tuple[int, int]]:
        """Generates a list of possible moves.

        Returns:
            List of coordinates for possible moves.
        """
        return [
            (i, j)
            for i, j in product(range(3), repeat=2)
            if self._board[i][j] == "-"
        ]

    def _is_victory(self) -> bool:
        """Victory check.

        Returns:
            True if someone won the game.
        """
        # Check rows and columns
        for i in range(3):
            if (
                self._board[i][0]
                == self._board[i][1]
                == self._board[i][2]
                != "-"
            ) or (
                self._board[0][i]
                == self._board[1][i]
                == self._board[2][i]
                != "-"
            ):
                return True
        # Check diagonals
        return (
            self._board[0][0] == self._board[1][1] == self._board[2][2] != "-"
        ) or (
            self._board[0][2] == self._board[1][1] == self._board[2][0] != "-"
        )

    def _is_tie(self) -> bool:
        """Tie check.

        Returns:
            True if tie.
        """
        return not any("-" in row for row in self._board)

    def _next_player(self, current_player: str) -> str:
        """Returns the next player.

        Args:
            current_player: Current player.

        Returns:
            Next player.
        """
        return PLAYER_O if current_player == PLAYER_X else PLAYER_X

    def _draw_board(self) -> None:
        """Drawing a game board"""
        board_location_point = rs.GetPoint("Set board starter point")
        if board_location_point:
            self._board_location_point = board_location_point
        point = self._board_location_point
        size = self._cell_size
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

    def _draw_o(self, point: tuple[float, float, float]) -> None:
        """Drawing a circle on the board.

        Args:
            point: Center point.
        """
        rs.AddCircle(point, self._cell_size * (0.7 / 2))
        rs.AddCircle(point, self._cell_size * (0.7 / 2 - 0.05))

    def _draw_x(self, point: tuple[float, float, float]) -> None:
        """Drawing a cross on the board.

        Args:
            point: Center point.
        """
        x = point[0] - self._cell_size * 0.025
        y = point[1] - (self._cell_size * 0.75) / 2
        r = rs.AddRectangle(
            (x, y, 0), self._cell_size * 0.05, self._cell_size * 0.75
        )
        rectangles = [
            rs.RotateObject(r, point, 45, copy=True),
            rs.RotateObject(r, point, -45, copy=True),
        ]
        rs.DeleteObject(r)
        rs.CurveBooleanUnion(rectangles)
        rs.DeleteObjects(rectangles)

    def _select_player_symbol(self) -> None:
        """Character selection for the player"""
        if (
            rs.ListBox(
                [PLAYER_O, PLAYER_X],
                message="Choose your symbol",
                default=PLAYER_O,
            )
            == PLAYER_O
        ):
            self._player_symbol, self._npc_symbol = (PLAYER_O, PLAYER_X)
        else:
            self._player_symbol, self._npc_symbol = (PLAYER_X, PLAYER_O)

    def _player_turn(self) -> tuple[int, int]:
        """Player turn.

        Returns:
            Coordinates on the board.
        """
        while True:
            point = rs.GetPoint(f"{self._player_symbol} turn")
            point_x, point_y, _ = point
            for i, j in self._get_possible_moves():
                p1, p2 = self._calculate_cell_bounds(i, j)
                if p1[0] <= point_x <= p2[0] and p1[1] <= point_y <= p2[1]:
                    return (i, j)

    def _npc_turn(self) -> tuple[int, int]:
        """Best turn for the NPC.

        Returns:
            Coordinates on the board.
        """
        best_score = -1000
        best_turn = None
        for i, j in self._get_possible_moves():
            self._board[i][j] = self._npc_symbol
            score = self._minimax(self._npc_symbol)
            self._board[i][j] = "-"
            if score > best_score:
                best_score = score
                best_turn = (i, j)
        return best_turn  # type: ignore

    def _minimax(
        self, player: str, depth: int = 0, maximizing: bool = False
    ) -> int:
        """Minimax Algorithm.

        Args:
            player: Player for whom the score will be calculated.
            depth: Depth of the algorithm.
            maximizing: Maximize the score if True; minimize it if False.

        Returns:
            Score for turn.
        """
        if self._is_victory():
            return -10 if maximizing else 10
        elif self._is_tie() or depth == self._minimax_depth:
            return 0
        best_score = -1000 if maximizing else 1000
        for i, j in self._get_possible_moves():
            self._board[i][j] = self._next_player(player)
            score = self._minimax(
                self._next_player(player), depth + 1, not maximizing
            )
            self._board[i][j] = "-"
            best_score = (
                max(best_score, score) if maximizing else min(best_score, score)
            )
        return best_score

    def _turn(self) -> None:
        """Players turn."""
        if self._is_player_turn:
            i, j = self._player_turn()
        else:
            if self._turn_number:
                i, j = self._npc_turn()  # type: ignore
            else:
                i, j = random.randint(0, 2), random.randint(0, 2)
        symbol = (
            self._player_symbol if self._is_player_turn else self._npc_symbol
        )
        self._board[i][j] = symbol

        # Draw symbol (in Rhino)
        p1, p2 = self._calculate_cell_bounds(i, j)
        point = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, 0)
        self._draw_x(point) if symbol == PLAYER_X else self._draw_o(point)

        self._is_player_turn = not self._is_player_turn

    def start(self) -> None:
        """Starts the game."""
        self._draw_board()
        self._select_player_symbol()

        # Who will start the game?
        self._is_player_turn = random.randint(0, 1)

        # Game loop
        while True:
            self._turn()
            if self._is_victory():
                message = f"{self._player_symbol if not self._is_player_turn else self._npc_symbol} wins!"
                rs.MessageBox(message, buttons=0, title="Tic Tac Toe")
                return
            elif self._is_tie():
                rs.MessageBox("Tie!", buttons=0, title="Tic Tac Toe")
                return
            self._turn_number += 1


if __name__ == "__main__":
    tic_tac_toe = TicTacToe()
    tic_tac_toe.start()
