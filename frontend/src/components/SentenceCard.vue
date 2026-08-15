<template>
  <div class="panel s-card" :class="{ zen }" :key="sentIdx">
    <template v-if="!zen">
      <div class="s-meta">
        <span class="pos">句子 <b>{{ sentIdx + 1 }}</b> / {{ sentTotal }}</span>
        <button
          class="mini-btn"
          :disabled="sentIdx === 0"
          title="上一句"
          aria-label="上一句"
          @click="$emit('prev-sent')"
        >
          <PhCaretLeft :size="13" weight="bold" /> 上一句
        </button>
        <button
          class="mini-btn"
          :disabled="sentIdx === sentTotal - 1"
          title="下一句"
          aria-label="下一句"
          @click="$emit('next-sent')"
        >
          下一句 <PhCaretRight :size="13" weight="bold" />
        </button>
        <span class="spacer"></span>
        <button class="mini-btn" title="播放整句" aria-label="播放整句" @click="$emit('speak-sent')">
          <PhSpeakerHigh :size="14" weight="bold" /> 整句
        </button>
        <button class="mini-btn" title="慢速播放" aria-label="慢速播放整句" @click="$emit('speak-slow')">
          <PhSpeakerLow :size="14" weight="bold" /> 慢速
        </button>
      </div>

      <div v-if="showZh" class="s-zh">{{ sent.zh }}</div>

      <div class="s-target" lang="en">
        <span
          v-for="(r, i) in wordRanges"
          :key="i"
          class="word"
          :class="{ current: ws[i] === 'typing', ok: ws[i] === 'ok', err: ws[i] === 'err' }"
          :title="ipaOf(r.word) ? '点击发音' : ''"
          role="button"
          tabindex="0"
          :aria-label="`发音 ${r.word}`"
          @click="emit('speak-word', r.word)"
          @keydown.enter.prevent="pronounce(r.word, $event)"
          @keydown.space.prevent="pronounce(r.word, $event)"
        >
          <span class="w">{{ r.word }}</span>
          <span v-if="showIpa" class="ipa">{{ ipaOf(r.word) }}</span>
        </span>
      </div>
    </template>

    <div v-if="showIpa && trackIpa" class="track-ipa" lang="en" aria-hidden="true">
      <span class="ti-label">发音</span>
      <span class="ti-word">{{ curWord }}</span>
      <span class="ti-ipa">/{{ trackIpa }}/</span>
    </div>

    <div
      class="track"
      :class="{ zen }"
      lang="en"
      tabindex="0"
      role="textbox"
      aria-label="跟打输入区，直接敲键盘开始"
      @click="$event.currentTarget.focus()"
    >
      <template v-for="(ch, i) in target.split('')" :key="i">
        <span v-if="!sentenceDone && i === typed.length" class="cursor"></span>
        <span
          class="ch"
          :class="[charCls[i], !sentenceDone && i === typed.length ? 'next' : '', ch === ' ' ? 'sp' : '']"
        >{{ typed[i] !== undefined ? typed[i] : target[i] }}</span>
      </template>
      <span v-if="sentenceDone || typed.length >= target.length" class="cursor done"></span>
    </div>

    <template v-if="!zen">
      <div class="s-words" lang="en" aria-label="逐词判定">
        <span v-for="(r, i) in wordRanges" :key="i" class="chip" :class="ws[i]">
          <PhCheckCircle v-if="ws[i] === 'ok'" :size="11" weight="bold" />
          <PhXCircle v-else-if="ws[i] === 'err'" :size="11" weight="bold" />
          <span class="chip-w">{{ r.word }}</span>
        </span>
      </div>

      <div v-if="sentenceResult" class="s-status" role="status" :class="okAll ? 'is-ok' : 'is-err'">
        <div class="status-line">
          <PhCheckCircle v-if="okAll" :size="15" weight="bold" />
          <PhXCircle v-else :size="15" weight="bold" />
          <span>
            <template v-if="okAll">本句全部正确（{{ sentenceResult.ok }}/{{ sentenceResult.words }} 词）</template>
            <template v-else>正确 {{ sentenceResult.ok }}/{{ sentenceResult.words }} 词</template>
          </span>
        </div>
        <div v-if="sentenceResult.bad.length" class="bad-words">
          <span v-for="(b, i) in sentenceResult.bad" :key="i" class="bad-word">
            <b>{{ b.word }}</b>
            <PhArrowRight :size="12" weight="bold" />
            <s>{{ b.got || '(空白)' }}</s>
          </span>
        </div>
        <div class="next-hint">{{ nextHint }}</div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { PhSpeakerHigh, PhSpeakerLow, PhCheckCircle, PhXCircle, PhArrowRight, PhCaretLeft, PhCaretRight } from '@phosphor-icons/vue'
