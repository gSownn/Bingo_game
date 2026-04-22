import pygame

import game_manager
from button import Button
from draw_utils import draw_background, draw_logo, draw_panel, draw_center_text
from settings import WIDTH, HEIGHT, TEXT_DARK, TEXT_MUTED, WHITE, GOLD


class MenuScene:
    def __init__(self, fonts):
        self.font_title = fonts["title"]
        self.font_button = fonts["medium"]
        self.font_medium = fonts["medium"]
        self.font_small = fonts["small"]

        btn_w, btn_h = 320, 68
        x = (WIDTH - btn_w) // 2
        self.play_button = Button((x, 320, btn_w, btn_h), "Chơi", self.font_button)
        self.setting_button = Button((x, 406, btn_w, btn_h), "Tùy chỉnh", self.font_button)
        self.card = pygame.Rect((WIDTH - 460) // 2, 206, 460, 340)

        # --- SETUP POPUP TÙY CHỈNH ---
        self.show_settings = False
        popup_w, popup_h = 320, 300
        self.popup_rect = pygame.Rect((WIDTH - popup_w) // 2, (HEIGHT - popup_h) // 2, popup_w, popup_h)

        p_btn_w, p_btn_h = 240, 56
        cx = self.popup_rect.centerx - p_btn_w // 2
        sy = self.popup_rect.y + 70
        self.btn_audio = Button((cx, sy, p_btn_w, p_btn_h), "Tắt âm thanh", self.font_medium)
        self.btn_quit = Button((cx, sy + 70, p_btn_w, p_btn_h), "Thoát game", self.font_medium)
        self.btn_close = Button((cx, sy + 140, p_btn_w, p_btn_h), "Đóng", self.font_medium)

    def handle_event(self, event, game_manager):
        # --- XỬ LÝ KHI MỞ POPUP ---
        if self.show_settings:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.btn_audio.is_clicked(event):
                    game_manager.audio.play_sfx("click")
                    game_manager.audio.toggle_audio()
                elif self.btn_quit.is_clicked(event):
                    game_manager.audio.play_sfx("click")
                    pygame.event.post(pygame.event.Event(pygame.QUIT))
                elif self.btn_close.is_clicked(event):
                    game_manager.audio.play_sfx("click")
                    self.show_settings = False
            return None  # Chặn click xuyên qua

        # --- XỬ LÝ BÌNH THƯỜNG ---
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.play_button.is_clicked(event):
                game_manager.audio.play_sfx("click")
                return "difficulty"

            if self.setting_button.is_clicked(event):
                game_manager.audio.play_sfx("click")
                self.show_settings = True
                return None
        return None

    def update(self, dt):
        pass

    def draw(self, screen, game_manager):
        mouse_pos = pygame.mouse.get_pos()
        draw_background(screen)
        draw_logo(screen, self.font_title, y=34)
        draw_panel(screen, self.card)

        subtitle_rect = pygame.Rect(self.card.x + 36, self.card.y + 36, self.card.width - 72, 72)
        draw_center_text(screen, "Sẵn sàng cho một ván Bingo rực rỡ?", self.font_small, TEXT_DARK, subtitle_rect, shadow=False)

        self.play_button.draw(screen, mouse_pos=mouse_pos, active=True)
        self.setting_button.draw(screen, mouse_pos=mouse_pos)

        # --- VẼ POPUP TÙY CHỈNH ---
        if getattr(self, "show_settings", False):
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            screen.blit(overlay, (0, 0))

            draw_panel(screen, self.popup_rect, border_color=GOLD)
            title_rect = pygame.Rect(self.popup_rect.x, self.popup_rect.y + 15, self.popup_rect.width, 40)
            draw_center_text(screen, "TÙY CHỈNH", self.font_medium, TEXT_DARK, title_rect, shadow=False)

            # Cập nhật chữ trên nút tùy thuộc vào trạng thái âm thanh
            self.btn_audio.text = "Tắt âm thanh" if game_manager.audio.sound_enabled else "Bật âm thanh"

            self.btn_audio.draw(screen, mouse_pos=mouse_pos)
            self.btn_quit.draw(screen, mouse_pos=mouse_pos)
            self.btn_close.draw(screen, mouse_pos=mouse_pos)
