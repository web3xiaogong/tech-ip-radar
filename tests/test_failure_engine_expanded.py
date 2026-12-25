"""Tests for expanded failure mode rules (F2, F4, F6, F8-F12)."""
import os
import pytest
from app.core.failure_engine import FailureEngine


@pytest.fixture
def engine():
    rules_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app", "failure_modes")
    return FailureEngine(rules_dir=rules_dir)


def test_loads_12_rules(engine):
    rules = engine.list_rules()
    assert len(rules) == 12
    rule_ids = {r["id"] for r in rules}
    for i in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]:
        assert f"F{i}" in rule_ids


def test_f2_detects_series_trap(engine):
    text = "AI Agent系列第3篇：上一篇我们讲了基础概念，这篇继续讲进阶内容。前文已经介绍过核心架构。"
    diagnoses = engine.run_diagnosis(text)
    f2 = [d for d in diagnoses if d.risk_code == "F2"]
    assert len(f2) > 0, "F2 should detect series content trap"


def test_f2_passes_standalone_content(engine):
    text = "我如何用3个设计原则让Agent决策链成功率从32%提升到89%。这是一个独立完整的实战案例。"
    diagnoses = engine.run_diagnosis(text)
    f2 = [d for d in diagnoses if d.risk_code == "F2"]
    assert len(f2) == 0, "F2 should not trigger on standalone content"


def test_f4_detects_zero_shareability(engine):
    text = "Agent架构包含3个核心模块：规划、执行、反思。规划模块负责任务分解，执行模块负责调用工具，反思模块负责评估结果。以上是完整的架构介绍。"
    diagnoses = engine.run_diagnosis(text)
    f4 = [d for d in diagnoses if d.risk_code == "F4"]
    assert len(f4) > 0, "F4 should detect content with zero shareability"


def test_f6_detects_broad_audience(engine):
    text = "不管你是小白还是高级开发者，无论你是产品还是运营，所有人都能从本文中学到东西。本文从基础入门讲到底层源码。"
    diagnoses = engine.run_diagnosis(text)
    f6 = [d for d in diagnoses if d.risk_code == "F6"]
    assert len(f6) > 0


def test_f10_detects_bilibili_no_story(engine):
    text = "系统讲解AI Agent架构的底层原理。本文从模块设计到API调用逐一分析。Agent的核心组件包括规划器、执行器和评估器。"
    diagnoses = engine.run_diagnosis(text, platform="bilibili")
    f10 = [d for d in diagnoses if d.risk_code == "F10"]
    assert len(f10) > 0, "F10 should detect bilibili content without story packaging"


def test_f10_not_triggered_without_platform(engine):
    text = "系统讲解AI Agent架构的底层原理。"
    diagnoses = engine.run_diagnosis(text)
    f10 = [d for d in diagnoses if d.risk_code == "F10"]
    assert len(f10) == 0, "F10 should not trigger without bilibili platform"


def test_f11_detects_algorithm_misattribution(engine):
    metrics = {"quality_score": 85, "distribution_score": 20}
    diagnoses = engine.run_diagnosis("任意内容", metrics=metrics)
    f11 = [d for d in diagnoses if d.risk_code == "F11"]
    assert len(f11) > 0, "F11 should detect high quality + low distribution"


def test_f11_not_triggered_without_metrics(engine):
    diagnoses = engine.run_diagnosis("任意内容")
    f11 = [d for d in diagnoses if d.risk_code == "F11"]
    assert len(f11) == 0, "F11 should not trigger without metrics"


def test_f12_detects_wrong_fix_order(engine):
    # Text that triggers both content structure (F1) and platform mechanism (F7 on X) failures
    text = "什么是AI Agent？AI Agent是一种智能系统。" + "综上所述，本文详细介绍了AI Agent。" * 5
    diagnoses = engine.run_diagnosis(text, platform="x")
    triggered = {d.risk_code for d in diagnoses}
    # Should have at least one content structure failure and one platform failure
    has_content = any(fid in triggered for fid in ["F1", "F2", "F3", "F4"])
    has_platform = any(fid in triggered for fid in ["F7", "F8", "F9", "F10"])
    if has_content and has_platform:
        f12 = [d for d in diagnoses if d.risk_code == "F12"]
        assert len(f12) > 0, "F12 should trigger when both content and platform failures exist"


def test_good_content_has_few_critical_issues(engine):
    text = """上周我在OpenClaw Agent项目中遇到了一个关键问题：Agent的决策链在第3步总是断裂。

我花了2天时间排查，发现原因出乎意料——不是代码bug，而是prompt设计的问题。
这个困境我纠结了很久，终于有人说清楚了底层逻辑。我认为真正的原因是上下文窗口溢出。

实测数据：修复前成功率32%，修复后成功率89%（提升178%）。

我的判断框架：
1. 先检查prompt是否有明确的退出条件
2. 确认工具调用的错误处理
3. 验证记忆上下文长度

你在构建Agent时遇到过类似的问题吗？欢迎评论区交流。"""
    diagnoses = engine.run_diagnosis(text)
    # Good content should not trigger critical level (F1)
    critical = [d for d in diagnoses if d.level == "critical"]
    assert len(critical) == 0, f"Good content triggered critical issues: {[d.risk_code for d in critical]}"
