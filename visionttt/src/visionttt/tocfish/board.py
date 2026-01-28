from typing import List
from enum import Enum

import numpy as np


class BoardState(Enum):
    WIN_NEGATIVE = -1
    NORMAL = 0
    WIN_POSITIVE = 1
    DRAW = 2


class Board:
    def __init__(
        self,
        initial_state: List[List[int]] = [[0, 0, 0], [0, 0, 0], [0, 0, 0]],
    ) -> None:
        self.state = np.asarray(initial_state)

    def possible_moves(self):
        return np.argwhere(self.state == 0)

    def get_game_state(self) -> int:
        winner = self.get_winner()
        if winner != 0:
            return winner  # Maps -1 to WIN_NEGATIVE, 1 to WIN_POSITIVE

        if len(self.possible_moves()) == 0:
            return 2

        return 0

    def get_winner(self) -> int:
        # check rows
        row_sums = np.sum(self.state, axis=1)
        col_sums = np.sum(self.state, axis=0)

        diag_sum = np.trace(self.state)
        anit_diag_sum = np.trace(np.fliplr(self.state))

        all_sums = np.concatenate([row_sums, col_sums, [diag_sum, anit_diag_sum]])

        if 3 in all_sums:
            return 1
        elif -3 in all_sums:
            return -1

        return 0

    def do_move(self, space: np.ndarray, player: int) -> bool:
        coord = tuple(np.asarray(space).flatten())

        if not (
            0 <= coord[0] < self.state.shape[0] and 0 <= coord[1] < self.state.shape[1]
        ):
            return False

        if self.state[coord] != 0:
            return False

        self.state[coord] = player
        return True

    def undo_move(self, space: np.ndarray) -> bool:
        coord = tuple(np.asarray(space).flatten())

        if not (
            0 <= coord[0] < self.state.shape[0] and 0 <= coord[1] < self.state.shape[1]
        ):
            return False

        self.state[coord] = 0
        return True

    def __str__(self) -> str:
        return str(self.state)


if __name__ == "__main__":
    board = Board([[1, 0, 1], [0, 0, 0], [-1, -1, -1]])
    possible_moves = board.possible_moves()
    print(board.get_game_state())
    print(possible_moves[0])
    board.do_move(possible_moves[0], player=1)
    board.undo_move(possible_moves[0])
    print(board)
    print(board.get_winner())
    print(board.get_game_state())
