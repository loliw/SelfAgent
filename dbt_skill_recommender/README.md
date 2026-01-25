# DBT技能推荐模块

DBT（辩证行为疗法）技能推荐服务，是SelfAgent系统的决策支持组件，负责根据情绪状态和干预评估推荐合适的DBT技能。

## 功能特性

- **规则匹配引擎**: 基于预设规则快速匹配合适的DBT技能
- **LLM辅助推荐**: 处理边缘情况，生成个性化推荐理由
- **完整DBT技能库**: 包含四大模块、15+技能、12+匹配规则
- **引导策略生成**: 根据风险等级和情绪状态生成引导策略
- **管理员接口**: 支持规则和技能的增删改查，动态调整推荐策略

## 技术架构

| 组件 | 选型 | 说明 |
|-----|------|------|
| 框架 | FastAPI | 异步Web框架 |
| 数据库 | SQLite/PostgreSQL | 存储DBT技能库和规则 |
| ORM | SQLAlchemy 2.0 | 异步数据库操作 |
| LLM | OpenAI兼容接口 | 支持任何OpenAI格式的模型 |
| 数据验证 | Pydantic v2 | 输入输出模型定义 |

## 目录结构

```
dbt_skill_recommender/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI入口
│   ├── config.py                    # 配置管理
│   │
│   ├── models/                      # 数据模型
│   │   ├── database.py              # SQLAlchemy模型
│   │   ├── schemas.py               # Pydantic模型
│   │   └── enums.py                 # 枚举定义
│   │
│   ├── services/                    # 业务逻辑
│   │   ├── skill_matcher.py         # 规则匹配引擎
│   │   ├── llm_service.py           # LLM服务
│   │   └── recommendation_engine.py # 推荐引擎
│   │
│   ├── repositories/                # 数据访问层
│   │   └── skill_repository.py      # 技能库数据访问
│   │
│   ├── api/                         # API路由
│   │   ├── routes.py                # 推荐API端点
│   │   └── admin_routes.py          # 管理员API端点
│   │
│   └── db/                          # 数据库相关
│       ├── session.py               # 数据库会话
│       └── init_data.py             # 初始化数据
│
├── tests/                           # 测试文件
├── config.yaml                      # 配置文件
└── requirements.txt                 # 依赖清单
```

## 快速开始

### 1. 安装依赖

```bash
cd dbt_skill_recommender
pip install -r requirements.txt
```

### 2. 配置

编辑 `config.yaml` 配置文件：

```yaml
# 数据库配置
database:
  url: "sqlite+aiosqlite:///./dbt_skills.db"

# LLM配置（可选）
llm:
  base_url: "https://api.openai.com/v1"
  api_key: "${OPENAI_API_KEY}"  # 从环境变量读取
  model: "gpt-4o-mini"
```

或设置环境变量：

```bash
export OPENAI_API_KEY=your_api_key
export DBT_ADMIN_API_KEY=your_admin_key  # 管理员API密钥（默认: dbt-admin-secret-key）
```

### 3. 启动服务

```bash
# 开发模式
uvicorn app.main:app --reload --port 8001

# 或直接运行
python -m app.main
```

### 4. 访问文档

- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

---

## API文档

### 推荐接口（公开）

| 方法 | 路径 | 说明 |
|-----|------|------|
| POST | `/api/v1/dbt/recommend` | 获取技能推荐 |
| GET | `/api/v1/dbt/skills` | 获取所有技能列表 |
| GET | `/api/v1/dbt/skills/{id}` | 获取技能详情 |
| GET | `/api/v1/dbt/modules` | 获取DBT模块列表 |
| GET | `/api/v1/dbt/health` | 健康检查 |

### 管理员接口（需要认证）

所有管理员接口需要在请求头中携带 `X-Admin-Key`。

#### 规则管理

| 方法 | 路径 | 说明 |
|-----|------|------|
| GET | `/api/v1/admin/rules` | 获取所有规则（支持 `?active_only=true`） |
| GET | `/api/v1/admin/rules/{id}` | 获取规则详情 |
| POST | `/api/v1/admin/rules` | 创建新规则 |
| PUT | `/api/v1/admin/rules/{id}` | 更新规则 |
| DELETE | `/api/v1/admin/rules/{id}` | 删除规则 |
| POST | `/api/v1/admin/rules/{id}/toggle` | 切换规则启用/禁用状态 |

