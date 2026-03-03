import time
from src.board import create_board, print_board, EMPTY, HUMAN, AI, check_win
from src.ai import find_best_move


def play_game():
    board = create_board()

    while True:
        print_board(board)

        x = int(input("Nhập dòng: "))
        y = int(input("Nhập cột: "))

        if board[x][y] != EMPTY:
            print("Ô đã có quân!")
            continue

        board[x][y] = HUMAN

        if check_win(board, HUMAN):
            print_board(board)
            print("Bạn thắng!")
            break

        print("AI đang suy nghĩ...")
        start = time.time()

        move = find_best_move(board, depth=3)

        end = time.time()

        board[move[0]][move[1]] = AI
        print(f"AI đánh tại {move}, thời gian: {end-start:.2f}s")

        if check_win(board, AI):
            print_board(board)
            print("AI thắng!")
            break