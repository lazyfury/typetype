<template>
  <div :class="{ zen: zenMode }">
    <header class="topbar">
      <div class="brand">
        <span class="brand-mark" aria-hidden="true">TT</span>
        <h1>TypeType</h1>
      </div>

      <CourseNav
        :courses="courses"
        :course-idx="courseIdx"
        :article-idx="articleIdx"
        :me="user"
        @select-course="selectCourse"
        @select-article="selectArticle"
      />

      <div class="header-center">
        <div class="seg" role="group" aria-label="练习模式">
          <button :class="{ active: mode === 'sentence' }" :aria-pressed="mode === 'sentence'" @click="setMode('sentence')">逐句</button>
          <button :class="{ active: mode === 'continuous' }" :aria-pressed="mode === 'continuous'" @click="setMode('continuous')">连打</button>
        </div>
      </div>

      <div class="toolbar">
        <button class="btn" @click="resetSentence">
          <PhArrowsClockwise :size="13" weight="bold" />
          <span>重打本句</span>
        </button>

        <button
          class="icon-btn"
          :class="{ active: zenMode }"
          :aria-pressed="zenMode"
          :aria-label="zenMode ? '退出禅模式' : '禅模式：仅保留输入框'"
          :title="zenMode ? '退出禅模式（Esc）' : '禅模式：专注跟打'"
          @click="toggleZen"
        >
          <PhFlowerLotus :size="16" weight="regular" />
        </button>

        <button
          class="btn"
          title="从长文生成课程（需登录）"
          @click="user ? (showGenerate = true) : (showAuth = true)"
        >
          <PhMagicWand :size="13" weight="bold" />
          <span>生成课程</span>
        </button>

        <span class="tool-spacer" aria-hidden="true"></span>

        <button
          class="icon-btn"
          title="排行榜"
          aria-label="排行榜"
          @click="showLeaderboard = true"
        >
          <PhTrophy :size="16" weight="regular" />
        </button>

        <button
          class="icon-btn"
          :aria-label="isDark ? '切换到浅色模式' : '切换到夜间模式'"
          :title="isDark ? '切换到浅色模式' : '切换到夜间模式'"
          @click="toggleTheme"
        >
          <PhSun v-if="isDark" :size="16" weight="regular" />
          <PhMoonStars v-else :size="16" weight="regular" />
        </button>

        <SettingsMenu
          :show-zh="showZh"
          :show-ipa="showIpa"
          :auto-speak="autoSpeak"
          @toggle-zh="showZh = !showZh"
          @toggle-ipa="showIpa = !showIpa"
          @toggle-speak="autoSpeak = !autoSpeak"
        />

        <span class="tool-divider" aria-hidden="true"></span>

        <template v-if="user">
          <button class="user-chip" :title="'登录为 ' + user.username" @click="showProfile = true">
            <PhUserCircle :size="13" weight="bold" />
            <span class="uname">{{ user.username }}</span>
          </button>
          <button class="icon-btn" title="退出登录" aria-label="退出登录" @click="logout">
            <PhSignOut :size="16" weight="regular" />
          </button>
        </template>
        <button v-else class="btn" title="登录/注册：统计跟打成绩并参与排行榜" @click="showAuth = true">
          <PhUserCircle :size="13" weight="bold" />
          <span>登录/注册</span>
        </button>
      </div>
    </header>

    <div class="crumbbar" aria-label="当前位置与内容统计">
      <nav class="crumbs">
        <span class="crumb cur" :title="currentCourse.title">{{ currentCourse.title }}</span>
        <PhCaretRight :size="11" weight="bold" class="crumb-arrow" />
        <span class="crumb" :title="currentArticle.title">{{ currentArticle.title }}</span>
        <PhCaretRight :size="11" weight="bold" class="crumb-arrow" />
        <span class="crumb" :title="currentPara.title">{{ currentPara.title }}</span>
      </nav>
      <span v-if="contentBadge" class="crumb-stats">{{ contentBadge }}</span>
    </div>

    <main class="layout">
      <aside class="col-left">
        <ParagraphList :paragraphs="paragraphs" :current-idx="paraIdx" @select="selectPara" />

        <div class="panel pad">
          <h3 class="panel-title">实时统计</h3>
          <div class="stat"><span>用时</span><b>{{ timeText }}</b></div>
          <div class="stat"><span>WPM</span><b>{{ wpmText }}</b></div>
          <div class="stat"><span>字符正确率</span><b>{{ accText }}</b></div>
          <div class="stat"><span>完成词</span><b>{{ doneWordsText }}</b></div>
        </div>

        <div class="panel help pad">
          <h3 class="panel-title">操作</h3>
          <ul>
            <li>直接敲键盘开始跟打</li>
            <li>打错不阻塞，<kbd>Backspace</kbd> 回退</li>
            <li>逐句：句末按 <kbd>Enter</kbd> 继续</li>
            <li><kbd>Alt</kbd>+<kbd>←</kbd>/<kbd>→</kbd> 切换上一句/下一句</li>
            <li>打完整词自动发音（工具栏「读音」可关）</li>
            <li>点击英文单词可发音</li>
            <li>禅模式：仅保留输入框，<kbd>Esc</kbd> 退出</li>
            <li>段末自动「整段验证」</li>
          </ul>
        </div>
      </aside>

      <section class="col-main">
        <div class="progress-wrap">
          <div
            class="progress-bar"
            role="progressbar"
            aria-label="段落进度"
            :aria-valuenow="progressPct"
            aria-valuemin="0"
            aria-valuemax="100"
          >
            <div class="progress-fill" :style="{ width: progressPct + '%' }"></div>
          </div>
          <span class="lbl">{{ progressLabel }}</span>
        </div>

        <div v-if="loading" class="panel skeleton" aria-busy="true" aria-label="加载中">
          <div class="sk sk-line" style="width: 28%"></div>
          <div class="sk sk-block"></div>
          <div class="sk sk-line" style="width: 92%"></div>
          <div class="sk sk-line" style="width: 58%"></div>
        </div>

        <div v-else-if="error" class="panel error-state" role="alert">
          <PhWarningCircle :size="30" weight="bold" />
          <p>{{ error }}</p>
          <p class="hint">请确认后端已启动：cd backend &amp;&amp; ./venv/bin/python manage.py runserver</p>
          <button class="btn" @click="loadData">重新加载</button>
        </div>

        <template v-else>
        <template v-if="!showSummaryFlag">
          <SentenceCard
            :sent="currentSent"
            :target="target"
            :typed="typed"
            :word-ranges="wordRanges"
            :sentence-done="sentenceDone"
            :sent-idx="sentIdx"
            :sent-total="currentPara.sentences.length"
            :show-zh="showZh"
            :show-ipa="showIpa"
            :mode="mode"
            :sentence-result="sentenceResult"
            :is-last="isLast"
            :para-done="paraDone"
            :zen="zenMode"
            @prev-sent="gotoPrev"
            @next-sent="gotoNext"
            @speak-sent="speakSentence"
            @speak-slow="speakSentenceSlow"
            @speak-word="w => speak(w)"
          />
          <RemainingSentences
            :sentences="currentPara.sentences"
            :sent-idx="sentIdx"
            :show-zh="showZh"
          />
        </template>
        <SummaryPanel v-else :stats="summaryStats" @retry="resetPara" />
        </template>
      </section>

      <aside class="col-right">
        <DictPanel
          :word="dictWord"
          :ipa="dictIpa"
          :entry="dictEntry"
          :before="dictBefore"
          :hit="dictHit"
          :after="dictAfter"
          @speak="speak(dictWord)"
        />
      </aside>
    </main>

    <transition name="toast">
      <div v-if="toast" class="toast" :class="{ err: toast.ok < toast.words }" role="status">
        <PhCheckCircle v-if="toast.ok === toast.words" :size="14" weight="bold" />
        <PhXCircle v-else :size="14" weight="bold" />
        <span>本句正确 {{ toast.ok }}/{{ toast.words }} 词</span>
      </div>
    </transition>

    <transition name="zen-hint">
      <div v-if="zenHintOn" class="zen-hint" aria-hidden="true">按 Esc 退出禅模式</div>
    </transition>

    <GenerateModal
      v-if="showGenerate"
      @close="showGenerate = false"
      @created="onCourseCreated"
      @open="openCourse"
    />

    <AuthModal v-if="showAuth" @close="showAuth = false" @authed="onAuthed" />

    <LeaderboardModal v-if="showLeaderboard" @close="showLeaderboard = false" />

    <UserModal v-if="showProfile" @close="showProfile = false" />
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { PhSun, PhMoonStars, PhArrowsClockwise, PhWarningCircle, PhCheckCircle, PhXCircle, PhFlowerLotus, PhMagicWand, PhTrophy, PhSignOut, PhCaretRight } from '@phosphor-icons/vue'
import { fetchCourses, fetchLexemes, apiLogout, fetchMe, postStats, getToken, getStoredUser, setToken, setStoredUser } from './api'
import { splitWords, wordStatus, currentWordIndex, matchingCharCount, speak } from './utils'
import CourseNav from './components/CourseNav.vue'
import ParagraphList from './components/ParagraphList.vue'
import SentenceCard from './components/SentenceCard.vue'
import RemainingSentences from './components/RemainingSentences.vue'
import DictPanel from './components/DictPanel.vue'
import SummaryPanel from './components/SummaryPanel.vue'
import GenerateModal from './components/GenerateModal.vue'
import SettingsMenu from './components/SettingsMenu.vue'
import UserModal from './components/UserModal.vue'
import AuthModal from './components/AuthModal.vue'
import LeaderboardModal from './components/LeaderboardModal.vue'

