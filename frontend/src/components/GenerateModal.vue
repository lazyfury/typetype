<template>
  <div class="modal-mask" @mousedown.self="close">
    <div class="modal gen" role="dialog" aria-modal="true" aria-label="从长文生成课程">
      <div class="gen-head">
        <PhMagicWand :size="16" weight="bold" class="head-icon" />
        <h3 class="panel-title">从长文生成课程</h3>
        <button class="icon-btn sm" aria-label="关闭" title="关闭" @click="close">
          <PhX :size="14" weight="bold" />
        </button>
      </div>

      <!-- 输入表单 -->
      <template v-if="!job">
        <label class="f-label" for="gen-title">课程标题（可选）</label>
        <input
          id="gen-title"
          v-model="title"
          class="f-input"
          maxlength="60"
          placeholder="例如：Godot 官方文档 · 首页"
        />

        <label class="f-label" for="gen-text">英文长文</label>
        <textarea
          id="gen-text"
          v-model="text"
          class="f-textarea"
          rows="9"
          spellcheck="false"
          placeholder="粘贴网页正文或一段英文长文：&#10;· 段落之间用空行分隔（没有空行时会自动按行/整段处理）&#10;· 程序自动切分句子，原文绝不改写&#10;· LLM 自动生成：中文语义提示 + 美式音标 + 词典释义"
        ></textarea>
        <div class="gen-meta">
          <span>{{ text.length.toLocaleString() }} / 60,000 字符</span>
          <span v-if="text.length > 60000" class="err-text">超出上限，请删减</span>
        </div>

        <div class="gen-actions">
          <button class="primary" :disabled="!canStart" @click="start">
            <PhMagicWand :size="14" weight="bold" /> 生成课程
          </button>
          <span class="hint">LLM 直调生成，通常需要 10–60 秒</span>
        </div>
      </template>

      <!-- 进行中 -->
      <template v-else-if="job.status === 'running' || job.status === 'queued'">
        <div class="gen-progress" role="status" aria-live="polite">
          <PhSpinnerGap :size="18" weight="bold" class="spin" />
          <span>{{ job.step || '准备中…' }}</span>
        </div>
        <div class="progress-bar gen-bar">
          <div class="progress-fill" :style="{ width: job.progress + '%' }"></div>
        </div>
        <div class="gen-meta"><span>{{ job.progress }}% · 请勿关闭页面</span></div>
      </template>

      <!-- 失败 -->
      <template v-else-if="job.status === 'error'">
        <div class="gen-result err" role="alert">
          <PhWarningCircle :size="18" weight="bold" />
          <p>{{ job.error || '生成失败，请重试' }}</p>
        </div>
        <div class="gen-actions">
          <button class="btn" @click="back">修改文本重试</button>
          <button class="btn" @click="close">关闭</button>
        </div>
      </template>

      <!-- 成功 -->
      <template v-else>
        <div class="gen-result ok" role="status">
          <PhCheckCircle :size="18" weight="bold" />
          <p>
            课程「{{ job.title }}」已生成：{{ job.stats }}
            <span class="sub">句子原文保留，未做任何改写</span>
          </p>
        </div>
        <div class="gen-actions">
          <button class="primary" @click="enter">进入课程</button>
          <button class="btn" @click="back">再生成一篇</button>
          <button class="btn" @click="close">关闭</button>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { PhMagicWand, PhX, PhSpinnerGap, PhCheckCircle, PhWarningCircle } from '@phosphor-icons/vue'
import { startGeneration, fetchGenerationJob } from '../api'

const emit = defineEmits(['close', 'created', 'open'])

const title = ref('')
const text = ref('')
const job = ref(null)        // 当前任务（null = 未开始）
const busy = ref(false)      // 提交中（防重复点击）
let pollTimer = null

const canStart = computed(() => {
  const t = text.value.trim()
  return t.length >= 50 && t.length <= 60000 && !busy.value
})

async function start() {
  if (!canStart.value) return
  busy.value = true
  try {
    job.value = await startGeneration(title.value.trim(), text.value.trim())
    pollTimer = setInterval(poll, 1500)
  } catch (e) {
    job.value = { status: 'error', error: String(e.message || e) }
  } finally {
    busy.value = false
  }
}

async function poll() {
  if (!job.value) return
  try {
    const j = await fetchGenerationJob(job.value.id)
    job.value = j
    if (j.status === 'success') {
      stopPoll()
      emit('created', { id: j.course.id, title: j.title, stats: j.stats })
    } else if (j.status === 'error') {
      stopPoll()
    }
  } catch (e) {
    // 轮询失败：保留当前状态继续轮询（网络抖动）
  }
}

function stopPoll() {
  if (pollTimer) { clearInterval(pollTimer); pollTimer = null }
}

function back() {
  stopPoll()
  job.value = null
}

function enter() {
  const c = job.value && job.value.course
  if (c) emit('open', c.id)
  close()
}

function close() {
  stopPoll()
  emit('close')
}

function onEsc(e) {
  if (e.key === 'Escape' && !job.value) close()   // 进行中不允许误关
}

onMounted(() => window.addEventListener('keydown', onEsc))
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onEsc)
  stopPoll()
})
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
  max-height: 90vh;
  overflow-y: auto;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: var(--shadow);
  padding: 18px 20px;
}

.gen-head { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; }
.gen-head .head-icon { color: var(--accent); }
.gen-head .panel-title { margin-bottom: 0; flex: 1; }
.gen-head .icon-btn { margin-left: auto; }

.f-label { display: block; font-size: 12px; color: var(--muted); margin: 12px 0 5px; }
.f-input, .f-textarea {
  width: 100%;
  background: var(--bg-inset);
  border: 1px solid var(--border);
  border-radius: 8px;
  color: var(--text);
  font: inherit;
  font-size: 13.5px;
  padding: 8px 10px;
}
.f-textarea { font-family: var(--mono); line-height: 1.6; resize: vertical; min-height: 140px; }
.f-input:focus, .f-textarea:focus {
  outline: none;
  border-color: var(--accent-border);
  box-shadow: 0 0 0 3px var(--accent-soft);
}

.gen-meta {
  display: flex;
  justify-content: space-between;
  font-family: var(--mono);
  font-size: 11.5px;
  color: var(--muted);
  margin-top: 6px;
}
.err-text { color: var(--err); }

.gen-actions { display: flex; align-items: center; gap: 10px; margin-top: 16px; flex-wrap: wrap; }
.hint { font-size: 12px; color: var(--muted); }

.gen-progress {
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--accent);
  font-size: 13.5px;
  font-weight: 600;
  padding: 6px 0 14px;
}
.spin { animation: rot 1s linear infinite; flex-shrink: 0; }
@keyframes rot { to { transform: rotate(360deg); } }
.gen-bar { height: 8px; }
.gen-bar .progress-fill { transition: width .3s ease; }

.gen-result { display: flex; gap: 10px; align-items: flex-start; font-size: 14px; padding: 6px 0 2px; }
.gen-result.ok { color: var(--ok); }
.gen-result.err { color: var(--err); }
.gen-result p { line-height: 1.65; }
.gen-result .sub { display: block; font-size: 12px; color: var(--muted); margin-top: 4px; font-weight: 400; }
</style>
