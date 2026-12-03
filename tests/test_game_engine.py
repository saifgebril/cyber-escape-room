from game_engine import GameEngine, PuzzleType, GameState, HINT_PENALTY
from stegon import level_3_image_lsb


def new_engine(mode):
    engine = GameEngine()
    engine.start_new_game(mode)
    return engine


def test_encryption_correct_and_incorrect_answer():
    engine = new_engine(PuzzleType.ENCRYPTION)
    assert not engine.submit_answer("wrong answer")
    assert engine.state.score == 0
    assert engine.submit_answer("open the box")  # case/space insensitive
    assert engine.state.score == 50


def test_network_correct_and_incorrect_choice():
    engine = new_engine(PuzzleType.NETWORK)
    assert not engine.submit_answer("2")  # 192.168.1.100:21 hits the FTP block rule
    assert engine.submit_answer("1")  # 10.0.0.5:80 matches the allow rule
    assert engine.state.score == 50


def test_steganography_correct_and_incorrect_answer():
    engine = new_engine(PuzzleType.STEGANOGRAPHY)
    assert not engine.submit_answer("nope")
    assert engine.submit_answer("sstegret")  # case-insensitive
    assert engine.state.score == 50


def test_hint_penalty_reduces_score_and_counts_hints():
    engine = new_engine(PuzzleType.ENCRYPTION)
    engine.state.score = 125
    engine.get_hint()
    assert engine.state.score == 125 - HINT_PENALTY
    assert engine.state.hints_used == 1


def test_hint_penalty_never_goes_below_zero():
    engine = new_engine(PuzzleType.ENCRYPTION)
    engine.get_hint()
    assert engine.state.score == 0


def test_progress_and_mode_completion():
    engine = new_engine(PuzzleType.STEGANOGRAPHY)
    assert engine.state.get_progress() == 0
    engine.submit_answer("SSTEGRET")
    assert round(engine.state.get_progress()) == 33
    engine.state.advance_level()
    engine.submit_answer("GSWEDDENSSR")
    engine.state.advance_level()
    engine.submit_answer("OPEN")
    assert engine.state.get_progress() == 100
    assert engine.state.is_mode_complete()
    assert engine.state.score == 50 + 75 + 100


def test_state_survives_session_round_trip():
    engine = new_engine(PuzzleType.ENCRYPTION)
    engine.submit_answer("OPEN THE BOX")
    restored = GameState.from_dict(engine.state.to_dict())
    assert restored.score == 50
    assert restored.completed_levels == {1}


def test_lsb_decoder_reads_hidden_message_from_stegopic():
    assert level_3_image_lsb().upper() == "OPEN"
