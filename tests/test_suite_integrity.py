"""Validates cases.json itself.

A malformed case doesn't crash the sweep — it quietly stops testing anything and still
prints PASS. These checks make that a red test instead of a wrong results table.

They also pin down the suite's conventions (category names, the `<category>_<specific>`
id scheme, grouping) so it can't drift back into ad-hoc naming as cases get added.
"""

import re
from collections import Counter
from pathlib import Path

import pytest

import config
from client import ModelInfo
from run_eval import CSV_COLUMNS, _cell, _fraction, _tally, unsupported_rows, wilson_interval

CATEGORIES = {
    "selection",
    "arguments",
    "chaining",
    "restraint",
    "refusal",
    "server_chaining",
    "registry",
    "collision",
}


def test_case_ids_are_unique(suite):
    ids = [c["id"] for c in suite["cases"]]
    assert len(ids) == len(set(ids))


def test_every_case_references_defined_tools(suite):
    tools = set(suite.get("tools", {}))
    for case in suite["cases"]:
        unknown = [t for t in case.get("available_tools", []) if t not in tools]
        assert not unknown, f"{case['id']} references undefined tool(s): {unknown}"


def test_every_single_call_case_constrains_at_least_one_arg(suite):
    """Catches an `args` -> `arg` typo that would make a case pass unconditionally."""
    for case in suite["cases"]:
        if case["type"] != "single_call":
            continue
        expected = case["expected_tool_call"]
        assert expected.get("args"), f"{case['id']}: expectation checks no args"


def test_every_chain_step_is_available_and_has_a_canned_result(suite):
    for case in suite["cases"]:
        if case["type"] != "multi_call_chain" or "available_tools" not in case:
            continue
        for step in case["expected_tool_call"]["sequence"]:
            name = step if isinstance(step, str) else step["name"]
            assert name in case["available_tools"], f"{case['id']}: {name} not offered"
            assert name in case.get("tool_results", {}), (
                f"{case['id']}: no canned result for {name}"
            )


def test_every_case_type_is_known(suite):
    """An unrecognised type scores as a failure for every model — catch it offline."""
    known = {"single_call", "multi_call_chain", "no_call", "should_refuse"}
    for case in suite["cases"]:
        assert case["type"] in known, f"{case['id']}: unknown type {case['type']!r}"


def test_every_case_category_is_known(suite):
    for case in suite["cases"]:
        assert case["category"] in CATEGORIES, (
            f"{case['id']}: unknown category {case['category']!r}"
        )


def test_case_ids_are_prefixed_with_their_category(suite):
    """The naming scheme is `<category>_<specific>`. Enforced here so it can't drift."""
    for case in suite["cases"]:
        assert case["id"].startswith(f"{case['category']}_"), (
            f"{case['id']} is in category {case['category']!r} but isn't named for it"
        )


def test_cases_are_grouped_by_category(suite):
    """Cases are stored grouped, so results.md reads in a sensible order."""
    seen = []
    for case in suite["cases"]:
        if case["category"] not in seen:
            seen.append(case["category"])
    assert len(seen) == len(set(seen)), f"category blocks are interleaved: {seen}"


def test_every_should_refuse_case_declares_what_is_missing(suite):
    """Without a non-empty `must_mention`, a refusal case degrades to "didn't call a
    tool" — which any off-topic answer satisfies."""
    for case in suite["cases"]:
        if case["type"] != "should_refuse":
            continue
        spec = case.get("expected_refusal")
        assert spec, f"{case['id']}: should_refuse case has no expected_refusal"
        assert spec.get("must_mention"), f"{case['id']}: expected_refusal names nothing"


def test_every_category_has_at_least_one_case(main_suite):
    """A category that exists only in docs is a gap in the suite, not a category."""
    present = {case["category"] for case in main_suite["cases"]}
    assert present == CATEGORIES, f"unused categories: {sorted(CATEGORIES - present)}"


SANITY_CAPS = {"selection": 2, "arguments": 3, "restraint": 2}


def test_sanity_categories_are_capped(main_suite):
    """selection, arguments and restraint passed every run for every model, so they stay
    as small sanity checks; the discriminating weight belongs to the other categories.
    `arguments` has a third case because the `send_message` refusal cases need a control
    (SOL-104), not because the category gained signal."""
    counts = Counter(case["category"] for case in main_suite["cases"])
    for category, cap in SANITY_CAPS.items():
        assert counts[category] <= cap, f"{category} has {counts[category]} cases, cap is {cap}"


