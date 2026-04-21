import pygame
from button import Button
from draw_utils import draw_background, draw_logo, draw_panel, draw_center_text
from settings import WIDTH, TEXT_DARK, TEXT_MUTED, WHITE


class MenuScene:
    def __init__(self, fonts):
        self.font_title = fonts["title"]
        self.font_button = fonts["medium"]
        self.font_small = fonts["small"]

        btn_w, btn_h = 320, 68
        x = (WIDTH - btn_w) // 2
        self.play_button = Button((x, 320, btn_w, btn_h), "Chơi", self.font_button)
        self.setting_button = Button((x, 406, btn_w, btn_h), "Tùy chỉnh", self.font_button)
        self.card = pygame.Rect((WIDTH - 460) // 2, 206, 460, 340)

    def handle_event(self, event):
        if self.play_button.is_clicked(event):
            return "difficulty"
        if self.setting_button.is_clicked(event):
            return "menu"
        return None

    def update(self, dt):
        pass

    def draw(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        draw_background(screen)
        draw_logo(screen, self.font_title, y=34)
        draw_panel(screen, self.card)

        subtitle_rect = pygame.Rect(self.card.x + 36, self.card.y + 36, self.card.width - 72, 72)
        draw_center_text(screen, "Sẵn sàng cho một ván Bingo rực rỡ?", self.font_small, TEXT_DARK, subtitle_rect, shadow=False)

        

        self.play_button.draw(screen, mouse_pos=mouse_pos, active=True)
        self.setting_button.draw(screen, mouse_pos=mouse_pos)
