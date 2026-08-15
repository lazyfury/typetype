/** 跟打核心逻辑（纯函数，可测试） */

/** 将句子拆成单词区间 [{start, end, word}]（不含标点） */
export function splitWords(en) {
  const ranges = []
  const re = /[\w'-]+/g
  let m
  while ((m = re.exec(en)) !== null) {
    ranges.push({ start: m.index, end: m.index + m[0].length, word: m[0] })
  }
  return ranges
}

/** 用户已输入的部分词列表（按空白拆分，去掉尾部未完成词的空格） */
function typedWords(typed) {
  return typed.trimEnd().split(/\s+/).filter(Boolean)
}

/**
 * 字符状态：ok 正确 / err 错误 / pend 未输入
 * 按「词内对齐」判定：每个目标词与其对应的用户输入词逐字符比较。
 * 这样打错一个字符后不会整句错位飘红；注意缺/多打字符导致词位整体偏移时，
 * 后续本应对齐的词会整体逐字标红（启发式局限，可接受）。
 * 用户词可能带前导标点（如目标 "(updated" 时输入词为 "(updated"），
 * 与目标词对齐时先跳过前导标点，避免括号把整词顶错位。
 */
export function charStatus(typed, target, i, ranges = splitWords(target)) {
  if (i >= typed.length) return 'pend'
  const r = ranges.find(x => x.end > i)          // 覆盖下标 i 的目标词（间隙归下一个词）
  const idx = r ? ranges.indexOf(r) : -1
  const uw = idx >= 0 ? typedWords(typed)[idx] : undefined
  if (r && uw !== undefined) {
    const off = i - r.start
    if (off >= 0 && off < uw.length) {
      // 跳过用户词前导标点后，目标词字符与用户词逐字符对齐
      const lead = uw.match(/^[^\w'-]*/)[0].length
      const k = off + lead
      if (k >= 0 && k < uw.length) {
        return uw[k] === target[i] ? 'ok' : 'err'
      }
    }
  }
  // 词数错位 / 词间隙 / 越界时退化为直接下标比较
  return typed[i] === target[i] ? 'ok' : 'err'
}

/**
 * 词状态：pending 未开始 / typing 输入中 / ok 正确 / err 错误
 * 按「用户第 n 个完整词 vs 目标第 n 个词」判定，与用户的直觉一致。
 * 比较前去掉用户词两侧标点（如 "(updated" / "Monday):" 中的括号冒号）。
 */
export function wordStatus(typed, target, r, ranges = splitWords(target)) {
  const idx = ranges.findIndex(x => x.start === r.start)
  if (idx < 0) return 'pending'                   // 防御：r 不在目标句中
  const tw = ranges[idx].word
  const uw = typedWords(typed)[idx]
  if (uw === undefined) {
    // 这个词用户还没开始（可能前一个词多打了字符越界到这里）
    return typed.length > r.start ? 'typing' : 'pending'
  }
  if (typed.length < r.end) return 'typing'       // 仍在输入这个词
  // 去掉用户词首尾标点后与目标词比较
  return uw.replace(/^[^\w'-]+|[^\w'-]+$/g, '') === tw ? 'ok' : 'err'
}

/** 当前词下标（正在输入或即将输入） */
export function currentWordIndex(typed, wordRanges) {
  for (let i = 0; i < wordRanges.length; i++) {
    if (typed.length <= wordRanges[i].end) return i
  }
  return wordRanges.length - 1
}

/** 对齐后的匹配字符数（用于正确率统计，与界面着色一致） */
export function matchingCharCount(typed, target, ranges = splitWords(target)) {
  let ok = 0
  for (let i = 0; i < typed.length; i++) {
    if (charStatus(typed, target, i, ranges) === 'ok') ok++
  }
  return ok
}

/** 浏览器语音朗读 */
export function speak(text, rate = 1) {
  if (!('speechSynthesis' in window)) return
  speechSynthesis.cancel()
  const u = new SpeechSynthesisUtterance(text)
  u.lang = 'en-US'
  u.rate = rate
  const voices = speechSynthesis.getVoices()
  const v = voices.find(v => /en[-_]US/i.test(v.lang) && /(Samantha|Alex|Google US English|Microsoft Aria|Microsoft Jenny|Zira|Karen)/i.test(v.name))
         || voices.find(v => /^en/i.test(v.lang))
  if (v) u.voice = v
  speechSynthesis.speak(u)
}

/** HTML 转义 */
export function esc(s) {
  return String(s ?? '').replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]))
}
