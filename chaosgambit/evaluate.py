"""Aggressive, asymmetric evaluation.

Static score is material + piece placement + king attack terms. The engine weighs
its own attack heavily and the opponent's attack lightly, so it happily trades
material for initiative.
"""
import chess
from chess import PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING, WHITE, BLACK

PIECE_VALUE = {PAWN: 100, KNIGHT: 320, BISHOP: 330, ROOK: 500, QUEEN: 900, KING: 0}
ZONE_WEIGHT = {KNIGHT: 3, BISHOP: 3, ROOK: 4, QUEEN: 6}
ATTACKER_MULT = [0.0, 0.0, 0.5, 1.0, 1.6, 2.2, 3.0, 3.0, 3.0, 3.0]


def _build_pst():
    pst = {pt: {WHITE: [0] * 64, BLACK: [0] * 64} for pt in PIECE_VALUE}
    for sq in range(64):
        f, r = chess.square_file(sq), chess.square_rank(sq)
        dist = (abs(2 * f - 7) + abs(2 * r - 7)) / 2.0  # 1 (center) .. 7 (corner)
        cen = 6 - dist
        for color in (WHITE, BLACK):
            rr = r if color == WHITE else 7 - r
            vals = {
                PAWN: (rr - 1) * 6 + (3 - abs(f - 3.5)) * (4 if 2 <= rr <= 4 else 1) if 1 <= rr <= 6 else 0,
                KNIGHT: cen * 6,
                BISHOP: cen * 3.5,
                ROOK: 10 if rr == 6 else 0,
                QUEEN: cen * 1.2,
                KING: 0,
            }
            for pt, v in vals.items():
                pst[pt][color][sq] = int(v)
    return pst


PST = _build_pst()


def _king_eg(sq):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    dist = (abs(2 * f - 7) + abs(2 * r - 7)) / 2.0
    return int((6 - dist) * 8)


def _attack_score(board, pm, attacker, enemy_npm):
    ksq = board.king(not attacker)
    if ksq is None:
        return 0
    zone = chess.BB_KING_ATTACKS[ksq] | chess.BB_SQUARES[ksq]
    kr = chess.square_rank(ksq)
    # push the zone one rank towards the attacker's side
    zone |= (zone << 8) if attacker == BLACK else (zone >> 8)
    total = 0
    n_att = 0
    kf = chess.square_file(ksq)
    for sq, p in pm.items():
        if p.color != attacker:
            continue
        pt = p.piece_type
        if pt in ZONE_WEIGHT:
            hits = chess.popcount(board.attacks_mask(sq) & zone)
            if hits:
                total += hits * ZONE_WEIGHT[pt]
                n_att += 1
        elif pt == PAWN:
            f = chess.square_file(sq)
            if abs(f - kf) <= 1:
                rel = chess.square_rank(sq) if attacker == WHITE else 7 - chess.square_rank(sq)
                if rel >= 3:
                    total += (rel - 2) * 3
    score = total * ATTACKER_MULT[min(n_att, 9)] * 3
    # naked enemy king: missing pawn shield
    shield = 0
    step = 8 if (not attacker) == WHITE else -8
    for df in (-1, 0, 1):
        f = kf + df
        if 0 <= f <= 7:
            for k in (1, 2):
                s = ksq + step * k + df
                if 0 <= s < 64 and abs(chess.square_file(s) - kf) <= 1:
                    q = pm.get(s)
                    if q and q.piece_type == PAWN and q.color == (not attacker):
                        shield += 1
                        break
    score += (3 - shield) * 14 * (1 if n_att else 0.3)
    scale = min(1.0, enemy_npm / 2400.0)
    return int(score * scale)


def evaluate(board, me, aggression=1.35, passivity=0.65):
    """Score in centipawns from the side to move's point of view.
    `me` is the colour the engine is playing (style is asymmetric)."""
    pm = board.piece_map()
    npm = {WHITE: 0, BLACK: 0}
    bishops = {WHITE: 0, BLACK: 0}
    for p in pm.values():
        if p.piece_type not in (PAWN, KING):
            npm[p.color] += PIECE_VALUE[p.piece_type]
            if p.piece_type == BISHOP:
                bishops[p.color] += 1
    eg = 1.0 - min(1.0, (npm[WHITE] + npm[BLACK]) / 4000.0)
    score = 0
    for sq, p in pm.items():
        pt = p.piece_type
        v = PIECE_VALUE[pt] + PST[pt][p.color][sq]
        if pt == KING:
            v = int(_king_eg(sq) * eg)
        score += v if p.color == WHITE else -v
    if bishops[WHITE] >= 2:
        score += 30
    if bishops[BLACK] >= 2:
        score -= 30
    aw = aggression if me == WHITE else passivity
    ab = aggression if me == BLACK else passivity
    score += int(aw * _attack_score(board, pm, WHITE, npm[BLACK]))
    score -= int(ab * _attack_score(board, pm, BLACK, npm[WHITE]))
    score += 10 if board.turn == WHITE else -10
    return score if board.turn == WHITE else -score
