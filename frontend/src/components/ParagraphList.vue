<template>
  <div class="panel">
    <div class="list-head">
      <PhListBullets :size="15" weight="bold" />
      <h3 class="panel-title">自然段</h3>
    </div>
    <ul class="para-list">
      <li
        v-for="(p, i) in paragraphs"
        :key="p.id"
        :class="{ active: i === currentIdx }"
        @click="$emit('select', i)"
      >
        <span class="idx">{{ String(i + 1).padStart(2, '0') }}</span>
        <span class="body">
          <span class="title" :title="p.title">{{ p.title }}</span>
          <span class="meta">{{ p.sentences.length }} 句</span>
        </span>
      </li>
    </ul>
  </div>
</template>

<script setup>
import { PhListBullets } from '@phosphor-icons/vue'

defineProps({
  paragraphs: { type: Array, default: () => [] },
  currentIdx: { type: Number, default: 0 },
})
defineEmits(['select'])
</script>

<style scoped>
.list-head { display: flex; align-items: center; gap: 7px; color: var(--muted); padding: 14px 16px 6px; }
.list-head .panel-title { margin-bottom: 0; }

.para-list { list-style: none; display: flex; flex-direction: column; gap: 6px; padding: 10px 12px 14px; }
.para-list li {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 11px;
  border-radius: 9px;
  border: 1px solid transparent;
  font-size: 13px;
  cursor: pointer;
  transition: background-color .12s, border-color .12s;
}
.para-list li:hover { background: var(--bg-hover); }
.para-list li.active {
  background: var(--accent-soft);
  border-color: var(--accent-border);
}
.idx {
  font-family: var(--mono);
  font-size: 11px;
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 1px 5px;
  flex-shrink: 0;
}
.para-list li.active .idx { color: var(--accent); border-color: var(--accent-border); background: transparent; }
.body { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.title { color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.para-list li.active .title { color: var(--accent); font-weight: 600; }
.meta { font-family: var(--mono); font-size: 10.5px; color: var(--muted); }
</style>
