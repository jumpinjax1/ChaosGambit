from dataclasses import dataclass, replace


@dataclass
class Config:
    # search strength
    max_depth: int = 4
    move_time: float = 2.0          # seconds per move when no clock is given
    # human-like move choice
    window: int = 90                # centipawns: moves this close to best are "playable"
    temperature: float = 40.0       # softmax temperature (higher = more random)
    blunder_rate: float = 0.05      # chance of a human-style inaccuracy
    # style
    aggression: float = 1.35        # weight on our own king attack
    passivity: float = 0.65         # weight on enemy attacks against us (lower = more reckless)
    check_bonus: int = 25
    sac_bonus: int = 30
    storm_bonus: int = 12
    # opening book
    use_book: bool = True
    book_plies: int = 24
    seed: object = None


PRESETS = {
    "1600": Config(max_depth=3, move_time=1.0, window=120, temperature=60, blunder_rate=0.10),
    "1800": Config(max_depth=3, move_time=2.0, window=100, temperature=50, blunder_rate=0.07),
    "2000": Config(),
    "2200": Config(max_depth=5, move_time=4.0, window=70, temperature=30, blunder_rate=0.025),
}


def preset(name, **overrides):
    return replace(PRESETS[name], **overrides)
