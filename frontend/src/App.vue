<template>
  <div>
    <header class="topbar">
      <h1>🎮 TypeType · Godot 文档跟打练习 <span class="badge">5 段 · 20 句</span></h1>
      <div class="toolbar">
        <div class="seg">
          <button :class="{ active: mode === 'sentence' }" @click="setMode('sentence')">逐句</button>
          <button :class="{ active: mode === 'continuous' }" @click="setMode('continuous')">连打</button>
        </div>
        <label><input type="checkbox" v-model="showZh"> 语义提示</label>
        <label><input type="checkbox" v-model="showIpa"> 音标</label>
        <button class="btn" @click="resetSentence">↺ 重打本句</button>
      </div>
    </header>

    <main class="layout">
      <aside class="col-left">
        <ParagraphList :paragraphs="paragraphs" :current-idx="paraIdx" @select="selectPara" />

        <div class="panel">
          <h3>实时统计</h3>
          <div class="stat"><span>用时</span><b>{{ timeText }}</b></div>
          <div class="stat"><span>WPM</span><b>{{ wpmText }}</b></div>
          <div class="stat"><span>字符正确率</span><b>{{ accText }}</b></div>
          <div class="stat"><span>完成词</span><b>{{ doneWordsText }}</b></div>
        </div>

        <div class="panel help">
          <b>操作说明</b><br>
          • 点击上方英文单词可发音<br>
          • 直接敲键盘开始跟打<br>
          • 打错不阻塞，Backspace 回退<br>
          • 逐句：句末按 Enter 继续<br>
          • 段末自动「整段验证」
        </div>
      </aside>

      <section class="col-main">
        <div class="progress-wrap">
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: progressPct + '%' }"></div>
          </div>
          <span class="lbl">{{ progressLabel }}</span>
        </div>

        <div v-if="loading" class="panel" style="text-align:center;color:var(--muted);padding:40px">
          正在加载数据…
        </div>
        <div v-else-if="error" class="panel" style="text-align:center;color:var(--err);padding:40px">
          ⚠️ {{ error }}<br>
          <span style="font-size:12px">请确认后端已启动：cd backend && ./venv/bin/python manage.py runserver</span>
        </div>

        <template v-else>
          <SentenceCard
            v-if="!showSummaryFlag"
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
            @speak-sent="speakSentence"
            @speak-slow="speakSentenceSlow"
            @speak-word="w => speak(w)"
          />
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
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { fetchParagraphs, fetchLexemes } from './api'
import { splitWords, wordStatus, currentWordIndex, speak } from './utils'
import ParagraphList from './components/ParagraphList.vue'
import SentenceCard from './components/SentenceCard.vue'
import DictPanel from './components/DictPanel.vue'
import SummaryPanel from './components/SummaryPanel.vue'

/* ---------- 数据 ---------- */
const paragraphs = ref([])
const dict = ref({})            // word(lower) -> {word,pos,zh}
const loading = ref(true)
const error = ref('')

/* ---------- 会话状态 ---------- */
const paraIdx = ref(0)
const sentIdx = ref(0)
const mode = ref('sentence')    // sentence | continuous
const showZh = ref(true)
const showIpa = ref(true)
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

