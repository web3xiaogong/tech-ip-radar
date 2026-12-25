"""Tests for YAML-based failure diagnosis engine."""
import os
import pytest
from app.core.failure_engine import FailureEngine


@pytest.fixture
def engine():
    rules_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app", "failure_modes")
    return FailureEngine(rules_dir=rules_dir)


def test_engine_loads_rules(engine):
    rules = engine.list_rules()
    assert len(rules) >= 4
    rule_ids = {r["id"] for r in rules}
    assert "F1" in rule_ids
    assert "F3" in rule_ids
    assert "F5" in rule_ids
    assert "F7" in rule_ids


def test_f1_detects_definition_start(engine):
    text = "什么是AI Agent？AI Agent是一种智能系统，它能够自主完成各种任务。本文将详细介绍AI Agent的定义和分类。"
    diagnoses = engine.run_diagnosis(text)
    f1_found = any(d.risk_code == "F1" for d in diagnoses)
    assert f1_found, "F1 should detect definition-style opening"


def test_f1_passes_narrative_content(engine):
    text = "上个月我的自动化系统崩了3次，每次都是同一个问题——Agent的决策链断了。我踩了很多坑，最终找到了解决方案。"
    diagnoses = engine.run_diagnosis(text)
    f1_found = any(d.risk_code == "F1" for d in diagnoses)
    assert not f1_found, "F1 should not trigger on narrative content"


def test_f3_detects_no_subject(engine):
    text = "自动化工作流应该包含以下步骤：第一步设计流程，第二步选择工具，第三步测试验证，第四步部署上线。这是一个标准的自动化流程设计方法论。"
    diagnoses = engine.run_diagnosis(text)
    f3_found = any(d.risk_code == "F3" for d in diagnoses)
    assert f3_found, "F3 should detect lack of narrative subject"


def test_f7_detects_platform_mismatch(engine):
    text = "综上所述，本文详细介绍了AI Agent的发展历程和技术原理。" * 5
    diagnoses = engine.run_diagnosis(text, platform="x")
    f7_found = any(d.risk_code == "F7" for d in diagnoses)
    assert f7_found, "F7 should detect formal tone for X platform"


def test_diagnosis_has_fix_suggestion(engine):
    text = "什么是AI Agent？AI Agent是一种智能系统。"
    diagnoses = engine.run_diagnosis(text)
    for d in diagnoses:
        assert d.fix_suggestion, "Each diagnosis should have a fix suggestion"