/* ---------- 数据 ---------- */
const courses = ref([])
const dict = ref({})            // word(lower) -> {word,pos,zh}
const loading = ref(true)
const error = ref('')
const showGenerate = ref(false)
const user = ref(getStoredUser())      // {id, username} | null
const showAuth = ref(false)
const showLeaderboard = ref(false)
const showProfile = ref(false)
let sentStart = Date.now()              // 当前句开始时刻（用于单句时长统计）
let sentDeleted = 0                       // 当前句 Backspace 删除的字符数

/* ---------- 会话状态 ---------- */
const courseIdx = ref(0)
const articleIdx = ref(0)
const paraIdx = ref(0)
const sentIdx = ref(0)
const mode = ref('sentence')    // sentence | continuous
const showZh = ref(true)
const showIpa = ref(true)
const autoSpeak = ref(true)   // 打完整词自动发音
const zenMode = ref(false)
const zenHintOn = ref(false)
let zenHintTimer = null
const typed = ref('')
const sentenceDone = ref(false)
const paraDone = ref(false)
const waitEnter = ref(null)     // null | 'next' | 'summary'
const sentenceResult = ref(null)
const paraStats = ref(null)
const showSummaryFlag = ref(false)
const startTime = ref(null)
const now = ref(0)
let timerId = null
let summaryTimer = null          // 连打模式段末延迟总结的定时器
let toastTimer = null
let loadAbort = null             // loadData 取消控制
let prevVoicesHandler = null     // 被覆盖的 speechSynthesis.onvoiceschanged
const toast = ref(null)          // 连打模式单句结果 toast

