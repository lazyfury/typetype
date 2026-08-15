<template>
  <div class="modal-mask" @mousedown.self="close">
    <div class="modal profile" role="dialog" aria-modal="true" aria-label="用户信息与统计">
      <div class="pf-head">
        <span class="avatar" aria-hidden="true">{{ initial }}</span>
        <div class="pf-id">
          <h3 class="pf-name">{{ data?.user.username || '…' }}</h3>
          <span class="pf-joined">注册于 {{ data?.user.joined || '…' }}</span>
        </div>
        <button class="icon-btn sm" aria-label="关闭" title="关闭" @click="close">
          <PhX :size="14" weight="bold" />
        </button>
      </div>

      <div v-if="loading" class="pf-empty">
        <PhSpinnerGap :size="18" weight="bold" class="spin" /> 加载中…
      </div>
      <div v-else-if="error" class="pf-empty err">{{ error }}</div>

      <template v-else>
        <!-- 统计卡片 -->
        <div class="pf-stats">
          <div class="stat-card"><span class="v">{{ stats.total_words.toLocaleString() }}</span><span class="k">总词数</span></div>
          <div class="stat-card"><span class="v">{{ stats.total_chars.toLocaleString() }}</span><span class="k">总字符</span></div>
          <div class="stat-card"><span class="v">{{ stats.accuracy }}%</span><span class="k">正确率</span></div>
          <div class="stat-card"><span class="v">{{ stats.wpm }}</span><span class="k">WPM</span></div>
          <div class="stat-card"><span class="v">{{ stats.total_deleted.toLocaleString() }}</span><span class="k">删除字符</span></div>
          <div class="stat-card"><span class="v">{{ stats.error_rate }}%</span><span class="k">删除率</span></div>
          <div class="stat-card"><span class="v">{{ timeText }}</span><span class="k">练习时长</span></div>
          <div class="stat-card"><span class="v">{{ stats.sessions }}</span><span class="k">练习句数</span></div>
        </div>

        <!-- 趋势图 -->
        <div class="pf-section">
          <div class="pf-sec-title">近 14 天练习量 <span class="dim">（词数）</span></div>
          <div class="pf-chart" :class="{ empty: maxWords === 0 }">
            <template v-if="maxWords > 0">
              <div v-for="(d, i) in chartDays" :key="i" class="bar-col" :title="`${d.date}：${d.words} 词 · ${d.sessions} 句`">
                <div class="bar" :style="{ height: pct(d.words) + '%' }"></div>
                <span class="bar-lbl" :class="{ today: d.label === '今天' }">{{ d.label }}</span>
              </div>
            </template>
            <div v-else class="chart-empty">还没有练习数据 —— 登录后跟打几句，这里就会出现趋势</div>
          </div>
        </div>

        <!-- 分析 -->
        <div class="pf-section">
          <div class="pf-sec-title">简单分析</div>
          <ul class="pf-insight">
            <li><b>{{ accTier.icon }} 正确率 {{ stats.accuracy }}%</b> —— {{ accTier.text }}</li>
            <li><b>{{ wpmTier.icon }} WPM {{ stats.wpm }}</b> —— {{ wpmTier.text }}</li>
            <li><b>🔥 连续练习 {{ streak }} 天</b> —— {{ streak >= 3 ? '保持节奏，很棒！' : streak >= 2 ? '继续坚持，形成习惯！' : '每天来练几句，形成习惯' }}</li>
            <li v-if="stats.total_time > 0"><b>⏱ 平均每句 {{ avgSec }} 秒</b> —— {{ stats.wpm > 0 ? '速度与准确率同步提升中' : '先求准确，再求速度' }}</li>
            <li v-if="stats.total_deleted > 0"><b>⌫ 删除 {{ stats.total_deleted }} 字符</b> —— {{ delTier.icon }} {{ delTier.text }}</li>
            <li v-else><b>⌫ 删除 0 字符</b> —— 🧼 零删字，干净利落！</li>
          </ul>
        </div>

        <!-- 最近练习 -->
        <div class="pf-section" v-if="recent.length">
          <div class="pf-sec-title">最近练习</div>
          <ul class="pf-recent">
            <li v-for="r in recent" :key="r.id">
              <span class="t">{{ r.time }}</span>
              <span class="p" :title="r.course + ' › ' + r.paragraph">{{ r.paragraph || r.course || '跟打练习' }}</span>
              <span class="w" :class="{ bad: r.word_ok < r.word_tot }">{{ r.word_ok }}/{{ r.word_tot }} 词</span>
              <span class="acc">{{ r.char_tot ? Math.round(r.char_ok / r.char_tot * 100) + '%' : '–' }}</span>
              <span class="del" :class="{ bad: r.deleted > 0 }">⌫{{ r.deleted }}</span>
            </li>
          </ul>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { PhX, PhSpinnerGap } from '@phosphor-icons/vue'