#### 技能管理

| 方法 | 路径 | 说明 |
|-----|------|------|
| GET | `/api/v1/admin/skills` | 获取所有技能（含禁用的） |
| GET | `/api/v1/admin/skills/{id}` | 获取技能完整详情 |
| POST | `/api/v1/admin/skills` | 创建新技能 |
| PUT | `/api/v1/admin/skills/{id}` | 更新技能 |
| DELETE | `/api/v1/admin/skills/{id}` | 删除技能 |
| POST | `/api/v1/admin/skills/{id}/toggle` | 切换技能启用/禁用状态 |

#### 统计信息

| 方法 | 路径 | 说明 |
|-----|------|------|
| GET | `/api/v1/admin/stats` | 获取系统统计信息 |

---

## 使用示例

### 获取技能推荐

```bash
curl -X POST http://localhost:8001/api/v1/dbt/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "emotion_input": {
      "emotions": {"焦虑": 0.7, "悲伤": 0.3},
      "arousal": 0.75
    },
    "intervention_assessment": {
      "triggered": true,
      "risk_level": "MEDIUM",
      "urgency_score": 0.6,
      "trigger_signals": {
        "agitation_level": 0.5,
        "despair_level": 0.2
      },
      "intervention_reason": "焦虑(0.70)"
    },
    "context": "学业压力"
  }'
```

**响应示例：**

```json
{
  "recommended_module": "痛苦耐受",
  "recommended_skills": [
    {
      "skill_id": 1,
      "skill_name": "TIPP",
      "skill_name_en": "TIPP",
      "module_name": "痛苦耐受",
      "description": "通过改变身体化学状态快速降低情绪强度",
      "steps": [
        {
          "step_number": 1,
          "instruction": "Temperature - 用冷水敷脸或握冰块",
          "goal": "激活潜水反射，降低心率和唤醒度",
          "prompt_hint": "你可以试着用冷水轻轻拍一下脸，感受一下凉意"
        }
      ],
      "match_score": 0.85,
      "match_reason": "焦虑情绪较强(70%); 激越状态明显"
    }
  ],
  "recommendation_reason": "我注意到你现在感到很焦虑，这种感觉一定很不好受。TIPP技能可以帮助你快速平复这种强烈的情绪。",
  "guidance_strategy": {
    "approach": "empathy_first",
    "intensity": "standard_training",
    "tone": "warm",
    "key_points": ["先认可用户的情绪体验", "引导用户感受身体状态", "一步一步引导TIPP技能"]
  }
}
```

### 管理员操作示例

#### 创建新规则

```bash
curl -X POST http://localhost:8001/api/v1/admin/rules \
  -H "Content-Type: application/json" \
  -H "X-Admin-Key: dbt-admin-secret-key" \
  -d '{
    "rule_name": "custom_anxiety_rule",
    "priority": 80,
    "conditions": {
      "emotion_conditions": [
        {"emotion": "焦虑", "operator": ">=", "value": 0.6}
      ],
      "arousal": {"operator": ">=", "value": 0.5}
    },
    "skill_ids": [1, 2],
    "module_id": 2,
    "description": "自定义焦虑规则"
  }'
```

#### 更新规则优先级

```bash
curl -X PUT http://localhost:8001/api/v1/admin/rules/1 \
  -H "Content-Type: application/json" \
  -H "X-Admin-Key: dbt-admin-secret-key" \
  -d '{
    "priority": 95,
    "description": "更新后的描述"
  }'
```

#### 禁用规则

```bash
curl -X POST http://localhost:8001/api/v1/admin/rules/1/toggle \
  -H "X-Admin-Key: dbt-admin-secret-key"
```

#### 创建新技能

