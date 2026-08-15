const BASE = '/api'

/** 拉取完整课程树（课程 > 文章 > 段落 > 句子 > 音标；登录时带 token 可见私有课程） */
export async function fetchCourses(signal) {
  const r = await authFetch(`${BASE}/courses/`, { signal })
  return r
}

export async function fetchParagraphs(signal) {
  const r = await authFetch(`${BASE}/paragraphs/`, { signal })
  return r
}

/** 拉取词典（word -> {word, pos, zh}） */
export async function fetchLexemes(signal) {
  const r = await authFetch(`${BASE}/lexemes/`, { signal })
  return r
}

/** 提交长文生成课程，返回任务 {id, status, ...}（需登录） */
export async function startGeneration(title, text) {
  return authFetch(`${BASE}/generate/`, {
    method: 'POST',
    body: JSON.stringify({ title, text }),
  })
}

/** 查询生成任务进度 */
export async function fetchGenerationJob(id, signal) {
  const r = await fetch(`${BASE}/generate/jobs/${id}/`, { signal })
  if (!r.ok) throw new Error(`generate job API ${r.status}`)
  return r.json()
}

/* ---------- 账号 / 统计 / 排行榜 ---------- */

const TOKEN_KEY = 'tt-token'
const USER_KEY = 'tt-user'

export function getToken() {
  try { return localStorage.getItem(TOKEN_KEY) || '' } catch (e) { return '' }
}
export function setToken(t) {
  try { t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY) } catch (e) { /* ignore */ }
}
export function getStoredUser() {
  try { return JSON.parse(localStorage.getItem(USER_KEY) || 'null') } catch (e) { return null }
}
export function setStoredUser(u) {
  try { u ? localStorage.setItem(USER_KEY, JSON.stringify(u)) : localStorage.removeItem(USER_KEY) } catch (e) { /* ignore */ }
}

/** 带 token 的 fetch（JSON 请求，非 2xx 抛错并携带后端 error 文案） */
async function authFetch(url, opts = {}) {
  const headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) }
  const token = getToken()
  if (token) headers.Authorization = `Token ${token}`
  const r = await fetch(url, { ...opts, headers })
  const data = await r.json().catch(() => ({}))
  if (!r.ok) {
    const err = new Error(data.error || data.detail || `API ${r.status}`)
    err.status = r.status
    throw err
  }
  return data
}

export const apiRegister = (username, password) =>
  authFetch(`${BASE}/auth/register/`, { method: 'POST', body: JSON.stringify({ username, password }) })
export const apiLogin = (username, password) =>
  authFetch(`${BASE}/auth/login/`, { method: 'POST', body: JSON.stringify({ username, password }) })
export const apiLogout = () => authFetch(`${BASE}/auth/logout/`, { method: 'POST' })
export const fetchMe = () => authFetch(`${BASE}/me/`)
export const postStats = stats =>
  authFetch(`${BASE}/stats/`, { method: 'POST', body: JSON.stringify(stats) })
export const fetchLeaderboard = () => authFetch(`${BASE}/leaderboard/`)
