import sys
import chess
from .engine import ChaosGambit
from .config import PRESETS, preset


def _time_for(board, tokens, default):
    t = dict(zip(tokens[::2], tokens[1::2]))
    key = "wtime" if board.turn == chess.WHITE else "btime"
    inc = "winc" if board.turn == chess.WHITE else "binc"
    if "movetime" in t:
        return int(t["movetime"]) / 1000.0
    if key in t:
        return max(0.1, min(int(t[key]) / 1000.0 / 30 + int(t.get(inc, 0)) / 2000.0, 15.0))
    return default


def main():
    engine = ChaosGambit(PRESETS["2000"])
    board = chess.Board()
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        cmd = parts[0]
        if cmd == "uci":
            print("id name ChaosGambit 0.1")
            print("id author you")
            print("option name Strength type combo default 2000 var 1600 var 1800 var 2000 var 2200")
            print("uciok")
        elif cmd == "isready":
            print("readyok")
        elif cmd == "setoption" and "Strength" in parts:
            engine = ChaosGambit(preset(parts[-1]))
        elif cmd == "ucinewgame":
            board = chess.Board()
        elif cmd == "position":
            if parts[1] == "startpos":
                board = chess.Board()
                rest = parts[2:]
            else:
                idx = parts.index("moves") if "moves" in parts else len(parts)
                board = chess.Board(" ".join(parts[2:idx]))
                rest = parts[idx:]
            if rest and rest[0] == "moves":
                for u in rest[1:]:
                    board.push_uci(u)
        elif cmd == "go":
            depth = int(parts[parts.index("depth") + 1]) if "depth" in parts else None
            move = engine.choose(board, movetime=_time_for(board, parts[1:], engine.cfg.move_time), depth=depth)
            print(f"info string {engine.last_info}")
            print(f"bestmove {move.uci() if move else '0000'}")
        elif cmd == "quit":
            break
        sys.stdout.flush()


if __name__ == "__main__":
    main()
