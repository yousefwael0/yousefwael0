"""
Tic Tac Toe Player
"""

import math
import copy

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """
    Returns player who has the next turn on a board.
    """
    x_count, o_count = 0, 0
    for row in board:
        x_count += row.count(X)
        o_count += row.count(O)

    if x_count == o_count:
        return X
    return O


def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    moves = set()
    for i, row in enumerate(board):
        for j, cell in enumerate(row):
            if cell is EMPTY:
                moves.add((i, j))
    return moves


def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """
    # check for the action in all the possible actions and raise an exception if not there
    moves = actions(board)
    if action not in moves:
        raise NameError('Move Invalid!')

    # if action exists copy the board return the copy with the new move
    cpy = copy.deepcopy(board)
    cpy[action[0]][action[1]] = player(board)
    return cpy


def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    # check the rows
    for row in board:
        if row[0] != EMPTY and row[0] == row[1] == row[2]:
            return row[0]

    # check the columns
    for coll in range(3):
        if board[0][coll] != EMPTY and board[0][coll] == board[1][coll] == board[2][coll]:
            return board[0][coll]

        # check the diagonals
    if board[0][0] != EMPTY and board[0][0] == board[1][1] == board[2][2]:
        return board[0][0]
    if board[2][0] != EMPTY and board[2][0] == board[1][1] == board[0][2]:
        return board[2][0]

    # No winner found
    return None


def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    # if there are more moves to be played and there's no winner return false
    if len(actions(board)) > 0 and winner(board) == None:
        return False

    # otherwise return true
    return True


def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    match winner(board):
        case "X":
            return 1
        case "O":
            return -1
        case _:
            return 0


def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """
    if terminal(board):
        return None

    alpha = -math.inf
    beta = math.inf

    if player(board) is X: # MAX Player
        best_score = -math.inf
        best_action = None
        for action in actions(board):
            v = min_value(result(board, action), alpha, beta)
            best_score, best_action = (v, action) if v > best_score else (best_score, best_action)
            alpha = max(alpha, v)
            if alpha >= beta:
                break
        return best_action
    else: # MIN Player
        best_score = math.inf
        best_action = None
        for action in actions(board):
            v = max_value(result(board, action), alpha, beta)
            best_score, best_action = (v, action) if v < best_score else (best_score, best_action)
            beta = min(beta, v)
            if beta <= alpha:
                break
        return best_action


def max_value(board, alpha, beta):
    if terminal(board):
        return utility(board)

    v = -math.inf
    for action in actions(board):
        v = max(v, min_value(result(board, action), alpha, beta))
        alpha = max(alpha, v)
        if alpha >= beta:
            break
    return v


def min_value(board, alpha, beta):
    if terminal(board):
        return utility(board)

    v = math.inf
    for action in actions(board):
        v = min(v, max_value(result(board, action), alpha, beta))
        beta = min(beta, v)
        if beta <= alpha:
            break
    return v
