import pygame


class SoundManager:
    """Handles background music and sound effects."""

    def __init__(self):
        self.crash_sound = None
        self.win_sound = None
        self.lose_sound = None
        self.crash_sound_played = False
        self.load_sounds()

    def load_sounds(self):
        try:
            pygame.mixer.init()

            self.crash_sound = pygame.mixer.Sound(
                "assets/sounds/crash.mp3"
            )

            self.win_sound = pygame.mixer.Sound(
                "assets/sounds/win.mp3"
            )

            self.lose_sound = pygame.mixer.Sound(
                "assets/sounds/lose.mp3"
            )

            pygame.mixer.music.load(
                "assets/sounds/background.mp3"
            )

            pygame.mixer.music.set_volume(0.25)
            pygame.mixer.music.play(-1)

        except Exception:
            self.crash_sound = None
            self.win_sound = None
            self.lose_sound = None

    def reset_crash_sound(self):
        self.crash_sound_played = False

    def play_crash(self):
        if self.crash_sound and not self.crash_sound_played:
            self.crash_sound.play()
            self.crash_sound_played = True

    def play_win(self):
        if self.win_sound:
            self.win_sound.play()

    def play_lose(self):
        if self.lose_sound:
            self.lose_sound.play()