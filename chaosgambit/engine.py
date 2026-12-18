import math
import random
import chess
from .book import OpeningBook
from .config import Config
from .evaluate import PIECE_VALUE
from .search import Searcher, MATE


class ChaosGambit:
    def __init__(self, cfg=None):
        self.cfg = cfg or Config()
        self.rng = random.Random(self.cfg.seed)
        self.book = OpeningBook()
        self.last_info = ""

    def choose(self, board, movetime=None, depth=None):
        legal = list(board.legal_moves)
        if not legal:
            return None
        if self.cfg.use_book and board.ply() <= self.cfg.book_plies:
            m = self.book.pick(board, self.rng)
            if m:
                self.last_info = "book"
                return m
        if len(legal) == 1:
            return legal[0]
        searcher = Searcher(board.turn, self.cfg)
        scores = searcher.search_root(
            board, depth or self.cfg.max_depth, movetime or self.cfg.move_time, self.cfg.window
        )
        move = self._humanize(board, scores)
        self.last_info = f"nodes {searcher.nodes} eval {scores.get(move, 0)}"
        return move

    def _style_bonus(self, board, m):
        c = self.cfg
        b = 0
        pt = board.piece_type_at(m.from_square)
        if board.gives_check(m):
            b += c.check_bonus
        captured = 0
        if board.is_capture(m):
            captured = PIECE_VALUE[board.piece_type_at(m.to_square) or chess.PAWN]
            b += 8
        if pt != chess.KING and board.is_attacked_by(not board.turn, m.to_square):
            if PIECE_VALUE[pt] > captured:
                b += c.sac_bonus
        eking = board.king(not board.turn)
        if pt == chess.PAWN and eking is not None:
            rel = chess.square_rank(m.to_square) if board.turn else 7 - chess.square_rank(m.to_square)
            if abs(chess.square_file(m.to_square) - chess.square_file(eking)) <= 1 and rel >= 4:
                b += c.storm_bonus
        return b

    def _humanize(self, board, scores):
        c = self.cfg
        ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
        best_move, best = ranked[0]
        if best > MATE - 200 or best < -MATE + 200:
            return best_move
        # occasional human inaccuracy among the top few moves
        if self.rng.random() < c.blunder_rate:
            pool = [m for m, s in ranked[:4] if s >= best - 250]
            return self.rng.choice(pool)
        cands = [(m, s) for m, s in ranked if s >= best - c.window]
        adj = [(m, s + self._style_bonus(board, m)) for m, s in cands]
        top = max(s for _, s in adj)
        weights = [math.exp((s - top) / c.temperature) for _, s in adj]
        return self.rng.choices([m for m, _ in adj], weights=weights, k=1)[0]
