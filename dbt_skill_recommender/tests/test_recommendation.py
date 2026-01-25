"""
推荐引擎测试
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import (
    EmotionInput, TriggerSignals, InterventionAssessment, RecommendRequest
)
from app.models.enums import RiskLevel, GuidanceApproach, GuidanceIntensity, GuidanceTone
from app.repositories.skill_repository import SkillRepository
from app.services.recommendation_engine import RecommendationEngine


@pytest.mark.asyncio
async def test_recommendation_returns_complete_result(async_session: AsyncSession, sample_data):
    """测试推荐引擎返回完整结果"""
    repo = SkillRepository(async_session)
    engine = RecommendationEngine(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"焦虑": 0.7, "悲伤": 0.2},
            arousal=0.8
        ),
        intervention_assessment=InterventionAssessment(
            triggered=True,
            risk_level=RiskLevel.MEDIUM,
            urgency_score=0.6,
            trigger_signals=TriggerSignals(agitation_level=0.5),
            intervention_reason="焦虑(0.70)"
        ),
        context="学业压力"
    )

    recommendation = await engine.recommend(request)

    # 检查所有必需字段
    assert recommendation.recommended_module is not None
    assert recommendation.recommended_skills is not None
    assert recommendation.recommendation_reason is not None
    assert recommendation.guidance_strategy is not None


@pytest.mark.asyncio
async def test_guidance_strategy_for_high_risk(async_session: AsyncSession, sample_data):
    """测试高风险状态的引导策略"""
    repo = SkillRepository(async_session)
    engine = RecommendationEngine(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"绝望": 0.8, "悲伤": 0.6},
            arousal=0.9
        ),
        intervention_assessment=InterventionAssessment(
            triggered=True,
            risk_level=RiskLevel.HIGH,
            urgency_score=0.9,
            trigger_signals=TriggerSignals(despair_level=0.7),
            intervention_reason="绝望(0.80)"
        )
    )

    recommendation = await engine.recommend(request)

    # 高风险应使用共情优先和温暖语气
    assert recommendation.guidance_strategy.approach == GuidanceApproach.EMPATHY_FIRST
    assert recommendation.guidance_strategy.tone == GuidanceTone.WARM


@pytest.mark.asyncio
async def test_guidance_strategy_for_high_arousal(async_session: AsyncSession, sample_data):
    """测试高唤醒状态的引导策略"""
    repo = SkillRepository(async_session)
    engine = RecommendationEngine(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"焦虑": 0.6},
            arousal=0.85  # 高唤醒
        ),
        intervention_assessment=InterventionAssessment(
            triggered=True,
            risk_level=RiskLevel.MEDIUM,
            urgency_score=0.5,
            trigger_signals=TriggerSignals(agitation_level=0.4),
            intervention_reason="焦虑"
        )
    )

    recommendation = await engine.recommend(request)

    # 高唤醒应使用平静语气
    assert recommendation.guidance_strategy.tone == GuidanceTone.CALM


@pytest.mark.asyncio
async def test_critical_risk_intensity(async_session: AsyncSession, sample_data):
    """测试危急风险等级的引导强度"""
    repo = SkillRepository(async_session)
    engine = RecommendationEngine(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"绝望": 0.9},
            arousal=0.95
        ),
        intervention_assessment=InterventionAssessment(
            triggered=True,
            risk_level=RiskLevel.CRITICAL,
            urgency_score=1.0,
            trigger_signals=TriggerSignals(
                self_harm_impulse=0.8,
                despair_level=0.9
            ),
            intervention_reason="危急"
        )
    )

    recommendation = await engine.recommend(request)

    # 危急状态应使用危机优先强度
    assert recommendation.guidance_strategy.intensity == GuidanceIntensity.CRISIS_PRIORITY


@pytest.mark.asyncio
async def test_key_points_not_empty(async_session: AsyncSession, sample_data):
    """测试关键引导点不为空"""
    repo = SkillRepository(async_session)
    engine = RecommendationEngine(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"焦虑": 0.6},
            arousal=0.7
        ),
        intervention_assessment=InterventionAssessment(
            triggered=True,
            risk_level=RiskLevel.MEDIUM,
            urgency_score=0.5,
            trigger_signals=TriggerSignals(agitation_level=0.4),
            intervention_reason="焦虑"
        )
    )

    recommendation = await engine.recommend(request)

    assert len(recommendation.guidance_strategy.key_points) > 0


@pytest.mark.asyncio
async def test_metadata_contains_risk_level(async_session: AsyncSession, sample_data):
    """测试元数据包含风险等级"""
    repo = SkillRepository(async_session)
    engine = RecommendationEngine(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"焦虑": 0.6},
            arousal=0.7
        ),
        intervention_assessment=InterventionAssessment(
            triggered=True,
            risk_level=RiskLevel.MEDIUM,
            urgency_score=0.5,
            trigger_signals=TriggerSignals(agitation_level=0.4),
            intervention_reason="焦虑"
        )
    )

    recommendation = await engine.recommend(request)

    assert "risk_level" in recommendation.metadata
    assert recommendation.metadata["risk_level"] == "MEDIUM"
