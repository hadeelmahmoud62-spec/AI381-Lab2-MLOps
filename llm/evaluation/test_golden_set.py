import json
from pathlib import Path

def test_golden_set_has_at_least_20_questions_including_arabic():
    cases=json.loads(Path(__file__).with_name("golden_set.json").read_text(encoding="utf-8"))
    assert len(cases) >= 20
    assert sum(item["language"] == "ar" for item in cases) >= 5
