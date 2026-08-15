const BASE = '/api'

export async function fetchParagraphs() {
  const r = await fetch(`${BASE}/paragraphs/`)
  if (!r.ok) throw new Error(`paragraphs API ${r.status}`)
  return r.json()
}

/** 拉取词典（word -> {word, pos, zh}） */
export async function fetchLexemes() {
  const r = await fetch(`${BASE}/lexemes/`)
  if (!r.ok) throw new Error(`lexemes API ${r.status}`)
  return r.json()
}
