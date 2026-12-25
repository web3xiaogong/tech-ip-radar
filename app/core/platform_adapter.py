from typing import Dict, List, Optional
from dataclasses import dataclass

from app.core.compliance_scanner import ComplianceScanner, PLATFORM_MAX_WEB3_LEVEL, WEB3_EXPRESSION_LEVELS


@dataclass
class PlatformContent:
    platform: str
    format_type: str
    adapted_title: str
    hook_style: str
    structure_outline: List[str]
    success_metric: str
    compliance_notes: List[str]


PLATFORM_STRATEGIES = {
    "zhihu": {
        "format_type": "long_article",
        "hook_style": "搜索问题匹配 + 方法论结构",
        "structure": [
            "搜索型标题（如何/为什么/对比）",
            "痛点开头 → 失败经历",
            "方法论框架（可复用）",
            "实战案例 + 数据",
            "总结 + CTA",
        ],
        "success_metric": "搜索排名 + 收藏数",
        "max_web3_level": 2,
    },
    "bilibili": {
        "format_type": "video_script",
        "hook_style": "演示 + 过程 + 复盘",
        "structure": [
            "3秒钩子（结果展示）",
            "问题背景（30秒）",
            "操作演示（主体）",
            "踩坑复盘",
            "总结 + 关注引导",
        ],
        "success_metric": "完播率 + 三连",
        "max_web3_level": 2,
    },
    "x": {
        "format_type": "thread",
        "hook_style": "Build in public 进度日志",
        "structure": [
            "一句话成果/发现",
            "背景（1-2句）",
            "关键细节/截图",
            "学到了什么",
            "下一步计划",
        ],
        "success_metric": "转发 + 关注转化",
        "max_web3_level": 4,
    },
    "xiaohongshu": {
        "format_type": "image_text",
        "hook_style": "图文评测 + 工具 + 结论先行",
        "structure": [
            "结论先行（封面图文字）",
            "使用场景",
            "效果对比（前后截图）",
            "操作步骤（图片标注）",
            "一句话总结",
        ],
        "success_metric": "收藏 + 点赞",
        "max_web3_level": 1,
    },
}


def adapt_for_platform(
    title: str,
    content_text: str,
    platform: str,
    scanner: Optional[ComplianceScanner] = None,
) -> PlatformContent:
    strategy = PLATFORM_STRATEGIES.get(platform, PLATFORM_STRATEGIES["zhihu"])

    adapted_title = _adapt_title(title, platform)

    compliance_notes = []
    if scanner:
        result = scanner.scan(content_text, platform)
        if result.flagged_terms:
            compliance_notes = result.suggestions
        compliance_notes.append(f"合规风险等级: {result.risk_level} (分数: {result.total_score})")

    return PlatformContent(
        platform=platform,
        format_type=strategy["format_type"],
        adapted_title=adapted_title,
        hook_style=strategy["hook_style"],
        structure_outline=strategy["structure"],
        success_metric=strategy["success_metric"],
        compliance_notes=compliance_notes,
    )


def _adapt_title(title: str, platform: str) -> str:
    if platform == "zhihu":
        if not any(title.startswith(q) for q in ["如何", "为什么", "怎么", "什么", "哪些"]):
            title = f"如何{title}" if "方案" in title or "系统" in title else title
    elif platform == "x":
        if len(title) > 100:
            title = title[:97] + "..."
    elif platform == "xiaohongshu":
        if len(title) > 20:
            title = title[:20]
    return title


def rewrite_for_platform(
    title: str,
    content_text: str,
    platform: str,
    scanner: Optional[ComplianceScanner] = None,
) -> Dict:
    """Use LLM to rewrite content for a specific platform, with compliance check."""
    from app.core.llm_client import llm_json

    strategy = PLATFORM_STRATEGIES.get(platform, PLATFORM_STRATEGIES["zhihu"])
    max_level = strategy.get("max_web3_level", 2)

    prompt = f"""你是一个内容平台适配专家。请把以下内容改写为适合{platform}平台的版本。

原标题：{title}
原内容摘要：{content_text[:500]}

平台要求：
- 格式类型：{strategy['format_type']}
- 风格：{strategy['hook_style']}
- 结构：{', '.join(strategy['structure'])}
- Web3表达最高级别：Level {max_level}（1=安全/2=中性/3=Web3/4=高风险，超过此级别的词汇必须替换为更安全的表达）

请返回JSON格式：
{{
  "adapted_title": "适配后的标题",
  "adapted_content": "适配后的内容摘要",
  "hook": "开头钩子",
  "structure": ["段落1要点", "段落2要点", ...],
  "web3_replacements": {{"原词": "替换词", ...}}
}}

只返回JSON，不要其他内容。"""

    result = llm_json(prompt)

    adapted = adapt_for_platform(title, content_text, platform, scanner=scanner)

    if result and isinstance(result, dict):
        return {
            "platform": platform,
            "format_type": strategy["format_type"],
            "adapted_title": result.get("adapted_title", adapted.adapted_title),
            "adapted_content": result.get("adapted_content", ""),
            "hook": result.get("hook", adapted.hook_style),
            "structure": result.get("structure", adapted.structure_outline),
            "web3_replacements": result.get("web3_replacements", {}),
            "compliance_notes": adapted.compliance_notes,
            "success_metric": adapted.success_metric,
        }

    return {
        "platform": adapted.platform,
        "format_type": adapted.format_type,
        "adapted_title": adapted.adapted_title,
        "adapted_content": "",
        "hook": adapted.hook_style,
        "structure": adapted.structure_outline,
        "web3_replacements": {},
        "compliance_notes": adapted.compliance_notes,
        "success_metric": adapted.success_metric,
    }
