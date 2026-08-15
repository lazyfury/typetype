<template>
  <div class="panel">
    <div class="s-meta">
      <span class="pos">句子 <b>{{ sentIdx + 1 }}</b> / {{ sentTotal }}</span>
      <button class="mini-btn" @click="$emit('speak-sent')">🔊 播放整句</button>
      <button class="mini-btn" @click="$emit('speak-slow')">🐢 慢速</button>
    </div>

    <div v-if="showZh" class="s-zh">{{ sent.zh }}</div>

    <div class="s-target">
      <span
        v-for="(r, i) in wordRanges"
        :key="i"
        class="word"
        :class="{ current: ws[i] === 'typing', dim: ws[i] === 'ok', err: ws[i] === 'err' }"
        :title="ipaOf(r.word) ? '点击发音' : ''"
        @click="$emit('speak-word', r.word)"
      >
        <span class="w">{{ r.word }}</span>
        <span v-if="showIpa" class="ipa">{{ ipaOf(r.word) }}</span>
      </span>
    </div>

    <div class="s-input" tabindex="0" @click="$event.target.focus()">
      <template v-for="(ch, i) in target.split('')" :key="i">
        <span v-if="!sentenceDone && i === typed.length" class="cursor"></span>
        <span
          class="ch"
          :class="[charCls[i], !sentenceDone && i === typed.length ? 'next' : '']"
        >{{ typed[i] !== undefined ? typed[i] : target[i] }}</span>
      </template>
      <span v-if="sentenceDone || typed.length >= target.length" class="cursor done"></span>
    </div>

    <div class="s-words">
      <span v-for="(r, i) in wordRanges" :key="i" class="chip" :class="ws[i]">
        {{ chipText(i) }}
      </span>
    </div>

    <div v-if="sentenceResult" class="s-status">
      <div v-if="sentenceResult.ok === sentenceResult.words" class="ok-line">
        🎉 本句全部正确（{{ sentenceResult.ok }}/{{ sentenceResult.words }} 词）
      </div>
      <div v-else class="err-line">⚠️ 正确 {{ sentenceResult.ok }}/{{ sentenceResult.words }} 词</div>
      <div v-if="sentenceResult.bad.length" class="bad-words">
        <span v-for="(b, i) in sentenceResult.bad" :key="i" class="bad-word">
          {{ b.word }} → <s>{{ b.got }}</s>
        </span>
      </div>
      <div class="next-hint" v-html="nextHint"></div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { charStatus, wordStatus } from '../utils'

const props = defineProps({
  sent: { type: Object, required: true },
  target: { type: String, default: '' },
  typed: { type: String, default: '' },
  wordRanges: { type: Array, default: () => [] },
  sentenceDone: { type: Boolean, default: false },
  sentIdx: { type: Number, default: 0 },
  sentTotal: { type: Number, default: 0 },
  showZh: { type: Boolean, default: true },
  showIpa: { type: Boolean, default: true },
  mode: { type: String, default: 'sentence' },
  sentenceResult: { type: Object, default: null },
  isLast: { type: Boolean, default: false },
  paraDone: { type: Boolean, default: false },
})
defineEmits(['speak-sent', 'speak-slow', 'speak-word'])

const charCls = computed(() =>
  props.target.split('').map((_, i) => charStatus(props.typed, props.target, i))
)
const ws = computed(() =>
  props.wordRanges.map(r => wordStatus(props.typed, props.target, r))
)

function ipaOf(word) {
  const entry = (props.sent && props.sent.ipas || []).find(x => x.word === word)
  return entry ? entry.ipa : ''
}

function chipText(i) {
  const w = props.wordRanges[i].word
  return { ok: '✓ ' + w, err: '✗ ' + w, pending: '· ' + w, typing: w }[ws.value[i]]
}

const nextHint = computed(() => {
  if (!props.sentenceResult) return ''
  if (props.isLast) {
    return props.mode === 'sentence'
      ? '本段完成！按 Enter 查看「整段验证」总结'
      : '正在生成整段总结…'
  }
  return props.mode === 'sentence'
    ? '按 Enter 或继续输入下一句（句末自动判定）'
    : '即将自动进入下一句…'
})
</script>

<style scoped>
.s-meta { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; }
.s-meta .pos { font-size: 13.5px; color: var(--muted); }
.s-meta .pos b { color: var(--accent-dark); font-size: 15px; }
.s-zh {
  background: #f3f8fc;
  border-left: 3px solid var(--accent);
  border-radius: 4px 8px 8px 4px;
  padding: 8px 12px;
  font-size: 13.5px;
  color: #33576f;
  margin-bottom: 16px;
  line-height: 1.6;
}
.s-target { display: flex; flex-wrap: wrap; gap: 4px 12px; margin-bottom: 18px; line-height: 1.15; }
.word { text-align: center; cursor: pointer; border-radius: 6px; padding: 2px 3px; transition: background .1s; }
.word:hover { background: #eaf3fa; }
.word.current { background: #eaf3fa; outline: 2px solid var(--accent); }
.word.dim .w { color: #a9bccd; }
.word.err .w { color: var(--err); }
.word .w { font-size: 20px; font-weight: 600; letter-spacing: .01em; display: block; }
.word .ipa { display: block; font-family: var(--mono); font-size: 11px; color: var(--muted); margin-top: 3px; min-height: 13px; }
.s-input {
  font-family: var(--mono);
  font-size: 22px;
  line-height: 2.1;
  background: #fff;
  border: 2px solid var(--border);
  border-radius: 10px;
  padding: 10px 16px;
  min-height: 76px;
  word-break: break-all;
  user-select: none;
}
.s-input:focus-within { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(71,140,191,.15); }
.s-input .ch { white-space: pre; }
.s-input .ch.ok { color: var(--ok); }
.s-input .ch.err { color: var(--err); background: var(--err-bg); border-radius: 3px; }
.s-input .ch.pend { color: #c4cfd9; border-bottom: 1px dotted #dbe3ea; }
.s-input .ch.next { background: rgba(71,140,191,.22); color: var(--accent-dark); font-weight: 700; border-radius: 3px; box-shadow: inset 0 -3px 0 var(--accent); }
.s-input .cursor {
  display: inline-block;
  width: 2px;
  height: 26px;
  background: var(--accent-dark);
  vertical-align: middle;
  animation: blink 1s steps(1) infinite;
  margin-left: 1px;
}
.s-input .cursor.done { background: var(--ok); animation: none; }
@keyframes blink { 50% { opacity: 0; } }
.s-words { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 14px; }
.chip { font-size: 12.5px; padding: 3px 10px; border-radius: 999px; border: 1px solid var(--border); background: #f8fafc; color: var(--muted); }
.chip.ok { background: #ecfdf3; border-color: #a7e6c0; color: #147a3f; }
.chip.err { background: var(--err-bg); border-color: #f3b6b6; color: #b91c1c; }
.chip.pending { background: #fff; }
.s-status { margin-top: 14px; font-size: 14px; }
.s-status .ok-line { color: var(--ok); font-weight: 600; }
.s-status .err-line { color: var(--err); }
.s-status .next-hint { color: var(--muted); font-size: 12.5px; margin-top: 4px; }
.bad-words { margin-top: 8px; display: flex; flex-wrap: wrap; gap: 6px; }
.bad-word { font-family: var(--mono); font-size: 12.5px; background: var(--err-bg); border: 1px solid #f3b6b6; color: #b91c1c; border-radius: 6px; padding: 3px 8px; }
.bad-word s { color: #b91c1c; opacity: .75; }
</style>
