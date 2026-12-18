import time
import chess
from .evaluate import evaluate, PIECE_VALUE

INF = 10 ** 6
MATE = 100000
EXACT, LOWER, UPPER = 0, 1, 2


class Timeout(Exception):
    pass


class Searcher:
    def __init__(self, me, cfg):
        self.me = me
        self.cfg = cfg
        self.tt = {}
        self.killers = [[None, None] for _ in range(64)]
        self.nodes = 0
        self.deadline = float("inf")

    def _eval(self, board):
        return evaluate(board, self.me, self.cfg.aggression, self.cfg.passivity)

    def _order(self, board, moves, tt_move, ply, quiet_checks=True):
        killers = self.killers[min(ply, 63)]

        def key(m):
            if m == tt_move:
                return 10 ** 6
            if board.is_capture(m):
                victim = board.piece_type_at(m.to_square) or chess.PAWN
                attacker = board.piece_type_at(m.from_square)
                return 20000 + 10 * PIECE_VALUE[victim] - PIECE_VALUE[attacker] // 10
            if m.promotion:
                return 19000
            s = 0
            if m in killers:
                s += 9000
            if quiet_checks and board.gives_check(m):
                s += 8000  # aggressive: look at checks early
            return s

        moves.sort(key=key, reverse=True)
        return moves

    def qsearch(self, board, alpha, beta, ply, qd):
        self.nodes += 1
        if self.nodes & 1023 == 0 and time.time() > self.deadline:
            raise Timeout
        stand = self._eval(board)
        if qd >= 6:
            return stand
        if stand >= beta:
            return stand
        if stand + 1000 < alpha:
            return stand
        alpha = max(alpha, stand)
        moves = [m for m in board.legal_moves if board.is_capture(m) or m.promotion]
        self._order(board, moves, None, ply, quiet_checks=False)
        best = stand
        for m in moves:
            board.push(m)
            score = -self.qsearch(board, -beta, -alpha, ply + 1, qd + 1)
            board.pop()
            if score > best:
                best = score
                if score > alpha:
                    alpha = score
                    if alpha >= beta:
                        break
        return best

    def negamax(self, board, depth, alpha, beta, ply):
        self.nodes += 1
        if self.nodes & 1023 == 0 and time.time() > self.deadline:
            raise Timeout
        if ply > 0 and (board.halfmove_clock >= 100 or board.is_insufficient_material()
                        or board.is_repetition(2)):
            return 0
        in_check = board.is_check()
        if in_check and ply < 40:
            depth += 1
        if depth <= 0:
            return self.qsearch(board, alpha, beta, ply, 0)

        key = board._transposition_key()
        entry = self.tt.get(key)
        tt_move = None
        if entry:
            d, flag, sc, tt_move = entry
            if sc > MATE - 1000:
                sc -= ply
            elif sc < -MATE + 1000:
                sc += ply
            if d >= depth and ply > 0:
                if flag == EXACT:
                    return sc
                if flag == LOWER:
                    alpha = max(alpha, sc)
                elif flag == UPPER:
                    beta = min(beta, sc)
                if alpha >= beta:
                    return sc

        moves = list(board.legal_moves)
        if not moves:
            return -MATE + ply if in_check else 0
        self._order(board, moves, tt_move, ply, quiet_checks=depth >= 2)

        alpha0 = alpha
        best = -INF
        best_move = None
        for i, m in enumerate(moves):
            quiet = not board.is_capture(m) and not m.promotion
            gives_check = board.gives_check(m) if (quiet and i >= 3 and depth >= 3) else False
            board.push(m)
            if i >= 4 and depth >= 3 and quiet and not in_check and not gives_check:
                score = -self.negamax(board, depth - 2, -alpha - 1, -alpha, ply + 1)
                if score > alpha:
                    score = -self.negamax(board, depth - 1, -beta, -alpha, ply + 1)
            else:
                score = -self.negamax(board, depth - 1, -beta, -alpha, ply + 1)
            board.pop()
            if score > best:
                best, best_move = score, m
                if score > alpha:
                    alpha = score
                    if alpha >= beta:
                        if quiet:
                            k = self.killers[min(ply, 63)]
                            if m != k[0]:
                                k[1], k[0] = k[0], m
                        break

        flag = EXACT
        if best <= alpha0:
            flag = UPPER
        elif best >= beta:
            flag = LOWER
        store = best
        if store > MATE - 1000:
            store += ply
        elif store < -MATE + 1000:
            store -= ply
        self.tt[key] = (depth, flag, store, best_move)
        return best

    def search_root(self, board, max_depth, time_limit, margin):
        """Iterative deepening. Returns {move: score} for the last completed depth.
        Moves far worse than the best may carry upper-bound scores only."""
        n0 = len(board.move_stack)
        moves = list(board.legal_moves)
        self._order(board, moves, None, 0)
        last = {m: 0 for m in moves}
        start = time.time()
        for depth in range(1, max_depth + 1):
            self.deadline = float("inf") if depth == 1 else start + time_limit
            results = {}
            best = -INF
            try:
                for m in moves:
                    board.push(m)
                    alpha = max(best - margin, -INF)
                    score = -self.negamax(board, depth - 1, -INF, -alpha, 1)
                    board.pop()
                    results[m] = score
                    best = max(best, score)
            except Timeout:
                while len(board.move_stack) > n0:
                    board.pop()
                break
            last = results
            moves.sort(key=lambda mv: last[mv], reverse=True)
            if best > MATE - 200:
                break
            if time.time() - start > time_limit * 0.6:
                break
        return last
