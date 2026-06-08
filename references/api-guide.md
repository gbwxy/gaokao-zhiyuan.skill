# 高考数据 API 与数据源参考

## 概述

本文档整理了高考志愿填报相关的数据接口、API端点和数据采集方案。

**重要说明**：
- 阳光高考网和各省考试院**没有官方公开API**
- 数据主要通过第三方平台（掌上高考）的逆向接口获取
- 使用时需注意反爬机制和频率限制

---

## 一、掌上高考 API（推荐）

掌上高考是目前最成熟、数据最全的高考数据聚合平台。

### 1.1 基础信息

| 项目 | 说明 |
|------|------|
| 官网 | https://www.gaokao.cn |
| 静态数据CDN | https://static-data.gaokao.cn |
| 动态API | https://api.zjzw.cn |
| 数据格式 | JSON |
| 反爬机制 | 频率限制，需伪装User-Agent |

### 1.2 院校数据 API

#### 院校名称索引（已验证可用）
```
GET https://static-data.gaokao.cn/www/2.0/school/name.json
```
返回所有院校的ID和名称映射。

#### 院校详细信息
```
GET https://static-data.gaokao.cn/www/2.0/school/{school_id}/info.json
```
返回院校基本信息、简介、类型等。

#### 院校排名
```
GET https://static-data.gaokao.cn/www/2.0/school/{school_id}/rank.json
```

#### 院校代码
```
GET https://static-data.gaokao.cn/www/2.0/school/school_code.json
```

### 1.3 专业数据 API

#### 专业分数线
```
GET https://static-data.gaokao.cn/www/2.0/schoolspecialscore/{school_id}/{year}/{province_id}.json
```

#### 招生计划
```
GET https://static-data.gaokao.cn/www/2.0/schoolspecialplan/{school_id}/{year}/{province}.json
```

#### 招生计划字典
```
GET https://static-data.gaokao.cn/www/2.0/yk/school/{school_id}/dic/specialplan.json
```

### 1.4 录取分数 API（动态）

#### 专业录取分数
```
GET https://api.zjzw.cn/web/api/
参数:
  local_province_id: 省份ID
  school_id: 学校ID
  year: 年份
  uri: apidata/api/gk/score/special
  page: 页码
  size: 每页条数（默认10）
```

#### 批次线查询
```
GET https://api.zjzw.cn/web/api/
参数:
  uri: apidata/api/gk/score/province
  school_id: 学校ID
  local_province_id: 省份ID
  year: 年份
```

### 1.5 其他数据接口

| 接口 | URL | 说明 |
|------|-----|------|
| 联动信息 | `static-data.gaokao.cn/www/2.0/info/linkage.json` | 省份、科类等基础数据 |
| 配置信息 | `static-data.gaokao.cn/www/2.0/config/81004.json` | 系统配置 |

### 1.6 省份ID映射

| 省份 | ID | 省份 | ID |
|------|-----|------|-----|
| 北京 | 11 | 湖北 | 42 |
| 天津 | 12 | 湖南 | 43 |
| 河北 | 13 | 广东 | 44 |
| 山西 | 14 | 广西 | 45 |
| 内蒙古 | 15 | 海南 | 46 |
| 辽宁 | 21 | 重庆 | 50 |
| 吉林 | 22 | 四川 | 51 |
| 黑龙江 | 23 | 贵州 | 52 |
| 上海 | 31 | 云南 | 53 |
| 江苏 | 32 | 西藏 | 54 |
| 浙江 | 33 | 陕西 | 61 |
| 安徽 | 34 | 甘肃 | 62 |
| 福建 | 35 | 青海 | 63 |
| 江西 | 36 | 宁夏 | 64 |
| 山东 | 37 | 新疆 | 65 |
| 河南 | 41 | | |

---

## 二、阳光高考网 API

### 2.1 基础信息

| 项目 | 说明 |
|------|------|
| 官网 | https://gaokao.chsi.com.cn |
| 反爬机制 | **阿里云盾WAF**，HTTP 412拦截 |
| 数据格式 | HTML + 部分JSON |

### 2.2 院校查询