import { charStatus, wordStatus, currentWordIndex } from '../utils'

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
  zen: { type: Boolean, default: false },
})
const emit = defineEmits(['speak-sent', 'speak-slow', 'speak-word', 'prev-sent', 'next-sent'])

const charCls = computed(() => {
  const ranges = props.wordRanges
  return props.target.split('').map((_, i) => charStatus(props.typed, props.target, i, ranges))
})
const ws = computed(() => {
  const ranges = props.wordRanges
  return ranges.map(r => wordStatus(props.typed, props.target, r, ranges))
})
const okAll = computed(() => props.sentenceResult && props.sentenceResult.ok === props.sentenceResult.words)

/** 键盘激活发音后把焦点归还，避免后续打字被全局监听的交互豁免拦截 */
function pronounce(word, e) {
  emit('speak-word', word)
  e.target.blur()
}

function ipaOf(word) {
  const entry = (props.sent && props.sent.ipas || []).find(x => x.word === word)
  return entry ? entry.ipa : ''
}

/** 当前输入/即将输入的词（用于输入框上方的发音条） */
const curWord = computed(() => {
  const r = props.wordRanges[currentWordIndex(props.typed, props.wordRanges)]
  return r ? r.word : ''
})
const trackIpa = computed(() => ipaOf(curWord.value))

const nextHint = computed(() => {
  if (!props.sentenceResult) return ''
  if (props.isLast) {
    return props.mode === 'sentence'
      ? '本段完成！按 Enter 查看整段验证总结'
      : '正在生成整段总结…'
  }
  return props.mode === 'sentence'
    ? '按 Enter 继续下一句'
    : '自动进入下一句（单句结果见左下角提示）'
})
</script>

<style scoped>
.s-card {
  padding: 20px 22px;
  animation: s-in .38s cubic-bezier(.16, 1, .3, 1) both;
}
@keyframes s-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: none; }
}
@media (prefers-reduced-motion: reduce) { .s-card { animation: none; } }

/* ---------- meta row ---------- */
.s-meta { display: flex; align-items: center; gap: 8px; margin-bottom: 14px; flex-wrap: wrap; }
.s-meta .spacer { flex: 1; }
.pos { font-family: var(--mono); font-size: 12.5px; color: var(--muted); }
.pos b { color: var(--text); font-size: 14px; font-weight: 600; }

/* ---------- 中文语义 ---------- */
.s-zh {
  font-size: 13.5px;
  line-height: 1.65;
  color: var(--text-2);
  background: var(--accent-soft);
  border-left: 3px solid var(--accent);
  border-radius: 0 8px 8px 0;
  padding: 8px 14px;
  margin-bottom: 16px;
}

/* ---------- 目标句（词 + 音标） ---------- */
.s-target { display: flex; flex-wrap: wrap; gap: 4px 14px; margin-bottom: 16px; line-height: 1.15; }
.word {
  display: inline-block;
  text-align: center;
  cursor: pointer;
  border-radius: 6px;
  padding: 3px 4px;
  transition: background-color .12s, box-shadow .12s, color .12s;
}
.word:hover { background: var(--bg-hover); }
.word.current {
  background: var(--accent-soft);
  box-shadow: inset 0 -2px 0 var(--accent);
}
.word .w { font-size: 21px; font-weight: 600; letter-spacing: .01em; display: block; color: var(--text); }
.word .ipa {
  display: block;
  font-family: var(--mono);
  font-size: 10.5px;
  color: var(--muted);
  margin-top: 3px;
  min-height: 13px;
  font-weight: 400;
}
.word.ok .w { color: var(--ok); }
.word.ok .ipa { color: color-mix(in srgb, var(--ok) 65%, var(--muted)); }
.word.err .w { color: var(--err); }
.word.err .ipa { color: color-mix(in srgb, var(--err) 65%, var(--muted)); }

