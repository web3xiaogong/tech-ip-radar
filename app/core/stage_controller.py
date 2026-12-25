from enum import Enum
from typing import Dict, List, Optional
from dataclasses import dataclass


class IpStage(str, Enum):
    STAGE_0 = "STAGE_0"  # 探索期
    STAGE_1 = "STAGE_1"  # 冷启动
    STAGE_2 = "STAGE_2"  # 增长期
    STAGE_3 = "STAGE_3"  # 信任期


# Content level types
# L1 = search型 (搜索流量)
# L2 = trust型 (信任建设)
# L3 = build_log型 (深度代表作)

@dataclass
class StageConfig:
    stage: IpStage
    name: str
    goal: str
    content_mix: Dict[str, float]  # L1/L2/L3 ratios
    platform_priority: List[str]
    transition_conditions: Dict[str, float]


STAGE_CONFIGS: Dict[IpStage, StageConfig] = {
    IpStage.STAGE_0: StageConfig(
        stage=IpStage.STAGE_0,
        name="探索期",
        goal="确定方向，积累素材",
        content_mix={"L1": 0.9, "L2": 0.1, "L3": 0.0},
        platform_priority=["zhihu"],
        transition_conditions={"min_content_count": 5, "min_topics_explored": 3},
    ),
    IpStage.STAGE_1: StageConfig(
        stage=IpStage.STAGE_1,
        name="冷启动",
        goal="建立搜索流量入口，积累初始信任",
        content_mix={"L1": 0.7, "L2": 0.3, "L3": 0.0},
        platform_priority=["zhihu", "xiaohongshu"],
        transition_conditions={"min_followers": 500, "min_avg_views": 1000, "min_content_count": 30},
    ),
    IpStage.STAGE_2: StageConfig(
        stage=IpStage.STAGE_2,
        name="增长期",
        goal="扩大影响力，启动 Build in Public",
        content_mix={"L1": 0.5, "L2": 0.4, "L3": 0.1},
        platform_priority=["zhihu", "x", "bilibili"],
        transition_conditions={"min_followers": 5000, "min_avg_views": 5000, "min_monetization_events": 3},
    ),
    IpStage.STAGE_3: StageConfig(
        stage=IpStage.STAGE_3,
        name="信任期",
        goal="深度代表作，建立行业权威",
        content_mix={"L1": 0.2, "L2": 0.5, "L3": 0.3},
        platform_priority=["zhihu", "x", "bilibili", "wechat"],
        transition_conditions={},
    ),
}


def get_stage_config(stage: IpStage) -> StageConfig:
    return STAGE_CONFIGS[stage]


def get_content_type_for_stage(stage: IpStage, angle_type: str) -> float:
    """Get the weight/ratio for a given angle type at a given stage."""
    config = STAGE_CONFIGS[stage]
    type_map = {"search": "L1", "trust": "L2", "build_log": "L3"}
    level = type_map.get(angle_type, "L1")
    return config.content_mix.get(level, 0.0)


def check_stage_transition(
    current_stage: IpStage,
    metrics: Dict[str, float],
) -> Optional[IpStage]:
    """Check if metrics satisfy transition conditions to next stage.
    Returns the next stage if conditions are met, None otherwise.
    """
    stage_order = [IpStage.STAGE_0, IpStage.STAGE_1, IpStage.STAGE_2, IpStage.STAGE_3]
    current_idx = stage_order.index(current_stage)
    if current_idx >= len(stage_order) - 1:
        return None

    config = STAGE_CONFIGS[current_stage]
    conditions = config.transition_conditions
    if not conditions:
        return None

    for key, threshold in conditions.items():
        if metrics.get(key, 0) < threshold:
            return None

    return stage_order[current_idx + 1]


def recommend_angle_types(stage: IpStage, count: int = 3) -> List[str]:
    """Recommend angle types based on current stage content mix, ordered by weight."""
    config = STAGE_CONFIGS[stage]
    level_to_angle = {"L1": "search", "L2": "trust", "L3": "build_log"}
    sorted_levels = sorted(config.content_mix.items(), key=lambda x: -x[1])
    result = []
    for level, weight in sorted_levels:
        if weight > 0:
            result.append(level_to_angle[level])
    return result[:count]