#### 院校搜索列表
```
GET https://gaokao.chsi.com.cn/sch/search.do
参数:
  searchType: 1
  ssdm: 省份代码
  yxls: 院校类型
  xlcc: 学历层次
  zgsx: 
  yxjbz: 
```

#### 院校详情页
```
GET https://gaokao.chsi.com.cn/sch/schoolInfoMain--schId-{sch_id}.dhtml
```

### 2.3 专业查询（JSON API）

#### 专业目录分类
```
GET https://gaokao.chsi.com.cn/zyk/zybk/mlCategory/{category_key}
```

#### 学科分类
```
GET https://gaokao.chsi.com.cn/zyk/zybk/xkCategory/{ml_key}
```

#### 专业详情
```
GET https://gaokao.chsi.com.cn/zyk/zybk/specialityesByCategory/{xk_key}
```

### 2.4 录取分数线查询

#### 分数线查询
```
GET https://gaokao.chsi.com.cn/lqfs/query.do
参数:
  ssdm: 省份代码
  year: 年份
  kldm: 科类代码（1-文/历史，5-理/物理）
  score: 分数
  ranger: 分数范围
  type: 1
```

### 2.5 反爬注意事项

- **阿里云盾WAF**会拦截自动化请求，返回HTTP 412
- 需要使用反检测浏览器（如Playwright + stealth插件）
- 需要合适的Cookie和Session管理
- 建议使用代理池轮换IP

---

## 三、GitHub 开源项目

### 3.1 数据采集项目

#### ⭐ lifefloating/gaokao-vault（强烈推荐）
- **链接**: https://github.com/lifefloating/gaokao-vault
- **Stars**: 11
- **描述**: 阳光高考全量数据抓取系统
- **技术栈**: Python + Scrapling + PostgreSQL + asyncpg
- **数据类型**: 13类数据（院校、专业、分数线、一分一段表、招生计划等）
- **特性**: 三阶段任务编排、增量去重、双Session反爬、三层代理池、断点续爬
- **推荐理由**: 最完善、最专业的数据采集方案

#### FutureTechQuant/sunshine-gaokao-scraper
- **链接**: https://github.com/FutureTechQuant/sunshine-gaokao-scraper
- **Stars**: 3
- **描述**: 阳光高考专业信息爬虫
- **技术栈**: Python + Playwright
- **特点**: 有阿里云盾WAF绕过经验

#### School-Robot/YiFenYiDuan
- **链接**: https://github.com/School-Robot/YiFenYiDuan
- **描述**: 基于掌上高考数据的一分一段表查询工具
- **状态**: 已归档，但有掌上高考API调用参考

### 3.2 志愿填报推荐系统

#### visionsss/recommend_system_version2
- **链接**: https://github.com/visionsss/recommend_system_version2
- **Stars**: 182
- **描述**: 高考志愿推荐系统，含院校推荐和专业推荐模块
- **技术栈**: Python + Django

#### electronic-pig/gkvr_system_backend
- **链接**: https://github.com/electronic-pig/gkvr_system_backend
- **Stars**: 109
- **描述**: 高考志愿推荐系统后端
- **技术栈**: Java (SpringBoot + MyBatis-Plus + MySQL)
- **配套前端**: https://github.com/electronic-pig/gkvr_system_frontend (90 stars)

#### wonbest/GaoKao
- **链接**: https://github.com/wonbest/GaoKao
- **Stars**: 49
- **描述**: 高考志愿填报推荐系统
- **技术栈**: TypeScript (React + Mobx + Antd) + Java (Spring)

### 3.3 数据参考项目

#### firmianay/gaokao
- **链接**: https://github.com/firmianay/gaokao
- **Stars**: 44
- **描述**: 高考志愿参考系统，根据近三年分数段统计表计算录取概率
- **参考价值**: 录取概率计算算法

#### PingWorkStudio/gaokao_python
- **链接**: https://github.com/PingWorkStudio/gaokao_python
- **描述**: 全国高考数据，数据来源掌上高考
- **参考价值**: 有Excel格式的数据样本

---

## 四、各省考试院官网

各省教育考试院**没有公开API**，数据获取方式为网页爬取。

