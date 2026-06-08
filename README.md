# 🎓 高考志愿填报助手 (gaokao-zhiyuan)

> 为中国高考考生提供专业的志愿填报咨询服务，覆盖全国31省，支持传统高考和新高考模式。

## ✨ 核心功能

| 功能 | 说明 | 状态 |
|------|------|------|
| 🎯 **位次分析** | 以位次为核心推荐，而非分数 | ✅ |
| 📊 **三档推荐** | 冲(10-35%)、稳(40-75%)、保(80-98%) | ✅ |
| 🧮 **概率计算** | 基于历史数据的录取概率模型 | ✅ |
| 🏫 **院校数据库** | 内置985/211/双一流院校信息 | ✅ |
| 📈 **数据抓取** | Python脚本解析一分一段表 | ✅ |
| 📋 **政策解读** | 全国31省招生政策全覆盖 | ✅ |
| 🧠 **MBTI测试** | 性格测试辅助专业推荐 | ✅ |
| 👨‍🏫 **专家视角** | 5位著名专家的思维框架 | ✅ |
| 🔌 **API指南** | 阳光高考/掌上高考数据接口 | ✅ |

---

## 📁 文件结构

```
gaokao-zhiyuan/
├── SKILL.md                              # 主文件（Hermes Skill格式）
├── README.md                             # 本文档
│
├── references/                           # 参考资料
│   ├── provinces-policy.md               # 各省政策详细说明
│   ├── scoring-strategy.md               # 冲稳保策略详解
│   ├── universities.json                 # 院校数据库（C9/985/211/双一流）
│   ├── api-guide.md                      # API接口文档
│   └── experts/                          # 专家视角Skill
│       ├── README.md                     # 专家索引
│       ├── zhangxuefeng-perspective.md   # 张雪峰
│       ├── chensheng-perspective.md      # 陈晟
│       ├── chuyin-perspective.md         # 储殷
│       ├── caixiaohui-perspective.md     # 蔡晓辉
│       └── chenwu-perspective.md         # 晨雾
│
└── scripts/                              # 工具脚本
    ├── fetch_score_table.py              # 一分一段表解析工具
    ├── admission_probability.py          # 录取概率计算模型
    ├── mbti_test.py                      # MBTI性格测试工具
    └── cache/                            # 数据缓存目录
```

---

## 🚀 快速开始

### 1. 在Hermes中使用

本skill遵循Hermes Agent格式，可直接在Hermes中使用：

```
# 直接提问
"山东考生，620分，位次15000，想学计算机，帮我推荐学校"

# 使用专家视角
"用张雪峰的视角分析一下计算机专业"

# 做MBTI测试
"我想做个性格测试，看看适合什么专业"
```

### 2. 命令行工具

#### 一分一段表工具

```bash
# 生成示例数据
python3 scripts/fetch_score_table.py demo

# 查询分数对应位次
python3 scripts/fetch_score_table.py query cache/sample_score_table.json 650

# 查询分数区间
python3 scripts/fetch_score_table.py range cache/sample_score_table.json 650 10

# 查看数据概览
python3 scripts/fetch_score_table.py info cache/sample_score_table.json
```

#### 录取概率模型

```bash
# 生成示例数据
python3 scripts/admission_probability.py demo

# 计算单个院校录取概率
python3 scripts/admission_probability.py calc cache/sample_admission_history.json 示例大学A 山东 11000

# 批量计算生成报告
python3 scripts/admission_probability.py batch cache/sample_admission_history.json cache/universities.json 山东 10000
```

#### MBTI性格测试

```bash
# 显示所有测试题目
python3 scripts/mbti_test.py questions

# 运行示例测试
python3 scripts/mbti_test.py demo

# 计算测试结果
python3 scripts/mbti_test.py calc '{"1":"A","2":"B","3":"B",...}'

# 查看某类型详情
python3 scripts/mbti_test.py type INTJ

# 显示所有MBTI类型
python3 scripts/mbti_test.py types
```

---

## 📖 使用指南

### 场景1：标准志愿填报流程

```
步骤1: 收集考生信息
   - 省份、分数、位次、科类/选科
   - 意向专业、意向地区、其他偏好

步骤2: MBTI性格测试（可选）
   - 20道选择题，了解性格特点
   - 输出专业推荐参考

步骤3: 数据分析
   - 加载院校数据库
   - 搜索一分一段表
   - 搜索历年录取数据
   - 计算录取概率

步骤4: 生成方案
   - 冲一冲（10%-35%）
   - 稳一稳（40%-75%）
   - 保一保（80%-98%）

步骤5: 交互优化
   - 调整意向地区/专业
   - 调整策略（更冲/更保）
   - 生成最终方案
```

