# TypeType 跟打练习 —— Django 后端

Django 4.2 LTS + Django REST Framework + SQLite。

## 模型
- `Paragraph` 自然段（title、sort_order）
- `Sentence` 句子（paragraph FK、text、zh、sort_order）
- `WordIpa` 单词音标（sentence FK、word、ipa）
- `Lexeme` 词典条目（word、pos、zh）

## API
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/paragraphs/ | 段落列表（含句子与音标） |
| GET | /api/lexemes/ | 词典条目（支持 ?word= 查询） |
| GET | /api/lexemes/bulk/ | 批量查询 ?words=a,b,c |

## 数据
`seed.py`：解析 reference/data.js（PARAGRAPHS + DICT）导入 SQLite。
音标与释义由 LLM 生成（美式 IPA），非 API 抓取。

## 运行
```bash
cd backend
./venv/bin/python manage.py migrate
./venv/bin/python manage.py seed
./venv/bin/python manage.py runserver
```