| 省份 | 官网 | 数据类型 |
|------|------|----------|
| 北京 | www.bjeea.cn | 一分一段表、投档线 |
| 天津 | www.zhaokao.net | 一分一段表、投档线 |
| 河北 | www.hebeea.edu.cn | 一分一段表、投档线 |
| 山西 | www.sxkszx.cn | 一分一段表、投档线 |
| 内蒙古 | www.nm.zsks.cn | 一分一段表、投档线 |
| 辽宁 | www.lnzsks.com | 一分一段表、投档线 |
| 吉林 | www.jleea.com.cn | 一分一段表、投档线 |
| 黑龙江 | www.lzk.hl.cn | 一分一段表、投档线 |
| 上海 | www.shmeea.edu.cn | 一分一段表、投档线 |
| 江苏 | www.jseea.cn | 一分一段表、投档线 |
| 浙江 | www.zjzs.net | 一分一段表、投档线 |
| 安徽 | www.ahzsks.cn | 一分一段表、投档线 |
| 福建 | www.eeafj.cn | 一分一段表、投档线 |
| 江西 | www.jxeea.cn | 一分一段表、投档线 |
| 山东 | www.sdzk.cn | 一分一段表、投档线 |
| 河南 | www.haeea.cn | 一分一段表、投档线 |
| 湖北 | www.hbea.edu.cn | 一分一段表、投档线 |
| 湖南 | www.hneeb.cn | 一分一段表、投档线 |
| 广东 | eea.gd.gov.cn | 一分一段表、投档线 |
| 广西 | www.gxeea.cn | 一分一段表、投档线 |
| 海南 | ea.hainan.gov.cn | 一分一段表、投档线 |
| 重庆 | www.cqksy.cn | 一分一段表、投档线 |
| 四川 | www.sceea.cn | 一分一段表、投档线 |
| 贵州 | zsksy.guizhou.gov.cn | 一分一段表、投档线 |
| 云南 | www.ynzs.cn | 一分一段表、投档线 |
| 西藏 | zsks.edu.xizang.gov.cn | 一分一段表、投档线 |
| 陕西 | www.sneea.cn | 一分一段表、投档线 |
| 甘肃 | www.ganseea.cn | 一分一段表、投档线 |
| 青海 | www.qhjyks.com | 一分一段表、投档线 |
| 宁夏 | www.nxjyksy.com | 一分一段表、投档线 |
| 新疆 | www.xjzk.gov.cn | 一分一段表、投档线 |

---

## 五、Python 示例代码

### 5.1 获取院校列表

```python
import requests

url = "https://static-data.gaokao.cn/www/2.0/school/name.json"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

response = requests.get(url, headers=headers)
schools = response.json()

# 返回格式示例: {"1": "北京大学", "2": "清华大学", ...}
print(f"共有 {len(schools)} 所院校")
```

### 5.2 获取院校信息

```python
import requests

def get_school_info(school_id):
    url = f"https://static-data.gaokao.cn/www/2.0/school/{school_id}/info.json"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    response = requests.get(url, headers=headers)
    return response.json()

# 示例：获取北京大学信息
info = get_school_info(1)
print(info)
```

### 5.3 获取专业录取分数

```python
import requests

def get_special_score(school_id, year, province_id, page=1, size=10):
    url = "https://api.zjzw.cn/web/api/"
    params = {
        "local_province_id": province_id,
        "school_id": school_id,
        "year": year,
        "uri": "apidata/api/gk/score/special",
        "page": page,
        "size": size
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    response = requests.get(url, params=params, headers=headers)
    return response.json()

# 示例：获取北京大学2024年在北京的专业分数
scores = get_special_score(school_id=1, year=2024, province_id=11)
print(scores)
```

---

## 六、反爬策略建议

### 6.1 基础防护

```python
import time
import random

# 1. 伪装User-Agent
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://www.gaokao.cn/",
    "Accept": "application/json, text/plain, */*"
}

# 2. 请求间隔（避免频率限制）
time.sleep(random.uniform(1, 3))

# 3. 使用Session保持Cookie
session = requests.Session()
session.headers.update(headers)
```

### 6.2 高级防护（针对阿里云盾WAF）

