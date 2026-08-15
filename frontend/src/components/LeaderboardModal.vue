<template>
  <div class="modal-mask" @mousedown.self="close">
    <div class="modal lb" role="dialog" aria-modal="true" aria-label="排行榜">
      <div class="lb-head">
        <PhTrophy :size="18" weight="bold" class="head-icon" />
        <h3 class="panel-title">排行榜 · 按总词数</h3>
        <button class="icon-btn sm" :aria-label="'刷新'" title="刷新" @click="load">
          <PhArrowsClockwise :size="14" weight="bold" :class="{ spin: loading }" />
        </button>
        <button class="icon-btn sm" aria-label="关闭" title="关闭" @click="close">
          <PhX :size="14" weight="bold" />
        </button>
      </div>

      <div v-if="loading" class="lb-empty">
        <PhSpinnerGap :size="18" weight="bold" class="spin" />
        加载中…
      </div>

      <div v-else-if="error" class="lb-empty err">{{ error }}</div>

      <template v-else>
        <div v-if="!top.length" class="lb-empty">
          暂无数据 —— 登录后跟打，成绩就会出现在这里
        </div>

        <ol v-else class="lb-list">
          <li v-for="row in top" :key="row.rank" :class="{ me: me && row.rank === me.rank }">
            <span class="rk" :class="{ top: row.rank <= 3 }">{{ row.rank }}</span>
            <span class="nm" :title="row.username">{{ row.username }}</span>
            <span class="stat">{{ row.total_words.toLocaleString() }} 词</span>
            <span class="stat dim">{{ row.accuracy }}%</span>
            <span class="stat dim">{{ row.wpm }} WPM</span>
            <span class="stat dim hide-sm">{{ row.sessions }} 句</span>
          </li>
        </ol>

        <div v-if="me && me.rank > 20" class="lb-me">
          <span class="rk">{{ me.rank }}</span>
          <span class="nm">{{ me.username }}</span>
          <span class="stat">{{ me.total_words.toLocaleString() }} 词</span>
          <span class="stat dim">{{ me.accuracy }}%</span>
          <span class="stat dim">{{ me.wpm }} WPM</span>
          <span class="stat dim hide-sm">{{ me.sessions }} 句</span>
        </div>
        <div class="lb-foot">
          <span v-if="me">你当前排名 <b>#{{ me.rank }}</b></span>
          <span v-else>登录后参与排名</span>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { PhTrophy, PhX, PhArrowsClockwise, PhSpinnerGap } from '@phosphor-icons/vue'
import { fetchLeaderboard } from '../api'

const emit = defineEmits(['close'])

const top = ref([])
const me = ref(null)
const loading = ref(true)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    const data = await fetchLeaderboard()
    top.value = data.top || []
    me.value = data.me || null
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
  width: min(620px, 94vw);
  max-height: 88vh;
  overflow-y: auto;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: var(--shadow);
  padding: 18px 20px;
}

.lb-head { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; }
.lb-head .head-icon { color: var(--accent); }
.lb-head .panel-title { margin-bottom: 0; flex: 1; }

.lb-empty { text-align: center; color: var(--muted); font-size: 13px; padding: 26px 0; display: flex; align-items: center; justify-content: center; gap: 8px; }
.lb-empty.err { color: var(--err); }

.lb-list { list-style: none; display: flex; flex-direction: column; gap: 2px; }
.lb-list li, .lb-me {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 7px 10px;
  border-radius: 8px;
  font-size: 13px;
}
.lb-list li:nth-child(odd) { background: var(--bg-inset); }
.lb-list li.me { background: var(--accent-soft); box-shadow: inset 0 0 0 1px var(--accent-border); }

.rk {
  font-family: var(--mono);
  font-size: 12px;
  width: 30px;
  flex-shrink: 0;
  color: var(--muted);
  text-align: center;
}
.rk.top { color: var(--accent); font-weight: 700; }
.nm { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 600; }
.stat { font-family: var(--mono); font-size: 12px; color: var(--text-2); flex-shrink: 0; }
.stat.dim { color: var(--muted); }

.lb-me {
  margin-top: 8px;
  background: var(--accent-soft);
  box-shadow: inset 0 0 0 1px var(--accent-border);
}
.lb-foot { margin-top: 12px; font-size: 12px; color: var(--muted); text-align: right; }
.lb-foot b { color: var(--accent); }

.spin { animation: rot 1s linear infinite; }
@keyframes rot { to { transform: rotate(360deg); } }

@media (max-width: 520px) { .hide-sm { display: none; } }
</style>