```bash
curl -X POST http://localhost:8001/api/v1/admin/skills \
  -H "Content-Type: application/json" \
  -H "X-Admin-Key: dbt-admin-secret-key" \
  -d '{
    "module_id": 2,
    "name": "深呼吸练习",
    "name_en": "Deep Breathing",
    "description": "通过深呼吸放松身心",
    "trigger_emotions": ["焦虑", "紧张"],
    "difficulty_level": 1,
    "steps": [
      {
        "step_number": 1,
        "instruction": "找一个舒适的姿势坐下或躺下",
        "goal": "放松身体",
        "prompt_hint": "你可以靠在椅背上，或者躺在床上"
      },
      {
        "step_number": 2,
        "instruction": "用鼻子慢慢吸气4秒",
        "goal": "深度吸气",
        "prompt_hint": "感受空气填满你的腹部"
      },
      {
        "step_number": 3,
        "instruction": "屏住呼吸4秒",
        "goal": "保持",
        "prompt_hint": "保持平静，不要紧张"
      },
      {
        "step_number": 4,
        "instruction": "用嘴慢慢呼气6秒",
        "goal": "完全呼出",
        "prompt_hint": "想象把所有紧张都呼出去"
      }
    ]
  }'
```

#### 获取统计信息

```bash
curl http://localhost:8001/api/v1/admin/stats \
  -H "X-Admin-Key: dbt-admin-secret-key"
```

**响应示例：**

```json
{
  "total_modules": 4,
  "total_skills": 15,
  "active_skills": 15,
  "total_rules": 12,
  "active_rules": 12,
  "skills_per_module": {
    "正念": 4,
    "痛苦耐受": 5,
    "情绪调节": 3,
    "人际效能": 3
  }
}
```

---

## DBT技能库

### 四大模块

| 模块 | 英文名 | 说明 |
|-----|-------|------|
| 正念 | Mindfulness | 培养当下觉察能力，不评判地观察内心体验 |
| 痛苦耐受 | Distress Tolerance | 在危机时刻接受现实、度过难关而不使情况恶化 |
| 情绪调节 | Emotion Regulation | 理解和管理情绪，减少情绪脆弱性 |
| 人际效能 | Interpersonal Effectiveness | 在维护关系和自尊的同时有效地表达需求 |

### 主要技能

**痛苦耐受**
| 技能 | 说明 |
|-----|------|
| TIPP | 快速降低情绪强度（温度、运动、呼吸、放松） |
| STOP | 冲动行为前暂停思考（停下、退后、观察、继续） |
| ACCEPTS | 转移注意力度过危机 |
| 自我安抚 | 用五感（视听嗅味触）安抚自己 |
| 彻底接纳 | 接受不能改变的现实 |

**情绪调节**
| 技能 | 说明 |
|-----|------|
| 检查事实 | 验证情绪是否符合事实 |
| 相反行动 | 做与情绪冲动相反的行为 |
| ABC PLEASE | 积累正面体验、建立掌控感、照顾身体 |

**人际效能**
| 技能 | 说明 |
|-----|------|
| DEAR MAN | 有效请求或拒绝（描述、表达、明确、强化...） |
| GIVE | 维护人际关系（温和、感兴趣、验证、轻松） |
| FAST | 维护自尊（公平、不过度道歉、坚持价值观、真实） |

**正念**
| 技能 | 说明 |
|-----|------|
| 智慧心 | 在理性与情感之间找到平衡 |
| 观察 | 不评判地觉察当下体验 |
| 描述 | 用语言描述观察到的内容 |
| 参与 | 全身心投入当前活动 |

---

## 匹配规则

系统使用基于规则的匹配引擎，规则按优先级排序：

| 规则名 | 优先级 | 条件 | 推荐技能 |
|-------|-------|------|---------|
| high_arousal_anxiety | 100 | 焦虑≥0.5 AND 激越≥0.4 AND 唤醒≥0.6 | TIPP |
| impulse_control | 95 | 自伤冲动≥0.3 | STOP, TIPP |
| despair_crisis | 90 | 绝望≥0.5 AND 绝望情绪≥0.4 | 彻底接纳, TIPP |
| shame_spiral | 85 | 羞愧≥0.5 | 彻底接纳, 自我安抚 |
| emotional_volatility | 80 | 情绪斜率≥0.2 | 检查事实 |
| interpersonal_conflict | 75 | context含"人际" AND 愤怒≥0.3 | DEAR MAN, GIVE |
| sadness_withdrawal | 70 | 悲伤≥0.5 | 相反行动, ABC PLEASE |

