import json
import re
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class ScanResult:
    risk_level: str  # "high" / "medium" / "low" / "pass"
    total_score: int
    flagged_terms: List[Dict[str, str]]  # [{"term": ..., "risk": ..., "weight": ...}]
    suggestions: List[str]
    platform: str


# Web3 expression levels
WEB3_EXPRESSION_LEVELS = {
    1: {"name": "安全", "terms": ["自动化研究", "数据系统", "信号监控", "数据分析", "自动化工具"]},
    2: {"name": "中性", "terms": ["量化研究", "市场信号", "交易系统", "策略回测", "数据驱动"]},
    3: {"name": "Web3", "terms": ["链上数据", "加密市场", "DeFi", "Web3", "区块链应用"]},
    4: {"name": "高风险", "terms": ["套利", "空投", "token", "挖矿", "ICO", "代币"]},
}

# Platform max tolerable Web3 expression level
PLATFORM_MAX_WEB3_LEVEL: Dict[str, int] = {
    "x": 4,
    "zhihu": 2,
    "bilibili": 2,
    "xiaohongshu": 1,
    "wechat": 1,
}


class ComplianceScanner:
    def __init__(self, rules_dir: Optional[str] = None):
        if rules_dir is None:
            rules_dir = str(Path(__file__).parent.parent / "compliance_rules")
        self.rules_dir = Path(rules_dir)
        self._keywords: Dict[str, List[str]] = {}
        self._patterns: List[Dict] = []
        self._platform_rules: Dict = {}
        self._load_rules()

    def _load_rules(self):
        kw_path = self.rules_dir / "keywords.json"
        if kw_path.exists():
            with open(kw_path, "r", encoding="utf-8") as f:
                self._keywords = json.load(f)

        pat_path = self.rules_dir / "patterns.json"
        if pat_path.exists():
            with open(pat_path, "r", encoding="utf-8") as f:
                self._patterns = json.load(f)

        pr_path = self.rules_dir / "platform_rules.json"
        if pr_path.exists():
            with open(pr_path, "r", encoding="utf-8") as f:
                self._platform_rules = json.load(f)

    def scan(self, text: str, platform: str) -> ScanResult:
        total_score = 0
        flagged: List[Dict[str, str]] = []
        suggestions: List[str] = []

        # 1. Keyword matching
        for term in self._keywords.get("high_risk_keywords", []):
            if term in text:
                total_score += 10
                flagged.append({"term": term, "risk": "high", "weight": "10"})

        for term in self._keywords.get("medium_risk_keywords", []):
            if term in text:
                total_score += 5
                flagged.append({"term": term, "risk": "medium", "weight": "5"})

        for term in self._keywords.get("low_risk_keywords", []):
            if term in text:
                total_score += 1
                flagged.append({"term": term, "risk": "low", "weight": "1"})

        # 2. Pattern matching
        for pat_entry in self._patterns:
            pattern = pat_entry.get("pattern", "")
            weight = pat_entry.get("weight", 5)
            try:
                if re.search(pattern, text):
                    total_score += weight
                    flagged.append({"term": f"pattern:{pat_entry.get('name', pattern)}", "risk": "pattern", "weight": str(weight)})
            except re.error:
                pass

        # 3. Platform-specific rules
        platform_config = self._platform_rules.get(platform, {})
        for term in platform_config.get("forbidden_keywords", []):
            if term in text:
                total_score += 10
                flagged.append({"term": term, "risk": "platform_forbidden", "weight": "10"})

        # 4. Web3 expression level check
        max_level = PLATFORM_MAX_WEB3_LEVEL.get(platform, 2)
        for level in sorted(WEB3_EXPRESSION_LEVELS.keys(), reverse=True):
            if level > max_level:
                for term in WEB3_EXPRESSION_LEVELS[level]["terms"]:
                    if term in text:
                        total_score += 8
                        flagged.append({"term": term, "risk": f"web3_level_{level}_exceeds_platform_max_{max_level}", "weight": "8"})
                        suggestions.append(f"替换 '{term}' 为 Level {max_level} 以下的表达")

        # 5. Determine risk level
        if total_score >= 20:
            risk_level = "high"
            suggestions.insert(0, "内容风险过高，建议拦截或大幅修改")
        elif total_score >= 10:
            risk_level = "medium"
            suggestions.insert(0, "内容存在中等风险，建议人工复核或替换敏感词")
        elif total_score > 0:
            risk_level = "low"
        else:
            risk_level = "pass"

        return ScanResult(
            risk_level=risk_level,
            total_score=total_score,
            flagged_terms=flagged,
            suggestions=suggestions,
            platform=platform,
        )

    def get_web3_safe_alternatives(self, term: str, target_level: int) -> List[str]:
        """Suggest safer alternatives for a Web3 term."""
        alternatives = []
        for level in range(1, target_level + 1):
            alternatives.extend(WEB3_EXPRESSION_LEVELS.get(level, {}).get("terms", []))
        return alternatives
