import os
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass

import yaml


@dataclass
class Diagnosis:
    risk_code: str
    name: str
    level: str  # low / medium / high / critical
    reason: str
    fix_suggestion: str
    matched_rules: List[str]


@dataclass
class FailureRule:
    id: str
    name: str
    tier: int
    severity: str
    description: str
    detection_type: str
    rules: List[Dict]
    min_matches: int
    fix_suggestion: str


class FailureEngine:
    def __init__(self, rules_dir: Optional[str] = None):
        if rules_dir is None:
            rules_dir = str(Path(__file__).parent.parent / "failure_modes")
        self.rules_dir = Path(rules_dir)
        self._rules: List[FailureRule] = []
        self._load_rules()

    def _load_rules(self):
        if not self.rules_dir.exists():
            return
        for yaml_file in sorted(self.rules_dir.glob("*.yaml")):
            try:
                with open(yaml_file, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                if data:
                    rule = FailureRule(
                        id=data["id"],
                        name=data["name"],
                        tier=data.get("tier", 1),
                        severity=data.get("severity", "medium"),
                        description=data.get("description", ""),
                        detection_type=data.get("detection", {}).get("type", "text_pattern"),
                        rules=data.get("detection", {}).get("rules", []),
                        min_matches=data.get("detection", {}).get("min_matches", 1),
                        fix_suggestion=data.get("fix_suggestion", ""),
                    )
                    self._rules.append(rule)
            except Exception:
                pass

    def _get_text_slice(self, text: str, apply_to: str) -> str:
        if apply_to == "full_text":
            return text
        if apply_to.startswith("first_"):
            pct_str = apply_to.replace("first_", "").replace("_percent", "")
            try:
                pct = int(pct_str) / 100
            except ValueError:
                return text
            end = max(1, int(len(text) * pct))
            return text[:end]
        return text

    def _check_rule(self, text: str, rule_def: Dict, platform: Optional[str] = None) -> bool:
        import re

        # Platform-specific rule
        rule_platform = rule_def.get("platform")
        if rule_platform:
            if not platform or rule_platform != platform:
                return False

        pattern = rule_def.get("pattern", "")
        if not pattern:
            return False

        apply_to = rule_def.get("apply_to", "full_text")
        text_slice = self._get_text_slice(text, apply_to)

        try:
            match = re.search(pattern, text_slice, re.DOTALL)
            return match is not None
        except re.error:
            return False

    def _check_metric(self, rule_def: Dict, metrics: Optional[Dict] = None) -> bool:
        if not metrics:
            return False
        conditions = rule_def.get("conditions", [])
        for cond in conditions:
            field = cond.get("field", "")
            op = cond.get("operator", ">=")
            threshold = cond.get("threshold", 0)
            value = metrics.get(field)
            if value is None:
                return False
            if op == ">=" and not (value >= threshold):
                return False
            if op == "<" and not (value < threshold):
                return False
            if op == "<=" and not (value <= threshold):
                return False
            if op == ">" and not (value > threshold):
                return False
            if op == "==" and not (value == threshold):
                return False
        return True

    def run_diagnosis(
        self,
        text: str,
        platform: Optional[str] = None,
        metrics: Optional[Dict] = None,
    ) -> List[Diagnosis]:
        results = []
        triggered_ids: set = set()

        # Phase 1: text_pattern and metric rules
        for rule in self._rules:
            if rule.detection_type == "text_pattern":
                matched = []
                for rule_def in rule.rules:
                    if self._check_rule(text, rule_def, platform):
                        matched.append(rule_def.get("check", rule_def.get("description", "unknown")))
                if len(matched) >= rule.min_matches:
                    triggered_ids.add(rule.id)
                    results.append(Diagnosis(
                        risk_code=rule.id,
                        name=rule.name,
                        level=rule.severity,
                        reason=f"匹配到 {len(matched)} 条规则: {', '.join(matched)}",
                        fix_suggestion=rule.fix_suggestion,
                        matched_rules=matched,
                    ))
            elif rule.detection_type == "metric":
                matched = []
                for rule_def in rule.rules:
                    if self._check_metric(rule_def, metrics):
                        matched.append(rule_def.get("check", rule_def.get("description", "unknown")))
                if len(matched) >= rule.min_matches:
                    triggered_ids.add(rule.id)
                    results.append(Diagnosis(
                        risk_code=rule.id,
                        name=rule.name,
                        level=rule.severity,
                        reason=f"指标异常 {len(matched)} 项: {', '.join(matched)}",
                        fix_suggestion=rule.fix_suggestion,
                        matched_rules=matched,
                    ))

        # Phase 2: composite rules (depend on phase 1 results)
        for rule in self._rules:
            if rule.detection_type != "composite":
                continue
            matched = []
            for rule_def in rule.rules:
                requires_any = rule_def.get("requires_any", [])
                if any(rid in triggered_ids for rid in requires_any):
                    matched.append(rule_def.get("check", rule_def.get("description", "unknown")))
            if len(matched) >= rule.min_matches:
                triggered_ids.add(rule.id)
                results.append(Diagnosis(
                    risk_code=rule.id,
                    name=rule.name,
                    level=rule.severity,
                    reason=f"复合诊断: 同时存在内容结构和平台机制失败，修复顺序警告",
                    fix_suggestion=rule.fix_suggestion,
                    matched_rules=matched,
                ))

        return results

    def list_rules(self) -> List[Dict]:
        return [
            {
                "id": r.id,
                "name": r.name,
                "tier": r.tier,
                "severity": r.severity,
                "description": r.description,
            }
            for r in self._rules
        ]
