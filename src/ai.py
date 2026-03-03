import math
import time

BOARD_SIZE = 20
EMPTY = 0
HUMAN = 1
AI = 2

# Tăng nhẹ radius ở đầu game để AI chơi chủ động hơn
SEARCH_RADIUS = 2
MAX_CANDIDATES = 50  # giới hạn số nước đi xem xét mỗi lượt để tránh chậm

# ==================== KIỂM TRA THẮNG ====================
def check_winner(board, player):
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]  # ngang, dọc, chéo chính, chéo phụ

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] != player:
                continue

            for dr, dc in directions:
                count = 1
                positions = [(r, c)]

                # Đi theo hướng dương
                for k in range(1, 5):
                    nr, nc = r + k * dr, c + k * dc
                    if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and board[nr][nc] == player:
                        count += 1
                        positions.append((nr, nc))
                    else:
                        break

                # Đi theo hướng âm (nếu cần để đủ 5)
                if count < 5:
                    for k in range(1, 5 - count + 1):
                        nr, nc = r - k * dr, c - k * dc
                        if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and board[nr][nc] == player:
                            count += 1
                            positions.insert(0, (nr, nc))
                        else:
                            break

                if count >= 5:
                    return positions[:5]  # trả về đúng 5 ô thắng

    return None


# ==================== CANDIDATE MOVES + ORDERING ====================
def get_candidate_moves(board):
    moves = set()
    has_piece = False

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] != EMPTY:
                has_piece = True
                for dr in range(-SEARCH_RADIUS - 1, SEARCH_RADIUS + 2):
                    for dc in range(-SEARCH_RADIUS - 1, SEARCH_RADIUS + 2):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and board[nr][nc] == EMPTY:
                            moves.add((nr, nc))

    if not has_piece:
        return [(BOARD_SIZE // 2, BOARD_SIZE // 2)]

    # Giới hạn số lượng để tăng tốc
    if len(moves) > MAX_CANDIDATES * 2:
        # Ưu tiên nước gần trung tâm nếu bàn cờ còn trống nhiều
        center_r, center_c = BOARD_SIZE // 2, BOARD_SIZE // 2
        moves = sorted(moves, key=lambda m: (abs(m[0] - center_r) + abs(m[1] - center_c)))[:MAX_CANDIDATES]
    else:
        moves = list(moves)

    return moves


def score_move(board, r, c, player):
    """Điểm sơ bộ nếu đặt quân tại (r,c) - dùng để sắp xếp"""
    board[r][c] = player
    score = evaluate_board(board)
    board[r][c] = EMPTY
    return score


def get_ordered_moves(board, maximizing=True):
    moves = get_candidate_moves(board)
    player = AI if maximizing else HUMAN

    # Sắp xếp theo điểm (cao nhất trước nếu maximizing)
    scored = [(score_move(board, r, c, player), r, c) for r, c in moves]
    scored.sort(reverse=maximizing)  # True → giảm dần, False → tăng dần
    return [(r, c) for _, r, c in scored]


# ==================== HEURISTIC MẠNH HƠN ====================
def evaluate_pattern(count, open_ends):
    if count >= 5:
        return 1000000 if open_ends > 0 else 0
    if count == 4:
        if open_ends == 2: return 80000
        if open_ends == 1: return 15000
        return 200
    if count == 3:
        if open_ends == 2: return 8000
        if open_ends == 1: return 1500
        return 100
    if count == 2:
        if open_ends == 2: return 400
        if open_ends == 1: return 80
        return 10
    if count == 1:
        return 15 if open_ends == 2 else 3
    return 0


def evaluate_board(board):
    score = 0
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == EMPTY:
                continue

            player = board[r][c]
            mult = 1 if player == AI else -1

            for dr, dc in directions:
                count = 1
                open_ends = 0

                # Hướng dương
                blocked_fwd = False
                for k in range(1, 6):
                    nr, nc = r + k * dr, c + k * dc
                    if not (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE):
                        blocked_fwd = True
                        break
                    if board[nr][nc] == player:
                        count += 1
                    elif board[nr][nc] == EMPTY:
                        open_ends += 1
                        break
                    else:
                        blocked_fwd = True
                        break

                # Hướng âm
                blocked_bwd = False
                for k in range(1, 6):
                    nr, nc = r - k * dr, c - k * dc
                    if not (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE):
                        blocked_bwd = True
                        break
                    if board[nr][nc] == player:
                        count += 1
                    elif board[nr][nc] == EMPTY:
                        open_ends += 1
                        break
                    else:
                        blocked_bwd = True
                        break

                if count >= 5:
                    return mult * 1000000

                # Nếu cả hai đầu bị chặn và <5 → không đáng kể
                if blocked_fwd and blocked_bwd and count < 5:
                    continue

                value = evaluate_pattern(count, open_ends)
                score += mult * value

    # Bonus nhẹ cho trung tâm nếu bàn còn trống nhiều
    empty_count = sum(row.count(EMPTY) for row in board)
    if empty_count > BOARD_SIZE**2 * 0.6:
        if board[10][10] == AI:
            score += 50
        elif board[10][10] == HUMAN:
            score -= 50

    return score


# ==================== MINIMAX + ALPHA-BETA ====================
def minimax(board, depth, alpha, beta, maximizing):
    if win := check_winner(board, AI):
        return 2000000 + depth * 10   # thắng nhanh hơn càng tốt
    if win := check_winner(board, HUMAN):
        return -2000000 - depth * 10

    if depth == 0:
        return evaluate_board(board)

    moves = get_ordered_moves(board, maximizing)

    if maximizing:
        max_eval = -math.inf
        for r, c in moves:
            board[r][c] = AI
            eval = minimax(board, depth - 1, alpha, beta, False)
            board[r][c] = EMPTY
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = math.inf
        for r, c in moves:
            board[r][c] = HUMAN
            eval = minimax(board, depth - 1, alpha, beta, True)
            board[r][c] = EMPTY
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break
        return min_eval


# ==================== TÌM NƯỚC ĐI TỐT NHẤT ====================
def best_move(board, depth=3, time_limit=4.0):
    best_move = None
    best_score = -math.inf
    start_time = time.time()

    moves = get_ordered_moves(board, maximizing=True)

    for current_depth in range(1, depth + 1):
        if time.time() - start_time > time_limit:
            print(f"Đạt giới hạn thời gian {time_limit}s tại depth {current_depth-1}")
            break

        temp_best = None
        temp_score = -math.inf

        for r, c in moves:
            if time.time() - start_time > time_limit:
                break

            board[r][c] = AI
            score = minimax(board, current_depth - 1, -math.inf, math.inf, False)
            board[r][c] = EMPTY

            if score > temp_score:
                temp_score = score
                temp_best = (r, c)

        if temp_best is not None:
            best_move = temp_best
            best_score = temp_score
            print(f"Depth {current_depth}: best move {best_move}, score {best_score:.0f}, time elapsed {time.time()-start_time:.2f}s")

    return best_move