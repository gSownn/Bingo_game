import sys
import pygame

from settings import WIDTH, HEIGHT, FPS, TITLE, FONT_MAIN
from game_manager import GameManager
from menu_scene import MenuScene
from difficulty_scene import DifficultyScene
from game_scene import GameScene
from victory_scene import VictoryScene
from dice_roll_scene import DiceRollScene


def build_fonts():
    return {
        "title": pygame.font.SysFont(FONT_MAIN, 50, bold=True),
        "big": pygame.font.SysFont(FONT_MAIN, 40, bold=True),
        "medium": pygame.font.SysFont(FONT_MAIN, 28, bold=True),
        "small": pygame.font.SysFont(FONT_MAIN, 20, bold=True),
        "tiny": pygame.font.SysFont(FONT_MAIN, 16, bold=True),
        "micro": pygame.font.SysFont(FONT_MAIN, 13, bold=False),
    }


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    fonts = build_fonts()
    game_manager = GameManager()

    scenes = {
        "menu": MenuScene(fonts),
        "difficulty": DifficultyScene(fonts),
        "dice": DiceRollScene(fonts),
        "game": GameScene(fonts),
        "victory": VictoryScene(fonts),
    }

    current_scene = "menu"

    # Phát nhạc nền menu ban đầu
    game_manager.audio.play_bgm("assets/menu_bgm.mp3")
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0
        scene_obj = scenes[current_scene]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # GỌI SỰ KIỆN - Truyền game_manager cho tất cả các scene
            if current_scene == "menu":
                next_scene = scene_obj.handle_event(event, game_manager)  # Đã thêm game_manager
            else:
                next_scene = scene_obj.handle_event(event, game_manager)

            # CHUYỂN SCENE VÀ ĐỔI NHẠC
            if next_scene is not None:
                current_scene = next_scene
                scene_obj = scenes[current_scene]

                # Logic đổi nhạc nền / reset tùy scene
                if current_scene == "menu":
                    game_manager.audio.play_bgm("assets/menu_bgm.mp3")
                elif current_scene == "game":
                    game_manager.audio.play_bgm("assets/game_bgm.mp3")
                elif current_scene == "victory":
                    game_manager.audio.stop_bgm()
                    game_manager.audio.play_sfx("win")
                elif current_scene == "dice":
                    game_manager.audio.stop_bgm()
                    scene_obj.reset()

        # UPDATE LOGIC
        next_scene = None
        if current_scene == "menu":
            scene_obj.update(dt)
        elif current_scene == "difficulty":
            scene_obj.update(dt)
        elif current_scene == "dice":
            scene_obj.update(dt, game_manager)
        elif current_scene == "game":
            next_scene = scene_obj.update(dt, game_manager)
        elif current_scene == "victory":
            scene_obj.update(dt)

        if next_scene is not None:  # Nếu logic update yêu cầu chuyển scene (ví dụ AI thắng)
            current_scene = next_scene
            scene_obj = scenes[current_scene]
            if current_scene == "victory":
                game_manager.audio.stop_bgm()
                game_manager.audio.play_sfx("win")

        # RENDER GIAO DIỆN
        if current_scene == "menu":
            scene_obj.draw(screen, game_manager)  # Đã thêm game_manager để nút lấy trạng thái audio
        elif current_scene == "difficulty":
            scene_obj.draw(screen)
        elif current_scene == "dice":
            scene_obj.draw(screen, game_manager)
        elif current_scene == "game":
            scene_obj.draw(screen, game_manager)
        elif current_scene == "victory":
            scene_obj.draw(screen, game_manager)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()