# TypeType · 英文跟打练习

前后端分离的英文跟打器：把网页正文/长文变成跟打课程 —— 展示**英文句子 + 美式音标 + 中文语义 + 词典释义**，逐句/逐词跟打、实时校验、整段验证；支持账号、成绩统计与排行榜，并可用 LLM 从任意长文一键生成新课程。

![TypeType 界面预览](images/preview.png)

## 功能

**跟打练习**
- 逐字符实时校验（绿 = 对 / 红 = 错）、词级判定 chips、`Backspace` 回退不阻塞
- 两种模式：**逐句**（句末 `Enter` 继续）/ **连打**（句间无缝衔接不丢字）
- 当前词实时词典（词头 / 音标 / 词性 / 释义 / 原文例句）、点击发音
- 输入框上方发音条（当前词 + 美式 IPA），**打完整词自动发音**（可关）
- 上一句 / 下一句（按钮或 `Alt + ←/→`）
- **禅模式**：只保留输入框居中（大字号），`Esc` 退出
- 整段验证：字符/单词正确率、WPM、用时、逐句明细、错词回顾
- 深浅主题

**课程生成（LLM 直调）**
- 粘贴长文 → 自动分段分句（原文绝不改写）→ LLM 生成中文语义 / 美式音标 / 词典
- 异步任务 + 进度条，生成课程归属当前用户（私有），系统课程全局共享
- 需登录使用（防止匿名消耗 LLM 额度）

**账号 / 统计 / 排行榜**
- 注册 / 登录 / 登出（DRF Token 认证，前端 localStorage 持久化）
- 每完成一句自动上报成绩（字符/单词/用时/**删除字符**）
- 个人主页：累计统计（词数、字符、正确率、WPM、删除率、时长）、近 14 天练习趋势图、简单分析（准确率/WPM/连续练习天数评级）、最近练习记录
- 排行榜：按总词数排名（Top 20 + 我的排名，含正确率 / WPM）

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Django 4.2 LTS + Django REST Framework + SQLite（Token 认证） |
| 前端 | Vue 3 + Vite 5（无 UI 框架，手写样式） |
| LLM | OpenAI 兼容接口直调（DeepSeek），仅标准库，零第三方依赖 |
| 音标/语义 | LLM 生成（美式 IPA），不依赖任何词典 API |

## 快速开始

```bash
# 1. 后端（端口 8000）—— 首次需配置 LLM Key（课程生成功能）
cd backend
cp .env.example .env        # 填入 LLM_API_KEY，或直接用环境变量
./venv/bin/python manage.py migrate
./venv/bin/python manage.py seed          # 导入内置数据（5 段 / 20 句 / 142 词条）
./venv/bin/python manage.py runserver

# 2. 前端（端口 5173，vite 代理 /api → 8000）
cd frontend
npm install
npm run dev
```

打开 http://localhost:5173 开始跟打。

**LLM 配置**（OpenAI 兼容接口，`.env` 或环境变量）：

```bash
LLM_API_KEY=sk-xxx                    # 必填
LLM_BASE_URL=https://api.deepseek.com/v1   # 默认 OpenAI
LLM_MODEL=deepseek-chat                # 注意：推理模型（如 deepseek-v4-flash）会先烧 token 在 reasoning 上，请用非推理模型
```

## 数据模型

```
Course(owner) ─┬─ Article(user) ─┬─ Paragraph ── Sentence ── WordIpa
               │                 │      └─ Lexeme（全局词典，小写去重）
               └─ GenerationJob(user, course)  ← 长文生成任务（异步线程）
TypingStat(user)                    ← 单句成绩上报（统计/排行榜数据源）
```

- 归属规则：`owner/user = NULL` 为系统默认（全局可见）；用户生成的课程/文章私有，仅创建者可见
- 数据流（内置数据）：`reference/data.js` → node 转 `backend/data.json` → `manage.py seed`

## REST API

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/courses/` | 课程树（匿名见全局，登录加自己的） |
| GET | `/api/paragraphs/` | 全部自然段 |
| GET | `/api/lexemes/` | 词典（`?words=a,b,c` 批量） |
| POST | `/api/auth/register/` `/api/auth/login/` `/api/auth/logout/` | 账号 |
| GET | `/api/me/` | 用户信息 + 累计统计 + 14 天趋势 + 最近记录 |
| POST | `/api/stats/` | 上报一句成绩（需登录） |
| GET | `/api/leaderboard/` | 排行榜（Top 20 + 我的排名） |
| POST | `/api/generate/` | 提交长文生成课程（需登录，异步） |
| GET | `/api/generate/jobs/<id>/` | 生成任务进度 |

## 验证

- 纯函数单测：`frontend/src/utils.js`（词判定/音标覆盖/括号对齐）可用 node 直接跑
- 浏览器端到端：Chrome headless + CDP（见 `agent.md`）
- 本地模拟 LLM：起一个 OpenAI 兼容假服务，设 `LLM_BASE_URL` 指向它即可全流程测试（测试后 `manage.py seed` 恢复词典）

## 文档

- `agent.md` — 项目流程、关键决策与常见坑（LLM 选型、网络约束、数据维护）
