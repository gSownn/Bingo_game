import math
import random
import pygame
from settings import (
    WIDTH, HEIGHT,
    BG_TOP, BG_BOTTOM, PANEL_TOP, PANEL_BOTTOM,
    BLUE_1, BLUE_2, BLUE_3,
    GREEN_1, GREEN_2,
    GOLD, PREVIEW, WHITE, WIN_PINK, FONT_SYMBOL
)

_BG_CACHE = None
_SYMBOL_FONT_CACHE = {}


def get_symbol_font(size: int, bold: bool = True):
    key = (size, bold)
    if key not in _SYMBOL_FONT_CACHE:
        _SYMBOL_FONT_CACHE[key] = pygame.font.SysFont(FONT_SYMBOL, size, bold=bold)
    return _SYMBOL_FONT_CACHE[key]


def draw_vertical_gradient(surface, top_color, bottom_color):
    h = surface.get_height()
    for y in range(h):
        t = y / max(1, h - 1)
        color = (
            int(top_color[0] * (1 - t) + bottom_color[0] * t),
            int(top_color[1] * (1 - t) + bottom_color[1] * t),
            int(top_color[2] * (1 - t) + bottom_color[2] * t),
        )
        pygame.draw.line(surface, color, (0, y), (surface.get_width(), y))