import { fetchMe } from '../api'

const emit = defineEmits(['close'])

const data = ref(null)
const loading = ref(true)
const error = ref('')

const stats = computed(() => data.value?.stats || { total_words: 0, total_chars: 0, accuracy: 0, wpm: 0, sessions: 0, total_time: 0, total_deleted: 0, error_rate: 0 })
const daily = computed(() => data.value?.daily || [])
const recent = computed(() => data.value?.recent || [])
const initial = computed(() => (data.value?.user?.username || '?').charAt(0).toUpperCase())

// 后端 daily 从新到旧（第一个是今天）；图表左旧右新
const chartDays = computed(() => [...daily.value].reverse())
const maxWords = computed(() => Math.max(1, ...daily.value.map(d => d.words)))
const pct = w => Math.max(4, Math.round(w / maxWords.value * 100))

const timeText = computed(() => {
  const s = Math.round(stats.value.total_time)
  if (!s) return '0s'
  const m = Math.floor(s / 60)
  return m > 0 ? `${m} 分 ${s % 60} 秒` : `${s} 秒`
})

const accTier = computed(() => {
  const a = stats.value.accuracy
  if (a >= 95) return { icon: '🎯', text: '精准大师，几乎零失误' }
  if (a >= 90) return { icon: '✅', text: '优秀，准确度很好' }
  if (a >= 80) return { icon: '👍', text: '良好，再稳一点更好' }
  if (a >= 60) return { icon: '💪', text: '稳步提升，注意常见错误' }
  return { icon: '🌱', text: '从基础开始，慢慢来' }
})
const delTier = computed(() => {
  const e = stats.value.error_rate
  if (e < 3) return { icon: '🧼', text: '几乎不删字，手感很准' }
  if (e < 8) return { icon: '👍', text: '偶尔修正，正常水平' }
  if (e < 15) return { icon: '💪', text: '错字偏多，放慢一点先求准' }
  return { icon: '🎯', text: '需要多练手指定位，慢慢来' }
})
const wpmTier = computed(() => {
  const w = stats.value.wpm
  if (w >= 45) return { icon: '⚡', text: '飞毛腿，速度惊人' }
  if (w >= 30) return { icon: '🚀', text: '熟练水平，继续加油' }
  if (w >= 18) return { icon: '🚶', text: '入门水平，熟能生巧' }
  return { icon: '🐢', text: '慢速起步，先练手感' }
})

const streak = computed(() => {
  const today = new Date()
  let n = 0
  for (let i = 0; i < daily.value.length; i++) {
    const d = daily.value[i]        // daily 从新到旧，第一个是今天
    const dt = new Date(); dt.setDate(today.getDate() - i)
    const ds = `${String(dt.getMonth() + 1).padStart(2, '0')}-${String(dt.getDate()).padStart(2, '0')}`
    if (d.date === ds && d.words > 0) n++
    else if (i === 0 && d.words === 0) continue  // 今天还没练：从昨天起算
    else break
  }
  return n
})

const avgSec = computed(() => stats.value.sessions ? (stats.value.total_time / stats.value.sessions).toFixed(1) : 0)

