from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Date, ForeignKey, JSON
from sqlalchemy.sql import func

from app.db.session import Base


class RawContentItem(Base):
    __tablename__ = "raw_content_items"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(50), nullable=False)
    external_id = Column(String(255), nullable=False)
    title = Column(Text, nullable=False)
    body_text = Column(Text, default="")
    author = Column(String(255))
    published_at = Column(DateTime, nullable=True)
    url = Column(Text)
    content_type = Column(String(50))
    tags = Column(JSON, default=list)
    metrics = Column(JSON, default=dict)
    metadata_ = Column("metadata", JSON, default=dict)
    created_at = Column(DateTime, server_default=func.now())


class TopicAssignment(Base):
    __tablename__ = "topic_assignments"

    id = Column(Integer, primary_key=True, index=True)
    content_item_id = Column(Integer, ForeignKey("raw_content_items.id"))
    primary_topic = Column(String(100), nullable=False)
    secondary_topics = Column(JSON, default=list)
    confidence = Column(Float, nullable=False)
    extracted_keywords = Column(JSON, default=list)
    created_at = Column(DateTime, server_default=func.now())


class TopicDailyScore(Base):
    __tablename__ = "topic_daily_scores"

    id = Column(Integer, primary_key=True, index=True)
    topic_name = Column(String(100), nullable=False)
    score_date = Column(Date, nullable=False)
    demand_score = Column(Float, default=0)
    competition_score = Column(Float, default=0)  # deprecated, kept for compat
    momentum_score = Column(Float, default=0)
    longevity_score = Column(Float, default=0)
    monetization_score = Column(Float, default=0)
    personal_fit_score = Column(Float, default=0)
    moat_score = Column(Float, default=0)
    compliance_risk_score = Column(Float, default=0)  # now independent interceptor
    platform_fit_score = Column(Float, default=0)
    novelty_score = Column(Float, default=0)
    builder_bonus = Column(Float, default=0)
    empty_field_bonus = Column(Float, default=0)
    opportunity_score = Column(Float, default=0)
    created_at = Column(DateTime, server_default=func.now())


class AudienceProfile(Base):
    __tablename__ = "audience_profiles"

    id = Column(Integer, primary_key=True, index=True)
    audience_id = Column(String(100), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    pains = Column(JSON, default=list)
    identity_needs = Column(JSON, default=list)
    signal_needs = Column(JSON, default=list)
    preferred_platforms = Column(JSON, default=list)
    monetization_value = Column(Float, default=0)
    created_at = Column(DateTime, server_default=func.now())


class ContentIdea(Base):
    __tablename__ = "content_ideas"

    id = Column(Integer, primary_key=True, index=True)
    topic_name = Column(String(100), nullable=False)
    audience_id = Column(String(100), nullable=False)
    angle_type = Column(String(50), nullable=False)
    title_candidates = Column(JSON, default=list)
    narrative_hook = Column(Text)
    target_problem = Column(Text)
    personal_story = Column(Text)
    reusable_framework = Column(Text)
    cta = Column(Text)
    status = Column(String(50), default="candidate")
    created_at = Column(DateTime, server_default=func.now())


class PlatformPlan(Base):
    __tablename__ = "platform_plans"

    id = Column(Integer, primary_key=True, index=True)
    content_idea_id = Column(Integer, ForeignKey("content_ideas.id"))
    platform = Column(String(50), nullable=False)
    format_type = Column(String(50), nullable=False)
    hook_style = Column(String(255))
    structure_outline = Column(JSON, default=list)
    success_metric = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())


class FailureDiagnosis(Base):
    __tablename__ = "failure_diagnoses"

    id = Column(Integer, primary_key=True, index=True)
    content_idea_id = Column(Integer, ForeignKey("content_ideas.id"))
    risk_code = Column(String(20), nullable=False)
    level = Column(String(20), nullable=False)
    reason = Column(Text, nullable=False)
    fix_suggestion = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class ContentPerformance(Base):
    __tablename__ = "content_performance"

    id = Column(Integer, primary_key=True, index=True)
    content_idea_id = Column(Integer, ForeignKey("content_ideas.id"))
    platform = Column(String(50), nullable=False)
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    completion_rate = Column(Float)
    follow_conversion_rate = Column(Float)
    inquiry_rate = Column(Float)
    created_at = Column(DateTime, server_default=func.now())


class IpStageConfig(Base):
    __tablename__ = "ip_stage_config"

    id = Column(Integer, primary_key=True, index=True)
    current_stage = Column(String(20), nullable=False, default="STAGE_1")
    transition_rules = Column(JSON, default=dict)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class ComplianceScanResult(Base):
    __tablename__ = "compliance_scan_results"

    id = Column(Integer, primary_key=True, index=True)
    content_idea_id = Column(Integer, ForeignKey("content_ideas.id"))
    platform = Column(String(50), nullable=False)
    risk_level = Column(String(20), nullable=False)
    total_score = Column(Integer, default=0)
    flagged_terms = Column(JSON, default=list)
    suggestions = Column(JSON, default=list)
    created_at = Column(DateTime, server_default=func.now())


class GeneratedContent(Base):
    __tablename__ = "generated_contents"

    id = Column(Integer, primary_key=True, index=True)
    content_idea_id = Column(Integer, ForeignKey("content_ideas.id"))
    platform = Column(String(50), nullable=False)
    title = Column(Text, nullable=False)
    full_text = Column(Text, nullable=False)
    word_count = Column(Integer, default=0)
    format_type = Column(String(50))
    compliance_result = Column(JSON, default=dict)
    status = Column(String(50), default="draft")  # draft / reviewed / published
    created_at = Column(DateTime, server_default=func.now())
