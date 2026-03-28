"""Tests for typo generation."""

from humantype.typos import inject_typos, needs_shift, base_key


def test_no_typos_at_zero_rate():
    actions = inject_typos("hello world", typo_rate=0.0)
    chars = [a["char"] for a in actions if a["type"] == "char"]
    assert "".join(chars) == "hello world"


def test_typos_include_backspaces():
    # With 100% typo rate, every eligible char should produce backspaces
    actions = inject_typos("abcdef", typo_rate=1.0)
    backspaces = [a for a in actions if a["type"] == "backspace"]
    assert len(backspaces) > 0


def test_typos_include_pauses():
    actions = inject_typos("abcdef", typo_rate=1.0)
    pauses = [a for a in actions if a["type"] == "pause"]
    assert len(pauses) > 0


def test_needs_shift():
    assert needs_shift("A") is True
    assert needs_shift("!") is True
    assert needs_shift("a") is False
    assert needs_shift("1") is False


def test_base_key():
    assert base_key("A") == "a"
    assert base_key("!") == "1"
    assert base_key("a") == "a"