async function load() {
  loading.value = true
  error.value = ''
  try {
    data.value = await fetchMe()
  } catch (e) {
    error.value = String(e.message || e)
  } finally {
    loading.value = false
  }
}

function close() { emit('close') }
function onEsc(e) { if (e.key === 'Escape') close() }

onMounted(() => { load(); window.addEventListener('keydown', onEsc) })
onBeforeUnmount(() => window.removeEventListener('keydown', onEsc))
</script>

<style scoped>
.modal-mask {
  position: fixed;
  inset: 0;
  z-index: 70;
  background: rgba(0, 0, 0, .55);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}
.modal {
  width: min(560px, 94vw);
  max-height: 88vh;
  overflow-y: auto;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: var(--shadow);
  padding: 18px 20px;
}

.pf-head { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
.avatar {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 700;
  color: var(--mark-text);
  background: var(--mark-bg);
  flex-shrink: 0;
}
.pf-id { flex: 1; min-width: 0; }
.pf-name { font-size: 16px; font-weight: 700; margin: 0; }
.pf-joined { font-size: 12px; color: var(--muted); }

.pf-empty { text-align: center; color: var(--muted); font-size: 13px; padding: 26px 0; display: flex; align-items: center; justify-content: center; gap: 8px; }
.pf-empty.err { color: var(--err); }
.spin { animation: rot 1s linear infinite; }
@keyframes rot { to { transform: rotate(360deg); } }

.pf-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}
.stat-card {
  background: var(--bg-inset);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px 8px;
  text-align: center;
}
.stat-card .v { display: block; font-family: var(--mono); font-size: 17px; font-weight: 700; color: var(--accent); }
.stat-card .k { display: block; font-size: 11px; color: var(--muted); margin-top: 2px; }

.pf-section { margin-top: 16px; }
.pf-sec-title { font-size: 12px; color: var(--muted); letter-spacing: .05em; margin-bottom: 8px; }
.pf-sec-title .dim { color: var(--border-strong); letter-spacing: 0; }

.pf-chart {
  display: flex;
  align-items: flex-end;
  gap: 4px;
  height: 84px;
  padding: 6px 4px 0;
  background: var(--bg-inset);
  border: 1px solid var(--border);
  border-radius: 10px;
}
.pf-chart.empty { align-items: center; justify-content: center; }
.chart-empty { font-size: 12px; color: var(--muted); }
.bar-col { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 3px; height: 100%; justify-content: flex-end; }
.bar {
  width: 100%;
  max-width: 18px;
  background: var(--accent);
  opacity: .85;
  border-radius: 3px 3px 0 0;
  transition: opacity .12s;
}
.bar-col:hover .bar { opacity: 1; }
.bar-lbl { font-family: var(--mono); font-size: 9px; color: var(--muted); white-space: nowrap; }
.bar-lbl.today { color: var(--accent); font-weight: 700; }

.pf-insight { list-style: none; display: flex; flex-direction: column; gap: 7px; font-size: 13px; color: var(--text-2); }
.pf-insight b { color: var(--text); font-weight: 600; }

.pf-recent { list-style: none; display: flex; flex-direction: column; gap: 2px; max-height: 190px; overflow-y: auto; }
.pf-recent li {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 9px;
  border-radius: 7px;
  font-size: 12.5px;
  background: var(--bg-inset);
}
.pf-recent .t { font-family: var(--mono); font-size: 11px; color: var(--muted); flex-shrink: 0; }
.pf-recent .p { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: var(--text-2); }
.pf-recent .w { font-family: var(--mono); color: var(--ok); flex-shrink: 0; }
.pf-recent .w.bad { color: var(--err); }
.pf-recent .acc { font-family: var(--mono); font-size: 11px; color: var(--muted); flex-shrink: 0; width: 40px; text-align: right; }
.pf-recent .del { font-family: var(--mono); font-size: 11px; color: var(--muted); flex-shrink: 0; width: 44px; text-align: right; }
.pf-recent .del.bad { color: var(--err); }
</style>
