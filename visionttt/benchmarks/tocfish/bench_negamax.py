import pytest

from visionttt.tocfish.solver import Board, TTTSolver


def bench_empty_board(benchmark):
    board = Board()
    solver = TTTSolver(board=board)

    result = benchmark(solver.best_move, player=1)

    assert result is not None


def bench_endgame_board(benchmark):
    board = Board(initial_state=[[1, 0, 0], [1, 0, 0], [0, -1, 0]])
    solver = TTTSolver(board=board)

    result = benchmark(solver.best_move, player=1)

    assert result is not None
