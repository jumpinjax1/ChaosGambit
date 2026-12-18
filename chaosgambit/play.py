"""Play ChaosGambit in the terminal: python -m chaosgambit.play [--black] [--strength 2000]"""
import argparse
import chess
from .engine import ChaosGambit
from .config import PRESETS, preset


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--black", action="store_true", help="you play Black")
    ap.add_argument("--strength", default="2000", choices=list(PRESETS))
    args = ap.parse_args()
    engine = ChaosGambit(preset(args.strength))
    board = chess.Board()
    human = chess.BLACK if args.black else chess.WHITE
    while not board.is_game_over():
        print(board, "\n")
        if board.turn == human:
            try:
                board.push_san(input("your move: ").strip())
            except ValueError:
                print("illegal move")
        else:
            m = engine.choose(board)
            print("engine plays", board.san(m), f"({engine.last_info})")
            board.push(m)
    print(board)
    print("result:", board.result())


if __name__ == "__main__":
    main()