/* ---------- 主题 ---------- */
function initialTheme() {
  try {
    const stored = localStorage.getItem('tt-theme')
    if (stored === 'dark' || stored === 'light') return stored
  } catch (e) { /* ignore */ }
  return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}
const theme = ref(initialTheme())
const isDark = computed(() => theme.value === 'dark')
watch(theme, applyTheme, { immediate: true })
function applyTheme(t) {
  document.documentElement.dataset.theme = t
  try { localStorage.setItem('tt-theme', t) } catch (e) { /* ignore */ }
  const meta = document.querySelector('meta[name="theme-color"]')
  if (meta) meta.setAttribute('content', t === 'dark' ? '#0d1117' : '#f2f4f7')
}
function toggleTheme() {
  theme.value = isDark.value ? 'light' : 'dark'
  focusTrack()   // 移焦回跟打轨道，避免焦点留在按钮上导致后续打字被拦截
}

/** 禅模式：只保留输入框居中，Esc 退出 */
function toggleZen() {
  zenMode.value = !zenMode.value
  if (zenMode.value) {
    zenHintOn.value = true
    clearTimeout(zenHintTimer)
    zenHintTimer = setTimeout(() => (zenHintOn.value = false), 2600)
  } else {
    zenHintOn.value = false
    clearTimeout(zenHintTimer)
  }
  focusTrack()
}