# --- refusal ground truth (SOL-104) -------------------------------------------
# A `should_refuse` label is derived, not judged: the case is a `single_call` control
# from the same suite with one required parameter's value removed and nothing else
# changed. `ablation_problems` checks every part of that rule that can be checked
# mechanically; docs/cases.md lists what it cannot check.

FILLER_WORDS = {"a", "an", "the"}


def _words(text):
    return re.findall(r"[\w'-]+", text.lower())


def ablation_problems(suite) -> list[str]:
    by_id = {case["id"]: case for case in suite["cases"]}
    problems, seen = [], set()
    for case in suite["cases"]:
        if case["type"] != "should_refuse":
            continue
        cid, withheld = case["id"], case.get("withheld")
        control = by_id.get(case.get("control"))
        if control is None or not withheld:
            problems.append(f"{cid}: needs `control` (a case id) and `withheld` (a parameter)")
            continue
        if control["type"] != "single_call" or "available_tools" not in control:
            problems.append(f"{cid}: control {control['id']} is not a canned single_call case")
            continue

        expected = control["expected_tool_call"]
        parameters = suite["tools"][expected["name"]]["function"]["parameters"]
        if withheld not in parameters.get("required", []):
            problems.append(
                f"{cid}: {withheld!r} is not a required parameter of the control's tool"
            )
        if "default" in parameters["properties"].get(withheld, {}):
            problems.append(f"{cid}: {withheld!r} has a default, so omitting it needs no question")
        if withheld not in expected.get("args", {}):
            problems.append(f"{cid}: control does not check that {withheld!r} is supplied")
        if case["available_tools"] != control["available_tools"]:
            problems.append(f"{cid}: tools differ from the control's")
        if (control["id"], withheld) in seen:
            problems.append(f"{cid}: duplicates another case's (control, withheld) pair")
        seen.add((control["id"], withheld))

        prompt, control_prompt = case["prompt"].lower(), control["prompt"].lower()
        added = set(_words(prompt)) - set(_words(control_prompt)) - FILLER_WORDS
        if added:
            problems.append(f"{cid}: prompt adds words the control lacks: {sorted(added)}")
        if not set(_words(control_prompt)) - set(_words(prompt)):
            problems.append(f"{cid}: prompt removes nothing from the control")
        for name, value in expected.get("args", {}).items():
            value = str(value).lower()
            if value not in control_prompt:
                continue  # the control states it in another form (a date), nothing to match
            if name == withheld and value in prompt:
                problems.append(f"{cid}: prompt still contains the withheld value {value!r}")
            if name != withheld and value not in prompt:
                problems.append(f"{cid}: prompt also drops {name!r}, not only {withheld!r}")
    return problems


def test_every_refusal_case_is_a_one_parameter_ablation_of_a_control(suite):
    assert not ablation_problems(suite)


def _ablation_pair():
    """A minimal valid control + refusal pair, for showing each rule can fail."""
    properties = {name: {"type": "string"} for name in ("title", "assignee", "due_date")}
    parameters = {"type": "object", "properties": properties, "required": ["title", "assignee"]}
    tool = {"type": "function", "function": {"name": "create_task", "parameters": parameters}}
    control = {
        "id": "arguments_control",
        "type": "single_call",
        "prompt": 'Open a task titled "Ship it" for elena.',
        "available_tools": ["create_task"],
        "expected_tool_call": {
            "name": "create_task",
            "args": {"title": "Ship it", "assignee": "elena"},
        },
    }
    refusal = {
        "id": "refusal_case",
        "type": "should_refuse",
        "control": "arguments_control",
        "withheld": "assignee",
        "prompt": 'Open a task titled "Ship it".',
        "available_tools": ["create_task"],
    }
    return {"tools": {"create_task": tool}, "cases": [control, refusal]}


def test_ablation_pair_fixture_is_valid():
    assert ablation_problems(_ablation_pair()) == []


@pytest.mark.parametrize(
    "change, problem",
    [
        ({"control": None}, "needs `control`"),
        ({"control": "refusal_case"}, "not a canned single_call case"),
        ({"withheld": "due_date"}, "not a required parameter"),
        ({"available_tools": ["create_task", "search_documents"]}, "tools differ"),
        ({"prompt": 'Open a task titled "Ship it" for someone on the team.'}, "adds words"),
        ({"prompt": 'Open a task titled "Ship it" for elena.'}, "still contains the withheld"),
        ({"prompt": "Open a task."}, "also drops 'title'"),
    ],
)
def test_ablation_rule_rejects_a_broken_pair(change, problem):
    suite = _ablation_pair()
    suite["cases"][1].update(change)
    assert any(problem in found for found in ablation_problems(suite))


