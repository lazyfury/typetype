<template>
  <div class="modal-mask" @mousedown.self="close">
    <div class="modal auth" role="dialog" aria-modal="true" :aria-label="mode === 'login' ? '登录' : '注册'">
      <div class="auth-head">
        <PhUserCircle :size="18" weight="bold" class="head-icon" />
        <h3 class="panel-title">{{ mode === 'login' ? '登录' : '注册账号' }}</h3>
        <button class="icon-btn sm" aria-label="关闭" title="关闭" @click="close">
          <PhX :size="14" weight="bold" />
        </button>
      </div>

      <div class="seg auth-tabs" role="group" :aria-label="'账号操作'">
        <button :class="{ active: mode === 'login' }" :aria-pressed="mode === 'login'" @click="mode = 'login'">登录</button>
        <button :class="{ active: mode === 'register' }" :aria-pressed="mode === 'register'" @click="mode = 'register'">注册</button>
      </div>

      <form @submit.prevent="submit">
        <label class="f-label" for="auth-username">用户名</label>
        <input
          id="auth-username"
          v-model="username"
          class="f-input"
          autocomplete="username"
          maxlength="50"
          placeholder="字母、数字、下划线"
          required
        />

        <label class="f-label" for="auth-password">密码</label>
        <input
          id="auth-password"
          v-model="password"
          type="password"
          class="f-input"
          autocomplete="current-password"
          maxlength="64"
          :placeholder="mode === 'register' ? '至少 4 位' : '输入密码'"
          required
        />

        <p v-if="mode === 'register'" class="auth-tip">
          注册后跟打成绩会自动统计（字数 / 正确率 / WPM），并参与排行榜。
        </p>

        <div v-if="error" class="auth-error" role="alert">{{ error }}</div>

        <div class="auth-actions">
          <button class="primary" type="submit" :disabled="busy">
            <PhSpinnerGap v-if="busy" :size="14" weight="bold" class="spin" />
            <span>{{ mode === 'login' ? '登 录' : '注 册' }}</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { PhUserCircle, PhX, PhSpinnerGap } from '@phosphor-icons/vue'
import { apiRegister, apiLogin } from '../api'

const emit = defineEmits(['close', 'authed'])

const mode = ref('login')
const username = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  if (busy.value) return
  error.value = ''
  busy.value = true
  try {
    const data = mode.value === 'login'
      ? await apiLogin(username.value.trim(), password.value)
      : await apiRegister(username.value.trim(), password.value)
    emit('authed', data)
    close()
  } catch (e) {
    error.value = String(e.message || e)
  } finally {
    busy.value = false
  }
}

function close() { emit('close') }
function onEsc(e) { if (e.key === 'Escape') close() }

onMounted(() => window.addEventListener('keydown', onEsc))
onBeforeUnmount(() => window.removeEventListener('keydown', onEsc))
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
  width: min(400px, 94vw);
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: var(--shadow);
  padding: 18px 20px;
}

.auth-head { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; }
.auth-head .head-icon { color: var(--accent); }
.auth-head .panel-title { margin-bottom: 0; flex: 1; }

.auth-tabs { width: 100%; margin-bottom: 14px; }
.auth-tabs button { flex: 1; }

.f-label { display: block; font-size: 12px; color: var(--muted); margin: 12px 0 5px; }
.f-input {
  width: 100%;
  background: var(--bg-inset);
  border: 1px solid var(--border);
  border-radius: 8px;
  color: var(--text);
  font: inherit;
  font-size: 13.5px;
  padding: 8px 10px;
}
.f-input:focus { outline: none; border-color: var(--accent-border); box-shadow: 0 0 0 3px var(--accent-soft); }

.auth-tip { font-size: 12px; color: var(--muted); line-height: 1.6; margin-top: 12px; }
.auth-error {
  margin-top: 12px;
  font-size: 12.5px;
  color: var(--err);
  background: var(--err-soft);
  border: 1px solid color-mix(in srgb, var(--err) 35%, transparent);
  border-radius: 8px;
  padding: 8px 10px;
}
.auth-actions { margin-top: 16px; }
.auth-actions .primary { width: 100%; justify-content: center; }
.spin { animation: rot 1s linear infinite; }
@keyframes rot { to { transform: rotate(360deg); } }
</style>
