from pathlib import Path

from test_gap.coverage.cobertura import parse_cobertura
from test_gap.coverage.lcov import parse_lcov


def test_parse_cobertura_fixture():
    data = parse_cobertura(Path("fixtures/python_parser_project/coverage/coverage.xml"))
    assert "parser_project/parser.py" in data
    assert data["parser_project/parser.py"].line_percent is not None


def test_parse_lcov_fixture():
    data = parse_lcov(Path("fixtures/ts_next_like/coverage/lcov.info"))
    assert "lib/session.ts" in data
    assert data["lib/session.ts"].branch_percent == 0

