"""长文 → 课程 生成管线。

流程（确定性切分 + LLM 标注，en 原文绝不交给 LLM 改写）：
  1. split_paragraphs  按空行分段（无空行时按行/整段启发式）
  2. split_sentences    标点切句 + 缩写保护 + 超长句二次切分
  3. _annotate_batch    每批 ≤MAX_SENT_BATCH 句调 LLM：zh / 每词美式 IPA / 词典词条
  4. 校验 en 与原文逐字一致（去空白比较），不一致自动重试一次
  5. 入库：Course → Article → Paragraph → Sentence → WordIpa，并合并 Lexeme
"""
import re
from datetime import date

from django.db import transaction

from .llm import LLMError, chat_json
from .models import (
    Article,
    Course,
    GenerationJob,
    Lexeme,
    Paragraph,
    Sentence,
    WordIpa,
)

MAX_CHARS = 60000      # 单次生成文本上限（字符）
MAX_PARAGRAPHS = 30    # 段落上限
MAX_SENT_BATCH = 10    # 每次 LLM 调用最多标注的句子数
SENT_LIMIT = 90        # 超长句子二次切分阈值（字符）
SENT_MIN_CUT = 18      # 二次切分时不切开头过短的部分

WORD_RE = re.compile(r"[\w'-]+")

# 常见缩写（后面紧跟句点时不要断句）
_ABBREV = {
    "mr", "mrs", "ms", "dr", "prof", "rev", "sr", "jr", "st", "vs", "etc",
    "e.g", "i.e", "no", "fig", "al", "approx", "dept", "univ", "inc", "ltd",
    "co", "corp", "u.s", "u.k", "jan", "feb", "mar", "apr", "jun", "jul",
    "aug", "sep", "oct", "nov", "dec",
}

SYSTEM_PROMPT = """你是英文跟打课程的数据标注器。用户会给出若干英文句子（编号 1. 2. 3. …），
请你为每个句子生成标注，并只输出一个 JSON 对象，格式如下：
{
  "segments": [
    {
      "en": "原句（必须与给定的句子逐字一致，不得改写、增删任何单词或标点）",
      "zh": "中文语义提示（简短自然，作为跟打时的语义提示）",
      "ipa": {"单词": "该单词的美式 IPA 音标（不含斜杠，重音用 ˈ 和 ˌ 标注）"}
    }
  ],
  "words": [
    {"word": "单词（小写）", "pos": "词性（如 n. / v. / adj. / adv. / prep. / conj. / pron. / art.）", "zh": "中文释义"}
  ]
}
要求：
1. en 必须与输入句子完全一致，这是跟打原文，严禁改写；
2. ipa 的 key 必须覆盖句子中出现的每个英文单词，只写单词本身（不含 # @ & 等前后缀符号，如 #documentation 的 key 是 documentation；含大小写，如 Godot、I've）；
3. words 汇总本批句子中所有出现过的单词（小写去重、同样去掉 # @ & 等符号），用于词典。"""


def _normalize(s):
    """去空白后比较，用于校验 en 与原文一致（容忍换行/多余空格差异）"""
    return re.sub(r"\s+", "", s or "")


# ---------- 分段 ----------

def split_paragraphs(text):
    """按空行分段；无空行时启发式处理（长行视为一段正文，短行按行分段）。"""
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n[ \t]*\n", text)
    if len(blocks) <= 1:
        lines = text.split("\n")
        if lines and max(len(l) for l in lines) > 120:
            candidates = [text]
        else:
            candidates = lines
    else:
        candidates = blocks
    out = []
    for b in candidates:
        b = b.strip()
        if len(b) >= 5:
            out.append(b)
        if len(out) >= MAX_PARAGRAPHS:
            break
    return out


# ---------- 分句 ----------

def _looks_abbrev(seg):
    w = re.sub(r"[^a-zA-Z.]", "", seg).lower().rstrip(".")
    return w in _ABBREV


