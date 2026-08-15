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

## 长文生成课程（LLM 直调）

- 前端「生成课程」按钮 → 粘贴长文 → 后端 `POST /api/generate/` 建 GenerationJob → 后台线程执行 → 前端轮询 `GET /api/generate/jobs/<id>/`
- 管线 `backend/api/generation.py`：确定性分段/分句（空行分段、标点切句+缩写保护+超长二次切分）→ 每批 ≤10 句调 LLM（结构化 JSON）→ 校验 en 与原文逐字一致（去空白比对，失败重试一次）→ 入库 Course > Article > Paragraph > Sentence > WordIpa + 合并 Lexeme
- **en 绝不交给 LLM 改写**（只生成 zh/ipa/词典）；音标缺失时容错重试一次
- LLM 走 OpenAI 兼容接口（`api/llm.py`，仅标准库 urllib）：环境变量 `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL`（settings.py 有注释）
- 模型已配置：`backend/.env`（勿提交 git）→ DeepSeek，`LLM_MODEL=deepseek-chat`（注意：`deepseek-v4-flash` 是推理模型会先烧 token 在 reasoning_content，生成管线务必用 `deepseek-chat`）
- 本地端到端测试：起 mock LLM（/tmp 里的 OpenAI 兼容假服务）后设 `LLM_BASE_URL=http://127.0.0.1:9998/v1` 即可全流程验证
- 注意：mock 的 update_or_create 会覆盖真实词典，测试后要 `manage.py seed` 恢复

## 会员账号 / 统计 / 排行榜

- 账号：Django 内置 User + DRF Token 认证（`rest_framework.authtoken`），前端 localStorage 存 token
  - `POST /api/auth/register|login/` 返回 token；`POST /api/auth/logout/` 吊销；`GET /api/me/` 返回用户+累计统计
- 统计：登录用户每完成一句，前端 `POST /api/stats/` 上报 {course, paragraph, char_ok/tot, word_ok/tot, duration}，落 `TypingStat`（`sentStart` 在切句/重打/换段时重置，单句时长=完成时刻-开始时刻）
- 排行榜：`GET /api/leaderboard/` 按总词数降序，返回 top20 + 当前用户排名（WPM=总词/(总秒/60)，正确率=对字符/总字符）
- 前端：AuthModal（登录/注册）、LeaderboardModal（排行榜）、工具栏用户 chip / 退出；未登录不记录成绩
- **课程归属**：`Course.owner`（空=系统默认课程，全局可见）；生成的课程绑定创建者，`/api/courses/` 匿名只见全局、登录见全局+自己的；`GenerationJob.user` 记录发起人；生成接口**仅登录用户可用**（防匿名耗 LLM 额度），前端未登录点「生成课程」会先弹登录框
- **文章归属**：`Article.user` 同样绑定创建者（生成时写入）；Django admin 的 Article 列表显示 课程/创建者 列，Course 列表显示 owner；前端 CourseNav 下拉显示归属：课程 meta 前缀「系统 / 我的 / 用户名」，文章 meta 追加「by 用户名」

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
