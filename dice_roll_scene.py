import math
import random
import pygame

from settings import WIDTH, HEIGHT, TEXT_DARK, TEXT_MUTED, WHITE, GOLD, BLUE_1, BLUE_3
from draw_utils import (
    draw_background,
    draw_logo,
    draw_center_text,
    draw_rounded_gradient_rect,
)
from button import Button


def ease_out_back(t):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


class DiceRollScene:
    def __init__(self, fonts):
        self.font_title = fonts["title"]
        self.font_big = fonts["big"]
        self.font_medium = fonts["medium"]
        self.font_small = fonts["small"]
        self.font_tiny = fonts["tiny"]
        self.font_micro = fonts["micro"]

        self.roll_button = Button(((WIDTH - 220) // 2, 592, 220, 52), "Đổ xúc xắc", self.font_medium)
        self.continue_button = Button(((WIDTH - 220) // 2, 592, 220, 52), "Bắt đầu", self.font_medium)

        self.player_panel = pygame.Rect(170, 190, 330, 260)
        self.ai_panel = pygame.Rect(WIDTH - 500, 190, 330, 260)

        self.player_die_rect = pygame.Rect(self.player_panel.centerx - 52, self.player_panel.y + 82, 104, 104)
        self.ai_die_rect = pygame.Rect(self.ai_panel.centerx - 52, self.ai_panel.y + 82, 104, 104)

        self.reset()

    def reset(self):
        self.player_roll = None
        self.ai_roll = None

        self.final_player_roll = None
        self.final_ai_roll = None

        self.result_text = "Bấm nút để quyết định ai đi trước"
        self.sub_text = "Ai có số lớn hơn sẽ được đi trước"
        self.done = False
        self.rolling = False

        self.roll_start = 0
        self.player_stop_time = 0
        self.ai_stop_time = 0

        self.player_scale = 1.0
        self.ai_scale = 1.0

        self.player_flash = 0
        self.ai_flash = 0

    def start_roll(self):
        now = pygame.time.get_ticks()

        self.rolling = True
        self.done = False

        self.roll_start = now
        self.player_stop_time = now + 950
        self.ai_stop_time = now + 1350

        self.player_roll = random.randint(1, 6)
        self.ai_roll = random.randint(1, 6)

        self.final_player_roll = random.randint(1, 6)
        self.final_ai_roll = random.randint(1, 6)

        self.result_text = "Đang tung xúc xắc..."
        self.sub_text = "Chờ kết quả"

        self.player_flash = 0
        self.ai_flash = 0

    def handle_event(self, event, game_manager):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self.rolling and not self.done and self.roll_button.is_clicked(event):
                game_manager.audio.play_sfx("dice")  # <--- ÂM THANH XÚC XẮC
                self.start_roll()

            elif self.done and self.continue_button.is_clicked(event):
                game_manager.audio.play_sfx("click") # <--- ÂM THANH CLICK
                if game_manager.current_turn == "ai":
                    game_manager.ai_wait_until = pygame.time.get_ticks() + 450
                return "game"

        return None

    def update(self, dt, game_manager):
        if not self.rolling:
            return None

        now = pygame.time.get_ticks()

        # Player die rolling
        if now < self.player_stop_time:
            self.player_roll = random.randint(1, 6)
        else:
            if self.player_roll != self.final_player_roll:
                self.player_roll = self.final_player_roll
                self.player_flash = now

        # AI die rolling
        if now < self.ai_stop_time:
            self.ai_roll = random.randint(1, 6)
        else:
            if self.ai_roll != self.final_ai_roll:
                self.ai_roll = self.final_ai_roll
                self.ai_flash = now

        # squash / bounce animation
        player_t = max(0.0, min(1.0, (now - self.roll_start) / max(1, self.player_stop_time - self.roll_start)))
        ai_t = max(0.0, min(1.0, (now - self.roll_start) / max(1, self.ai_stop_time - self.roll_start)))

        self.player_scale = 1.0 + 0.12 * math.sin(now * 0.045) * (1.0 - player_t * 0.6)
        self.ai_scale = 1.0 + 0.12 * math.sin(now * 0.047 + 1.2) * (1.0 - ai_t * 0.6)

        if now >= self.ai_stop_time + 260:
            self.rolling = False

            if self.final_player_roll > self.final_ai_roll:
                game_manager.current_turn = "player"
                self.result_text = "Bạn đi trước"
                self.sub_text = "Bấm bắt đầu để vào trận"
                self.done = True

            elif self.final_player_roll < self.final_ai_roll:
                game_manager.current_turn = "ai"
                self.result_text = "Máy đi trước"
                self.sub_text = "Bấm bắt đầu để vào trận"
                self.done = True

            else:
                game_manager.current_turn = None
                self.result_text = "Hòa nhau"
                self.sub_text = "Bấm đổ xúc xắc để tung lại"
                self.done = False

        return None

    def draw_glow(self, screen, center, radius, color=(255, 230, 120), alpha=36):
        glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*color, alpha), (radius, radius), radius)
        pygame.draw.circle(glow, (*color, alpha // 2), (radius, radius), max(8, int(radius * 0.65)))
        screen.blit(glow, (center[0] - radius, center[1] - radius))

    def draw_dice_face(self, screen, rect, value, scale=1.0, flash=False):
        scaled_w = int(rect.width * scale)
        scaled_h = int(rect.height * scale)
        die_rect = pygame.Rect(0, 0, scaled_w, scaled_h)
        die_rect.center = rect.center

        shadow = pygame.Surface((scaled_w + 14, scaled_h + 14), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 45), (7, 7, scaled_w, scaled_h), border_radius=18)
        screen.blit(shadow, (die_rect.x - 3, die_rect.y - 2))

        if flash:
            self.draw_glow(screen, die_rect.center, max(scaled_w, scaled_h) // 2 + 24, color=(255, 240, 150), alpha=55)

        pygame.draw.rect(screen, (248, 248, 250), die_rect, border_radius=18)
        pygame.draw.rect(screen, (218, 218, 226), die_rect, 3, border_radius=18)

        gloss = pygame.Surface((scaled_w, scaled_h), pygame.SRCALPHA)
        pygame.draw.rect(gloss, (255, 255, 255, 22), (10, 8, scaled_w - 20, max(8, scaled_h // 7)), border_radius=10)
        screen.blit(gloss, die_rect.topleft)

        cx, cy = die_rect.center
        offset = scaled_w // 4
        pip_r = max(5, scaled_w // 14)

        pip_color = (48, 54, 72)

        def pip(x, y):
            pygame.draw.circle(screen, pip_color, (int(x), int(y)), pip_r)
            pygame.draw.circle(screen, (255, 255, 255), (int(x - pip_r * 0.25), int(y - pip_r * 0.25)), max(1, pip_r // 3))

        pos = {
            "tl": (cx - offset, cy - offset),
            "tr": (cx + offset, cy - offset),
            "ml": (cx - offset, cy),
            "mr": (cx + offset, cy),
            "bl": (cx - offset, cy + offset),
            "br": (cx + offset, cy + offset),
            "c": (cx, cy),
        }

        if value == 1:
            pip(*pos["c"])
        elif value == 2:
            pip(*pos["tl"]); pip(*pos["br"])
        elif value == 3:
            pip(*pos["tl"]); pip(*pos["c"]); pip(*pos["br"])
        elif value == 4:
            pip(*pos["tl"]); pip(*pos["tr"]); pip(*pos["bl"]); pip(*pos["br"])
        elif value == 5:
            pip(*pos["tl"]); pip(*pos["tr"]); pip(*pos["c"]); pip(*pos["bl"]); pip(*pos["br"])
        elif value == 6:
            pip(*pos["tl"]); pip(*pos["tr"]); pip(*pos["ml"]); pip(*pos["mr"]); pip(*pos["bl"]); pip(*pos["br"])

    def draw_player_panel(self, screen):
        draw_rounded_gradient_rect(
            screen,
            self.player_panel,
            BLUE_1,
            BLUE_3,
            border_color=GOLD,
            radius=22,
            border_width=3,
            shadow_alpha=42,
            gloss=False,
        )

        title = self.font_medium.render("Người chơi", True, WHITE)
        subtitle = self.font_micro.render("Xúc xắc của bạn", True, (228, 232, 255))
        screen.blit(title, title.get_rect(center=(self.player_panel.centerx, self.player_panel.y + 38)))
        screen.blit(subtitle, subtitle.get_rect(center=(self.player_panel.centerx, self.player_panel.y + 62)))

        if self.player_roll is not None:
            flash = self.player_flash and pygame.time.get_ticks() - self.player_flash < 240
            self.draw_dice_face(screen, self.player_die_rect, self.player_roll, scale=self.player_scale, flash=flash)
        else:
            dash = self.font_big.render("-", True, WHITE)
            screen.blit(dash, dash.get_rect(center=self.player_die_rect.center))

    def draw_ai_panel(self, screen):
        draw_rounded_gradient_rect(
            screen,
            self.ai_panel,
            BLUE_1,
            BLUE_3,
            border_color=GOLD,
            radius=22,
            border_width=3,
            shadow_alpha=42,
            gloss=False,
        )

        title = self.font_medium.render("Máy", True, WHITE)
        subtitle = self.font_micro.render("Xúc xắc của đối thủ", True, (228, 232, 255))
        screen.blit(title, title.get_rect(center=(self.ai_panel.centerx, self.ai_panel.y + 38)))
        screen.blit(subtitle, subtitle.get_rect(center=(self.ai_panel.centerx, self.ai_panel.y + 62)))

        if self.ai_roll is not None:
            flash = self.ai_flash and pygame.time.get_ticks() - self.ai_flash < 240
            self.draw_dice_face(screen, self.ai_die_rect, self.ai_roll, scale=self.ai_scale, flash=flash)
        else:
            dash = self.font_big.render("-", True, WHITE)
            screen.blit(dash, dash.get_rect(center=self.ai_die_rect.center))

    def draw_center_info(self, screen):
        title_rect = pygame.Rect((WIDTH - 520) // 2, 126, 520, 40)
        draw_center_text(
            screen,
            "Đổ xúc xắc để quyết định người đi trước",
            self.font_medium,
            TEXT_DARK,
            title_rect,
            shadow=False
        )

        result_rect = pygame.Rect((WIDTH - 440) // 2, 488, 440, 34)
        draw_center_text(screen, self.result_text, self.font_medium, TEXT_DARK, result_rect, shadow=False)

        sub_rect = pygame.Rect((WIDTH - 420) // 2, 523, 420, 24)
        draw_center_text(screen, self.sub_text, self.font_micro, TEXT_MUTED, sub_rect, shadow=False)

    def draw(self, screen, game_manager):
        mouse_pos = pygame.mouse.get_pos()

        draw_background(screen)
        draw_logo(screen, self.font_title, y=24)

        self.draw_center_info(screen)
        self.draw_player_panel(screen)
        self.draw_ai_panel(screen)

        if self.done:
            self.continue_button.draw(screen, mouse_pos=mouse_pos)
        else:
            self.roll_button.draw(screen, mouse_pos=mouse_pos, active=(not self.rolling))