from test_gap.config import _parse_minimal_yaml


def test_parse_minimal_yaml_config():
    cfg = _parse_minimal_yaml(
        """
source_roots:
  - src
risk:
  fail_risk_above: 90
  custom_sensitive_terms:
    - tenant
prompts:
  agent: codex
  top: 3
"""
    )
    assert cfg.source_roots == ["src"]
    assert cfg.fail_risk_above == 90
    assert cfg.custom_sensitive_terms == ["tenant"]
    assert cfg.prompt_agent == "codex"
    assert cfg.prompt_top == 3

