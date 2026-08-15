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

/** 字符状态：ok 正确 / err 错误 / pend 未输入 */
export function charStatus(typed, target, i) {
  if (i >= typed.length) return 'pend'
  return typed[i] === target[i] ? 'ok' : 'err'
}

/** 词状态：pending 未开始 / typing 输入中 / ok 正确 / err 错误 */
export function wordStatus(typed, target, r) {
  if (typed.length <= r.start) return 'pending'
  if (typed.length <= r.end) return 'typing'
  let ok = true
  for (let i = r.start; i < r.end; i++) {
    if (charStatus(typed, target, i) !== 'ok') { ok = false; break }
  }
  return ok ? 'ok' : 'err'
}

/** 当前词下标（正在输入或即将输入） */
export function currentWordIndex(typed, wordRanges) {
  for (let i = 0; i < wordRanges.length; i++) {
    if (typed.length <= wordRanges[i].end) return i
  }
  return wordRanges.length - 1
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
  return s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]))
}