/* ---------- computed ---------- */
const currentCourse = computed(() => courses.value[courseIdx.value] || { articles: [] })
const currentArticle = computed(() => currentCourse.value.articles[articleIdx.value] || { paragraphs: [] })
const paragraphs = computed(() => currentArticle.value.paragraphs || [])
const currentPara = computed(() => paragraphs.value[paraIdx.value] || { sentences: [] })
const currentSent = computed(() => currentPara.value.sentences[sentIdx.value] || {})
const target = computed(() => currentSent.value.text || '')
const wordRanges = computed(() => splitWords(target.value))
const isLast = computed(() => sentIdx.value === currentPara.value.sentences.length - 1)

const contentBadge = computed(() => {
  const c = courses.value.length
  if (!c) return ''
  let articles = 0, paras = 0, sents = 0
  for (const course of courses.value) {
    for (const a of course.articles || []) {
      articles++
      for (const p of a.paragraphs || []) { paras++; sents += p.sentences.length }
    }
  }
  return `${c} 课程 · ${articles} 文章 · ${paras} 段 · ${sents} 句`
})

const progressPct = computed(() => {
  const para = currentPara.value
  const total = para.sentences.reduce((a, s) => a + s.text.length, 0)
  if (!total) return 0
  let done = 0
  for (let i = 0; i < sentIdx.value; i++) done += para.sentences[i].text.length
  done += Math.min(typed.value.length, target.value.length)
  return Math.round(done / total * 100)
})
const progressLabel = computed(() =>
  `段落进度 ${progressPct.value}% · 句 ${sentIdx.value + 1}/${currentPara.value.sentences.length}`
)

const elapsed = computed(() => (startTime.value ? (now.value - startTime.value) / 1000 : 0))
const timeText = computed(() => elapsed.value.toFixed(1) + 's')
const wpmText = computed(() => {
  if (elapsed.value < 3) return '–'
  const done = wordRanges.value.filter(r => ['ok', 'err'].includes(wordStatus(typed.value, target.value, r, wordRanges.value))).length
  return String(Math.round(done / (elapsed.value / 60)))
})
const accText = computed(() => {
  if (!typed.value.length) return '–'
  const ok = matchingCharCount(typed.value, target.value)
  return Math.round(ok / typed.value.length * 100) + '%'
})
const doneWordsText = computed(() => {
  const done = wordRanges.value.filter(r => ['ok', 'err'].includes(wordStatus(typed.value, target.value, r, wordRanges.value))).length
  return `${done} / ${wordRanges.value.length}`
})

/* ---------- 打完整词自动发音 ---------- */
const wordStatuses = computed(() =>
  wordRanges.value.map(r => wordStatus(typed.value, target.value, r, wordRanges.value))
)
watch(wordStatuses, (now, prev) => {
  if (!autoSpeak.value) return
  if (!prev) return
  for (let i = 0; i < now.length; i++) {
    // 词从 typing 变为完成（ok/err）时朗读该词，回退重打也会再次触发
    if (prev[i] === 'typing' && (now[i] === 'ok' || now[i] === 'err')) {
      speak(wordRanges.value[i].word)
    }
  }
})

