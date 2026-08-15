<template>
  <div class="panel dict-panel">
    <span class="cur-tag">当前词</span>
    <h3>📖 单词词典</h3>
    <div class="dict-word">{{ word }}</div>
    <div class="dict-ipa">{{ ipa ? '/' + ipa + '/' : '' }}</div>
    <div class="dict-row">
      <button class="mini-btn" @click="$emit('speak')">🔊 发音</button>
      <span class="dict-pos">{{ entry ? entry.pos : '' }}</span>
    </div>
    <div class="dict-zh">{{ entry ? entry.zh : '（暂无释义）' }}</div>
    <div class="dict-example">
      <h4>原文例句</h4>
      <div class="dict-sent" v-html="exampleHtml"></div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { esc } from '../utils'

const props = defineProps({
  word: { type: String, default: '–' },
  ipa: { type: String, default: '' },
  entry: { type: Object, default: null },
  before: { type: String, default: '' },
  hit: { type: String, default: '' },
  after: { type: String, default: '' },
})
defineEmits(['speak'])

const exampleHtml = computed(
  () => `<span class="dict-sen">${esc(props.before)}</span><b>${esc(props.hit)}</b><span class="dict-sen">${esc(props.after)}</span>`
)
</script>

<style scoped>
.dict-panel { position: relative; }
.cur-tag {
  position: absolute;
  top: 12px;
  right: 12px;
  font-size: 11px;
  color: var(--accent-dark);
  background: #eaf3fa;
  border: 1px solid #cde5f5;
  padding: 1px 8px;
  border-radius: 999px;
}
.dict-word { font-size: 30px; font-weight: 700; color: var(--accent-dark); word-break: break-all; }
.dict-ipa { font-family: var(--mono); font-size: 15px; color: var(--muted); margin: 4px 0 12px; }
.dict-row { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.dict-pos { background: #eaf3fa; color: var(--accent-dark); border-radius: 6px; padding: 2px 9px; font-size: 12px; font-weight: 600; }
.dict-zh { font-size: 15px; line-height: 1.65; margin-bottom: 14px; padding-top: 10px; border-top: 1px dashed var(--border); }
.dict-example h4 { font-size: 12px; color: var(--muted); margin-bottom: 6px; }
.dict-sent { font-size: 13px; line-height: 1.7; color: #33475b; }
.dict-sent b { color: var(--accent-dark); background: #eaf3fa; border-radius: 4px; padding: 0 3px; }
.dict-sent .dict-sen { color: var(--muted); font-style: italic; }
</style>