def _split_long(seg, limit=SENT_LIMIT, minlen=SENT_MIN_CUT):
    """超长片段在逗号/分号/冒号处二次切分（保留切点标点，如 ", "），
    无标点则在单词边界硬切。"""
    parts, rest = [], seg
    while len(rest) > limit:
        cut = -1
        for ch in ",;:—":
            idx = rest.rfind(ch, minlen, limit)
            if idx > cut:
                cut = idx
        if cut < 0:
            cut = rest.rfind(" ", minlen, limit)
        if cut < 0:
            parts.append(rest)
            rest = ""
            break
        parts.append(rest[: cut + 1])
        rest = rest[cut + 1 :].lstrip()
    if rest:
        parts.append(rest)
    return parts


def split_sentences(text):
    """把段落切成适合跟打的句子。

    - 在 . ! ? … 后（且后跟空白/引号/括号/行尾）断句；
    - 常见缩写（Mr. Dr. etc.）不断句；小数（3.6）不断句；
    - 超长片段在逗号/分号处二次切分，与现有数据风格一致（句子可带尾逗号）。
    """
    text = (text or "").strip()
    if not text:
        return []
    segments, pos = [], 0
    # 句末标点后可跟零个或多个收尾符（引号/括号），其后需为空白或结尾
    for m in re.finditer(r"[^.!?…]*?[.!?…]+[\"')\u2019\u201d\]]*?(?=\s|$)", text):
        segments.append(text[pos : m.end()])
        pos = m.end()
    tail = text[pos:].strip()
    if tail:
        segments.append(tail)
    # 缩写保护：以缩写结尾的片段并入下一段
    merged = []
    for seg in segments:
        if merged and _looks_abbrev(merged[-1]):
            merged[-1] = (merged[-1] + seg).strip()
        else:
            merged.append(seg)
    out = []
    for seg in merged:
        out.extend(_split_long(seg))
    return [s.strip() for s in out if s.strip()]


# ---------- LLM 标注 ----------

def _clean_word_key(s):
    """去掉单词 key 的首尾符号（#documentation → documentation），与前端 splitWords 对齐"""
    return re.sub(r"^[^\w'-]+|[^\w'-]+$", "", s or "")


def _annotate_batch(batch):
    """为一批句子生成标注；en 必须与原文一致（去空白比较），失败重试一次。"""
    lines = "\n".join(f"{i + 1}. {s}" for i, s in enumerate(batch))
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"请为下面 {len(batch)} 个句子生成标注：\n{lines}"},
    ]
    for attempt in (1, 2):
        data = chat_json(messages)
        segments = data.get("segments") or []
        words = data.get("words") or []
        if len(segments) != len(batch):
            if attempt == 2:
                raise LLMError(f"LLM 返回句子数不符（{len(segments)} ≠ {len(batch)}），请重试")
            continue
        if not all(
            _normalize(s.get("en", "")) == _normalize(t) for s, t in zip(segments, batch)
        ):
            if attempt == 2:
                raise LLMError("LLM 返回的句子与原文不一致（en 被改写），请检查文本后重试")
            continue
        # 归一化 ipa key 与词典词条：去掉首尾符号（LLM 会把 #documentation 整体当 key）
        for seg in segments:
            ipa = {}
            for k, v in (seg.get("ipa") or {}).items():
                ck = _clean_word_key(k)
                if ck and v:
                    ipa[ck] = v
            seg["ipa"] = ipa
        cleaned_words = []
        for w in words or []:
            cw = _clean_word_key(w.get("word", ""))
            if cw:
                cleaned_words.append({"word": cw, "pos": w.get("pos", ""), "zh": w.get("zh", "")})
        words = cleaned_words
        # 音标覆盖校验：缺失时重试一次，仍缺则接受（前端对应单词音标留空）
        missing = [
            w for s in segments for w in WORD_RE.findall(s.get("en", ""))
            if w not in s["ipa"]
        ]
        if missing and attempt == 1:
            continue
        return segments, words
    raise LLMError("LLM 标注失败，请重试")


