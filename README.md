# ChaosGambit

A human-like chess engine that plays insane gambits and goes straight for the king.
Target strength is roughly 2000 Elo. Think AggroBot's attitude with Maia's habit of
making human mistakes.

Pure Python, built on [python-chess](https://github.com/niklasf/python-chess).

## Quick start

```bash
pip install -r requirements.txt
python -m chaosgambit.play                 # play it in the terminal
python -m chaosgambit.play --black --strength 1800
pytest                                      # run tests
```

Use it in any UCI GUI (Arena, CuteChess, Lichess-bot) by pointing the GUI at:

```bash
python -m chaosgambit
```

## How the style works

- **Gambit-only book** (`book.py`): Muzio, Kieseritzky, Halloween, Evans, Fried Liver,
  Danish, Smith-Morra, Blackmar-Diemer, Grob as White. Traxler, Latvian, Icelandic, Albin,
  Budapest, Benko, plus accepting every White gambit as Black. Add lines in one line each.
- **Asymmetric eval** (`evaluate.py`): it counts its own king attack at 1.35x and the
  opponent's attack at 0.65x, so it trades material for initiative and ignores its own safety.
- **Style bonuses** (`engine.py`): checks, sacrifices onto attacked squares and pawn storms
  against the enemy king get extra weight when choosing between near-equal moves.

## How the human-likeness works

The search scores every root move, then the engine picks with a softmax over moves within
`window` centipawns of the best instead of always playing the top one. A `blunder_rate`
chance per move picks from the top 4 instead. This gives Maia-style "plausible but not
perfect" play without any neural network.

## Strength

Presets in `config.py`: `1600`, `1800`, `2000` (default), `2200`. They change search depth,
window, temperature and blunder rate.

The 2000 target is an estimate, not a measurement. Calibrate it yourself:

```bash
python scripts/calibrate.py --stockfish /path/to/stockfish --opp-elo 2000 --games 20
```

Stockfish's `UCI_Elo` is not the same scale as Lichess or FIDE ratings. If it scores too
high or low, adjust `max_depth`, `blunder_rate` and `temperature`.

## Ideas

- Swap the eval for Maia weights through `lc0` for truer human move prediction.
- Port the search to Rust or C++ for much deeper play at the same strength settings.

MIT licensed.
