# TypeType · 英文跟打练习

前后端分离的英文跟打器：从 Godot 官方文档首页提取 5 个自然段（20 句），展示**英文句子 + 美式音标 + 中文语义 + 词典释义**，逐句/逐词跟打，实时校验对错，整段验证（正确率 / WPM / 错词回顾）。

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Django 4.2 LTS + Django REST Framework + SQLite |
| 前端 | Vue 3 + Vite 5 |
| 音标/语义 | LLM 生成（美式 IPA），无外部词典 API |

## 快速开始

```bash
# 1. 后端（端口 8000）
cd backend
./venv/bin/python manage.py runserver

# 2. 前端（端口 5173，vite 代理 /api → 8000）
cd frontend
npm run dev
```

打开 http://localhost:5173 开始跟打。

## 功能

- **跟打**：逐字符实时校验（绿=对/红=错）、词级判定 chips、Backspace 回退
- **两种模式**：逐句（句末 Enter）/ 连打（无缝衔接不丢字）
- **词典面板**：当前词实时释义（词头/音标/词性/释义/原文例句），点击发音
- **整段验证**：字符&单词正确率、WPM、用时、逐句明细、错词回顾
- **发音**：speechSynthesis（整句/慢速/单词）

## 数据

- 模型：Paragraph / Sentence / WordIpa / Lexeme（见 `backend/api/models.py`）
- 数据源：`reference/data.js`（PARAGRAPHS + DICT，唯一人工编辑源）
- 导入：node 转 JSON → `./venv/bin/python manage.py seed`

## 文档

- `agent.md` — 项目流程与记忆
- `skills/typetype-development/SKILL.md` — 开发 skill（数据维护、音标规范、测试方法）
