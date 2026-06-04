from settings import *


class LevelBase:
    """Proxy base so level classes can read/write Game state."""

    def __init__(self, game):
        object.__setattr__(self, "game", game)

    def __getattr__(self, name):
        return getattr(self.game, name)

    def __setattr__(self, name, value):
        if name == "game":
            object.__setattr__(self, name, value)
        else:
            setattr(self.game, name, value)
