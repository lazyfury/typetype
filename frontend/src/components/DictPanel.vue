<template>
  <div class="panel dict">
    <div class="dict-head">
      <PhBookOpenText :size="15" weight="bold" />
      <h3 class="panel-title">词典</h3>
      <span class="cur-tag">当前词</span>
    </div>

    <div class="dict-word" lang="en" :class="{ long: word.length > 11 }">{{ word }}</div>
    <div class="dict-ipa" lang="en">{{ ipa ? '/' + ipa + '/' : '\u00A0' }}</div>

    <div class="dict-row">
      <button class="icon-btn sm" title="播放单词发音" aria-label="播放单词发音" @click="$emit('speak')">
        <PhSpeakerSimpleHigh :size="15" weight="bold" />
      </button>
      <span v-if="entry" class="pos">{{ entry.pos }}</span>
      <span v-else class="pos empty">—</span>
    </div>

    <div class="dict-zh">{{ entry ? entry.zh : '输入单词时自动匹配释义' }}</div>

    <div v-if="entry" class="dict-example">
      <div class="ex-label">原文例句</div>
      <div class="dict-sent" v-html="exampleHtml"></div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { PhBookOpenText, PhSpeakerSimpleHigh } from '@phosphor-icons/vue'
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
.dict { padding: 16px 18px; }

.dict-head { display: flex; align-items: center; gap: 7px; color: var(--muted); margin-bottom: 14px; }
.dict-head .panel-title { margin-bottom: 0; }
.cur-tag {
  margin-left: auto;
  font-size: 10.5px;
  font-family: var(--mono);
  color: var(--accent);
  background: var(--accent-soft);
  border: 1px solid var(--accent-border);
  padding: 1px 8px;
  border-radius: var(--radius-pill);
  white-space: nowrap;
}

.dict-word {
  font-family: var(--mono);
  font-size: 32px;
  font-weight: 700;
  letter-spacing: -.01em;
  color: var(--text);
  word-break: break-all;
}
.dict-word.long { font-size: 22px; line-height: 1.3; }
.dict-ipa {
  font-family: var(--mono);
  font-size: 15px;
  color: var(--muted);
  margin: 6px 0 14px;
  min-height: 18px;
}
.dict-row { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.pos {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--accent);
  background: var(--accent-soft);
  border-radius: 6px;
  padding: 2px 9px;
}
.pos.empty { color: var(--muted); background: var(--bg-inset); }

.dict-zh {
  font-size: 14.5px;
  line-height: 1.7;
  color: var(--text-2);
  padding-top: 12px;
  border-top: 1px dashed var(--border);
  min-height: 42px;
}

.dict-example { margin-top: 12px; }
.ex-label { font-size: 11px; color: var(--muted); letter-spacing: .05em; margin-bottom: 6px; }
.dict-sent { font-size: 13px; line-height: 1.8; color: var(--text-2); }
.dict-sent b {
  color: var(--accent);
  background: var(--accent-soft);
  border-radius: 4px;
  padding: 0 3px;
  font-weight: 600;
}
.dict-sent .dict-sen { color: var(--muted); font-style: italic; }
</style>