def _build_background():
    bg = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    draw_vertical_gradient(bg, BG_TOP, BG_BOTTOM)

    rng = random.Random(7)
    for _ in range(170):
        x = rng.randint(0, WIDTH)
        y = rng.randint(0, HEIGHT)
        r = rng.randint(2, 5)

        sparkle = pygame.Surface((r * 10, r * 10), pygame.SRCALPHA)
        cx = cy = r * 5
        pygame.draw.circle(sparkle, (255, 255, 255, 24), (cx, cy), r * 3)
        pygame.draw.circle(sparkle, (255, 255, 255, 72), (cx, cy), r * 2)
        pygame.draw.circle(sparkle, (255, 255, 255, 170), (cx, cy), r)
        bg.blit(sparkle, (x - cx, y - cy))

    for alpha, radius, inset in [(36, 240, 70), (22, 180, 120)]:
        glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 255, 255, alpha), (radius, radius), radius)
        bg.blit(glow, (WIDTH - radius - inset, -radius // 2))

    return bg


def draw_background(screen):
    global _BG_CACHE
    if _BG_CACHE is None:
        _BG_CACHE = _build_background()
    screen.blit(_BG_CACHE, (0, 0))


def draw_rounded_gradient_rect(screen, rect, top_color, bottom_color,
                               border_color=GOLD, radius=14, border_width=3,
                               shadow_alpha=42, gloss=False):
    # shadow dưới ô
    shadow = pygame.Surface((rect.width + 10, rect.height + 10), pygame.SRCALPHA)
    pygame.draw.rect(
        shadow,
        (0, 0, 0, shadow_alpha),
        (5, 5, rect.width, rect.height),
        border_radius=radius + 1
    )
    screen.blit(shadow, (rect.x, rect.y))

    # body chính
    body = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    draw_vertical_gradient(body, top_color, bottom_color)

    # mask bo góc để nền không bị vuông
    mask = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius)
    body.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    # gloss rất nhẹ, chỉ là một dải mỏng ở mép trên
    if gloss:
        gloss_h = max(6, rect.height // 7)
        gloss = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(
            gloss,
            (255, 255, 255, 18),
            (8, 6, rect.width - 16, gloss_h),
            border_radius=max(6, radius - 6)
        )
        body.blit(gloss, (0, 0))

    # viền
    pygame.draw.rect(body, border_color, body.get_rect(), border_width, border_radius=radius)

    # đẩy body lên màn hình
    screen.blit(body, rect.topleft)


def draw_panel(screen, rect, border_color=GOLD, radius=22, border_width=3):
    draw_rounded_gradient_rect(
        screen,
        rect,
        PANEL_TOP,
        PANEL_BOTTOM,
        border_color=border_color,
        radius=radius,
        border_width=border_width,
        shadow_alpha=34,
        gloss=False,
    )


def draw_center_text(screen, text, font, color, rect, shadow=True, shadow_color=(0, 0, 0), shadow_offset=(2, 2)):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=rect.center)

    if shadow:
        shadow_surface = font.render(text, True, shadow_color)
        shadow_rect = shadow_surface.get_rect(center=(text_rect.centerx + shadow_offset[0], text_rect.centery + shadow_offset[1]))
        screen.blit(shadow_surface, shadow_rect)

    screen.blit(text_surface, text_rect)


def draw_logo(screen, font_title, y=24):
    rect = pygame.Rect((WIDTH - 420) // 2, y, 420, 73)

    # shadow dưới logo
    shadow = pygame.Surface((rect.width + 10, rect.height + 10), pygame.SRCALPHA)
    pygame.draw.rect(
        shadow,
        (0, 0, 0, 42),
        (5, 5, rect.width, rect.height),
        border_radius=24
    )
    screen.blit(shadow, (rect.x, rect.y))

    # body chính
    body = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    draw_vertical_gradient(body, BLUE_1, BLUE_3)

    # mask bo góc cho đẹp
    mask = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=24)
    body.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    # gloss rất nhẹ, mỏng
    gloss = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(
        gloss,
        (255, 255, 255, 16),
        (10, 8, rect.width - 20, 10),
        border_radius=10
    )
    body.blit(gloss, (0, 0))

    # viền
    pygame.draw.rect(body, GOLD, body.get_rect(), 4, border_radius=24)

    # dán logo
    screen.blit(body, rect.topleft)

    # chữ
    txt = font_title.render("Bingo", True, (255, 220, 90))
    txt_shadow = font_title.render("Bingo", True, (104, 53, 0))
    txt_rect = txt.get_rect(center=rect.center)

    screen.blit(
        txt_shadow,
        txt_shadow.get_rect(center=(txt_rect.centerx + 3, txt_rect.centery + 4))
    )
    screen.blit(txt, txt_rect)


def ease_out_back(t):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def draw_pretty_tick(screen, center, progress=1.0, winning=False):
    progress = max(0.0, min(1.0, progress))
    scale = ease_out_back(progress)

    if winning:
        pulse = 1.0 + 0.08 * math.sin(pygame.time.get_ticks() * 0.015)
        scale *= pulse

    cx, cy = center
    s = 16 * scale

    p1 = (cx - 0.95 * s, cy + 0.02 * s)
    p2 = (cx - 0.2 * s, cy + 0.72 * s)
    p3 = (cx + 1.0 * s, cy - 0.82 * s)

    glow_size = max(40, int(64 * scale))
    glow = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
    gx, gy = glow_size // 2, glow_size // 2

    if winning:
        outer = (255, 180, 220, 35)
        inner = (255, 214, 235, 65)
        accent = (255, 156, 203)
        main = (255, 246, 250)
    else:
        outer = (160, 255, 210, 28)
        inner = (220, 255, 235, 58)
        accent = (96, 245, 170)
        main = (244, 255, 248)

    pygame.draw.circle(glow, outer, (gx, gy), max(10, int(21 * scale)))
    pygame.draw.circle(glow, inner, (gx, gy), max(6, int(13 * scale)))
    screen.blit(glow, (cx - gx, cy - gy))

    w_back = max(1, int(8 * scale))
    w_front = max(1, int(5 * scale))
    w_high = max(1, int(2 * scale))
    pygame.draw.line(screen, accent, (p1[0] + 1, p1[1] + 1), (p2[0] + 1, p2[1] + 1), w_back)
    pygame.draw.line(screen, accent, (p2[0] + 1, p2[1] + 1), (p3[0] + 1, p3[1] + 1), w_back)
    pygame.draw.line(screen, main, p1, p2, w_front)
    pygame.draw.line(screen, main, p2, p3, w_front)
    pygame.draw.line(screen, (255, 255, 255), (p1[0], p1[1] - 1), (p2[0], p2[1] - 1), w_high)
    pygame.draw.line(screen, (255, 255, 255), (p2[0], p2[1] - 1), (p3[0], p3[1] - 1), w_high)


def draw_bingo_cell(screen, rect, number, font_number,
                    selected=False, marked=False, winning=False,
                    tick_progress=1.0):
    if marked:
        top_c, bottom_c = GREEN_1, GREEN_2
    else:
        top_c, bottom_c = BLUE_1, BLUE_2

    border_color = GOLD
    if selected and not marked:
        border_color = PREVIEW
    if winning:
        border_color = WIN_PINK

    if selected and not marked:
        hover = pygame.Surface((rect.width + 10, rect.height + 10), pygame.SRCALPHA)
        pygame.draw.rect(hover, (118, 218, 255, 58), hover.get_rect(), border_radius=12)
        screen.blit(hover, (rect.x - 5, rect.y - 5))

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
        draw_pretty_tick(
            screen,
            (rect.centerx, rect.centery - 8),
            progress=tick_progress,
            winning=winning,
        )

    num_surface = font_number.render(str(number), True, WHITE)
    num_rect = num_surface.get_rect(center=(rect.centerx, rect.bottom - 18))
    screen.blit(num_surface, num_rect)


def draw_symbol_text(screen, symbol, center, size=34, color=WHITE):
    font = get_symbol_font(size)
    surf = font.render(symbol, True, color)
    rect = surf.get_rect(center=center)
    screen.blit(surf, rect)
