import pygame

from settings import (
    WIDTH, HEIGHT,
    PLAYER_BOARD_ORIGIN_X, PLAYER_BOARD_ORIGIN_Y,
    AI_BOARD_ORIGIN_X, AI_BOARD_ORIGIN_Y,
    CELL_SIZE, CELL_GAP, BOARD_WIDTH,
    TEXT_DARK, TEXT_MUTED, GOLD,
    BLUE_1, BLUE_2, BLUE_3, GREEN_1, GREEN_2, WHITE,
)
from draw_utils import (
    draw_background,
    draw_logo,
    draw_bingo_cell,
    draw_center_text,
    draw_rounded_gradient_rect,
    draw_panel,
    draw_pretty_tick,
)
from button import Button


class GameScene:
    def __init__(self, fonts):
        self.font_title = fonts["title"]
        self.font_medium = fonts["medium"]
        self.font_small = fonts["small"]
        self.font_tiny = fonts["tiny"]
        self.font_micro = fonts["micro"]
        self.anim_duration = 180

        self.top_bar = pygame.Rect(44, 128, WIDTH - 88, 54)
        self.bottom_panel = pygame.Rect(44, 575, WIDTH - 88, 80)

        self.setting_button = Button((WIDTH - 100, 20, 90, 44), "Tùy chọn", self.font_tiny)
        self.confirm_button = Button(((WIDTH - 250) // 2, 670, 200, 60), "Xác nhận", self.font_medium)

        self.player_label = pygame.Rect(PLAYER_BOARD_ORIGIN_X + 70, 132, BOARD_WIDTH - 140, 40)
        self.ai_label = pygame.Rect(AI_BOARD_ORIGIN_X + 70, 132, BOARD_WIDTH - 140, 40)
        self.history_label = pygame.Rect(72, 612, 220, 26)

        # --- PHẦN THÊM MỚI CHO POPUP TÙY CHỌN ---
        self.show_settings = False
        popup_w, popup_h = 320, 380
        self.popup_rect = pygame.Rect((WIDTH - popup_w) // 2, (HEIGHT - popup_h) // 2, popup_w, popup_h)

        btn_w, btn_h = 240, 56
        cx = self.popup_rect.centerx - btn_w // 2
        sy = self.popup_rect.y + 70
        self.btn_new_game = Button((cx, sy, btn_w, btn_h), "Game mới", self.font_medium)
        self.btn_main_menu = Button((cx, sy + 70, btn_w, btn_h), "Menu", self.font_medium)
        self.btn_quit = Button((cx, sy + 140, btn_w, btn_h), "Thoát game", self.font_medium)
        self.btn_close_settings = Button((cx, sy + 210, btn_w, btn_h), "Đóng", self.font_medium)

    def player_board_cell_rect(self, row, col):
        x = PLAYER_BOARD_ORIGIN_X + col * (CELL_SIZE + CELL_GAP)
        y = PLAYER_BOARD_ORIGIN_Y + row * (CELL_SIZE + CELL_GAP)
        return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

    def ai_board_cell_rect(self, row, col):
        x = AI_BOARD_ORIGIN_X + col * (CELL_SIZE + CELL_GAP)
        y = AI_BOARD_ORIGIN_Y + row * (CELL_SIZE + CELL_GAP)
        return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

    def get_tick_progress(self, start_time):
        if start_time <= 0:
            return 1.0
        elapsed = pygame.time.get_ticks() - start_time
        return min(1.0, elapsed / self.anim_duration)

    def draw_hidden_ai_cell(self, screen, rect, marked=False, tick_progress=1.0, winning=False):
        if marked:
            top_c, bottom_c = GREEN_1, GREEN_2
        else:
            top_c, bottom_c = BLUE_1, BLUE_2

        border_color = (255, 122, 176) if winning else GOLD
        draw_rounded_gradient_rect(
            screen,
            rect,
            top_c,
            bottom_c,
            border_color=border_color,
            radius=12,
            border_width=3,
            shadow_alpha=34,
        )

        if marked:
            draw_pretty_tick(screen, rect.center, progress=tick_progress, winning=winning)
        else:
            hint_surface = self.font_medium.render("?", True, WHITE)
            hint_rect = hint_surface.get_rect(center=(rect.centerx, rect.centery - 2))
            screen.blit(hint_surface, hint_rect)

    def handle_event(self, event, game_manager):
        if game_manager.player_board is None:
            return None

        # --- XỬ LÝ SỰ KIỆN KHI POPUP TÙY CHỌN ĐANG MỞ ---
        if self.show_settings:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.btn_new_game.is_clicked(event):
                    self.show_settings = False
                    game_manager.start_new_game(game_manager.difficulty)
                    return "dice"
                elif self.btn_main_menu.is_clicked(event):
                    self.show_settings = False
                    return "menu"
                elif self.btn_quit.is_clicked(event):
                    pygame.event.post(pygame.event.Event(pygame.QUIT))
                    return None
                elif self.btn_close_settings.is_clicked(event):
                    self.show_settings = False
            return None  # Chặn mọi click khác lan xuống bàn cờ

        # --- XỬ LÝ SỰ KIỆN BÌNH THƯỜNG ---
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.setting_button.is_clicked(event):
                self.show_settings = True
                return None

            if game_manager.current_turn == "player":
                for r in range(5):
                    for c in range(5):
                        rect = self.player_board_cell_rect(r, c)
                        if rect.collidepoint(event.pos):
                            number = game_manager.player_board.numbers[r][c]
                            if number not in game_manager.called_numbers:
                                game_manager.audio.play_sfx("click")
                                game_manager.set_selected_cell(r, c)

                if self.confirm_button.is_clicked(event):
                    result = game_manager.confirm_player_move()
                    if result == "continue":
                        game_manager.ai_wait_until = pygame.time.get_ticks() + 420
                    elif result == "win":
                        return "victory"
        return None

    def update(self, dt, game_manager):
        # Tạm dừng logic AI nếu popup đang mở
        if getattr(self, "show_settings", False):
            return None

        if game_manager.current_turn == "ai":
            now = pygame.time.get_ticks()
            if now >= game_manager.ai_wait_until:
                result = game_manager.do_ai_move()
                if result == "win":
                    return "victory"
        return None

    def draw_board_header(self, screen, rect, title, subtitle):
        draw_rounded_gradient_rect(screen, rect, BLUE_1, BLUE_3, border_color=GOLD, radius=16, border_width=3)
        title_surf = self.font_tiny.render(title, True, WHITE)
        sub_surf = self.font_micro.render(subtitle, True, (222, 228, 255))
        screen.blit(title_surf, title_surf.get_rect(center=(rect.centerx, rect.centery - 8)))
        screen.blit(sub_surf, sub_surf.get_rect(center=(rect.centerx, rect.centery + 10)))

    def draw_history_panel(self, screen, game_manager):
        draw_panel(screen, self.bottom_panel)
        title = self.font_tiny.render("Lịch sử số đã gọi", True, TEXT_DARK)
        subtitle = self.font_micro.render("Các lượt gần nhất áp dụng cho cả hai bảng", True, TEXT_MUTED)
        screen.blit(title, (self.bottom_panel.x + 24, self.bottom_panel.y + 16))
        screen.blit(subtitle, (self.bottom_panel.x + 24, self.bottom_panel.y + 40))

        recent = game_manager.get_recent_history(9)
        if not recent:
            empty = self.font_small.render("Chưa có lượt nào", True, TEXT_MUTED)
            screen.blit(empty, empty.get_rect(center=(self.bottom_panel.centerx, self.bottom_panel.centery + 10)))
            return

        chip_w, chip_h, chip_gap = 70, 38, 12
        total_w = len(recent) * chip_w + max(0, len(recent) - 1) * chip_gap
        start_x = self.bottom_panel.centerx - total_w // 2
        y = self.bottom_panel.y + 27

        for i, n in enumerate(recent):
            chip = pygame.Rect(start_x + i * (chip_w + chip_gap), y, chip_w, chip_h)
            draw_rounded_gradient_rect(screen, chip, (233, 247, 238), (212, 236, 220), border_color=(93, 178, 110),
                                       radius=14, border_width=2, shadow_alpha=24, gloss=False)
            draw_pretty_tick(screen, (chip.x + 18, chip.centery), progress=1.0, winning=False)
            num = self.font_small.render(str(n), True, TEXT_DARK)
            screen.blit(num, num.get_rect(center=(chip.x + 51, chip.centery + 1)))

    def draw_turn_text(self, screen, game_manager):
        message = "Đến lượt bạn chọn số" if game_manager.current_turn == "player" else "Máy đang suy nghĩ..."
        status_rect = pygame.Rect((WIDTH - 320) // 2, 132, 320, 40)
        draw_center_text(screen, message, self.font_tiny, TEXT_DARK, status_rect, shadow=False)

    def draw_difficulty_badge(self, screen, game_manager):
        # Chuyển đổi từ khóa tiếng Anh sang tiếng Việt
        diff_map = {
            "easy": "Dễ",
            "medium": "Trung bình",
            "hard": "Khó"
        }
        diff_text = f"Độ khó: {diff_map.get(game_manager.difficulty, 'Dễ')}"

        # Tạo khung hình chữ nhật ở góc trên bên trái
        badge_rect = pygame.Rect(44, 20, 160, 44)

        # Vẽ khung gradient
        draw_rounded_gradient_rect(
            screen,
            badge_rect,
            BLUE_1,
            BLUE_3,
            border_color=GOLD,
            radius=16,
            border_width=3,
            shadow_alpha=34,
            gloss=False
        )

        # Vẽ chữ vào giữa khung
        draw_center_text(screen, diff_text, self.font_tiny, WHITE, badge_rect, shadow=False)
    def draw_line_counter(self, screen, game_manager):
        p_lines = game_manager.get_player_completed_lines()
        a_lines = game_manager.get_ai_completed_lines()

        left_rect = pygame.Rect(86, 74, 114, 52)
        right_rect = pygame.Rect(WIDTH - 200, 74, 114, 52)

        draw_rounded_gradient_rect(screen, left_rect, BLUE_1, BLUE_3)
        draw_rounded_gradient_rect(screen, right_rect, BLUE_1, BLUE_3)

        draw_center_text(screen, f"{p_lines}/5", self.font_small, WHITE, left_rect)
        draw_center_text(screen, f"{a_lines}/5", self.font_small, WHITE, right_rect)

    def draw_player_board(self, screen, game_manager):
        _, player_lines = game_manager.player_board.count_completed_lines()
        winning_cells = game_manager.player_board.get_cells_from_line_indexes(player_lines)

        for r in range(5):
            for c in range(5):
                rect = self.player_board_cell_rect(r, c)
                number = game_manager.player_board.numbers[r][c]
                marked = game_manager.player_board.marked[r][c]
                selected = (game_manager.selected_cell == (r, c))
                tick_progress = self.get_tick_progress(game_manager.player_mark_times[r][c])

                draw_bingo_cell(
                    screen,
                    rect,
                    number,
                    self.font_small,
                    selected=selected,
                    marked=marked,
                    winning=(r, c) in winning_cells,
                    tick_progress=tick_progress,
                )

    def draw_ai_board(self, screen, game_manager):
        _, ai_lines = game_manager.ai_board.count_completed_lines()
        winning_cells = game_manager.ai_board.get_cells_from_line_indexes(ai_lines)

        for r in range(5):
            for c in range(5):
                rect = self.ai_board_cell_rect(r, c)
                marked = game_manager.ai_board.marked[r][c]
                tick_progress = self.get_tick_progress(game_manager.ai_mark_times[r][c])
                self.draw_hidden_ai_cell(screen, rect, marked=marked, tick_progress=tick_progress,
                                         winning=(r, c) in winning_cells)

    def draw(self, screen, game_manager):
        mouse_pos = pygame.mouse.get_pos()
        draw_background(screen)
        draw_logo(screen, self.font_title, y=24)

        self.draw_difficulty_badge(screen, game_manager)
        self.draw_line_counter(screen, game_manager)

        # Vẽ nút tùy chọn ngoài cùng
        self.setting_button.draw(screen, mouse_pos=mouse_pos)

        self.draw_board_header(screen, self.player_label, "Người chơi 1", "Bảng của bạn")
        self.draw_board_header(screen, self.ai_label, "Người chơi 2", "Bảng của máy")

        self.draw_turn_text(screen, game_manager)
        self.draw_player_board(screen, game_manager)
        self.draw_ai_board(screen, game_manager)
        self.draw_history_panel(screen, game_manager)
        self.confirm_button.draw(screen, mouse_pos=mouse_pos, active=(game_manager.selected_cell is not None))

        # --- VẼ POPUP TÙY CHỌN NẾU ĐANG MỞ ---
        if getattr(self, "show_settings", False):
            # Lớp phủ mờ (overlay)
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            screen.blit(overlay, (0, 0))

            # Nền popup
            draw_panel(screen, self.popup_rect, border_color=GOLD)

            # Tiêu đề
            title_rect = pygame.Rect(self.popup_rect.x, self.popup_rect.y + 15, self.popup_rect.width, 40)
            draw_center_text(screen, "TÙY CHỌN", self.font_medium, TEXT_DARK, title_rect, shadow=False)

            # Vẽ các nút trong popup
            self.btn_new_game.draw(screen, mouse_pos=mouse_pos)
            self.btn_main_menu.draw(screen, mouse_pos=mouse_pos)
            self.btn_quit.draw(screen, mouse_pos=mouse_pos)
            self.btn_close_settings.draw(screen, mouse_pos=mouse_pos)