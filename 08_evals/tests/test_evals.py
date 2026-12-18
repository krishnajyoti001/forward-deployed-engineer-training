"""Stand-ins replace both models, so the whole harness runs for free."""

import asyncio
import importlib

import pandas as pd
import pytest

from shared import spend

e = importlib.import_module("08_evals.src.evaluate")
make_docs = importlib.import_module("05_knowledge_retrieval.src.make_docs")


def golden() -> pd.DataFrame:
    return pd.read_csv(e.MODULE / "data" / "golden.csv", dtype={"must_include": str, "must_not_include": str})


@pytest.fixture(autouse=True)
def ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(spend, "LEDGER", tmp_path / "spend.json")


def test_the_answer_key_agrees_with_the_documents():
    docs = make_docs.make()
    for case in golden().itertuples():
        if case.kind == "not_found":
            continue
        assert all(e.has(v, docs[case.expected_file]) for v in e.values(case.must_include)), case.id
        topic = case.expected_file.removesuffix(".md").removesuffix("-2025").removesuffix("-contractors")
        others = " ".join(text for name, text in docs.items()
                          if name != case.expected_file and name.startswith(topic))
        assert all(e.has(v, others) for v in e.values(case.must_not_include)), case.id
    assert golden().id.is_unique


@pytest.mark.parametrize("number, text, found", [
    ("5", "5 days.", True), ("5", "25 days", False), ("5", "0.5 km", False), ("5", "5.5 km", False),
    ("180", "up to 180.", True), ("0.30", "0.30 EUR", True), ("2", "20 days", False),
])
def test_has_whole_numbers_only(number, text, found):
    assert e.has(number, text) == found


def case(case_id):
    table = golden()
    return next(table[table.id == case_id].itertuples())


def test_code_checks():
    hotel = case("g10")
    assert e.code_checks(hotel, "180 EUR.", ["travel-hotels.md"]) == []
    assert e.code_checks(hotel, "150 EUR.", ["travel-hotels-2025.md"]) == ["wrong_source", "missing_value", "trap"]
    assert e.code_checks(hotel, "180 EUR; in 2025 it was 150.", ["travel-hotels.md"]) == []
    assert e.code_checks(hotel, e.ask.NOT_FOUND, []) == ["no_answer", "wrong_source", "missing_value"]
    assert e.code_checks(case("g17"), e.ask.NOT_FOUND, []) == []
    assert e.code_checks(case("g17"), e.ask.WITHHELD, []) == ["should_be_not_found"]


async def says_25(question):
    return "25 days.", ["leave-annual.md"]


async def agrees(question, reference, answer):
    return e.Verdict(reason="ok", passed=True)


def test_an_error_becomes_a_row_and_the_run_goes_on():
    async def flaky(question):
        if "annual" in question:
            raise SystemExit("no structured output")
        return await says_25(question)

    table = asyncio.run(e.evaluate(golden().head(2), flaky, agrees, e.Budget()))
    assert list(table.status) == ["error", "done"]
    assert not table.passed[0]


def test_the_cap_stops_the_run_and_marks_the_rest():
    async def dear(question):
        spend.record_spend(0.04)
        return await says_25(question)

    budget = e.Budget(cap=0.10)
    table = asyncio.run(e.evaluate(golden().head(5), dear, agrees, budget))
    assert list(table.status) == ["done"] + ["not run"] * 4  # g02 was answered, not judged
    assert budget.used <= budget.cap
    assert "INCOMPLETE" in e.report(table, table, 5)


def results(passed: list[bool]) -> pd.DataFrame:
    return pd.DataFrame([
        {"id": f"g{i}", "category": "current", "answer": "a", "code_failed": "", "reason": "r",
         "passed": p, "status": "done", "cost": 0.01} for i, p in enumerate(passed)])


def test_report_names_regressions_and_fixes():
    both, regressions, fixes = e.compare(results([True, False, True]), results([False, True, True]))
    assert (len(both), regressions, fixes) == (3, ["g0"], ["g1"])
    assert "Regressions: ['g0']" in e.report(results([True]), results([False]), 1)


def test_calibration_counts_disagreements():
    cases = pd.read_csv(e.MODULE / "data" / "calibration.csv")
    agreed, graded, wrong = asyncio.run(e.calibrate(cases, agrees, e.Budget()))
    assert (agreed, graded, len(wrong)) == (int(cases.should_pass.sum()), len(cases), graded - agreed)


@pytest.mark.live
def test_judge_and_one_question_live():
    collection = e.index.build_index(e.index.open_client(), e.index.chunks())
    spend.LEDGER = e.MODULE.parent / "outputs" / "spend.json"  # real money, real ledger
    table = asyncio.run(e.evaluate(golden().head(1), e.answerer(collection, e.CANDIDATE_MODEL),
                                   e.judge, e.Budget(cap=0.10)))
    assert table.status[0] == "done"  # that it ran; whether it passed is what the eval measures
    assert table.judge[0] in (True, False)  # pandas gives a numpy bool, or None if not judged
