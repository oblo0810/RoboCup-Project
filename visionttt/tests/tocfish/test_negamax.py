from visionttt.tocfish.solver import Board, TTTSolver


def bench_endgame_board():
    board = Board(initial_state=[[1, 0, 0], [1, 0, 0], [0, -1, -1]])
    solver = TTTSolver(board=board)

    result = solver.best_move(player=1)

    print(result)

    assert result[0] == 1
