"""Tests for compliance scanner across platforms."""
import os
import pytest
from app.core.compliance_scanner import ComplianceScanner


@pytest.fixture
def scanner():
    rules_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app", "compliance_rules")
    return ComplianceScanner(rules_dir=rules_dir)


def test_high_risk_content(scanner):
    text = "这个量化策略稳赚不赔，每天收益5%，零风险投资"
    result = scanner.scan(text, "zhihu")
    assert result.risk_level == "high"
    assert result.total_score >= 20


def test_clean_content(scanner):
    text = "本文介绍一个开源的自动化研究工具，用于提升日常工作效率"
    result = scanner.scan(text, "zhihu")
    assert result.risk_level in ("pass", "low")


def test_medium_risk_content(scanner):
    text = "这篇投资建议文章教你一个赚钱方法"
    result = scanner.scan(text, "zhihu")
    assert result.total_score >= 10


def test_xiaohongshu_strict(scanner):
    text = "加我微信了解更多DeFi挖矿策略"
    result = scanner.scan(text, "xiaohongshu")
    assert result.risk_level == "high"
    # Should flag both platform-specific and web3 level violation
    assert len(result.flagged_terms) > 0


def test_x_lenient_web3(scanner):
    text = "链上数据显示DeFi协议TVL上升，Web3市场回暖"
    result = scanner.scan(text, "x")
    # X allows up to Level 4, so Level 3 terms should be fine
    web3_flags = [f for f in result.flagged_terms if "web3_level" in f.get("risk", "")]
    assert len(web3_flags) == 0


def test_zhihu_web3_level_violation(scanner):
    text = "链上数据显示DeFi协议TVL上升，加密市场回暖"
    result = scanner.scan(text, "zhihu")
    # Zhihu max level is 2, so Level 3 terms (链上数据, DeFi, 加密市场) should be flagged
    web3_flags = [f for f in result.flagged_terms if "web3_level" in f.get("risk", "")]
    assert len(web3_flags) > 0


def test_suggestions_provided(scanner):
    text = "套利策略保本保息"
    result = scanner.scan(text, "zhihu")
    assert len(result.suggestions) > 0


def test_pattern_matching(scanner):
    text = "本策略年化收益率达到35.5%"
    result = scanner.scan(text, "zhihu")
    pattern_flags = [f for f in result.flagged_terms if f.get("risk") == "pattern"]
    assert len(pattern_flags) > 0
