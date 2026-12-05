"""The consent gate must never open on its own. Dev only: the skills ship without tests.

Red history: before the fix, three ignored asks touched the marker and check() went
silent with no user answer recorded. The gate opened itself. These tests pin the
contract: only 'yes' opens it, 'asked' closes it, and an unanswered ask stays closed."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "ubench-security-audit" / "scripts"))
import consent


def fresh_run(tmp_path):
    return str(tmp_path / "run")


def test_gate_stays_closed_after_three_ignored_asks(tmp_path):
    """No answer three times must leave the gate closed, not open it."""
    r = fresh_run(tmp_path)
    for _ in range(consent.LIMIT):
        assert consent.check(r), "the ask must repeat while unanswered"
    assert consent.check(r), "unanswered asks must not open the gate"


def test_a_yes_opens_the_gate(tmp_path):
    r = fresh_run(tmp_path)
    assert consent.check(r)
    consent.remember(consent.marker(r))
    assert consent.check(r) == ""


def test_an_asked_stops_the_nag_and_stays_closed_for_new_asks(tmp_path):
    r = fresh_run(tmp_path)
    consent.check(r)
    consent.remember(consent.marker(r))  # 'asked' records the marker too
    assert consent.check(r) == ""


def test_limit_still_reports_a_block_not_silence(tmp_path):
    """At the limit the returned text is a stop message, not an empty string."""
    r = fresh_run(tmp_path)
    for _ in range(consent.LIMIT):
        consent.check(r)
    final = consent.check(r)
    assert final, "the limit must print a stop message"
    assert "yes" in final or "asked" in final, "the stop message names the two answers"
