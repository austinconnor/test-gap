from pathlib import Path

from test_gap.analysis.javascript import analyze_javascript
from test_gap.analysis.python import analyze_python
from test_gap.analysis.tests import analyze_tests


def test_python_analyzer_finds_parser_risk():
    targets = analyze_python(Path("fixtures/python_parser_project"), [Path("fixtures/python_parser_project/parser_project/parser.py")])
    target = next(t for t in targets if t.target.symbol == "parse_recipe")
    assert "parser" in target.risk_tags
    assert target.complexity["branches"] >= 4
    assert target.public_entrypoint


def test_js_analyzer_finds_route_and_auth():
    targets = analyze_javascript(Path("fixtures/ts_next_like"), [Path("fixtures/ts_next_like/lib/session.ts"), Path("fixtures/ts_next_like/app/api/session/route.ts")])
    labels = {t.target.label for t in targets}
    assert "lib/session.ts::validateSession" in labels
    assert any(t.public_entrypoint for t in targets if "route.ts" in t.target.path)


def test_test_analyzer_detects_weak_import_test():
    evidence = analyze_tests(Path("fixtures/weak_tests_project"), [Path("fixtures/weak_tests_project/tests/test_auth.py")])[0]
    assert "no assertions detected" in evidence.weak_indicators

