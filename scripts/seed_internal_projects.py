"""Seed 7 real internal projects as raw content items."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal, engine, Base
from app.db.models import RawContentItem, IpStageConfig

PROJECTS = [
    {
        "source": "internal_log",
        "external_id": "proj_openclaw_agent",
        "title": "OpenClaw Agent - 开源AI Agent框架",
        "body_text": "基于多智能体架构的开源Agent框架，支持工具调用、记忆管理和自主决策。解决了Agent决策链断裂和工具调用不稳定的问题。",
        "content_type": "log",
        "tags": ["agent", "multi-agent", "开源", "框架", "自动化"],
    },
    {
        "source": "internal_log",
        "external_id": "proj_cais",
        "title": "CAIS 加密情报系统",
        "body_text": "Crypto AI Intelligence System，自动采集链上数据和社交信号，生成加密市场情报报告。覆盖DeFi协议监控、巨鲸追踪、舆情分析。",
        "content_type": "log",
        "tags": ["加密市场", "数据监控", "情报系统", "Web3", "DeFi"],
    },
    {
        "source": "internal_log",
        "external_id": "proj_github_burst",
        "title": "GitHub 爆发监控系统",
        "body_text": "实时监控GitHub趋势仓库和star爆发事件，自动分析新兴开源项目。用于发现技术趋势和投资机会信号。",
        "content_type": "log",
        "tags": ["监控", "GitHub", "开源", "趋势", "数据"],
    },
    {
        "source": "internal_log",
        "external_id": "proj_web3_survival",
        "title": "Web3 生存分析报告",
        "body_text": "分析Web3项目的生存率和失败模式，基于链上数据和社区活跃度构建生存预测模型。发现80%的项目在6个月内失活。",
        "content_type": "log",
        "tags": ["Web3", "数据分析", "研究", "量化", "生存分析"],
    },
    {
        "source": "internal_log",
        "external_id": "proj_ai_startup_radar",
        "title": "AI Startup Radar - AI创业雷达",
        "body_text": "追踪全球AI创业公司动态，自动采集融资新闻、产品发布、团队变动。生成周报和趋势分析。",
        "content_type": "log",
        "tags": ["AI", "创业", "监控", "趋势", "研究系统"],
    },
    {
        "source": "internal_log",
        "external_id": "proj_auto_research",
        "title": "自动研究系统",
        "body_text": "端到端自动化研究流程：主题发现→资料采集→深度分析→报告生成。用AI Agent驱动整个研究工作流，将研究效率提升10倍。",
        "content_type": "log",
        "tags": ["研究系统", "自动化", "agent", "工作流", "效率"],
    },
    {
        "source": "internal_log",
        "external_id": "proj_vps_automation",
        "title": "VPS 自动化部署系统",
        "body_text": "一键部署和管理多台VPS服务器，自动配置环境、部署应用、监控状态。支持多云平台和自动扩缩容。",
        "content_type": "log",
        "tags": ["自动化", "部署", "DevOps", "系统架构", "效率"],
    },
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for proj in PROJECTS:
            existing = db.query(RawContentItem).filter(
                RawContentItem.external_id == proj["external_id"]
            ).first()
            if not existing:
                db.add(RawContentItem(**proj))
        db.commit()
        print(f"Seeded {len(PROJECTS)} internal projects.")

        # Initialize IP stage to STAGE_1
        stage = db.query(IpStageConfig).first()
        if not stage:
            db.add(IpStageConfig(current_stage="STAGE_1"))
            db.commit()
            print("Initialized IP stage to STAGE_1.")
        else:
            print(f"IP stage already set to {stage.current_stage}.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
