import pygame
from settings import BLUE_1, BLUE_3, GOLD, WHITE, PREVIEW
from draw_utils import draw_rounded_gradient_rect, draw_center_text


class Button:
    def __init__(self, rect, text, font, text_color=WHITE):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.text_color = text_color

    def draw(self, screen, mouse_pos=None, active=False):
        hovered = mouse_pos is not None and self.is_hovered(mouse_pos)
        border = PREVIEW if hovered else GOLD
        top = (92, 145, 255) if hovered else BLUE_1
        bottom = (36, 78, 190) if hovered else BLUE_3

        draw_rounded_gradient_rect(
            screen,
            self.rect,
            top,
            bottom,
            border_color=border,
            radius=16,
            border_width=3,
            shadow_alpha=55 if active else 40,
        )

        if active:
            glow = pygame.Surface((self.rect.width + 14, self.rect.height + 14), pygame.SRCALPHA)
            pygame.draw.rect(glow, (247, 198, 91, 45), glow.get_rect(), border_radius=18)
            screen.blit(glow, (self.rect.x - 7, self.rect.y - 7))

        draw_center_text(screen, self.text, self.font, self.text_color, self.rect)

    def is_hovered(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )
