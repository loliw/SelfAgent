"""
Pytest配置和固件
"""

import pytest
import asyncio
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.models.database import Base, DBTModule, DBTSkill, SkillMatchingRule


@pytest.fixture(scope="session")
def event_loop():
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def async_engine():
    """创建异步测试引擎"""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    await engine.dispose()


@pytest.fixture(scope="function")
async def async_session(async_engine) -> AsyncGenerator[AsyncSession, None]:
    """创建异步测试会话"""
    async_session_maker = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async with async_session_maker() as session:
        yield session


@pytest.fixture(scope="function")
async def sample_data(async_session: AsyncSession):
    """创建示例测试数据"""
    # 创建模块
    module1 = DBTModule(
        name="痛苦耐受",
        name_en="distress_tolerance",
        description="测试模块1",
        priority=1
    )
    module2 = DBTModule(
        name="正念",
        name_en="mindfulness",
        description="测试模块2",
        priority=2
    )
    async_session.add_all([module1, module2])
    await async_session.commit()
    await async_session.refresh(module1)
    await async_session.refresh(module2)

    # 创建技能
    skill1 = DBTSkill(
        module_id=module1.id,
        name="TIPP",
        name_en="TIPP",
        description="快速降低情绪强度",
        trigger_emotions=["焦虑", "激越", "恐惧"],
        steps=[
            {"step_number": 1, "instruction": "用冷水敷脸", "goal": "激活潜水反射"}
        ],
        difficulty_level=1
    )
    skill2 = DBTSkill(
        module_id=module1.id,
        name="STOP",
        name_en="STOP",
        description="停下思考",
        trigger_emotions=["冲动", "愤怒"],
        difficulty_level=1
    )
    skill3 = DBTSkill(
        module_id=module2.id,
        name="观察",
        name_en="Observe",
        description="正念观察",
        trigger_emotions=["焦虑", "注意力分散"],
        difficulty_level=1
    )
    async_session.add_all([skill1, skill2, skill3])
    await async_session.commit()
    await async_session.refresh(skill1)
    await async_session.refresh(skill2)
    await async_session.refresh(skill3)

    # 创建规则
    rule1 = SkillMatchingRule(
        rule_name="high_arousal_anxiety",
        priority=100,
        conditions={
            "emotion_conditions": [
                {"emotion": "焦虑", "operator": ">=", "value": 0.5}
            ],
            "trigger_signals": [
                {"signal": "agitation_level", "operator": ">=", "value": 0.4}
            ]
        },
        skill_ids=[skill1.id],
        module_id=module1.id
    )
    rule2 = SkillMatchingRule(
        rule_name="impulse_control",
        priority=90,
        conditions={
            "trigger_signals": [
                {"signal": "self_harm_impulse", "operator": ">=", "value": 0.3}
            ]
        },
        skill_ids=[skill1.id, skill2.id],
        module_id=module1.id
    )
    async_session.add_all([rule1, rule2])
    await async_session.commit()

    return {
        "modules": [module1, module2],
        "skills": [skill1, skill2, skill3],
        "rules": [rule1, rule2]
    }
