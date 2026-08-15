---
name: typetype-development
description: 在 ~/typetype（TypeType 跟打练习）项目上开发、修改、扩展功能时使用。项目是前后端分离的英文跟打器：Django 4.2 + DRF + SQLite 后端，Vue 3 + Vite 前端。包含数据模型、API、跟打核心逻辑（逐字符校验/词判定/连打）、词典面板、音标（LLM 生成的美式 IPA）与语义数据维护、headless Chrome 自动化测试方法。也用于向该项目追加新段落/新句子/新词典条目。
---

# TypeType 跟打练习项目

前后端分离的英文跟打器：显示英文句子 + 音标/读音 + 词典释义，用户逐句/逐词跟打，实时校验对错，整段验证。

## 项目结构

```
~/typetype/
├── reference/          # 旧版单文件（typing_game.html + data.js），数据源
├── backend/            # Django 4.2 + DRF + SQLite
│   ├── api/            # models / serializers / views / seed 命令
│   ├── data.json       # seed 数据（由 reference/data.js 转换，勿手改）
│   └── venv/           # Python 虚拟环境（不入库）
├── frontend/           # Vue 3 + Vite
│   └── src/            # App.vue + components（ParagraphList/SentenceCard/DictPanel/SummaryPanel）
├── skills/typetype-development/SKILL.md
└── agent.md            # 项目流程与记忆
```

## 运行

```bash
# 后端（API: http://127.0.0.1:8000/api/）
cd ~/typetype/backend
./venv/bin/python manage.py runserver

# 前端（页面: http://localhost:5173/，vite 代理 /api → 8000）
cd ~/typetype/frontend
npm run dev
```

## 数据模型（backend/api/models.py）

| 模型 | 说明 |
|---|---|
| Paragraph | 自然段（title、sort_order） |
| Sentence | 句子（paragraph FK、text、zh 语义提示、sort_order） |
| WordIpa | 句子内单词音标（sentence FK、word、ipa） |
| Lexeme | 词典条目（word 小写唯一、pos 词性、zh 释义） |

API：`GET /api/paragraphs/`（含句子+音标）、`GET /api/lexemes/`（无参=全部，`?words=a,b`=批量）。

## 数据维护流程（加新段落/句子）

1. 编辑 `reference/data.js`：PARAGRAPHS（每句含 en/zh/ipa 对象）+ DICT（词条）
2. 转换并导入：
   ```bash
   cd ~/typetype/backend
   node -e "const fs=require('fs'),vm=require('vm');const s=fs.readFileSync('../reference/data.js','utf8')+'\nthis.__P=PARAGRAPHS;this.__D=DICT;';const c=vm.createContext({});vm.runInContext(s,c);fs.writeFileSync('data.json',JSON.stringify({paragraphs:c.__P,dict:c.__D}));"
   ./venv/bin/python manage.py seed
   ```

## 音标生成规范（LLM，不用 API）

- 一律标准**美式 IPA**，由 LLM 直接生成，**禁止调用 dictionaryapi 等外部 API**（用户明确要求）
- 特殊 token 处理：`2D→tuː diː`、`3D→θriː diː`、`HTML→eɪtʃ tiː ɛm ɛl`（逐字母）、`Godot→ˈɡɑːdoʊ`、`ePub→ˈiːpʌb`、`GitHub→ˈɡɪthʌb`
- 句中拆词用 `[\w'-]+`：`3.6` 拆成 `3`+`6`，`index.html` 拆成 `index`+`html`，`#documentation` 拆成词 `documentation`（`#` 作为普通输入字符）
- 词典 DICT 的 key 统一小写；句子内 `ipa` 的 key 保持原词大小写
- 每个单词都必须有音标与释义（自动化校验：`wordStatus` 全覆盖检查）

## 跟打核心逻辑（frontend/src/utils.js）

- `splitWords`：句子 → 词区间 [{start,end,word}]
- `charStatus`：逐字符 ok/err/pend
- `wordStatus`：词判定 pending/typing/ok/err（typed 越过词尾即判定）
- `currentWordIndex`：当前词 = 第一个 `typed.length <= r.end` 的词（用于词典跟随）
- `speak`：speechSynthesis 英文朗读

关键交互决策（历史教训）：
- **光标插入位置**：必须插在 `i === typed.length` 处（紧跟已输字符），不能 append 在行尾——否则输入几个字符后光标跑到末尾，输入框看起来"损坏"
- **未输入字符显示目标字符浅灰**（不能透明占位），当前待输字符蓝色高亮——空输入框会被用户误认为"坏了"
- **连打模式**：句末 `nextSentence()` 同步调用（不用 setTimeout），否则快速连打丢字符
- 逐句模式：句末 waitEnter='next'，Enter 处理；连打模式句末自动切，段末出总结

## 自动化测试（headless Chrome）

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --disable-gpu --no-first-run --virtual-time-budget=5000 \
  --dump-dom "http://localhost:5173/" > /tmp/dom.html
# 然后 python/grep 检查关键元素；交互测试用 document.body.setAttribute('data-test', ...) 注入结果
```

## 词典面板

右侧栏 `DictPanel`：当前词 + 音标 + 🔊发音 + 词性 + 释义 + 原文例句（当前词高亮）。随 typing 实时切换（currentWordIndex）。`/api/lexemes/` 一次全量拉取缓存。