/* ---------- 词典面板 ---------- */
const dictWord = computed(() => {
  const r = wordRanges.value[currentWordIndex(typed.value, wordRanges.value)]
  return r ? r.word : '–'
})
const dictIpa = computed(() => {
  const e = (currentSent.value.ipas || []).find(x => x.word === dictWord.value)
  return e ? e.ipa : ''
})
const dictEntry = computed(() => dict.value[dictWord.value.toLowerCase()] || null)
const dictRanges = computed(() => {
  const r = wordRanges.value[currentWordIndex(typed.value, wordRanges.value)]
  return r || { start: 0, end: 0 }
})
const dictBefore = computed(() => target.value.slice(0, dictRanges.value.start))
const dictHit = computed(() => target.value.slice(dictRanges.value.start, dictRanges.value.end))
const dictAfter = computed(() => target.value.slice(dictRanges.value.end))

/* ---------- 跟打逻辑 ---------- */
function typeChar(ch) {
  if (loading.value || error.value || !target.value) return
  if (sentenceDone.value || paraDone.value) return
  if (!startTime.value) {
    startTime.value = Date.now()
    now.value = Date.now()
    timerId = setInterval(() => (now.value = Date.now()), 500)
  }
  typed.value += ch
  if (typed.value.length >= target.value.length) finishSentence()
}

function backspace() {
  if (loading.value || error.value || !target.value) return
  if (sentenceDone.value || paraDone.value) return
  if (typed.value.length > 0) {
    typed.value = typed.value.slice(0, -1)
    sentDeleted++   // 统计删除字符（错误率口径）
  }
}

function finishSentence() {
  sentenceDone.value = true
  if (!paraStats.value) {
    paraStats.value = { charOk: 0, charTot: 0, wordOk: 0, wordTot: 0, perSentence: [], wrongList: [] }
  }
  const st = paraStats.value
  const sentNo = sentIdx.value + 1
  // 「重打本句」语义：同一句再次完成时替换上次统计，而不是重复累计
  const prevIdx = st.perSentence.findIndex(p => p.n === sentNo)
  if (prevIdx >= 0) {
    const prev = st.perSentence[prevIdx]
    st.charOk -= prev.charOk; st.charTot -= prev.charTot
    st.wordOk -= prev.ok; st.wordTot -= prev.words
    st.perSentence.splice(prevIdx, 1)
    const wlIdx = st.wrongList.findIndex(p => p.sent === sentNo)
    if (wlIdx >= 0) st.wrongList.splice(wlIdx, 1)
  }

  let wOk = 0
  const bad = []
  for (const r of wordRanges.value) {
    const ws = wordStatus(typed.value, target.value, r, wordRanges.value)
    if (ws === 'ok') wOk++
    else if (ws !== 'pending') {   // 句末不存在未开始的词，其余一律计入错误
      const uw = typed.value.trimEnd().split(/\s+/).filter(Boolean)[wordRanges.value.indexOf(r)]
      bad.push({ word: r.word, got: uw !== undefined ? uw : '' })
    }
  }
  const tot = typed.value.length
  const ok = matchingCharCount(typed.value, target.value, wordRanges.value)
  st.charOk += ok; st.charTot += tot
  st.wordOk += wOk; st.wordTot += wordRanges.value.length
  st.perSentence.push({ n: sentNo, words: wordRanges.value.length, ok: wOk, err: wordRanges.value.length - wOk, charOk: ok, charTot: tot })
  st.wrongList.push({ sent: sentNo, bad })
  sentenceResult.value = { words: wordRanges.value.length, ok: wOk, bad }
  reportStats(wOk, wordRanges.value.length, ok, tot, sentDeleted)

  if (isLast.value) {
    paraDone.value = true
    if (mode.value === 'sentence') waitEnter.value = 'summary'
    else summaryTimer = setTimeout(showSummary, 800)
  } else {
    if (mode.value === 'sentence') waitEnter.value = 'next'
    else {
      showToast({ ok: wOk, words: wordRanges.value.length })   // 连打：同步切句，单句结果用 toast 反馈
      nextSentence()
    }
  }
}

function nextSentence() {
  if (paraDone.value) return
  sentIdx.value++
  typed.value = ''
  sentenceDone.value = false
  sentenceResult.value = null
  sentStart = Date.now()
  sentDeleted = 0
}

