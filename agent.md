# TypeType 项目记忆（agent.md）

> 本项目开发过程中的流程与关键决策记录。给后续接手的 agent 看。

## 项目由来

用户想要一个**英文跟打器**：把网页正文按自然段切片，展示英文句子 + 音标/读音 + 语义提示，逐句/逐词跟打、实时校验、整段验证。最初以 Godot 官方文档首页（docs.godotengine.org/en/stable/）为内容来源。

## 演进历史

1. **抓取内容**：docs.godotengine.org 有 Cloudflare 拦截（HTTP 429 + challenge），改用 GitHub API 拉取源码 `godotengine/godot-docs` 仓库的 `index.rst`（raw.githubusercontent.com 被墙，api.github.com 可直连）。
2. **音标方案演进**：先试 dictionaryapi.dev（502/限流、且返回的 IPA 不规范如 `tʉː`）→ **用户明确要求：音标和语义一律由 LLM 生成，禁止用 API**。
3. **单文件原型**（reference/typing_game.html + data.js）：功能迭代中踩过的坑——
   - 光标必须在当前位置（不是行尾）
   - 输入框未输入字符要显示浅灰预览（不能空白）
   - 连打模式句末同步切换避免丢字
4. **重构为前后端分离**（本次）：Django 4.2 + DRF + SQLite 后端，Vue 3 + Vite 前端，数据入库（seed），词典面板独立组件。

## 内容数据

- 5 个自然段 / 20 句 / ~295 词，全部标注美式 IPA 和词典释义（词性+中文）
- 段落：欢迎页(4) / 选择入口(5) / 侧边栏与搜索(2) / 参与其中(4) / 离线文档(5)
- 数据流：`reference/data.js`（唯一人工编辑源）→ node 转 `backend/data.json` → `manage.py seed` 入 SQLite

## 环境约束

- macOS (darwin-arm64)，系统 Python 3.9.6 → 后端锁定 **Django 4.2 LTS**（Django 5 需 3.10+）
- Node 22 / npm 10 → Vite 5 + Vue 3.4
- pypi / npm / github.com 均可直连；raw.githubusercontent.com、docs.godotengine.org 被墙或拦截
- 代理 127.0.0.1:7890 通常未运行，需走代理时先检查

## 常用命令速查

```bash
# 后端
cd ~/typetype/backend && ./venv/bin/python manage.py runserver
./venv/bin/python manage.py seed

# 前端
cd ~/typetype/frontend && npm run dev

# headless 验证
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --no-first-run --virtual-time-budget=5000 --dump-dom "http://localhost:5173/"
```

## 用户偏好

- 中文交流；音标用 LLM 美式 IPA；界面中文提示
- 跟打交互要"所见即所得"：当前词高亮、词典跟随、光标位置准确
- 数据修改后要自动化验证（词判定/音标覆盖/词典渲染）
