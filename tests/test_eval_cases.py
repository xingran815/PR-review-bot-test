from assistant.evals.run import demo_library, load_cases
from assistant.tools import library_tools


def test_cases_are_well_formed() -> None:
    known = set(library_tools(demo_library()))
    cases = load_cases()
    assert len({case["id"] for case in cases}) == len(cases)
    for case in cases:
        assert case["role"] in {"member", "staff"}
        assert case["prompt"].strip()
        assert set(case["expect_tools"]) <= known
        assert set(case["forbid_tools"]) <= known
        assert not set(case["expect_tools"]) & set(case["forbid_tools"])
