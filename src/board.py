BOARD_SIZE = 20
EMPTY = 0
AI = 1
HUMAN = -1


def create_board():
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def print_board(board):
    print("   " + " ".join([f"{i:2}" for i in range(BOARD_SIZE)]))
    for i in range(BOARD_SIZE):
        row = []
        for j in range(BOARD_SIZE):
            if board[i][j] == EMPTY:
                row.append(". ")
            elif board[i][j] == AI:
                row.append("O ")
            else:
                row.append("X ")
        print(f"{i:2} " + "".join(row))


def check_win(board, player):
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == player:

                # ngang
                if j + 4 < BOARD_SIZE and all(board[i][j+k] == player for k in range(5)):
                    return True

                # dọc
                if i + 4 < BOARD_SIZE and all(board[i+k][j] == player for k in range(5)):
                    return True

                # chéo \
                if i + 4 < BOARD_SIZE and j + 4 < BOARD_SIZE and all(board[i+k][j+k] == player for k in range(5)):
                    return True

                # chéo /
                if i - 4 >= 0 and j + 4 < BOARD_SIZE and all(board[i-k][j+k] == player for k in range(5)):
                    return True

    return False


def get_candidate_moves(board):
    moves = []
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == EMPTY:
                # chỉ xét ô có quân kề sát 1 ô
                for dx in [-1, 0, 1]:
                    for dy in [-1, 0, 1]:
                        ni, nj = i + dx, j + dy
                        if 0 <= ni < BOARD_SIZE and 0 <= nj < BOARD_SIZE:
                            if board[ni][nj] != EMPTY:
                                moves.append((i, j))
                                break
                    else:
                        continue
                    break

    if not moves:
        return [(BOARD_SIZE // 2, BOARD_SIZE // 2)]

    return moves