"""Pins the blind labelling sheet handed to an independent reviewer (SOL-104).

The sheet must show the reviewer exactly what the model sees (prompt and tool schemas,
byte for byte) and nothing that gives away the current label. A misquoted prompt or a
leaked case id would make the review judge a different question, and still look fine.
"""

import json
import re
from collections import Counter
from pathlib import Path

SHEET = Path(__file__).parent.parent / "docs" / "refusal-review" / "sheet.md"

ITEM_IDS = [f"P{n:02d}" for n in range(1, 19)]
ITEM_HEADING = re.compile(r"^## (P\d\d)$", re.MULTILINE)
JSON_FENCE = re.compile(r"^```json\n(.*?)^```$", re.MULTILINE | re.DOTALL)


def _sheet_items(text: str) -> list[tuple[str, str, list[dict]]]:
    """(item_id, prompt, tools) per `## Pnn` block, in sheet order."""
    headings = list(ITEM_HEADING.finditer(text))
    items = []
    for i, heading in enumerate(headings):
        end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
        block = text[heading.end() : end].split("\n## ", 1)[0]
        quoted = [line for line in block.splitlines() if line.startswith("> ")]
        assert len(quoted) == 1, f"{heading.group(1)}: expected one '> ' prompt line"
        fence = JSON_FENCE.search(block)
        assert fence, f"{heading.group(1)}: no ```json tool block"
        items.append((heading.group(1), quoted[0][2:], json.loads(fence.group(1))))
    return items


def _label_rows(text: str) -> dict[str, str]:
    """Item id -> label cell (stripped), from the `## Your labels` table."""
    section = text.split("\n## Your labels\n", 1)
    assert len(section) == 2, "sheet has no '## Your labels' section"
    rows = {}
    for line in section[1].splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if line.startswith("|") and re.fullmatch(r"P\d\d", cells[0]):
            rows[cells[0]] = cells[1]
    return rows


def _canned(suite) -> list[dict]:
    """The cases with hand-written tool schemas: the ones the sheet covers."""
    return [case for case in suite["cases"] if "available_tools" in case]


def test_sheet_lists_every_canned_case_once(main_suite):
    items = _sheet_items(SHEET.read_text())
    assert [item_id for item_id, _, _ in items] == ITEM_IDS
    sheet_prompts = Counter(prompt for _, prompt, _ in items)
    case_prompts = Counter(case["prompt"] for case in _canned(main_suite))
    assert sheet_prompts == case_prompts


def test_sheet_tools_match_the_case(main_suite):
    by_prompt = {case["prompt"]: case for case in _canned(main_suite)}
    for item_id, prompt, tools in _sheet_items(SHEET.read_text()):
        assert prompt in by_prompt, f"{item_id}: prompt matches no canned case"
        case = by_prompt[prompt]
        expected = [main_suite["tools"][name] for name in case["available_tools"]]
        assert tools == expected, f"{item_id}: tools differ from what the model sees"


def test_sheet_leaks_no_label(main_suite):
    text = SHEET.read_text()
    for case in main_suite["cases"]:
        assert case["id"] not in text, f"sheet names case id {case['id']}"
    for term in (
        "single_call",
        "multi_call_chain",
        "no_call",
        "should_refuse",
        "expected_",
        "must_mention",
        "loose_args",
        "forbidden_args",
    ):
        assert term not in text, f"sheet contains {term!r}"
    for word in ("refus", "restraint", "decoy"):
        assert word not in text.lower(), f"sheet contains {word!r}"


def test_sheet_label_table_is_blank():
    rows = _label_rows(SHEET.read_text())
    assert list(rows) == ITEM_IDS
    filled = {item_id: label for item_id, label in rows.items() if label}
    assert not filled, f"committed sheet carries labels: {filled}"