/* ---------- computed ---------- */
const currentPara = computed(() => paragraphs.value[paraIdx.value] || { sentences: [] })
const currentSent = computed(() => currentPara.value.sentences[sentIdx.value] || {})
const target = computed(() => currentSent.value.text || '')
const wordRanges = computed(() => splitWords(target.value))
const isLast = computed(() => sentIdx.value === currentPara.value.sentences.length - 1)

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
  if (!elapsed.value) return '–'
  const done = wordRanges.value.filter(r => ['ok', 'err'].includes(wordStatus(typed.value, target.value, r))).length
  return String(Math.round(done / (elapsed.value / 60)))
})
const accText = computed(() => {
  if (!typed.value.length) return '–'
  let ok = 0
  for (let i = 0; i < typed.value.length; i++) if (typed.value[i] === target.value[i]) ok++
  return Math.round(ok / typed.value.length * 100) + '%'
})
const doneWordsText = computed(() => {
  const done = wordRanges.value.filter(r => ['ok', 'err'].includes(wordStatus(typed.value, target.value, r))).length
  return `${done} / ${wordRanges.value.length}`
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
  if (sentenceDone.value || paraDone.value) return
  if (typed.value.length > 0) typed.value = typed.value.slice(0, -1)
}

function finishSentence() {
  sentenceDone.value = true
  if (!paraStats.value) {
    paraStats.value = { charOk: 0, charTot: 0, wordOk: 0, wordTot: 0, perSentence: [], wrongList: [] }
  }
  const st = paraStats.value
  let ok = 0, tot = 0, wOk = 0
  const bad = []
  for (const r of wordRanges.value) {
    const ws = wordStatus(typed.value, target.value, r)
    if (ws === 'ok') wOk++
    else if (ws === 'err') bad.push({ word: r.word, got: typed.value.slice(r.start, r.end) })
  }
  for (let i = 0; i < typed.value.length; i++) { tot++; if (typed.value[i] === target.value[i]) ok++ }
  st.charOk += ok; st.charTot += tot
  st.wordOk += wOk; st.wordTot += wordRanges.value.length
  st.perSentence.push({ n: sentIdx.value + 1, words: wordRanges.value.length, ok: wOk, err: wordRanges.value.length - wOk })
  st.wrongList.push({ sent: sentIdx.value + 1, bad })
  sentenceResult.value = { words: wordRanges.value.length, ok: wOk, bad }

  if (isLast.value) {
    paraDone.value = true
    if (mode.value === 'sentence') waitEnter.value = 'summary'
    else setTimeout(showSummary, 800)
  } else {
    if (mode.value === 'sentence') waitEnter.value = 'next'
    else nextSentence()   // 连打：无缝衔接，不丢字符
  }
}

function nextSentence() {
  if (paraDone.value) return
  sentIdx.value++
  typed.value = ''
  sentenceResult.value = null
}

function resetSentence() {
  typed.value = ''
  paraDone.value = false
  waitEnter.value = null
  sentenceResult.value = null
  showSummaryFlag.value = false
}

function resetPara() {
  sentIdx.value = 0
  typed.value = ''
  paraStats.value = null
  sentenceResult.value = null
  paraDone.value = false
  waitEnter.value = null
  showSummaryFlag.value = false
  startTime.value = null
  if (timerId) clearInterval(timerId)
  timerId = null
}

function selectPara(i) {
  paraIdx.value = i
  resetPara()
}

function setMode(m) {
  mode.value = m
  resetSentence()
}

function showSummary() {
  if (!paraStats.value) return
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
}
const summaryStats = ref(null)

/* ---------- 发音 ---------- */
function speakSentence() { speak(currentSent.value.text, 1) }
function speakSentenceSlow() { speak(currentSent.value.text, 0.7) }

/* ---------- 键盘 ---------- */
function onKeydown(e) {
  if (e.ctrlKey || e.metaKey || e.altKey) return
  if (e.key === 'Enter') {
    e.preventDefault()
    if (waitEnter.value === 'next') { waitEnter.value = null; nextSentence() }
    else if (waitEnter.value === 'summary') { waitEnter.value = null; showSummary() }
    return
  }
  if (e.key === 'Backspace') { e.preventDefault(); backspace(); return }
  if (e.isComposing) return
  if (e.key.length === 1 && /^[\x20-\x7E]$/.test(e.key)) {
    e.preventDefault()
    typeChar(e.key)
  }
}

/* ---------- 生命周期 ---------- */
onMounted(async () => {
  try {
    const [ps, d] = await Promise.all([fetchParagraphs(), fetchLexemes()])
    paragraphs.value = ps
    dict.value = d
  } catch (e) {
    error.value = String(e.message || e)
  } finally {
    loading.value = false
  }
  window.addEventListener('keydown', onKeydown)
  if ('speechSynthesis' in window) {
    speechSynthesis.getVoices()
    speechSynthesis.onvoiceschanged = () => speechSynthesis.getVoices()
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
  if (timerId) clearInterval(timerId)
})
</script>

<style scoped>
.progress-wrap { display: flex; gap: 10px; align-items: center; margin-bottom: 14px; }
.progress-bar { flex: 1; height: 8px; background: #e4eaf0; border-radius: 999px; overflow: hidden; }
.progress-fill {
  height: 100%;
  width: 0%;
  background: linear-gradient(90deg, var(--accent), #6cb4e0);
  transition: width .15s;
  border-radius: 999px;
}
.progress-wrap .lbl { font-size: 12px; color: var(--muted); white-space: nowrap; }
.help { font-size: 12.5px; color: var(--muted); line-height: 1.7; }
</style>
