<template>
  <div class="panel">
    <h2>✅ 整段验证完成</h2>
    <div class="big-stats">
      <div class="big-stat"><div class="v">{{ stats.acc }}%</div><div class="k">字符正确率</div></div>
      <div class="big-stat"><div class="v">{{ stats.wordAcc }}%</div><div class="k">单词正确率</div></div>
      <div class="big-stat"><div class="v">{{ stats.wpm }}</div><div class="k">WPM</div></div>
      <div class="big-stat"><div class="v">{{ stats.time }}s</div><div class="k">用时</div></div>
    </div>

    <div class="per-sentence">
      <table>
        <thead><tr><th>句子</th><th>词数</th><th>正确</th><th>错误</th></tr></thead>
        <tbody>
          <tr v-for="row in stats.perSentence" :key="row.n">
            <td>句 {{ row.n }}</td>
            <td>{{ row.words }}</td>
            <td style="color:var(--ok)">{{ row.ok }}</td>
            <td style="color:var(--err)">{{ row.err }}</td>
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
          <span class="arrow">→</span>
          <span class="got">{{ w.got || '(空白)' }}</span>
        </div>
      </template>
      <div v-else style="color:var(--ok);font-weight:600">🏆 整段零错误，太棒了！</div>
    </div>

    <div class="summary-actions">
      <button class="primary" @click="$emit('retry')">↺ 再练一次本段</button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  stats: { type: Object, required: true },
})
defineEmits(['retry'])
</script>

<style scoped>
h2 { font-size: 18px; margin-bottom: 18px; color: var(--accent-dark); text-align: center; }
.big-stats { display: flex; justify-content: center; gap: 12px; flex-wrap: wrap; margin-bottom: 20px; }
.big-stat {
  background: #f3f8fc;
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px 26px;
  min-width: 120px;
  text-align: center;
}
.big-stat .v { font-size: 28px; font-weight: 700; color: var(--accent-dark); font-family: var(--mono); }
.big-stat .k { font-size: 12px; color: var(--muted); margin-top: 4px; }
.per-sentence { text-align: left; margin-bottom: 18px; }
.per-sentence table { width: 100%; border-collapse: collapse; font-size: 13px; }
.per-sentence th, .per-sentence td { padding: 6px 10px; border-bottom: 1px solid var(--border); text-align: left; }
.per-sentence th { color: var(--muted); font-weight: 600; font-size: 12px; }
.err-detail { text-align: left; }
.err-detail h4 { font-size: 13px; color: var(--muted); margin: 12px 0 8px; }
.err-row { font-family: var(--mono); font-size: 13px; padding: 5px 10px; border-bottom: 1px dashed var(--border); display: flex; gap: 14px; align-items: baseline; }
.err-row .lbl { color: var(--muted); }
.err-row .exp { color: var(--ok); font-weight: 600; }
.err-row .got { color: var(--err); }
.err-row .arrow { color: var(--muted); }
.summary-actions { display: flex; gap: 10px; justify-content: center; margin-top: 16px; }
</style>
