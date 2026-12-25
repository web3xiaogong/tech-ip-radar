# Tech IP Opportunity Radar

技术 IP 机会雷达 —— 帮助技术型创作者从选题评分到内容诊断的全流程决策系统。

## 核心功能

- **选题评分引擎** — 6维加权评分（longevity 22% / moat 22% / personal_fit 18% / demand 14% / platform_fit 12% / novelty 12%），优先推荐长期可持续的系统型主题
- **IP 阶段状态机** — STAGE_0(探索) → STAGE_1(冷启动) → STAGE_2(增长) → STAGE_3(信任)，不同阶段推荐不同内容策略
- **失败模式诊断** — 12 个 YAML 规则（F1-F12），支持 text_pattern / metric / composite 三种检测类型，覆盖内容结构、叙事主体、平台机制等维度
- **合规扫描** — Web3 内容分平台显隐策略（X=Level4 / 知乎&B站=Level2 / 小红书=Level1），高风险关键词自动拦截
- **多平台适配** — 知乎(搜索型) / B站(故事型) / X(进度日志) / 小红书(图文评测)
- **内容草稿诊断** — CLI 工具，写完草稿跑一遍即可发现问题

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量（可选，LLM 功能需要）
cp .env.example .env

# 初始化数据库 & 种子数据
python scripts/seed_topics.py
python scripts/seed_audiences.py
python scripts/seed_internal_projects.py

# 启动服务
uvicorn app.main:app --reload

# 访问
# API 文档: http://localhost:8000/docs
# Dashboard: http://localhost:8000/dashboard
```

## 草稿诊断

```bash
# 扫描内容草稿
python scripts/diagnose_draft.py drafts/your_post.md

# 指定目标平台（触发平台特定规则）
python scripts/diagnose_draft.py drafts/your_post.md --platform zhihu
python scripts/diagnose_draft.py drafts/your_post.md --platform bilibili

# 快速测试一段文字
python scripts/diagnose_draft.py --text "你的内容"
```

## 失败模式一览

| 编号 | 名称 | 维度 | 严重性 | 检测类型 |
|------|------|------|--------|----------|
| F1 | 知识逻辑替代叙事逻辑 | 内容结构 | critical | text_pattern |
| F2 | 系列内容陷阱：宽度替代深度 | 内容结构 | critical | text_pattern |
| F3 | 无叙事主体：内容变成文档 | 内容结构 | critical | text_pattern |
| F4 | 可分享性为零：只有用不有感 | 内容结构 | critical | text_pattern |
| F5 | 需求层级倒置 | 受众匹配 | medium | text_pattern |
| F6 | 受众定位失效 | 受众匹配 | medium | text_pattern |
| F7 | 跨平台内容形态错配 | 平台机制 | medium | text_pattern |
| F8 | 冷启动期使用成熟期策略 | 平台机制 | high | text_pattern |
| F9 | 忽视知乎搜索优化 | 平台机制 | high | text_pattern |
| F10 | B站完播率崩溃 | 平台机制 | high | text_pattern |
| F11 | 平台算法冷漠被误判为内容失败 | 平台机制 | medium | metric |
| F12 | 修复顺序错误 | 综合 | critical | composite |

## 项目结构

```
tech_ip_radar/
├── app/
│   ├── api/              # 11 组 REST 端点
│   ├── core/             # 评分、合规、诊断、阶段控制等核心逻辑
│   ├── compliance_rules/ # 合规关键词 & 平台规则 (JSON)
│   ├── failure_modes/    # 12 个失败模式定义 (YAML)
│   ├── db/               # SQLAlchemy 模型 & CRUD
│   ├── jobs/             # 定时任务（每日抓取/评分/报告）
│   ├── scrapers/         # GitHub Trending / 知乎热榜 / X
│   ├── schemas/          # Pydantic 请求响应模型
│   ├── static/           # Dashboard 前端
│   └── main.py
├── drafts/               # 内容草稿
├── scripts/              # 种子数据 & 诊断工具
├── tests/                # 60 个测试用例
└── requirements.txt
```

## 测试

```bash
python -m pytest tests/ -v -p no:pytest_ethereum
```

## 技术栈

FastAPI / SQLAlchemy / SQLite / Pydantic / APScheduler / OpenAI / YAML 规则引擎
