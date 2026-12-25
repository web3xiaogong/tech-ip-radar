import json
from typing import Dict, List, Tuple

TOPIC_TAXONOMY = [
    "AI_AUTOMATION",
    "AI_AGENT",
    "AI_RESEARCH_SYSTEM",
    "SYSTEM_ARCHITECTURE",
    "BUILD_IN_PUBLIC",
    "DEV_PRODUCTIVITY",
    "AI_TOOL_REVIEW",
    "TECH_CASE_ANALYSIS",
    "METHODOLOGY",
    "DATA_MONITORING",
]

# Keyword-to-topic mapping for rule-based fallback
KEYWORD_TOPIC_MAP: Dict[str, str] = {
    "自动化": "AI_AUTOMATION",
    "automation": "AI_AUTOMATION",
    "workflow": "AI_AUTOMATION",
    "工作流": "AI_AUTOMATION",
    "agent": "AI_AGENT",
    "智能体": "AI_AGENT",
    "多智能体": "AI_AGENT",
    "multi-agent": "AI_AGENT",
    "研究系统": "AI_RESEARCH_SYSTEM",
    "research": "AI_RESEARCH_SYSTEM",
    "论文": "AI_RESEARCH_SYSTEM",
    "架构": "SYSTEM_ARCHITECTURE",
    "architecture": "SYSTEM_ARCHITECTURE",
    "系统设计": "SYSTEM_ARCHITECTURE",
    "build in public": "BUILD_IN_PUBLIC",
    "公开构建": "BUILD_IN_PUBLIC",
    "踩坑": "BUILD_IN_PUBLIC",
    "复盘": "BUILD_IN_PUBLIC",
    "效率": "DEV_PRODUCTIVITY",
    "productivity": "DEV_PRODUCTIVITY",
    "开发工具": "DEV_PRODUCTIVITY",
    "工具测评": "AI_TOOL_REVIEW",
    "tool review": "AI_TOOL_REVIEW",
    "对比": "AI_TOOL_REVIEW",
    "案例": "TECH_CASE_ANALYSIS",
    "case study": "TECH_CASE_ANALYSIS",
    "拆解": "TECH_CASE_ANALYSIS",
    "方法论": "METHODOLOGY",
    "framework": "METHODOLOGY",
    "思维模型": "METHODOLOGY",
    "监控": "DATA_MONITORING",
    "monitoring": "DATA_MONITORING",
    "数据": "DATA_MONITORING",
}

# Internal log gets higher weight for these topics
INTERNAL_LOG_BOOST_TOPICS = {"BUILD_IN_PUBLIC", "AI_RESEARCH_SYSTEM", "SYSTEM_ARCHITECTURE"}


def normalize_by_keywords(title: str, body: str, tags: List[str], source: str) -> Tuple[str, List[str], float, List[str]]:
    """Rule-based topic normalization using keyword matching.
    Returns (primary_topic, secondary_topics, confidence, extracted_keywords).
    """
    text = f"{title} {body} {' '.join(tags)}".lower()
    topic_scores: Dict[str, float] = {}
    matched_keywords: List[str] = []

    for keyword, topic in KEYWORD_TOPIC_MAP.items():
        if keyword.lower() in text:
            matched_keywords.append(keyword)
            boost = 1.2 if (source == "internal_log" and topic in INTERNAL_LOG_BOOST_TOPICS) else 1.0
            topic_scores[topic] = topic_scores.get(topic, 0) + boost

    if not topic_scores:
        return "AI_AUTOMATION", [], 0.3, []

    sorted_topics = sorted(topic_scores.items(), key=lambda x: -x[1])
    primary = sorted_topics[0][0]
    secondary = [t for t, _ in sorted_topics[1:3]]
    confidence = min(0.95, 0.5 + sorted_topics[0][1] * 0.15)

    return primary, secondary, round(confidence, 2), matched_keywords


def build_llm_prompt(title: str, body: str, tags: List[str]) -> str:
    """Build a prompt for LLM-based topic classification."""
    return f"""你是一个技术内容分类器。请把以下内容归类到最匹配的主题。

可选主题列表：
{json.dumps(TOPIC_TAXONOMY, indent=2)}

内容标题：{title}
内容正文（前500字）：{body[:500]}
标签：{', '.join(tags)}

请返回JSON格式：
{{
  "primary_topic": "主题名",
  "secondary_topics": ["次要主题1", "次要主题2"],
  "confidence": 0.85,
  "extracted_keywords": ["关键词1", "关键词2"]
}}

只返回JSON，不要其他内容。"""


def normalize_topic(title: str, body: str, tags: List[str], source: str) -> Tuple[str, List[str], float, List[str]]:
    """Normalize topic using LLM with keyword fallback.
    Returns (primary_topic, secondary_topics, confidence, extracted_keywords).
    """
    from app.core.llm_client import llm_json

    prompt = build_llm_prompt(title, body, tags)
    result = llm_json(prompt)

    if result and isinstance(result, dict):
        primary = result.get("primary_topic", "")
        if primary in TOPIC_TAXONOMY:
            return (
                primary,
                [t for t in result.get("secondary_topics", []) if t in TOPIC_TAXONOMY],
                min(0.99, result.get("confidence", 0.8)),
                result.get("extracted_keywords", []),
            )

    return normalize_by_keywords(title, body, tags, source)