### 场景2：使用专家视角

```bash
# 张雪峰视角（流量型、实用主义）
"用张雪峰的视角帮我分析一下计算机专业"
# 风格：东北幽默、段子化、强调就业和薪资

# 陈晟视角（数据型、专业务实）
"用陈晟老师的视角看看山东650分能报什么学校"
# 风格：数据驱动、位次法、个性化方案

# 储殷视角（学者型、理性深度）
"用储殷的视角分析一下文科专业的价值"
# 风格：学者理性、教育分层论、通识价值

# 蔡晓辉视角（理论型、系统化学）
"用蔡晓辉的视角帮我做一个全周期升学规划"
# 风格：系统化、理论框架、全周期规划

# 晨雾视角（数据型、低调理性）
"用晨雾的视角用位次法分析一下北京考生的志愿"
# 风格：数据理性、位次法、线差法、风险量化
```

### 场景3：MBTI性格测试

```
对话流程：

助手: "为了更好地推荐专业，我想了解一下你的性格特点。
       有一个简短的性格测试（20道题），你愿意做一下吗？"

考生: "好的"

助手: "第1题：高考结束后，你更愿意怎么庆祝？
       A. 和同学们一起聚会狂欢
       B. 和几个好朋友安静地吃顿饭"

考生: "B"

助手: "第2题：在大学里，你更期待哪种学习方式？
       A. 小组讨论、团队项目
       B. 独立研究、自主学习"

... (继续提问)

助手: "你的MBTI是INTJ（建筑师型）
       性格特点：独立、有远见、逻辑性强、追求效率
       
       推荐专业：
       🔴 首选：计算机科学、人工智能、物理学、数学
       🟡 备选：自动化、电子信息工程、生物科学
       🟢 不太适合：护理、学前教育"
```

---

## 🔧 工具详解

### 1. 院校数据库 (`references/universities.json`)

```python
import json

with open("references/universities.json", "r", encoding="utf-8") as f:
    db = json.load(f)

# 查询C9院校
c9_schools = db["tiers"]["C9"]["universities"]

# 查询985院校
universities_985 = db["tiers"]["985"]["universities"]

# 查询某省顶尖院校
shandong_top = db["province_top_universities"]["山东"]

# 查询热门专业
hot_majors = db["hot_majors_by_tier"]["985"]["理工"]
```

**数据内容**：
- C9联盟：9所顶尖名校
- 985工程：40所完整名单（含代码、省份、类型）
- 双一流分类：A类36所、B类6所
- 各省顶尖院校：31省全覆盖
- 热门专业推荐：按院校层次分类
- 特殊招生项目：公费师范生、强基计划

### 2. 录取概率模型 (`scripts/admission_probability.py`)

**计算逻辑**：
1. 计算历史平均位次和标准差
2. 检测"大小年"波动模式
3. 考虑招生计划变化
4. 使用正态分布CDF计算概率
5. 根据策略（保守/平衡/激进）调整

**输出内容**：
- 录取概率百分比
- 风险等级（极高风险→极低风险）
- 推荐类别（冲/稳/保）
- 备注说明

### 3. MBTI测试 (`scripts/mbti_test.py`)

**测试维度**：
| 维度 | 选项 | 说明 |
|------|------|------|
| 精力来源 | E(外向) / I(内向) | 从哪里获取能量 |
| 信息获取 | S(感觉) / N(直觉) | 如何获取信息 |
| 决策方式 | T(思考) / F(情感) | 如何做决定 |
| 生活方式 | J(判断) / P(感知) | 如何安排生活 |

**16种类型**：
- 分析型：INTJ、INTP、ENTJ、ENTP
- 外交型：INFJ、INFP、ENFJ、ENFP
- 守卫型：ISTJ、ISFJ、ESTJ、ESFJ
- 探险型：ISTP、ISFP、ESTP、ESFP

---

## 📊 数据来源

### 内置数据

| 数据 | 来源 | 更新频率 |
|------|------|----------|
| 院校名单 | 教育部官方公布 | 每年 |
| 双一流名单 | 2022年第二轮评选 | 每5年 |
| 省份政策 | 各省教育考试院 | 每年 |
| 专家框架 | 公开著作和言论 | 定期 |

### 外部数据（需联网）

| 数据 | 来源 | 获取方式 |
|------|------|----------|
| 一分一段表 | 各省教育考试院 | `fetch_score_table.py` |
| 录取分数线 | 掌上高考/阳光高考 | 参见 `api-guide.md` |
| 招生计划 | 各院校官网 | 参见 `api-guide.md` |

