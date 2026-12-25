"""Seed 7 MVP audience profiles."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal, engine, Base
from app.db.models import AudienceProfile

AUDIENCES = [
    {
        "audience_id": "INDIE_HACKER_CN",
        "name": "中国独立开发者",
        "pains": ["不知道做什么产品", "缺少用户", "变现难", "技术选型焦虑"],
        "identity_needs": ["被认可为builder", "独立自主", "技术+商业双重认同"],
        "signal_needs": ["市场机会信号", "技术趋势", "变现路径验证"],
        "preferred_platforms": ["zhihu", "x", "xiaohongshu"],
        "monetization_value": 7.0,
    },
    {
        "audience_id": "AI_AUTOMATION_BUILDER",
        "name": "AI自动化构建者",
        "pains": ["工具太多不知道选哪个", "自动化流程不稳定", "效果难以量化"],
        "identity_needs": ["效率极客", "自动化专家", "工具达人"],
        "signal_needs": ["新工具评测", "自动化方案对比", "真实ROI数据"],
        "preferred_platforms": ["zhihu", "x", "bilibili"],
        "monetization_value": 8.0,
    },
    {
        "audience_id": "TECH_FOUNDER",
        "name": "技术创业者",
        "pains": ["技术转管理难", "产品方向不确定", "融资和增长压力"],
        "identity_needs": ["技术领袖", "创业者身份认同", "行业影响力"],
        "signal_needs": ["行业趋势", "竞品分析", "增长策略"],
        "preferred_platforms": ["x", "zhihu"],
        "monetization_value": 9.0,
    },
    {
        "audience_id": "AI_ENGINEER",
        "name": "AI工程师",
        "pains": ["模型部署复杂", "prompt engineering效果不稳定", "跟不上新技术"],
        "identity_needs": ["技术深度", "前沿探索者", "实战派"],
        "signal_needs": ["新模型评测", "工程最佳实践", "性能benchmark"],
        "preferred_platforms": ["zhihu", "bilibili", "x"],
        "monetization_value": 6.0,
    },
    {
        "audience_id": "DEV_EFFICIENCY_USER",
        "name": "效率开发者",
        "pains": ["重复劳动多", "工具链复杂", "信息过载"],
        "identity_needs": ["高效工作者", "工具专家"],
        "signal_needs": ["效率工具推荐", "工作流优化", "自动化技巧"],
        "preferred_platforms": ["zhihu", "xiaohongshu", "bilibili"],
        "monetization_value": 5.0,
    },
    {
        "audience_id": "RESEARCH_WORKFLOW_BUILDER",
        "name": "研究工作流构建者",
        "pains": ["信息检索效率低", "知识管理混乱", "研究产出慢"],
        "identity_needs": ["知识工作者", "系统思考者", "研究效率专家"],
        "signal_needs": ["研究工具评测", "知识管理方案", "自动化研究流程"],
        "preferred_platforms": ["zhihu", "x"],
        "monetization_value": 6.0,
    },
    {
        "audience_id": "FINTECH_SYSTEM_BUILDER",
        "name": "金融科技系统构建者",
        "pains": ["数据源不稳定", "策略回测困难", "合规要求复杂"],
        "identity_needs": ["量化专家", "系统架构师", "数据驱动决策者"],
        "signal_needs": ["数据源评测", "系统架构方案", "合规动态"],
        "preferred_platforms": ["zhihu", "x"],
        "monetization_value": 9.0,
    },
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for data in AUDIENCES:
            existing = db.query(AudienceProfile).filter(
                AudienceProfile.audience_id == data["audience_id"]
            ).first()
            if existing:
                for k, v in data.items():
                    setattr(existing, k, v)
            else:
                db.add(AudienceProfile(**data))
        db.commit()
        print(f"Seeded {len(AUDIENCES)} audience profiles.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
