import pytest

from shared import spend


@pytest.fixture(autouse=True)
def ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(spend, "LEDGER", tmp_path / "spend.json")


def test_fresh_day_gets_per_run_cap():
    assert spend.remaining_budget() == spend.PER_RUN_USD


def test_daily_cap_shrinks_then_blocks():
    spend.record_spend(4.80)
    assert spend.remaining_budget() == pytest.approx(0.20)
    spend.record_spend(0.30)  # overshoot must not go negative
    assert spend.remaining_budget() == 0


def test_corrupt_ledger_fails_loudly():
    spend.LEDGER.write_text("not json")
    with pytest.raises(ValueError):
        spend.remaining_budget()
