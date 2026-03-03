import pygame
import sys
import time
from src.ai import best_move, check_winner

# ==================== CÀI ĐẶT ====================
BOARD_SIZE = 20
CELL_SIZE = 32
GRID_WIDTH = BOARD_SIZE * CELL_SIZE
EXTRA_HEIGHT = 140  # chỗ cho nút
WIDTH = GRID_WIDTH
HEIGHT = GRID_WIDTH + EXTRA_HEIGHT

EMPTY = 0
HUMAN = 1   # X - Người chơi
AI = 2      # O - Máy

BG_COLOR = (12, 14, 30)
GRID_COLOR = (40, 60, 100)
HUMAN_COLOR = (255, 70, 100)
AI_COLOR = (80, 220, 255)
TEXT_COLOR = (220, 230, 255)
WIN_HIGHLIGHT = (255, 215, 0)
SHADOW_COLOR = (0, 0, 0, 180)
BUTTON_COLOR = (60, 70, 110)
BUTTON_HOVER = (90, 110, 160)

DIFFICULTY = 3


# ==================== HÀM VẼ LẠI MÀN HÌNH ====================
def redraw_screen(screen, board, win_line, winner, player_turn, font_status, font_title, mouse_pos):
    # Gradient nền
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        color = (int(12 + ratio * 8), int(14 + ratio * 6), int(30 + ratio * 10))
        pygame.draw.line(screen, color, (0, y), (WIDTH, y))

    # Lưới bàn cờ
    for i in range(BOARD_SIZE + 1):
        pygame.draw.line(screen, GRID_COLOR,
                         (i * CELL_SIZE, 0), (i * CELL_SIZE, GRID_WIDTH), 1)
        pygame.draw.line(screen, GRID_COLOR,
                         (0, i * CELL_SIZE), (GRID_WIDTH, i * CELL_SIZE), 1)

    # Quân cờ
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            x_center = c * CELL_SIZE + CELL_SIZE // 2
            y_center = r * CELL_SIZE + CELL_SIZE // 2

            if board[r][c] == HUMAN:
                x_font = pygame.font.SysFont(["segoe ui", "arial", "tahoma"], CELL_SIZE - 4, bold=True)
                x_shadow = x_font.render("X", True, SHADOW_COLOR)
                x_text   = x_font.render("X", True, HUMAN_COLOR)

                screen.blit(x_shadow, (x_center - x_shadow.get_width()//2 + 3,
                                       y_center - x_shadow.get_height()//2 + 3))
                screen.blit(x_text, (x_center - x_text.get_width()//2 - 1,
                                     y_center - x_text.get_height()//2 - 1))
                screen.blit(x_text, (x_center - x_text.get_width()//2 + 1,
                                     y_center - x_text.get_height()//2 + 1))
                screen.blit(x_text, (x_center - x_text.get_width()//2,
                                     y_center - x_text.get_height()//2))

            elif board[r][c] == AI:
                pygame.draw.circle(screen, (40, 100, 140), (x_center, y_center), 17, 0)
                pygame.draw.circle(screen, AI_COLOR, (x_center, y_center), 15, 0)
                pygame.draw.circle(screen, (140, 240, 255), (x_center-4, y_center-4), 8, 3)

    # Highlight thắng
    if win_line:
        for r, c in win_line:
            rect = (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, WIN_HIGHLIGHT, rect, 4)
            glow_rect = (rect[0]-4, rect[1]-4, rect[2]+8, rect[3]+8)

    # Trạng thái
    if winner:
        status_text = f"{winner} thắng!"
    else:
        status_text = "Lượt bạn (X)" if player_turn else "AI đang suy nghĩ..."

    shadow = font_status.render(status_text, True, SHADOW_COLOR)
    screen.blit(shadow, (22, GRID_WIDTH + 22))
    status = font_status.render(status_text, True, TEXT_COLOR)
    screen.blit(status, (20, GRID_WIDTH + 20))

    # Hướng dẫn nhỏ
    small_font = pygame.font.SysFont(["segoe ui", "arial", "tahoma"], 24)
    hint = small_font.render("Nhấn R để chơi lại" if winner else "", True, (160, 180, 220))
    screen.blit(hint, (20, GRID_WIDTH + 55))

    # Nút khi thắng
    restart_rect = None
    change_diff_rect = None
    if winner:
        # Nút Chơi lại
        restart_rect = pygame.Rect(WIDTH//2 - 180, GRID_WIDTH + 80, 160, 50)
        hovered = restart_rect.collidepoint(mouse_pos)
        pygame.draw.rect(screen, BUTTON_HOVER if hovered else BUTTON_COLOR, restart_rect, border_radius=10)
        pygame.draw.rect(screen, TEXT_COLOR, restart_rect, 2, border_radius=10)
        restart_text = small_font.render("Chơi lại", True, TEXT_COLOR)
        screen.blit(restart_text, (restart_rect.centerx - restart_text.get_width()//2,
                                   restart_rect.centery - restart_text.get_height()//2))

        # Nút Chọn độ khó mới
        change_diff_rect = pygame.Rect(WIDTH//2 + 20, GRID_WIDTH + 80, 160, 50)
        hovered = change_diff_rect.collidepoint(mouse_pos)
        pygame.draw.rect(screen, BUTTON_HOVER if hovered else BUTTON_COLOR, change_diff_rect, border_radius=10)
        pygame.draw.rect(screen, TEXT_COLOR, change_diff_rect, 2, border_radius=10)
        change_text = small_font.render("Độ khó mới", True, TEXT_COLOR)
        screen.blit(change_text, (change_diff_rect.centerx - change_text.get_width()//2,
                                  change_diff_rect.centery - change_text.get_height()//2))

    pygame.display.flip()

    return restart_rect, change_diff_rect


# ==================== MÀN HÌNH CHỌN ĐỘ KHÓ ====================
def select_difficulty(screen, font_title, font_option):
    global DIFFICULTY
    selecting = True

    difficulties = [
        {"name": "Dễ",       "desc": "Độ sâu 2",  "value": 2, "color": (100, 220, 120)},
        {"name": "Trung bình", "desc": "Độ sâu 3", "value": 3, "color": (255, 200, 80)},
        {"name": "Khó",      "desc": "Độ sâu 4", "value": 4, "color": (255, 90, 100)},
    ]

    button_width = 380
    button_height = 80
    spacing = 30
    start_y = 180

    buttons = []
    for i, diff in enumerate(difficulties):
        rect = pygame.Rect(
            (WIDTH - button_width) // 2,
            start_y + i * (button_height + spacing),
            button_width,
            button_height
        )
        buttons.append({"rect": rect, "diff": diff})

    clock = pygame.time.Clock()

    while selecting:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    DIFFICULTY = 2
                    selecting = False
                elif event.key == pygame.K_2:
                    DIFFICULTY = 3
                    selecting = False
                elif event.key == pygame.K_3:
                    DIFFICULTY = 4
                    selecting = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for btn in buttons:
                    if btn["rect"].collidepoint(event.pos):
                        DIFFICULTY = btn["diff"]["value"]
                        selecting = False
                        break

        # Vẽ menu
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            color = (int(12 + ratio * 20), int(14 + ratio * 10), int(30 + ratio * 40))
            pygame.draw.line(screen, color, (0, y), (WIDTH, y))

        title = font_title.render("CHỌN ĐỘ KHÓ", True, (220, 240, 255))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 100)))

        for btn in buttons:
            rect = btn["rect"]
            diff = btn["diff"]
            hovered = rect.collidepoint(mouse_pos)
            color = diff["color"] if hovered else (40, 45, 70)
            border = (220, 240, 255) if hovered else (100, 120, 180)

            shadow_rect = rect.inflate(8, 8)
            pygame.draw.rect(screen, (0,0,0,80), shadow_rect, border_radius=16)
            pygame.draw.rect(screen, color, rect, border_radius=16)
            pygame.draw.rect(screen, border, rect, 4, border_radius=16)

            name_surf = font_option.render(diff["name"], True, (255,255,255))
            screen.blit(name_surf, name_surf.get_rect(center=(rect.centerx, rect.centery - 15)))

            desc_surf = font_option.render(diff["desc"], True, (200, 220, 240))
            screen.blit(desc_surf, desc_surf.get_rect(center=(rect.centerx, rect.centery + 15)))

        hint = font_option.render("Nhấn 1-2-3 hoặc click vào lựa chọn", True, (160, 180, 220))
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 50)))

        pygame.display.flip()
        clock.tick(60)


# ==================== HÀM CHƠI GAME ====================
def play_gui():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Caro AI - Modern Edition")

    font_title   = pygame.font.SysFont(["segoe ui", "arial", "tahoma"], 52, bold=True)
    font_option  = pygame.font.SysFont(["segoe ui", "arial", "tahoma"], 36)
    font_status  = pygame.font.SysFont(["segoe ui", "arial", "tahoma"], 36, bold=True)
    font_button  = pygame.font.SysFont(["segoe ui", "arial", "tahoma"], 28)

    # Chọn độ khó lần đầu
    select_difficulty(screen, font_title, font_option)

    # Khởi tạo bàn cờ
    board = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
    player_turn = True
    winner = None
    win_line = None

    # Vẽ lần đầu ngay lập tức
    redraw_screen(screen, board, win_line, winner, player_turn, font_status, font_title, (0, 0))

    clock = pygame.time.Clock()

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        restart_rect, change_diff_rect = redraw_screen(screen, board, win_line, winner, player_turn, font_status, font_title, mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    print("Reset bàn cờ thành công!")
                    board = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
                    player_turn = True
                    winner = None
                    win_line = None
                    redraw_screen(screen, board, win_line, winner, player_turn, font_status, font_title, mouse_pos)
                    pygame.event.pump()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Click bàn cờ (lượt người chơi)
                if player_turn and not winner:
                    mx, my = event.pos
                    if my < GRID_WIDTH:
                        col = mx // CELL_SIZE
                        row = my // CELL_SIZE
                        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE and board[row][col] == EMPTY:
                            board[row][col] = HUMAN
                            win_line = check_winner(board, HUMAN)
                            if win_line:
                                winner = "Người chơi"
                            else:
                                player_turn = False
                            redraw_screen(screen, board, win_line, winner, player_turn, font_status, font_title, mouse_pos)

                # Click nút khi thắng (không bị chặn bởi player_turn)
                if winner:
                    if restart_rect and restart_rect.collidepoint(event.pos):
                        # Chơi lại cùng độ khó
                        board = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
                        player_turn = True
                        winner = None
                        win_line = None
                        print("Chơi lại - giữ độ khó:", DIFFICULTY)
                        redraw_screen(screen, board, win_line, winner, player_turn, font_status, font_title, mouse_pos)

                    elif change_diff_rect and change_diff_rect.collidepoint(event.pos):
                        # Chọn độ khó mới
                        print("Chọn độ khó mới...")
                        select_difficulty(screen, font_title, font_option)
                        board = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
                        player_turn = True
                        winner = None
                        win_line = None
                        redraw_screen(screen, board, win_line, winner, player_turn, font_status, font_title, mouse_pos)

        # AI đi
        if not player_turn and not winner:
            redraw_screen(screen, board, win_line, winner, player_turn, font_status, font_title, mouse_pos)

            start = time.time()
            move = best_move(board, depth=DIFFICULTY)
            ai_time = time.time() - start

            if move and board[move[0]][move[1]] == EMPTY:
                board[move[0]][move[1]] = AI
                win_line = check_winner(board, AI)
                if win_line:
                    winner = "AI"

            player_turn = True
            print(f"AI nghĩ: {ai_time:.2f}s")

            redraw_screen(screen, board, win_line, winner, player_turn, font_status, font_title, mouse_pos)

        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    play_gui()