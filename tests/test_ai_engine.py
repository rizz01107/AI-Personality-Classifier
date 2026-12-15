"""Tests for the keyword personality/emotion engine (pure stdlib)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.ai_engine import (
    EMOTION_KW, _score, analyze_text, get_chat_response, preprocess,
)


def test_preprocess_strips_punctuation_and_apostrophes():
    assert preprocess("Hello, WORLD! I can't wait...") == [
        "hello", "world", "i", "cant", "wait"]
    assert preprocess("don't know") == ["dont", "know"]
    assert preprocess("") == []


def test_analysis_is_deterministic():
    text = "Thank you so much, please let me help, you are a kind friend"
    first = analyze_text(text)
    for _ in range(20):
        assert analyze_text(text) == first


def test_scores_sum_to_about_100():
    result = analyze_text("data research evidence logic analysis statistics")
    assert abs(sum(result["personality_scores"].values()) - 100) < 1.0
    assert abs(sum(result["emotion_scores"].values()) - 100) < 1.0


def test_friendly_text_classified_friendly():
    result = analyze_text(
        "hello friend, thanks please, you are kind nice and wonderful, "
        "welcome, happy to help, grateful")
    assert result["personality_type"] == "Friendly"
    assert result["tone"] == "Positive"


def test_professional_text_classified_professional():
    result = analyze_text(
        "meeting project deadline report business strategy stakeholder "
        "agenda proposal client contract schedule")
    assert result["personality_type"] == "Professional"


def test_aggressive_text_negative_tone():
    result = analyze_text(
        "this is unacceptable, ridiculous, the worst, terrible, useless, "
        "I hate this awful failure")
    assert result["personality_type"] == "Aggressive"
    assert result["tone"] == "Negative"


def test_multiword_keywords_match():
    """'cant wait' / 'looking forward' could never match single tokens before."""
    scores = _score(preprocess("I can't wait, looking forward to it"), EMOTION_KW)
    assert scores["Excited"] > 0
    confused = _score(preprocess("I don't know"), EMOTION_KW)
    assert confused["Confused"] > 0


def test_no_keyword_match_gives_even_split():
    result = analyze_text("xyzzy plover qwerty")
    values = list(result["personality_scores"].values())
    assert max(values) - min(values) < 1.0


def test_empty_text_does_not_crash():
    result = analyze_text("")
    assert result["word_count"] == 1  # falls back to a neutral token
    assert 0 < result["confidence"] <= 1


def test_chat_matches_whole_words_only():
    # "which" and "this" contain "hi" but must not trigger the greeting.
    assert "personality" in get_chat_response("which personality type am I?").lower()
    assert "Hello" in get_chat_response("hello there")
    assert "Hi there" in get_chat_response("hi")
