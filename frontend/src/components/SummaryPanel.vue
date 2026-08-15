<template>
  <div class="panel summary">
    <div class="summary-title">
      <PhCheckCircle :size="20" weight="bold" />
      <h2 id="summary-title" tabindex="-1">整段验证完成</h2>
    </div>

    <div class="big-stats">
      <div class="big-stat"><div class="v">{{ stats.acc }}<span class="unit">%</span></div><div class="k">字符正确率</div></div>
      <div class="big-stat"><div class="v">{{ stats.wordAcc }}<span class="unit">%</span></div><div class="k">单词正确率</div></div>
      <div class="big-stat"><div class="v">{{ stats.wpm }}</div><div class="k">WPM</div></div>
      <div class="big-stat"><div class="v">{{ stats.time }}<span class="unit">s</span></div><div class="k">用时</div></div>
    </div>

    <div class="per-sentence">
      <table>
        <thead><tr><th scope="col">句子</th><th scope="col">词数</th><th scope="col">正确</th><th scope="col">错误</th></tr></thead>
        <tbody>
          <tr v-for="row in stats.perSentence" :key="row.n">
            <td class="n">句 {{ row.n }}</td>
            <td class="mono">{{ row.words }}</td>
            <td class="mono ok">{{ row.ok }}</td>
            <td class="mono err">{{ row.err }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="err-detail">
      <template v-if="stats.wrongList.length">
        <h4>错词回顾（期望 → 你的输入）</h4>
        <div v-for="(w, i) in stats.wrongList" :key="i" class="err-row">
          <span class="lbl">句{{ w.sent }}</span>
          <span class="exp">{{ w.word }}</span>
          <PhArrowRight :size="13" weight="bold" />
          <span class="got">{{ w.got || '(空白)' }}</span>
        </div>
      </template>
      <div v-else class="perfect">
        <PhCheckCircle :size="15" weight="bold" />
        <span>整段零错误，太棒了</span>
      </div>
    </div>

    <div class="summary-actions">
      <button class="primary" @click="$emit('retry')">
        <PhArrowsClockwise :size="15" weight="bold" />
        再练一次本段
      </button>
    </div>
  </div>
</template>

<script setup>
import { PhCheckCircle, PhArrowRight, PhArrowsClockwise } from '@phosphor-icons/vue'

defineProps({
  stats: { type: Object, required: true },
})
defineEmits(['retry'])
</script>

<style scoped>
.summary { padding: 26px 26px 30px; animation: s-in .38s cubic-bezier(.16, 1, .3, 1) both; }
@keyframes s-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: none; }
}
@media (prefers-reduced-motion: reduce) { .summary { animation: none; } }

.summary-title { display: flex; align-items: center; justify-content: center; gap: 9px; margin-bottom: 22px; color: var(--ok); }
.summary-title h2 { font-size: 18px; font-weight: 700; color: var(--text); }

.big-stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 22px; }
.big-stat {
  background: var(--bg-inset);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 14px 8px;
  text-align: center;
}
.big-stat .v {
  font-family: var(--mono);
  font-size: 26px;
  font-weight: 700;
  color: var(--text);
  letter-spacing: -.01em;
}
.big-stat .v .unit { font-size: 14px; color: var(--muted); font-weight: 500; margin-left: 1px; }
.big-stat .k { font-size: 11.5px; color: var(--muted); margin-top: 5px; }
@media (max-width: 560px) { .big-stats { grid-template-columns: repeat(2, 1fr); } }

.per-sentence { text-align: left; margin-bottom: 20px; }
.per-sentence table { width: 100%; border-collapse: collapse; font-size: 13px; }
.per-sentence th {
  color: var(--muted);
  font-weight: 600;
  font-size: 11px;
  letter-spacing: .05em;
  text-align: left;
  padding: 6px 10px;
  border-bottom: 1px solid var(--border);
}
.per-sentence td { padding: 7px 10px; border-bottom: 1px dashed var(--border); }
.per-sentence tr:last-child td { border-bottom: none; }
.per-sentence .n { color: var(--muted); }
.per-sentence .mono { font-family: var(--mono); font-size: 12.5px; }
.per-sentence .ok { color: var(--ok); }
.per-sentence .err { color: var(--err); }

.err-detail { text-align: left; }
.err-detail h4 { font-size: 12px; color: var(--muted); margin: 14px 0 8px; font-weight: 600; letter-spacing: .04em; }
.err-row {
  display: flex;
  align-items: center;
  gap: 12px;
  font-family: var(--mono);
  font-size: 13px;
  padding: 6px 10px;
  border-bottom: 1px dashed var(--border);
  color: var(--muted);
}
.err-row .exp { color: var(--ok); font-weight: 600; }
.err-row .got { color: var(--err); }
.perfect { display: flex; align-items: center; gap: 8px; color: var(--ok); font-weight: 600; font-size: 14px; padding: 6px 0; }

.summary-actions { display: flex; justify-content: center; margin-top: 22px; }
</style>