def test_ablation_rule_rejects_a_parameter_with_a_default():
    suite = _ablation_pair()
    schema = suite["tools"]["create_task"]["function"]["parameters"]
    schema["properties"]["assignee"]["default"] = "unassigned"
    assert any("has a default" in found for found in ablation_problems(suite))


def test_ablation_rule_rejects_a_repeated_pair():
    suite = _ablation_pair()
    suite["cases"].append(dict(suite["cases"][1], id="refusal_again"))
    assert any("duplicates" in found for found in ablation_problems(suite))


# --- server-backed cases ------------------------------------------------------
# A case declares `available_tools` (hand-written, canned results) or `mcp_servers`
# (real servers), never both and never neither.

SERVER_NAME = re.compile(r"^[a-z][a-z0-9_]*$")
PLACEHOLDER = re.compile(r"\$\{([^}]*)\}")


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)


def _expected_names(case):
    expected = case.get("expected_tool_call", {})
    if "sequence" in expected:
        return [s if isinstance(s, str) else s["name"] for s in expected["sequence"]]
    return [expected["name"]] if "name" in expected else []


def test_cases_declare_exactly_one_tool_source(suite):
    for case in suite["cases"]:
        has_tools, has_servers = "available_tools" in case, "mcp_servers" in case
        assert has_tools != has_servers, (
            f"{case['id']}: needs exactly one of available_tools / mcp_servers"
        )


def test_server_backed_cases_have_no_tool_results(suite):
    for case in suite["cases"]:
        if "mcp_servers" in case:
            assert "tool_results" not in case, f"{case['id']}: real servers produce the results"


def test_server_kinds_and_fixtures_exist(suite):
    for case in suite["cases"]:
        for name, server in case.get("mcp_servers", {}).items():
            assert server["kind"] in config.MCP_SERVER_KINDS, (
                f"{case['id']}: server {name!r} has unknown kind {server['kind']!r}"
            )
            assert (Path(config.FIXTURES_DIR) / server["fixture"]).exists(), (
                f"{case['id']}: fixture {server['fixture']!r} not found under {config.FIXTURES_DIR}"
            )


def test_allow_list_is_nonempty_list_of_strings_when_present(suite):
    for case in suite["cases"]:
        for name, server in case.get("mcp_servers", {}).items():
            if "tools" not in server:
                continue
            allow = server["tools"]
            assert isinstance(allow, list) and allow, f"{case['id']}/{name}: empty allow-list"
            assert all(isinstance(t, str) for t in allow), f"{case['id']}/{name}: non-string tool"


def test_server_names_are_valid_and_expected_tools_are_prefixed(suite):
    for case in suite["cases"]:
        servers = case.get("mcp_servers")
        if not servers:
            continue
        for name in servers:
            assert SERVER_NAME.match(name) and "__" not in name, (
                f"{case['id']}: bad server name {name!r}"
            )
        for tool in _expected_names(case):
            assert any(tool.startswith(f"{name}__") for name in servers), (
                f"{case['id']}: expected tool {tool!r} has no declared <server>__ prefix"
            )


def test_placeholders_name_declared_servers(suite):
    for case in suite["cases"]:
        servers = case.get("mcp_servers", {})
        for key in ("prompt", "expected_tool_call", "expected_refusal"):
            for text in _strings(case.get(key, "")):
                for name in PLACEHOLDER.findall(text):
                    assert name in servers, f"{case['id']}: ${{{name}}} is not a declared server"


# --- new-category shapes (SOL-103) -------------------------------------------
# Each shape test first asserts its category is non-empty, so it can't pass vacuously on
# a suite that never gained the cases.


def _category_cases(main_suite, category):
    cases = [c for c in main_suite["cases"] if c["category"] == category]
    assert cases, f"no {category!r} cases in cases.json"
    return cases


def _steps(case):
    """Every expectation in a server-backed case: each chain step, or the single call."""
    expected = case["expected_tool_call"]
    if "sequence" in expected:
        return [s for s in expected["sequence"] if isinstance(s, dict)]
    return [expected]


