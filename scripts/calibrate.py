"""Estimate Elo by playing Stockfish at a fixed UCI_Elo.

  python scripts/calibrate.py --stockfish /usr/bin/stockfish --opp-elo 2000 --games 20 --strength 2000

Stockfish's UCI_Elo scale is not the same as human Lichess/FIDE ratings, so treat the
result as a rough guide and tune Config (max_depth, blunder_rate, temperature) from it.
"""
import argparse
import math
import chess
import chess.engine
from chaosgambit import ChaosGambit
from chaosgambit.config import preset


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stockfish", default="stockfish")
    ap.add_argument("--opp-elo", type=int, default=2000)
    ap.add_argument("--games", type=int, default=10)
    ap.add_argument("--strength", default="2000")
    ap.add_argument("--sf-time", type=float, default=0.1)
    args = ap.parse_args()

    sf = chess.engine.SimpleEngine.popen_uci(args.stockfish)
    sf.configure({"UCI_LimitStrength": True, "UCI_Elo": max(1320, args.opp_elo)})
    score = 0.0
    for g in range(args.games):
        bot = ChaosGambit(preset(args.strength, seed=g))
        bot_color = chess.WHITE if g % 2 == 0 else chess.BLACK
        board = chess.Board()
        while not board.is_game_over(claim_draw=True) and board.ply() < 300:
            if board.turn == bot_color:
                board.push(bot.choose(board))
            else:
                board.push(sf.play(board, chess.engine.Limit(time=args.sf_time)).move)
        res = board.result(claim_draw=True)
        pts = {"1-0": 1.0, "0-1": 0.0}.get(res, 0.5)
        score += pts if bot_color == chess.WHITE else 1 - pts
        print(f"game {g + 1}: {res} (bot was {'white' if bot_color else 'black'})", flush=True)
    sf.quit()
    p = min(max(score / args.games, 0.01), 0.99)
    est = args.opp_elo - 400 * math.log10(1 / p - 1)
    print(f"score {score}/{args.games}, estimated Elo ~ {est:.0f}")


if __name__ == "__main__":
    main()
