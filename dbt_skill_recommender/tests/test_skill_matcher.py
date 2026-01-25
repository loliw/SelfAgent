"""
技能匹配器测试
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import (
    EmotionInput, TriggerSignals, InterventionAssessment, RecommendRequest
)
from app.models.enums import RiskLevel
from app.repositories.skill_repository import SkillRepository
from app.services.skill_matcher import SkillMatcher


@pytest.mark.asyncio
async def test_high_anxiety_matches_tipp(async_session: AsyncSession, sample_data):
    """测试高焦虑状态应匹配TIPP技能"""
    repo = SkillRepository(async_session)
    matcher = SkillMatcher(repo)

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
        )
    )

    result = await matcher.match(request)

    assert len(result.skills) > 0
    skill_names = [s.skill_name for s in result.skills]
    assert "TIPP" in skill_names
    assert result.module == "痛苦耐受"


@pytest.mark.asyncio
async def test_impulse_matches_stop_and_tipp(async_session: AsyncSession, sample_data):
    """测试冲动状态应匹配STOP和TIPP"""
    repo = SkillRepository(async_session)
    matcher = SkillMatcher(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"愤怒": 0.6},
            arousal=0.7
        ),
        intervention_assessment=InterventionAssessment(
            triggered=True,
            risk_level=RiskLevel.HIGH,
            urgency_score=0.8,
            trigger_signals=TriggerSignals(self_harm_impulse=0.5),
            intervention_reason="冲动风险"
        )
    )

    result = await matcher.match(request)

    assert len(result.skills) > 0
    skill_names = [s.skill_name for s in result.skills]
    assert "TIPP" in skill_names or "STOP" in skill_names


@pytest.mark.asyncio
async def test_low_emotion_uses_fallback(async_session: AsyncSession, sample_data):
    """测试低情绪状态应使用fallback机制"""
    repo = SkillRepository(async_session)
    matcher = SkillMatcher(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"平静": 0.8},
            arousal=0.2
        ),
        intervention_assessment=InterventionAssessment(
            triggered=False,
            risk_level=RiskLevel.LOW,
            urgency_score=0.1,
            trigger_signals=TriggerSignals(),
            intervention_reason=""
        )
    )

    result = await matcher.match(request)

    # 即使没有匹配规则，也应该有结果
    assert result.module is not None


@pytest.mark.asyncio
async def test_match_score_range(async_session: AsyncSession, sample_data):
    """测试匹配分数应在0-1范围内"""
    repo = SkillRepository(async_session)
    matcher = SkillMatcher(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"焦虑": 0.7},
            arousal=0.8
        ),
        intervention_assessment=InterventionAssessment(
            triggered=True,
            risk_level=RiskLevel.MEDIUM,
            urgency_score=0.6,
            trigger_signals=TriggerSignals(agitation_level=0.5),
            intervention_reason="焦虑"
        )
    )

    result = await matcher.match(request)

    for skill in result.skills:
        assert 0 <= skill.match_score <= 1


@pytest.mark.asyncio
async def test_match_reason_not_empty(async_session: AsyncSession, sample_data):
    """测试匹配原因不应为空"""
    repo = SkillRepository(async_session)
    matcher = SkillMatcher(repo)

    request = RecommendRequest(
        emotion_input=EmotionInput(
            emotions={"焦虑": 0.7},
            arousal=0.8
        ),
        intervention_assessment=InterventionAssessment(
            triggered=True,
            risk_level=RiskLevel.MEDIUM,
            urgency_score=0.6,
            trigger_signals=TriggerSignals(agitation_level=0.5),
            intervention_reason="焦虑"
        )
    )

    result = await matcher.match(request)

    for skill in result.skills:
        assert skill.match_reason is not None
        assert len(skill.match_reason) > 0