### 规则条件格式

```json
{
  "emotion_conditions": [
    {"emotion": "焦虑", "operator": ">=", "value": 0.5}
  ],
  "trigger_signals": [
    {"signal": "agitation_level", "operator": ">=", "value": 0.4}
  ],
  "arousal": {"operator": ">=", "value": 0.6},
  "context_contains": ["人际", "关系"],
  "risk_level": ["HIGH", "CRITICAL"]
}
```

支持的运算符：`>`, `>=`, `<`, `<=`, `==`, `!=`, `in`, `not_in`, `contains`

---

## 配置说明

### config.yaml

```yaml
# 服务器配置
server:
  host: "0.0.0.0"
  port: 8001
  debug: true
  log_level: "INFO"

# 数据库配置
database:
  url: "sqlite+aiosqlite:///./dbt_skills.db"  # 开发环境
  # url: "postgresql+asyncpg://user:pass@host:5432/db"  # 生产环境
  echo: false

# LLM配置
llm:
  base_url: "https://api.openai.com/v1"
  api_key: "${OPENAI_API_KEY}"
  model: "gpt-4o-mini"
  temperature: 0.7
  max_tokens: 500
  timeout: 30

# 推荐引擎配置
recommendation:
  max_skills_per_recommendation: 2  # 每次推荐的最大技能数
  min_match_score: 0.3              # 最小匹配分数阈值
  enable_llm_fallback: true         # 规则未匹配时使用LLM
  enable_llm_reason: true           # 使用LLM生成推荐理由
```

### 环境变量

| 变量名 | 说明 | 默认值 |
|-------|------|-------|
| `OPENAI_API_KEY` | OpenAI API密钥 | 无 |
| `DBT_ADMIN_API_KEY` | 管理员API密钥 | `dbt-admin-secret-key` |

---

## 测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_skill_matcher.py -v
pytest tests/test_recommendation.py -v

# 运行单个文件内置测试
python -m app.services.skill_matcher
python -m app.services.recommendation_engine
python -m app.models.enums
python -m app.config
```

---

## 与SelfAgent集成

DBT技能推荐模块作为SelfAgent的Tool使用：

1. SelfAgent检测到L2级别干预触发
2. 调用 `POST /api/v1/dbt/recommend` 获取推荐
3. 使用推荐结果生成引导对话

```python
# SelfAgent调用示例
import httpx

async def get_dbt_recommendation(emotion_data, intervention_assessment):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8001/api/v1/dbt/recommend",
            json={
                "emotion_input": emotion_data,
                "intervention_assessment": intervention_assessment
            }
        )
        return response.json()
```

---

## 开发指南

### 通过API添加新技能（推荐）

使用管理员接口动态添加：

```bash
curl -X POST http://localhost:8001/api/v1/admin/skills \
  -H "Content-Type: application/json" \
  -H "X-Admin-Key: your_admin_key" \
  -d '{
    "module_id": 2,
    "name": "新技能名称",
    "name_en": "New Skill",
    "description": "技能描述",
    "trigger_emotions": ["焦虑", "悲伤"],
    "difficulty_level": 1,
    "steps": [...]
  }'
```

### 通过代码添加新技能

在 `app/db/init_data.py` 的 `DBT_SKILLS` 列表中添加：

```python
{
    "module_name_en": "distress_tolerance",
    "name": "新技能名称",
    "name_en": "New Skill",
    "description": "技能描述",
    "trigger_emotions": ["焦虑", "悲伤"],
    "difficulty_level": 1,
    "steps": [
        {"step_number": 1, "instruction": "步骤1", "goal": "目标1", "prompt_hint": "提示"}
    ]
}
```

### 通过API添加新规则（推荐）

```bash
curl -X POST http://localhost:8001/api/v1/admin/rules \
  -H "Content-Type: application/json" \
  -H "X-Admin-Key: your_admin_key" \
  -d '{
    "rule_name": "new_rule",
    "priority": 80,
    "conditions": {
      "emotion_conditions": [
        {"emotion": "焦虑", "operator": ">=", "value": 0.5}
      ]
    },
    "skill_ids": [1, 2],
    "module_id": 2,
    "description": "规则描述"
  }'
```

---

## License

MIT
