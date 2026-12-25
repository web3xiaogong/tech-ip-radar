"""Full-text content generation engine with platform-specific templates."""
from typing import Dict, List, Optional
from app.core.llm_client import llm_chat
from app.core.compliance_scanner import ComplianceScanner
from app.core.platform_adapter import PLATFORM_STRATEGIES


# Platform-specific templates for rule-based generation (fallback when no LLM)
ZHIHU_TEMPLATE = """# {title}

> {hook}

## 背景：这个问题为什么重要

{target_problem}

## 我的经历

{personal_story}

## 解决方案

{framework}

## 实战效果

在实际项目中应用这个方案后，获得了以下结果：
- 效率提升
- 问题解决率改善
- 可复用的判断框架

## 总结

回到开头的问题——{target_problem}

核心要点：
1. 先明确问题本质
2. 从失败中提炼模式
3. 建立可复用框架

---

{cta}
"""

BILIBILI_TEMPLATE = """【视频脚本】{title}

=== 开场（0-15秒）===
[画面：展示最终效果/结果]
旁白：{hook}

=== 问题背景（15-60秒）===
[画面：问题场景展示]
旁白：{target_problem}
很多人在这里都会踩坑，我也不例外。

=== 我的经历（1-3分钟）===
[画面：实际操作录屏]
旁白：{personal_story}

=== 解决方案（3-6分钟）===
[画面：方案演示 + 代码/配置展示]
旁白：{framework}

关键步骤：
1. 第一步 - [具体操作]
2. 第二步 - [具体操作]
3. 第三步 - [具体操作]

=== 复盘总结（6-7分钟）===
[画面：总结要点卡片]
旁白：回顾一下今天的内容...

=== 结尾（7-8分钟）===
旁白：{cta}
如果觉得有帮助，一键三连支持一下！
"""

X_THREAD_TEMPLATE = """1/ {hook}

来聊聊 {title} 这个话题

2/ 背景：
{target_problem}

3/ 我的做法：
{personal_story}

4/ 核心框架：
{framework}

5/ 关键收获：
- 要点 1
- 要点 2
- 要点 3

6/ {cta}

觉得有用就转发，让更多人看到
"""

XIAOHONGSHU_TEMPLATE = """{title}

{hook}

---

{target_problem}

我的解决方案：

{framework}

---

{personal_story}

总结：
{cta}

#技术 #效率 #工具
"""

TEMPLATES = {
    "zhihu": ZHIHU_TEMPLATE,
    "bilibili": BILIBILI_TEMPLATE,
    "x": X_THREAD_TEMPLATE,
    "xiaohongshu": XIAOHONGSHU_TEMPLATE,
}


def generate_full_content(
    title: str,
    hook: str,
    target_problem: str,
    personal_story: str,
    framework: str,
    cta: str,
    platform: str,
    topic_name: str = "",
    audience_id: str = "",
    scanner: Optional[ComplianceScanner] = None,
) -> Dict:
    """Generate full-text content for a specific platform.

    Tries LLM first, falls back to template-based generation.
    Returns dict with: title, full_text, word_count, platform, compliance.
    """
    # Try LLM generation
    llm_text = _generate_with_llm(title, hook, target_problem, personal_story,
                                   framework, cta, platform, topic_name)

    if llm_text:
        full_text = llm_text
    else:
        full_text = _generate_from_template(title, hook, target_problem,
                                             personal_story, framework, cta, platform)

    # Compliance scan
    compliance = None
    if scanner:
        result = scanner.scan(full_text, platform)
        compliance = {
            "risk_level": result.risk_level,
            "total_score": result.total_score,
            "flagged_terms": [{"term": f["term"], "risk": f["risk"]} for f in result.flagged_terms],
            "suggestions": result.suggestions,
        }

    return {
        "title": title,
        "full_text": full_text,
        "word_count": len(full_text),
        "platform": platform,
        "format_type": PLATFORM_STRATEGIES.get(platform, {}).get("format_type", "article"),
        "compliance": compliance,
    }


def _generate_with_llm(title, hook, target_problem, personal_story,
                        framework, cta, platform, topic_name) -> Optional[str]:
    """Use LLM to generate full content."""
    strategy = PLATFORM_STRATEGIES.get(platform, PLATFORM_STRATEGIES["zhihu"])

    platform_guidance = {
        "zhihu": "知乎长文（1500-3000字），搜索优化型标题，方法论结构，段落清晰，有小标题，结尾有CTA",
        "bilibili": "B站视频脚本（5-8分钟），含时间轴标记[画面]和旁白，开头3秒钩子，有操作演示段落",
        "x": "X/Twitter Thread（5-8条），每条不超过280字，第1条是钩子，最后一条是CTA",
        "xiaohongshu": "小红书图文笔记（300-800字），结论先行，要点清晰，适合截图阅读，加话题标签",
    }

    guidance = platform_guidance.get(platform, platform_guidance["zhihu"])

    prompt = f"""你是一个技术内容创作专家。请基于以下素材，生成一篇完整的{platform}平台内容。

【平台要求】
{guidance}
结构参考：{', '.join(strategy.get('structure', []))}

【素材】
标题：{title}
主题：{topic_name}
开头钩子：{hook}
解决的问题：{target_problem}
个人经历：{personal_story}
可复用框架：{framework}
行动号召：{cta}

【写作要求】
1. 必须以叙事逻辑展开，不要写成说明书
2. 用第一人称"我"讲述
3. 包含具体的数据或案例（可合理虚构场景但要真实可信）
4. 段落之间有逻辑过渡
5. 结尾有明确的CTA

请直接输出完整内容文本，不要加任何元数据或解释。"""

    return llm_chat(prompt, temperature=0.7)


def _generate_from_template(title, hook, target_problem, personal_story,
                             framework, cta, platform) -> str:
    """Generate content using platform-specific templates (fallback)."""
    template = TEMPLATES.get(platform, TEMPLATES["zhihu"])

    return template.format(
        title=title,
        hook=hook,
        target_problem=target_problem,
        personal_story=personal_story,
        framework=framework,
        cta=cta,
    )


def generate_full_content_from_idea(idea, platform: str,
                                     scanner: Optional[ComplianceScanner] = None) -> Dict:
    """Generate full content directly from a ContentIdea DB object."""
    title = idea.title_candidates[0] if idea.title_candidates else idea.topic_name

    return generate_full_content(
        title=title,
        hook=idea.narrative_hook or "",
        target_problem=idea.target_problem or "",
        personal_story=idea.personal_story or "",
        framework=idea.reusable_framework or "",
        cta=idea.cta or "",
        platform=platform,
        topic_name=idea.topic_name,
        audience_id=idea.audience_id,
        scanner=scanner,
    )
