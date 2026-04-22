import pygame
import os


class AudioManager:
    def __init__(self):
        # Khởi tạo module mixer của pygame
        try:
            pygame.mixer.init()
            self.is_initialized = True
        except:
            self.is_initialized = False

        self.sound_enabled = True
        self.current_bgm = None
        self.sounds = {}

        # Tải các hiệu ứng âm thanh (SFX)
        self.load_sound("click", "assets/click.wav")
        self.load_sound("dice", "assets/dice.wav")
        self.load_sound("win", "assets/win.wav")
        self.load_sound("mark", "assets/mark.wav")

    def load_sound(self, name, path):
        if not self.is_initialized: return
        try:
            if os.path.exists(path):
                self.sounds[name] = pygame.mixer.Sound(path)
        except:
            print(f"Không thể tải âm thanh: {path}")

    def play_sfx(self, name):
        if self.is_initialized and self.sound_enabled and name in self.sounds:
            self.sounds[name].play()

    def play_bgm(self, path):
        if not self.is_initialized: return
        self.current_bgm = path
        if not self.sound_enabled: return

        try:
            if os.path.exists(path):
                pygame.mixer.music.load(path)
                pygame.mixer.music.play(-1)  # -1 để lặp vô hạn
        except:
            print(f"Không thể tải nhạc nền: {path}")

    def stop_bgm(self):
        if self.is_initialized:
            pygame.mixer.music.stop()

    def toggle_audio(self):
        self.sound_enabled = not self.sound_enabled
        if not self.sound_enabled:
            self.stop_bgm()
        else:
            if self.current_bgm:
                self.play_bgm(self.current_bgm)