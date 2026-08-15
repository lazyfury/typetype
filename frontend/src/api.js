const BASE = '/api'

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
