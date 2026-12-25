"""Tests for IP stage state machine."""
from app.core.stage_controller import (
    IpStage, get_stage_config, check_stage_transition,
    recommend_angle_types, get_content_type_for_stage,
)


def test_stage_configs_exist():
    for stage in IpStage:
        config = get_stage_config(stage)
        assert config.name
        assert config.goal
        assert sum(config.content_mix.values()) == pytest.approx(1.0, abs=0.01)


def test_stage1_content_mix():
    config = get_stage_config(IpStage.STAGE_1)
    assert config.content_mix["L1"] == 0.7
    assert config.content_mix["L2"] == 0.3
    assert config.content_mix["L3"] == 0.0


def test_stage2_content_mix():
    config = get_stage_config(IpStage.STAGE_2)
    assert config.content_mix["L1"] == 0.5
    assert config.content_mix["L2"] == 0.4
    assert config.content_mix["L3"] == 0.1


def test_stage3_content_mix():
    config = get_stage_config(IpStage.STAGE_3)
    assert config.content_mix["L1"] == 0.2
    assert config.content_mix["L2"] == 0.5
    assert config.content_mix["L3"] == 0.3


def test_transition_stage0_to_stage1():
    metrics = {"min_content_count": 10, "min_topics_explored": 5}
    next_stage = check_stage_transition(IpStage.STAGE_0, metrics)
    assert next_stage == IpStage.STAGE_1


def test_no_transition_insufficient_metrics():
    metrics = {"min_content_count": 2, "min_topics_explored": 1}
    next_stage = check_stage_transition(IpStage.STAGE_0, metrics)
    assert next_stage is None


def test_no_transition_from_stage3():
    metrics = {"anything": 999}
    next_stage = check_stage_transition(IpStage.STAGE_3, metrics)
    assert next_stage is None


def test_recommend_angle_types_stage1():
    angles = recommend_angle_types(IpStage.STAGE_1)
    assert angles[0] == "search"  # L1=0.7 is highest


def test_recommend_angle_types_stage3():
    angles = recommend_angle_types(IpStage.STAGE_3)
    assert angles[0] == "trust"  # L2=0.5 is highest


def test_get_content_type_weight():
    weight = get_content_type_for_stage(IpStage.STAGE_1, "search")
    assert weight == 0.7
    weight = get_content_type_for_stage(IpStage.STAGE_1, "build_log")
    assert weight == 0.0


import pytest
