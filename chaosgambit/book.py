"""Gambit-only opening repertoire.

Each line is (side the engine plays, weight, SAN moves). Only the engine's own
moves are recorded, so the engine leaves book as soon as the opponent deviates.
Transpositions merge automatically because the book is keyed by position.
"""
import chess

LINES = [
    # ---------------- as White ----------------
    ("white", 15, "e4 e5 f4 exf4 Nf3 g5 Bc4 g4 O-O gxf3 Qxf3"),                          # Muzio Gambit
    ("white", 15, "e4 e5 f4 exf4 Nf3 g5 h4 g4 Ne5 Nf6 Bc4 d5 exd5 Bd6 d4 Nh5 Nc3"),      # Kieseritzky
    ("white", 8,  "e4 e5 Nf3 Nc6 Nc3 Nf6 Nxe5 Nxe5 d4 Ng6 e5 Ng8 h4"),                   # Halloween Gambit
    ("white", 14, "e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 d4 exd4 O-O d6 cxd4 Bb6 Nc3"),   # Evans Gambit
    ("white", 12, "e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5 Nxf7 Kxf7 Qf3+ Ke6 Nc3 Nb4 Qe4 c6 a3 Na6 d4"),  # Fried Liver
    ("white", 12, "e4 e5 d4 exd4 c3 dxc3 Bc4 cxb2 Bxb2 d5 Bxd5 Nf6 Bxf7+ Kxf7 Qxd8 Bb4+"),  # Danish Gambit
    ("white", 12, "e4 c5 d4 cxd4 c3 dxc3 Nxc3 Nc6 Nf3 d6 Bc4 e6 O-O Nf6 Qe2 Be7 Rd1"),   # Smith-Morra
    ("white", 14, "d4 d5 e4 dxe4 Nc3 Nf6 f3 exf3 Nxf3 e6 Bd3 Be7 O-O O-O Qe1"),          # Blackmar-Diemer
    ("white", 4,  "g4 d5 Bg2 Bxg4 c4"),                                                   # Grob, why not
    # ---------------- as Black ----------------
    ("black", 15, "e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 Bc5 Nxf7 Bxf2+ Kxf2 Nxe4+ Ke1 Qh4+ g3 Nxg3"),  # Traxler
    ("black", 12, "e4 e5 Nf3 f5 Nxe5 Qf6 d4 d6 Nc4 fxe4 Nc3 Qg6 Ne3 c6"),                # Latvian Gambit
    ("black", 8,  "e4 d5 exd5 Nf6 c4 e6 dxe6 Bxe6"),                                      # Icelandic Gambit
    ("black", 12, "e4 e5 f4 exf4 Nf3 g5 h4 g4 Ne5 Nf6 Bc4 d5 exd5 Bd6"),                 # accept King's Gambit
    ("black", 10, "e4 e5 d4 exd4 c3 dxc3 Bc4 cxb2 Bxb2 d5 Bxd5 Nf6"),                    # accept Danish
    ("black", 8,  "e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 d4 exd4 O-O d6"),                # accept Evans
    ("black", 15, "d4 d5 c4 e5 dxe5 d4 Nf3 Nc6 g3 Be6"),                                  # Albin Countergambit
    ("black", 15, "d4 Nf6 c4 e5 dxe5 Ng4 Bf4 Nc6 Nf3 Bb4+ Nbd2 Qe7"),                    # Budapest Gambit
    ("black", 10, "d4 Nf6 c4 c5 d5 b5 cxb5 a6 bxa6 Bxa6 Nc3 d6"),                        # Benko Gambit
]


class OpeningBook:
    def __init__(self, lines=LINES):
        self.table = {}
        for side, weight, san in lines:
            color = chess.WHITE if side == "white" else chess.BLACK
            board = chess.Board()
            for token in san.split():
                move = board.parse_san(token)
                if board.turn == color:
                    entry = self.table.setdefault(board.epd(), {})
                    entry[move.uci()] = entry.get(move.uci(), 0) + weight
                board.push(move)

    def pick(self, board, rng):
        entry = self.table.get(board.epd())
        if not entry:
            return None
        moves = [chess.Move.from_uci(u) for u in entry]
        moves = [m for m in moves if m in board.legal_moves]
        if not moves:
            return None
        weights = [entry[m.uci()] for m in moves]
        return rng.choices(moves, weights=weights, k=1)[0]
