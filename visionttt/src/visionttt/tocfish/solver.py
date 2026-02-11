from typing import List

from visionttt.tocfish.board import Board


class TTTSolver:
    def __init__(self, board: Board) -> None:
        self.state = board

    def best_move(self, player: int):
        return self.negamax(player=player, alpha=-float("inf"), beta=float("inf"))

    def negamax(self, player: int, alpha: float, beta: float):
        winner = self.state.get_winner()
        if winner != 0:
            return winner * player, None  # Score relative to current player

        possible_moves = self.state.possible_moves()
        if len(possible_moves) == 0:
            return 0, None

        best_score = -float("inf")
        best_move = None

        for move in possible_moves:
            self.state.do_move(move, player)
            # Flip the sign of the result
            score = -self.negamax(-player, -beta, -alpha)[0]
            self.state.undo_move(move)

            if score > best_score:
                best_score = score
                best_move = move

            alpha = max(alpha, score)
            if alpha >= beta:
                break

        return best_score, best_move


def get_move_from_board(board: List[List[int]], player: int = 1):
    board_obj = Board(board)
    solver = TTTSolver(board=board_obj)
    best_move = solver.best_move(player=player)
    if best_move[1] is None:
        return None
    return tuple(map(int, best_move[1]))


def get_game_state_from_board(board: List[List[int]]):
    board_obj = Board(board)
    return board_obj.get_game_state()


if __name__ == "__main__":
    board = Board([[0, 0, 0], [0, 0, 0], [0, 0, 0]])
    solver = TTTSolver(board=board)
    print(solver.best_move(player=1))
    print(get_move_from_board(board=[[0, 0, 0], [0, 0, 0], [0, 0, 0]], player=1))
    print(get_game_state_from_board(board=[[0, 0, 0], [0, 0, 0], [0, 0, 0]]))