### API接口（参见 `references/api-guide.md`）

```python
# 掌上高考API（推荐）
import requests

# 获取院校列表
url = "https://static-data.gaokao.cn/www/2.0/school/name.json"
schools = requests.get(url).json()

# 获取院校信息
info = requests.get(f"https://static-data.gaokao.cn/www/2.0/school/{school_id}/info.json").json()

# 获取专业分数线
score_url = f"https://static-data.gaokao.cn/www/2.0/schoolspecialscore/{school_id}/{year}/{province_id}.json"
scores = requests.get(score_url).json()
```

---

## 🎓 专家视角说明

### 5位专家对比

| 专家 | 风格 | 核心方法 | 适用场景 |
|------|------|----------|----------|
| **张雪峰** | 东北幽默、段子化 | 社会筛子论、就业倒推法 | 快速判断、通俗易懂 |
| **陈晟** | 专业务实、数据驱动 | 位次法、数据模型预测 | 数据分析、个性化方案 |
| **储殷** | 学者理性、犀利幽默 | 教育分层论、通识价值 | 宏观分析、理论深度 |
| **蔡晓辉** | 学术系统、理论严谨 | 高考规划学、全周期规划 | 系统分析、长期规划 |
| **晨雾** | 低调理性、数据至上 | 位次法、线差法 | 理性决策、风险量化 |

### 激活关键词

```
张雪峰: "用张雪峰视角" "雪峰怎么说" "张老师视角"
陈晟: "用陈晟视角" "数据派怎么看" "陈老师视角"
储殷: "用储殷视角" "学者怎么看" "储老师视角"
蔡晓辉: "用蔡晓辉视角" "规划学怎么看" "蔡老师视角"
晨雾: "用晨雾视角" "理性数据分析" "数据派视角"
```

---

## ⚠️ 重要声明

1. **仅供参考**：所有建议仅供参考，不作为志愿填报的唯一依据
2. **数据时效**：高考数据每年变化，请以当年官方数据为准
3. **官方优先**：最终决策请参考各省教育考试院官方发布的数据
4. **综合考虑**：专业选择应综合考虑兴趣、能力、就业、家庭等多方面因素
5. **MBTI局限**：性格测试只是参考工具，不是绝对标准

---

## 📚 参考资源

### 官方网站

| 网站 | URL | 用途 |
|------|-----|------|
| 阳光高考 | gaokao.chsi.com.cn | 教育部官方平台 |
| 掌上高考 | www.gaokao.cn | 数据查询平台 |
| 各省考试院 | 见 `references/provinces-policy.md` | 省级官方数据 |

### GitHub项目

| 项目 | Stars | 链接 |
|------|-------|------|
| lifefloating/gaokao-vault | 11 | [链接](https://github.com/lifefloating/gaokao-vault) |
| azheea/score_to_school | 31 | [链接](https://github.com/azheea/score_to_school) |
| visionsss/recommend_system_version2 | 182 | [链接](https://github.com/visionsss/recommend_system_version2) |
| electronic-pig/gkvr_system_backend | 109 | [链接](https://github.com/electronic-pig/gkvr_system_backend) |

### 专家来源

| 专家 | 主要平台 | 著作/内容 |
|------|----------|----------|
| 张雪峰 | 抖音、B站 | 《选择比努力更重要》 |
| 陈晟 | 知乎、B站 | 陈晟老师课堂 |
| 储殷 | 《奇葩说》 | 《精准选择：高考志愿填报指南》 |
| 蔡晓辉 | 道南教育 | 高考规划学体系 |
| 晨雾 | 个人博客 | 北京家长圈数据分析 |

---

## 🛠️ 开发说明

### 环境要求

- Python 3.7+
- 无外部依赖（纯标准库）

### 扩展数据

如需添加新的省份数据或院校信息，可编辑：

- `references/universities.json` - 院校数据库
- `references/provinces-policy.md` - 省份政策
- `scripts/cache/` - 缓存数据

### 添加新专家

如需添加新的专家视角，可参考 `references/experts/` 目录下的格式创建新的 `.md` 文件。

---

## 📄 许可证

MIT License

---

## 👨‍💻 作者

Wang Jun (王君)

---

## 🙏 致谢

- 感谢张雪峰、陈晟、储殷、蔡晓辉、晨雾等专家的公开分享
- 感谢阳光高考网、掌上高考等平台提供的数据支持
- 感谢GitHub上所有高考志愿填报开源项目的贡献者
