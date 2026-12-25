from typing import Dict, List, Optional
from app.core.stage_controller import IpStage, get_stage_config, recommend_angle_types

ANGLE_TYPES = {
    "search": "搜索型 - 适合知乎，目标获取新流量",
    "trust": "信任型 - 适合知乎/B站，目标建立专业信任",
    "build_log": "构建日志型 - 适合X/社群/日志流，目标真实感和长期跟踪感",
}

NARRATIVE_TEMPLATE = """谁在什么场景下遇到了什么问题
→ 我也在真实项目中遇到过
→ 我一开始怎么做错了
→ 后来为什么换成现在这个方案
→ 当前方案的结构是什么
→ 你可以直接拿走什么判断框架"""


def build_strategy_prompt(topic_name: str, audience_id: str, audience_pains: List[str],
                          internal_logs: List[str], stage: Optional[IpStage] = None) -> str:
    """Build LLM prompt for content strategy generation, driven by IP stage."""
    logs_text = "\n".join(f"- {log}" for log in internal_logs[:5]) if internal_logs else "暂无"

    stage_guidance = ""
    if stage:
        config = get_stage_config(stage)
        recommended = recommend_angle_types(stage)
        stage_guidance = f"""
当前 IP 阶段：{config.name}（{config.stage.value}）
阶段目标：{config.goal}
推荐内容比例：L1(search)={config.content_mix['L1']:.0%}, L2(trust)={config.content_mix['L2']:.0%}, L3(build_log)={config.content_mix['L3']:.0%}
优先平台：{', '.join(config.platform_priority)}
请优先生成 {recommended[0]} 型内容。
"""

    return f"""你是一个技术内容策略专家。请基于以下信息生成内容策略建议。

主题：{topic_name}
目标受众：{audience_id}
受众痛点：{', '.join(audience_pains)}
{stage_guidance}
我的相关工作日志：
{logs_text}

叙事模板参考：
{NARRATIVE_TEMPLATE}

请为以下3种角度各生成一组建议：
1. search 型（搜索优化，适合知乎）
2. trust 型（专业信任，适合知乎/B站）
3. build_log 型（构建日志，适合X/社群）

每种角度请返回JSON格式：
{{
  "angle_type": "search/trust/build_log",
  "title_candidates": ["标题1", "标题2", "标题3"],
  "narrative_hook": "开头钩子",
  "target_problem": "解决什么问题",
  "personal_story": "你的真实经历切入点",
  "reusable_framework": "读者可拿走的框架",
  "cta": "行动号召"
}}

返回一个JSON数组，包含3个对象。只返回JSON，不要其他内容。"""


def generate_basic_ideas(topic_name: str, audience_id: str,
                         stage: Optional[IpStage] = None) -> List[Dict]:
    """Generate basic content ideas without LLM (rule-based fallback).
    When stage is provided, filter and weight ideas by stage content mix.
    """
    all_ideas = []

    # Search type (L1)
    all_ideas.append({
        "angle_type": "search",
        "title_candidates": [
            f"{topic_name} 入门指南：从0到1搭建你的系统",
            f"为什么大多数人做 {topic_name} 都失败了？",
            f"{topic_name} 实战对比：我测试了5种方案",
        ],
        "narrative_hook": f"很多人想做{topic_name}，但大部分人一开始的方向就错了",
        "target_problem": f"不知道如何正确开始{topic_name}",
        "personal_story": f"我在真实项目中尝试{topic_name}的经历",
        "reusable_framework": "判断框架：什么情况适合用什么方案",
        "cta": "如果你也在做类似的事，欢迎交流",
    })

    # Trust type (L2)
    all_ideas.append({
        "angle_type": "trust",
        "title_candidates": [
            f"我在{topic_name}上踩过的3个坑",
            f"{topic_name} 架构设计：为什么我选择了这个方案",
            f"做了半年{topic_name}，这是我总结的方法论",
        ],
        "narrative_hook": f"我一开始做{topic_name}的思路完全是错的",
        "target_problem": f"如何在{topic_name}中做出正确的技术决策",
        "personal_story": f"从错误方案到当前方案的转变过程",
        "reusable_framework": "决策清单：选择技术方案时要问自己的5个问题",
        "cta": "你的项目中遇到过类似的问题吗？",
    })

    # Build log type (L3)
    all_ideas.append({
        "angle_type": "build_log",
        "title_candidates": [
            f"Day N：{topic_name} 进度更新",
            f"今天在{topic_name}项目中的发现",
            f"{topic_name} 周报：本周做了什么、学到什么",
        ],
        "narrative_hook": f"今天在{topic_name}项目中有一个重要发现",
        "target_problem": f"保持{topic_name}项目的持续推进",
        "personal_story": "今天的具体工作内容和发现",
        "reusable_framework": "一个小结论或判断原则",
        "cta": "持续更新中，关注不迷路",
    })

    if stage:
        config = get_stage_config(stage)
        type_map = {"search": "L1", "trust": "L2", "build_log": "L3"}
        # Filter out ideas with 0 weight in current stage
        all_ideas = [idea for idea in all_ideas if config.content_mix.get(type_map[idea["angle_type"]], 0) > 0]

    return all_ideas


def generate_ideas_with_llm(topic_name: str, audience_id: str,
                             audience_pains: List[str] = None,
                             internal_logs: List[str] = None,
                             stage: Optional[IpStage] = None) -> List[Dict]:
    """Generate content ideas using LLM with rule-based fallback."""
    from app.core.llm_client import llm_json

    pains = audience_pains or []
    logs = internal_logs or []
    prompt = build_strategy_prompt(topic_name, audience_id, pains, logs, stage=stage)
    result = llm_json(prompt)

    if result and isinstance(result, list) and len(result) > 0:
        valid_ideas = []
        for idea in result:
            if isinstance(idea, dict) and "angle_type" in idea:
                valid_ideas.append({
                    "angle_type": idea.get("angle_type", "search"),
                    "title_candidates": idea.get("title_candidates", []),
                    "narrative_hook": idea.get("narrative_hook", ""),
                    "target_problem": idea.get("target_problem", ""),
                    "personal_story": idea.get("personal_story", ""),
                    "reusable_framework": idea.get("reusable_framework", ""),
                    "cta": idea.get("cta", ""),
                })
        if valid_ideas:
            if stage:
                config = get_stage_config(stage)
                type_map = {"search": "L1", "trust": "L2", "build_log": "L3"}
                valid_ideas = [i for i in valid_ideas if config.content_mix.get(type_map.get(i["angle_type"], "L1"), 0) > 0]
            return valid_ideas

    return generate_basic_ideas(topic_name, audience_id, stage=stage)
