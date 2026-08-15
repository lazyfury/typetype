<template>
  <div v-if="remaining.length" class="panel upcoming" :key="sentIdx">
    <div class="list-head">
      <PhListNumbers :size="15" weight="bold" />
      <h3 class="panel-title">剩余语句 <span class="count">{{ remaining.length }} 句</span></h3>
    </div>
    <ol class="up-list">
      <li v-for="(s, i) in remaining" :key="'r' + (sentIdx + 1 + i)">
        <span class="idx">{{ String(sentIdx + 2 + i).padStart(2, '0') }}</span>
        <div class="body">
          <div class="en" lang="en">{{ s.text }}</div>
          <div v-if="showZh && s.zh" class="zh">{{ s.zh }}</div>
        </div>
      </li>
    </ol>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { PhListNumbers } from '@phosphor-icons/vue'

const props = defineProps({
  sentences: { type: Array, default: () => [] },
  sentIdx: { type: Number, default: 0 },
  showZh: { type: Boolean, default: true },
})

const remaining = computed(() => props.sentences.slice(props.sentIdx + 1))
</script>

<style scoped>
.upcoming {
  padding: 14px 16px 16px;
  animation: up-in .38s cubic-bezier(.16, 1, .3, 1) both;
}
@keyframes up-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: none; }
}
@media (prefers-reduced-motion: reduce) { .upcoming { animation: none; } }

.list-head {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--muted);
}
.list-head .panel-title { margin-bottom: 0; }
.list-head .count { font-family: var(--mono); font-size: 10.5px; color: var(--muted); }

.up-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 12px;
}
.up-list li { display: flex; gap: 10px; align-items: flex-start; }
.up-list .idx {
  font-family: var(--mono);
  font-size: 10.5px;
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 1px 5px;
  margin-top: 2px;
  flex-shrink: 0;
}
.up-list .body { min-width: 0; }
.up-list .en {
  font-family: var(--mono);
  font-size: 14.5px;
  line-height: 1.75;
  color: var(--text-2);
}
.up-list .zh {
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--muted);
  margin-top: 2px;
}
</style>
