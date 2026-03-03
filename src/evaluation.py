from src.board import BOARD_SIZE, AI, HUMAN


def evaluate(board):
    return score_player(board, AI) - score_player(board, HUMAN)


def score_player(board, player):
    score = 0

    directions = [
        (0, 1),   # ngang
        (1, 0),   # dọc
        (1, 1),   # chéo \
        (-1, 1)   # chéo /
    ]

    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == player:
                for dx, dy in directions:
                    score += evaluate_direction(board, i, j, dx, dy, player)

    return score


def evaluate_direction(board, x, y, dx, dy, player):
    count = 0
    open_ends = 0

    BOARD_SIZE = len(board)

    # đếm quân liên tiếp
    i, j = x, y
    while 0 <= i < BOARD_SIZE and 0 <= j < BOARD_SIZE and board[i][j] == player:
        count += 1
        i += dx
        j += dy

    # kiểm tra đầu 1
    if 0 <= i < BOARD_SIZE and 0 <= j < BOARD_SIZE and board[i][j] == 0:
        open_ends += 1

    # kiểm tra đầu ngược lại
    i, j = x - dx, y - dy
    if 0 <= i < BOARD_SIZE and 0 <= j < BOARD_SIZE and board[i][j] == 0:
        open_ends += 1

    # tính điểm
    if count >= 5:
        return 100000
    if count == 4:
        if open_ends == 2:
            return 10000
        elif open_ends == 1:
            return 5000
    if count == 3:
        if open_ends == 2:
            return 1000
        elif open_ends == 1:
            return 200
    if count == 2:
        if open_ends == 2:
            return 100
        elif open_ends == 1:
            return 20

    return 0