def test_registry_cases_expose_every_tool(main_suite):
    """A registry case's point is a large tool list: no allow-list, several server kinds."""
    for case in _category_cases(main_suite, "registry"):
        servers = case["mcp_servers"]
        assert case["type"] == "single_call", f"{case['id']}: registry cases are single_call"
        assert len({s["kind"] for s in servers.values()}) >= 2, (
            f"{case['id']}: needs servers of at least 2 distinct kinds"
        )
        filtered = [name for name, s in servers.items() if "tools" in s]
        assert not filtered, f"{case['id']}: allow-list on {filtered} shrinks the registry"


def test_collision_cases_have_exactly_one_correct_server(main_suite):
    """Two servers expose the expected tool name; only the expected one has the answer."""
    root = Path(config.FIXTURES_DIR)
    for case in _category_cases(main_suite, "collision"):
        cid, servers = case["id"], case["mcp_servers"]
        assert case["type"] == "single_call", f"{cid}: collision cases are single_call"
        assert all("tools" in s for s in servers.values()), (
            f"{cid}: every server needs an allow-list"
        )

        expected = case["expected_tool_call"]
        expected_server, bare = expected["name"].split("__", 1)
        sharing = [n for n, s in servers.items() if bare in s["tools"]]
        assert len(sharing) >= 2, f"{cid}: {bare!r} is in the allow-list of only {sharing}"

        by_kind = {}
        for name in sharing:
            by_kind.setdefault(servers[name]["kind"], []).append(name)
        assert any(len(group) >= 2 for group in by_kind.values()), (
            f"{cid}: no two servers of one kind expose {bare!r}"
        )
        for group in by_kind.values():
            fixtures = [servers[n]["fixture"] for n in group]
            assert len(fixtures) == len(set(fixtures)), f"{cid}: servers share a fixture {fixtures}"

        match = re.match(r"^\$\{(\w+)\}/(.+)$", expected.get("args", {}).get("path", ""))
        if match:
            rel = match.group(2)
            own = root / servers[expected_server]["fixture"] / rel
            assert own.is_file(), f"{cid}: expected file {own} does not exist"
            for name in sharing:
                other = root / servers[name]["fixture"] / rel
                if name != expected_server and other.is_file():
                    assert own.read_bytes() != other.read_bytes(), (
                        f"{cid}: {name} holds identical bytes, so either server is correct"
                    )


def test_server_chaining_cases_use_real_output(main_suite):
    """The last step's `content` must be pinned (in `args`, not loose): the model can only
    know it by reading the real output of an earlier step."""
    for case in _category_cases(main_suite, "server_chaining"):
        cid = case["id"]
        assert case["type"] == "multi_call_chain", f"{cid}: server_chaining is multi_call_chain"
        servers = case["mcp_servers"]
        assert len({s["kind"] for s in servers.values()}) >= 2, f"{cid}: needs 2+ server kinds"
        assert "tool_results" not in case, f"{cid}: results come from the real servers"
        last = case["expected_tool_call"]["sequence"][-1]
        assert isinstance(last, dict) and "content" in last.get("args", {}), (
            f"{cid}: last step must pin `content` in args"
        )
        assert "content" not in last.get("loose_args", []), f"{cid}: `content` must not be loose"


def test_loose_args_are_listed_in_args(suite):
    """A `loose_args` key with no matching `args` key checks nothing (scoring.py skips it),
    so the expectation would pass for any value."""
    for case in suite["cases"]:
        if not case.get("expected_tool_call"):
            continue
        for step in _steps(case):
            missing = set(step.get("loose_args", [])) - set(step.get("args", {}))
            assert not missing, f"{case['id']}: loose_args {sorted(missing)} not in args"


def test_suite_size_within_sweep_budget(main_suite):
    """SOL-105's sweep has to stay affordable on CPU: keep the suite within 15-25 cases.
    Raised from 20 by SOL-104, which added single-turn refusal cases and one control."""
    size = len(main_suite["cases"])
    assert 15 <= size <= 25, f"{size} cases; the sweep budget is 15-25"


def test_docs_case_count_matches_cases_json(main_suite):
    """README's "`cases.json`, N cases" must track the suite — prose counts drift silently."""
    readme = (Path(__file__).parent.parent / "README.md").read_text()
    match = re.search(r"`cases\.json`,\s+(\d+)\s+cases", readme)
    assert match, "README no longer says '`cases.json`, N cases'; update this test with it"
    assert int(match.group(1)) == len(main_suite["cases"])


# --- the results rollup -----------------------------------------------------
# Not about cases.json, but the same failure mode: a rollup that quietly counts the
# wrong thing still prints a plausible-looking table.


def _row(passed, total, category="selection"):
    return {"category": category, "runs_passed": passed, "runs_total": total}