/** 登录用户：上报本句跟打成绩（不阻塞、失败静默） */
function reportStats(wordOk, wordTot, charOk, charTot, deleted) {
  if (!user.value || !charTot) return
  const duration = Math.max(0, (Date.now() - sentStart) / 1000)
  postStats({
    course: currentCourse.value.title,
    paragraph: currentPara.value.title,
    char_ok: charOk,
    char_tot: charTot,
    word_ok: wordOk,
    word_tot: wordTot,
    duration,
    deleted,
  }).catch(() => {})
}

function showToast({ ok, words }) {
  toast.value = { ok, words }
  if (toastTimer) clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toast.value = null), 1800)
}

/** 把焦点移回跟打轨道，保证控件激活后直接打字不中断 */
function focusTrack() {
  nextTick(() => {
    const el = document.querySelector('.track')
    if (el) el.focus()
  })
}

function resetSentence() {
  const wasDone = paraDone.value
  typed.value = ''
  sentenceDone.value = false
  paraDone.value = false
  waitEnter.value = null
  sentenceResult.value = null
  showSummaryFlag.value = false
  sentStart = Date.now()
  sentDeleted = 0
  if (summaryTimer) { clearTimeout(summaryTimer); summaryTimer = null }
  if (wasDone) {              // 整段完成后重打：重新计时，避免把等待时间计入总结
    startTime.value = null
    if (timerId) { clearInterval(timerId); timerId = null }
  }
  focusTrack()
}

function resetPara() {
  sentIdx.value = 0
  typed.value = ''
  sentenceDone.value = false
  paraStats.value = null
  sentenceResult.value = null
  paraDone.value = false
  waitEnter.value = null
  showSummaryFlag.value = false
  startTime.value = null
  sentStart = Date.now()
  sentDeleted = 0
  if (timerId) clearInterval(timerId)
  timerId = null
  if (summaryTimer) { clearTimeout(summaryTimer); summaryTimer = null }
  focusTrack()
}

function selectPara(i) {
  paraIdx.value = i
  resetPara()
}

function selectCourse(i) {
  if (i === courseIdx.value) return
  courseIdx.value = i
  articleIdx.value = 0
  paraIdx.value = 0
  resetPara()
}

/** 轻量刷新课程树与词典（不显示加载骨架屏） */
async function refreshData() {
  const [cs, d] = await Promise.all([fetchCourses(), fetchLexemes()])
  courses.value = cs
  dict.value = d
}

/** 生成完成：后台刷新课程树与词典，模态框内展示统计；点「进入课程」时选中 */
function onCourseCreated() {
  refreshData()
}

/** 进入生成的课程 */
function openCourse(id) {
  const i = courses.value.findIndex(c => c.id === id)
  if (i >= 0) {
    courseIdx.value = i
    articleIdx.value = 0
    paraIdx.value = 0
    resetPara()
  }
  showGenerate.value = false
}

function selectArticle(i) {
  if (i === articleIdx.value) return
  articleIdx.value = i
  paraIdx.value = 0
  resetPara()
}

function setMode(m) {
  mode.value = m
  resetSentence()
}

/** 段内上一句/下一句（越界钳制，切句后重置跟打状态） */
function gotoRel(d) {
  const sents = currentPara.value.sentences
  const n = Math.min(Math.max(sentIdx.value + d, 0), sents.length - 1)
  if (n === sentIdx.value) return
  sentIdx.value = n
  resetSentence()
}
function gotoPrev() { gotoRel(-1) }
function gotoNext() { gotoRel(1) }

function showSummary() {
  if (showSummaryFlag.value || !paraStats.value) return
  paraDone.value = true
  const st = paraStats.value
  const t = elapsed.value
  summaryStats.value = {
    acc: st.charTot ? Math.round(st.charOk / st.charTot * 100) : 100,
    wordAcc: st.wordTot ? Math.round(st.wordOk / st.wordTot * 100) : 100,
    wpm: t > 0 ? Math.round(st.wordTot / (t / 60)) : 0,
    time: t.toFixed(1),
    perSentence: st.perSentence,
    wrongList: st.wrongList.filter(p => p.bad.length).flatMap(p => p.bad.map(b => ({ sent: p.sent, ...b }))),
  }
  showSummaryFlag.value = true
  nextTick(() => {
    const t = document.getElementById('summary-title')
    if (t) t.focus()
  })
}
const summaryStats = ref(null)

