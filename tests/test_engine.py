import chess
from chaosgambit import ChaosGambit, Config
from chaosgambit.book import OpeningBook, LINES


def fast():
    return Config(max_depth=3, move_time=1.0, blunder_rate=0.0, seed=1)


def test_book_lines_are_legal():
    OpeningBook(LINES)  # parse_san raises on any illegal line


def test_book_gives_gambit_replies():
    b = OpeningBook()
    e = ChaosGambit(fast())
    board = chess.Board()
    assert e.book.pick(board, e.rng) is not None
    board.push_san("e4")
    board.push_san("e5")
    assert board.san(e.book.pick(board, e.rng)) in {"f4", "Nf3", "d4"}


def test_returns_legal_move():
    e = ChaosGambit(fast())
    board = chess.Board("r1bqkbnr/pppp1ppp/2n5/4p3/3PP3/5N2/PPP2PPP/RNBQKB1R b KQkq - 0 3")
    assert e.choose(board) in board.legal_moves


def test_finds_mate_in_one():
    e = ChaosGambit(fast())
    board = chess.Board("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1")
    assert board.san(e.choose(board)) == "Ra8#"


def test_takes_hanging_queen():
    e = ChaosGambit(fast())
    board = chess.Board("4k3/8/8/3q4/8/8/8/3RK3 w - - 0 1")
    assert board.san(e.choose(board)) == "Rxd5"


def test_plays_full_game_without_crashing():
    cfg = Config(max_depth=2, move_time=0.2, seed=3)
    w, b = ChaosGambit(cfg), ChaosGambit(cfg)
    board = chess.Board()
    for _ in range(60):
        if board.is_game_over():
            break
        board.push((w if board.turn else b).choose(board))