/* ---------- 输入框上方发音条 ---------- */
.track-ipa {
  display: flex;
  align-items: baseline;
  gap: 8px;
  padding: 0 4px 7px;
  font-family: var(--mono);
  font-size: 12.5px;
}
.track-ipa .ti-label {
  font-size: 11px;
  letter-spacing: .08em;
  color: var(--muted);
}
.track-ipa .ti-word {
  color: var(--accent);
  font-weight: 600;
}
.track-ipa .ti-ipa {
  color: var(--muted);
}
.mini-btn:disabled {
  opacity: .4;
  cursor: not-allowed;
}
.mini-btn:disabled:hover {
  border-color: var(--border);
  color: var(--text-2);
  background: var(--bg);
}

/* ---------- 跟打轨道（签名元素） ---------- */
.track {
  font-family: var(--mono);
  font-size: 21px;
  line-height: 2.3;
  background: var(--bg-inset);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px 18px;
  min-height: 86px;
  overflow-wrap: break-word;
  user-select: none;
  caret-color: transparent;
  transition: border-color .15s, box-shadow .15s;
}
.track:focus-within {
  border-color: var(--accent-border);
  box-shadow: 0 0 0 3px var(--accent-soft);
}
.track .ch { white-space: pre-wrap; transition: color .1s, background-color .1s; }
.track .ch.ok { color: var(--ok); }
.track .ch.err {
  color: var(--err);
  background: var(--err-soft);
  border-radius: 3px;
}
.track .ch.pend { color: var(--muted); }
.track .ch.next {
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 700;
  border-radius: 3px;
  box-shadow: inset 0 -2px 0 var(--accent);
}
.track .ch.next.sp { background: transparent; }
.track .cursor {
  display: inline-block;
  width: 2px;
  height: 26px;
  background: var(--accent);
  vertical-align: middle;
  margin-left: 1px;
  animation: blink 1.1s steps(1) infinite;
}
.track .cursor.done { background: var(--ok); animation: none; }
@keyframes blink { 50% { opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .track .cursor { animation: none; opacity: 1; } }

/* ---------- 逐词 chips ---------- */
.s-words { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 14px; }
.chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-family: var(--mono);
  font-size: 12px;
  padding: 3px 10px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border);
  background: transparent;
  color: var(--muted);
  transition: background-color .15s, border-color .15s, color .15s;
}
.chip.ok { background: var(--ok-soft); border-color: color-mix(in srgb, var(--ok) 35%, transparent); color: var(--ok); }
.chip.err { background: var(--err-soft); border-color: color-mix(in srgb, var(--err) 35%, transparent); color: var(--err); }
.chip.typing { background: var(--accent-soft); border-color: var(--accent-border); color: var(--accent); }
.chip.pending { background: transparent; }

/* ---------- 禅模式：只保留输入框 ---------- */
.s-card.zen {
  background: transparent;
  border: none;
  box-shadow: none;
  padding: 0;
}
.track.zen {
  font-size: 25px;
  line-height: 2.15;
  min-height: 116px;
  padding: 16px 24px;
  border-radius: 14px;
  box-shadow: var(--shadow);
}
.track.zen .cursor { height: 30px; }

/* ---------- 结果状态 ---------- */
.s-status { margin-top: 16px; }
.status-line { display: flex; align-items: center; gap: 7px; font-size: 14px; font-weight: 600; }
.is-ok .status-line { color: var(--ok); }
.is-err .status-line { color: var(--err); }
.bad-words { margin-top: 9px; display: flex; flex-wrap: wrap; gap: 6px; }
.bad-word {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-family: var(--mono);
  font-size: 12.5px;
  background: var(--err-soft);
  border: 1px solid color-mix(in srgb, var(--err) 35%, transparent);
  color: var(--err);
  border-radius: 7px;
  padding: 3px 9px;
}
.bad-word s { opacity: .75; }
.next-hint { color: var(--muted); font-size: 12.5px; margin-top: 8px; }
</style>
