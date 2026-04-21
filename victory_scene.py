import pygame

from settings import WIDTH, HEIGHT, CELL_SIZE, CELL_GAP, BOARD_WIDTH, GOLD, TEXT_DARK, TEXT_MUTED
from draw_utils import (
    draw_background,
    draw_logo,
    draw_bingo_cell,
    draw_center_text,
    draw_rounded_gradient_rect,
    draw_panel,
    draw_symbol_text,
)
from button import Button


class VictoryScene:
    def __init__(self, fonts):
        self.font_title = fonts["title"]
        self.font_medium = fonts["medium"]
        self.font_small = fonts["small"]
        self.font_tiny = fonts["tiny"]

        btn_w, btn_h = 220, 62
        gap = 24
        total_w = btn_w * 2 + gap
        start_x = (WIDTH - total_w) // 2
        y = 652
        self.play_again_button = Button((start_x, y, btn_w, btn_h), "Chơi lại", self.font_medium)
        self.menu_button = Button((start_x + btn_w + gap, y, btn_w, btn_h), "Menu", self.font_medium)

        self.win_board_origin_x = (WIDTH - BOARD_WIDTH) // 2
        self.win_board_origin_y = 238
        self.banner = pygame.Rect((WIDTH - 540) // 2, 132, 540, 72)
        self.card = pygame.Rect((WIDTH - 520) // 2, 216, 520, 402)

    def board_cell_rect(self, row, col):
        x = self.win_board_origin_x + col * (CELL_SIZE + CELL_GAP)
        y = self.win_board_origin_y + row * (CELL_SIZE + CELL_GAP)
        return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

    def handle_event(self, event, game_manager):
        if self.play_again_button.is_clicked(event):
            game_manager.start_new_game(game_manager.difficulty)
            return "dice"

        if self.menu_button.is_clicked(event):
            return "menu"

        return None

    def update(self, dt):
        pass

    def draw(self, screen, game_manager):
        mouse_pos = pygame.mouse.get_pos()
        draw_background(screen)
        draw_logo(screen, self.font_title, y=24)
        draw_panel(screen, self.card, border_color=GOLD)

        draw_rounded_gradient_rect(
            screen,
            self.banner,
            (55, 102, 224),
            (24, 50, 140),
            border_color=GOLD,
            radius=18,
            border_width=3
        )
        draw_center_text(screen, game_manager.winner_text, self.font_medium, (255, 224, 102), self.banner)
        draw_symbol_text(screen, "🏆", (self.banner.right - 34, self.banner.centery - 1), size=36, color=(255, 224, 102))

        subtitle = self.font_tiny.render("Bảng chiến thắng", True, TEXT_MUTED)
        screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 222)))

        board = game_manager.winning_board_snapshot
        winning_cells = game_manager.winning_line_cells

        if board is not None:
            for r in range(5):
                for c in range(5):
                    rect = self.board_cell_rect(r, c)
                    number = board.numbers[r][c]
                    marked = board.marked[r][c]
                    winning = (r, c) in winning_cells

                    draw_bingo_cell(
                        screen,
                        rect,
                        number,
                        self.font_small,
                        selected=False,
                        marked=marked,
                        winning=winning,
                        tick_progress=1.0
                    )

        self.play_again_button.draw(screen, mouse_pos=mouse_pos, active=True)
        self.menu_button.draw(screen, mouse_pos=mouse_pos)