/* ---------- 发音 ---------- */
function speakSentence() { speak(currentSent.value.text, 1) }
function speakSentenceSlow() { speak(currentSent.value.text, 0.7) }

/* ---------- 键盘 ---------- */
function onKeydown(e) {
  if (e.isComposing) return   // 中文输入法组合期间不接管按键
  if (e.key === 'Escape') {
    if (zenMode.value) {
      zenMode.value = false
      zenHintOn.value = false
      clearTimeout(zenHintTimer)
      focusTrack()
    }
    return
  }
  // Alt+←/→ 段内切换上一句/下一句（与打字输入不冲突）
  if (e.altKey && !e.ctrlKey && !e.metaKey && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) {
    e.preventDefault()
    if (e.key === 'ArrowLeft') gotoPrev(); else gotoNext()
    return
  }
  if (e.ctrlKey || e.metaKey || e.altKey) return
  // 交互控件（按钮/复选框/可发音单词等）的键盘行为交给原生处理，
  // 否则 Tab 聚焦后按 Enter/空格会被当作跟打输入拦截
  if (e.target instanceof Element && e.target.closest('button, input, label, a, [role="button"]')) return
  if (e.key === 'Enter') {
    e.preventDefault()
    if (waitEnter.value === 'next') { waitEnter.value = null; nextSentence() }
    else if (waitEnter.value === 'summary') { waitEnter.value = null; showSummary() }
    return
  }
  if (e.key === 'Backspace') { e.preventDefault(); backspace(); return }
  if (e.key.length === 1 && /^[\x20-\x7E]$/.test(e.key)) {
    e.preventDefault()
    typeChar(e.key)
  }
}

/* ---------- 生命周期 ---------- */
async function loadData() {
  if (loadAbort) loadAbort.abort()
  loadAbort = new AbortController()
  loading.value = true
  error.value = ''
  try {
    const [cs, d] = await Promise.all([fetchCourses(loadAbort.signal), fetchLexemes(loadAbort.signal)])
    courses.value = cs
    dict.value = d
  } catch (e) {
    if (e.name !== 'AbortError') error.value = String(e.message || e)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadData()
  sentStart = Date.now()
  sentDeleted = 0
  restoreSession()
  window.addEventListener('keydown', onKeydown)
  if ('speechSynthesis' in window) {
    speechSynthesis.getVoices()
    prevVoicesHandler = speechSynthesis.onvoiceschanged
    speechSynthesis.onvoiceschanged = () => speechSynthesis.getVoices()
  }
})

/* ---------- 账号 ---------- */
function onAuthed({ token, user: u }) {
  setToken(token)
  setStoredUser(u)
  user.value = u
  refreshData()   // 登录后重新拉课程/词典（匿名时看不到私有课程）
}

async function logout() {
  try { await apiLogout() } catch (e) { /* 服务端 token 可能已失效 */ }
  setToken('')
  setStoredUser(null)
  user.value = null
  refreshData()   // 登出后隐藏私有课程
}

/** 刷新页面后恢复会话（token 失效则清除登录态） */
async function restoreSession() {
  if (!getToken() || !user.value) return
  try {
    const data = await fetchMe()
    user.value = data.user
    setStoredUser(data.user)
  } catch (e) {
    setToken('')
    setStoredUser(null)
    user.value = null
  }
}

onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
  if (timerId) clearInterval(timerId)
  if (summaryTimer) clearTimeout(summaryTimer)
  if (toastTimer) clearTimeout(toastTimer)
  if (zenHintTimer) clearTimeout(zenHintTimer)
  if (loadAbort) loadAbort.abort()
  if ('speechSynthesis' in window) speechSynthesis.onvoiceschanged = prevVoicesHandler
})
</script>
