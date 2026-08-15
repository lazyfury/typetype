const BASE = '/api'

/** 拉取完整课程树（课程 > 文章 > 段落 > 句子 > 音标） */
export async function fetchCourses(signal) {
  const r = await fetch(`${BASE}/courses/`, { signal })
  if (!r.ok) throw new Error(`courses API ${r.status}`)
  return r.json()
}

export async function fetchParagraphs(signal) {
  const r = await fetch(`${BASE}/paragraphs/`, { signal })
  if (!r.ok) throw new Error(`paragraphs API ${r.status}`)
  return r.json()
}

/** 拉取词典（word -> {word, pos, zh}） */
export async function fetchLexemes(signal) {
  const r = await fetch(`${BASE}/lexemes/`, { signal })
  if (!r.ok) throw new Error(`lexemes API ${r.status}`)
  return r.json()
}