```python
# 使用 Playwright + stealth 插件
from playwright.sync_api import sync_playwright

def fetch_with_browser(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()
        page.goto(url)
        content = page.content()
        browser.close()
        return content
```

### 6.3 代理池

```python
proxies = [
    "http://proxy1:port",
    "http://proxy2:port",
    "http://proxy3:port",
]

def fetch_with_proxy(url):
    proxy = random.choice(proxies)
    return requests.get(url, proxies={"http": proxy, "https": proxy})
```

---

## 七、数据存储建议

### 7.1 推荐方案

| 数据类型 | 存储方案 | 说明 |
|----------|----------|------|
| 院校基础信息 | JSON/SQLite | 变化频率低，可全量缓存 |
| 专业信息 | JSON/SQLite | 同上 |
| 分数线数据 | PostgreSQL/MySQL | 数据量大，需要查询优化 |
| 一分一段表 | PostgreSQL/MySQL | 数据量大（百万级） |
| 招生计划 | PostgreSQL/MySQL | 按年份/省份分区存储 |

### 7.2 目录结构建议

```
data/
├── schools/                    # 院校数据
│   ├── school_list.json        # 院校列表
│   ├── school_info/            # 院校详情
│   │   ├── 1.json              # 北京大学
│   │   └── ...
│   └── school_rank.json        # 院校排名
├── majors/                     # 专业数据
│   ├── major_catalog.json      # 专业目录
│   └── major_info/             # 专业详情
├── scores/                     # 分数线数据
│   ├── 2024/
│   │   ├── 11/                 # 北京
│   │   │   ├── 1.json          # 北京大学在北京的分数线
│   │   │   └── ...
│   │   └── ...
│   └── ...
├── score_tables/               # 一分一段表
│   ├── 2024/
│   │   ├── 11.json             # 北京2024年一分一段表
│   │   └── ...
│   └── ...
└── plans/                      # 招生计划
    ├── 2024/
    │   └── ...
    └── ...
```

---

## 八、推荐工作流程

### 8.1 数据采集流程

```
1. 获取院校列表 (static-data.gaokao.cn)
   ↓
2. 遍历院校，获取基础信息
   ↓
3. 按省份+年份获取分数线
   ↓
4. 获取一分一段表（各省考试院/掌上高考）
   ↓
5. 存入数据库
   ↓
6. 定时更新（每年高考后）
```

### 8.2 推荐系统流程

```
1. 用户输入：省份、分数、位次、选科
   ↓
2. 查询一分一段表，确认位次
   ↓
3. 匹配历史数据，计算录取概率
   ↓
4. 按"冲-稳-保"生成方案
   ↓
5. 输出推荐结果
```

---

## 九、风险提示

1. **法律风险**：爬取数据可能违反网站ToS，请确保合法使用
2. **数据准确性**：爬取数据可能有误差，重要决策请核实官方数据
3. **反爬升级**：网站可能随时升级反爬机制，需要持续维护
4. **数据时效**：高考数据每年变化，需要定期更新
5. **频率限制**：大量请求可能触发封IP，建议控制频率

---

## 十、参考资源

### GitHub 项目

| 项目 | Stars | 链接 | 特点 |
|------|-------|------|------|
| lifefloating/gaokao-vault | 11 | [链接](https://github.com/lifefloating/gaokao-vault) | 最完整的阳光高考数据采集 |
| azheea/score_to_school | 31 | [链接](https://github.com/azheea/score_to_school) | 掌上高考API文档最全 |
| visionsss/recommend_system_version2 | 182 | [链接](https://github.com/visionsss/recommend_system_version2) | 高星推荐系统 |
| electronic-pig/gkvr_system_backend | 109 | [链接](https://github.com/electronic-pig/gkvr_system_backend) | 完整前后端系统 |
| FutureTechQuant/sunshine-gaokao-scraper | 3 | [链接](https://github.com/FutureTechQuant/sunshine-gaokao-scraper) | WAF绕过经验 |

### 官方网站

| 网站 | URL | 用途 |
|------|-----|------|
| 阳光高考 | gaokao.chsi.com.cn | 教育部官方平台 |
| 掌上高考 | www.gaokao.cn | 数据聚合平台 |
| 各省考试院 | 见上方列表 | 省级官方数据 |
