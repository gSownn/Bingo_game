import pygame
from button import Button
from draw_utils import draw_background, draw_logo, draw_panel, draw_center_text
from settings import WIDTH, TEXT_DARK, TEXT_MUTED


class DifficultyScene:
    def __init__(self, fonts):
        self.font_title = fonts["title"]
        self.font_button = fonts["medium"]
        self.font_small = fonts["small"]
        self.selected = "medium"

        btn_w, btn_h = 360, 64
        x = (WIDTH - btn_w) // 2
        self.easy_button = Button((x, 282, btn_w, btn_h), "Dễ", self.font_button)
        self.medium_button = Button((x, 364, btn_w, btn_h), "Trung bình", self.font_button)
        self.hard_button = Button((x, 446, btn_w, btn_h), "Khó", self.font_button)
        self.card = pygame.Rect((WIDTH - 500) // 2, 190, 500, 360)

    def handle_event(self, event, game_manager):
        if self.easy_button.is_clicked(event):
            self.selected = "easy"
            game_manager.start_new_game("easy")
            return "dice"

        if self.medium_button.is_clicked(event):
            self.selected = "medium"
            game_manager.start_new_game("medium")
            return "dice"

        if self.hard_button.is_clicked(event):
            self.selected = "hard"
            game_manager.start_new_game("hard")
            return "dice"

        return None

    def update(self, dt):
        pass

    def draw(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        draw_background(screen)
        draw_logo(screen, self.font_title, y=34)
        draw_panel(screen, self.card)

        title_rect = pygame.Rect(self.card.x + 30, self.card.y + 28, self.card.width - 60, 48)
        draw_center_text(screen, "Chọn độ khó", self.font_button, TEXT_DARK, title_rect, shadow=False)

        self.easy_button.draw(screen, mouse_pos=mouse_pos, active=self.selected == "easy")
        self.medium_button.draw(screen, mouse_pos=mouse_pos, active=self.selected == "medium")
        self.hard_button.draw(screen, mouse_pos=mouse_pos, active=self.selected == "hard")
