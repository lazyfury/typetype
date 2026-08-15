<template>
  <div class="panel">
    <h3>自然段</h3>
    <ul class="para-list">
      <li
        v-for="(p, i) in paragraphs"
        :key="p.id"
        :class="{ active: i === currentIdx }"
        @click="$emit('select', i)"
      >
        {{ i + 1 }}. {{ p.title }}（{{ p.sentences.length }} 句）
      </li>
    </ul>
  </div>
</template>

<script setup>
defineProps({
  paragraphs: { type: Array, default: () => [] },
  currentIdx: { type: Number, default: 0 },
})
defineEmits(['select'])
</script>

<style scoped>
.para-list { list-style: none; display: flex; flex-direction: column; gap: 6px; }
.para-list li {
  padding: 8px 11px;
  border-radius: 8px;
  border: 1px solid var(--border);
  font-size: 13.5px;
  cursor: pointer;
  transition: all .12s;
}
.para-list li:hover { border-color: var(--accent); }
.para-list li.active {
  background: #eaf3fa;
  border-color: var(--accent);
  color: var(--accent-dark);
  font-weight: 600;
}
</style>
