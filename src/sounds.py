import array
import math
from pathlib import Path

import pygame

pygame.mixer.quit()
pygame.mixer.init()

BASE_DIR = Path(__file__).resolve().parent.parent


class SoundManager:
    def __init__(self):
        self.snd_shoot = self._create_laser_sound()
        self.snd_shoot.set_volume(0.35)

        audio_exts = {".mp3", ".wav", ".ogg"}
        all_files = [
            p for p in BASE_DIR.rglob("*")
            if p.is_file() and p.suffix.lower() in audio_exts
        ]

        self.snd_bonus = self._load_sound("bonus", all_files, volume=0.7)
        self.snd_crash = self._load_sound("crash", all_files, volume=0.8)
        self.snd_win = self._load_sound("win", all_files, volume=0.8)
        self.snd_lose = self._load_sound("lose", all_files, volume=0.8)

        self._start_bg_music(all_files)

    def _load_sound(self, keyword, all_files, volume=0.7):
        for path in all_files:
            if keyword in path.name.lower():
                try:
                    snd = pygame.mixer.Sound(str(path))
                    snd.set_volume(volume)
                    return snd
                except pygame.error:
                    return None
        return None

    def _start_bg_music(self, all_files):
        music_path = None
        for path in all_files:
            name = path.name.lower()
            if "music" in name or "bg" in name:
                music_path = path
                break
        if not music_path:
            for path in all_files:
                name = path.name.lower()
                if not any(k in name for k in ("bonus", "crash", "win", "lose")):
                    music_path = path
                    break

        if music_path:
            try:
                pygame.mixer.music.load(str(music_path))
                pygame.mixer.music.set_volume(0.45)
                pygame.mixer.music.play(-1)
            except pygame.error:
                pass

    def _create_laser_sound(self):
        sample_rate = 44100
        duration = 0.13
        n_samples = int(sample_rate * duration)
        buf = array.array("h")
        for i in range(n_samples):
            t = i / sample_rate
            freq = 920 - (t / duration) * 600
            val = int(14000 * (1 - t / duration) * math.sin(2 * math.pi * freq * t))
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf)

    def play_shoot(self):
        self.snd_shoot.play()

    def play_bonus(self):
        if self.snd_bonus:
            self.snd_bonus.play()

    def play_crash(self):
        if self.snd_crash:
            self.snd_crash.play()

    def play_win(self):
        if self.snd_win:
            self.snd_win.play()

    def play_lose(self):
        if self.snd_lose:
            self.snd_lose.play()