# ---------- 入库 ----------

def _para_title(para, idx):
    s = re.sub(r"\s+", " ", para).strip().rstrip(".,;:!?…")
    if not s:
        return f"段落 {idx + 1}"
    return s[:20] + ("…" if len(s) > 20 else "")


def run_generation(job_pk):
    """后台线程执行生成任务（从 job 读取输入，写库后更新 job 状态）。"""
    from django.db import close_old_connections

    job = GenerationJob.objects.get(pk=job_pk)
    try:
        job.status = "running"
        job.step = "正在分段…"
        job.progress = 2
        job.save(update_fields=["status", "step", "progress", "updated_at"])

        paras = split_paragraphs(job.text)
        if not paras:
            raise LLMError("文本中没有可用内容（请至少粘贴一段 5 字符以上的英文）")
        total = len(paras)

        built = []            # [(para, [segments])]
        all_words = {}        # word(lower) -> (pos, zh)，首个出现者优先
        seg_count = 0

        for i, para in enumerate(paras):
            job.step = f"段落 {i + 1}/{total} · 正在生成"
            job.progress = 5 + int(85 * i / total)
            job.save(update_fields=["step", "progress", "updated_at"])

            sents = split_sentences(para)
            if not sents:
                sents = [para]  # 防御：整段作为一句
            segs = []
            for b in range(0, len(sents), MAX_SENT_BATCH):
                batch = sents[b : b + MAX_SENT_BATCH]
                segs_b, words_b = _annotate_batch(batch)
                segs.extend(segs_b)
                for w in words_b or []:
                    word = (w.get("word") or "").strip().lower()
                    if word and word not in all_words:
                        all_words[word] = (
                            w.get("pos", "").strip(),
                            w.get("zh", "").strip(),
                        )
            built.append((para, segs))
            seg_count += len(segs)

        job.step = "正在写入课程…"
        job.progress = 93
        job.save(update_fields=["step", "progress", "updated_at"])

        with transaction.atomic():
            course = Course.objects.create(
                title=job.title,
                description=f"由长文生成 · {date.today().isoformat()}",
                owner=job.user,
                sort_order=Course.objects.count() + 1,
            )
            article = Article.objects.create(course=course, title="正文", user=job.user, sort_order=1)
            for pi, (para, segs) in enumerate(built):
                p = Paragraph.objects.create(
                    article=article, title=_para_title(para, pi), sort_order=pi + 1
                )
                for si, seg in enumerate(segs):
                    s = Sentence.objects.create(
                        paragraph=p,
                        text=seg["en"],
                        zh=seg.get("zh", ""),
                        sort_order=si + 1,
                    )
                    for w, ipa in (seg.get("ipa") or {}).items():
                        if ipa:
                            WordIpa.objects.create(sentence=s, word=w, ipa=ipa)
            for word, (pos, zh) in all_words.items():
                if pos or zh:
                    Lexeme.objects.update_or_create(
                        word=word, defaults={"pos": pos, "zh": zh}
                    )

        ipa_count = sum(len(s.get("ipa") or {}) for _, segs in built for s in segs)
        job.course = course
        job.stats = f"{len(built)} 段 / {seg_count} 句 / {ipa_count} 音标 / {len(all_words)} 词条"
        job.step = "完成"
        job.progress = 100
        job.status = "success"
        job.save(update_fields=["course", "stats", "step", "progress", "status", "updated_at"])
    except Exception as e:  # noqa: BLE001 —— 任何异常都落库并展示给前端
        import traceback
        traceback.print_exc()
        job.status = "error"
        job.error = str(e)[:2000]
        job.save(update_fields=["status", "error", "updated_at"])
    finally:
        close_old_connections()