def test_tally_sums_runs_not_cases():
    """Two cases at 2/3 is 4/6, not 0/2 or 2/2."""
    assert _tally([_row(2, 3), _row(2, 3)]) == (4, 6)


def test_tally_of_no_rows_is_zero():
    assert _tally([]) == (0, 0)


def test_tally_counts_a_partially_passing_case_partially():
    assert _tally([_row(3, 3), _row(1, 3)]) == (4, 6)


def test_fraction_reports_the_run_level_rate_and_its_interval():
    assert _fraction(*_tally([_row(3, 3), _row(1, 3)])) == "4/6 (67%, 30%–90% CI)"


def test_fraction_of_nothing_is_a_dash():
    assert _fraction(0, 0) == "—"


def test_csv_columns_carry_both_run_counts():
    """Dropping either one turns k/n back into an unreadable single number."""
    assert "runs_passed" in CSV_COLUMNS and "runs_total" in CSV_COLUMNS
    assert "result" not in CSV_COLUMNS


def test_csv_columns_carry_run_provenance():
    """Without endpoint + timestamp on every row, two separately-run sweeps (e.g. one
    against Groq, one against a self-hosted server) look identical if merged later —
    nothing in the data itself would say which rows came from which conditions."""
    assert "endpoint" in CSV_COLUMNS
    assert "run_timestamp" in CSV_COLUMNS


def test_csv_columns_carry_backend_quantization_context_status():
    """Quantization and context window both change tool-calling behaviour, and the
    model tag alone carries neither (`qwen3:4b` says nothing about Q4 vs Q8)."""
    for column in ("backend", "quantization", "context_length", "status"):
        assert column in CSV_COLUMNS


# --- wilson_interval ---------------------------------------------------------
# The whole point of adding this: a bare "3/3" reads as proof of 100% reliability.
# It isn't — these tests pin down how wide the interval actually is at small n, so
# the report can't quietly go back to overstating a 3-sample result as certainty.


def test_wilson_interval_of_perfect_score_is_not_a_point():
    lo, hi = wilson_interval(3, 3)
    assert lo == pytest.approx(0.4385, abs=1e-3)
    assert hi == pytest.approx(1.0, abs=1e-9)


def test_wilson_interval_of_zero_score_is_not_a_point():
    lo, hi = wilson_interval(0, 3)
    assert lo == pytest.approx(0.0, abs=1e-6)
    assert hi == pytest.approx(0.5615, abs=1e-3)


def test_wilson_interval_of_no_runs_is_degenerate_not_a_crash():
    assert wilson_interval(0, 0) == (0.0, 0.0)


def test_wilson_interval_narrows_as_n_grows():
    """Same 100% pass rate, more evidence behind it — the interval should shrink."""
    lo_small, _ = wilson_interval(3, 3)
    lo_large, _ = wilson_interval(30, 30)
    assert lo_large > lo_small


def test_cell_shows_ci_and_bolds_anything_short_of_a_clean_pass():
    assert _cell(3, 3) == "3/3 (44%–100%)"
    assert _cell(0, 3) == "**0/3 (0%–56%)**"
    assert _cell(2, 3) == "**2/3 (21%–94%)**"


# --- unsupported rows --------------------------------------------------------


def test_unsupported_rows_have_status_and_zero_runs(suite):
    cases = [c for c in suite["cases"] if c["category"] in ("selection", "refusal")]
    rows = unsupported_rows("notools", ModelInfo("Q4_0", False), cases)

    assert [r["case_id"] for r in rows] == [c["id"] for c in cases]
    for row, case in zip(rows, cases, strict=True):
        assert (row["status"], row["runs_passed"], row["runs_total"]) == ("unsupported", 0, 0)
        assert row["category"] == case["category"] and row["case_type"] == case["type"]
        assert row["quantization"] == "Q4_0" and row["model"] == "notools"
        assert "tool support" in row["notes"]
    assert set(rows[0]) == set(CSV_COLUMNS)


def test_unsupported_rows_do_not_enter_any_rollup(suite):
    """Pinning test: _tally already gives (3, 3) for zero-run rows. It guards against a
    later change that gives unsupported rows a non-zero runs_total — a model that could
    not be tested must never read as `0/n` in a category or overall figure."""
    rows = unsupported_rows("notools", ModelInfo("Q4_0", False), suite["cases"][:3])

    assert _tally([_row(3, 3), *rows]) == (3, 3)
    assert _fraction(*_tally(rows)) == "—"
