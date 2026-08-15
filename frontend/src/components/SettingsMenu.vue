<template>
  <div ref="wrap" class="settings-dd">
    <button
      class="icon-btn"
      :class="{ active: open }"
      :aria-label="'设置'"
      :aria-expanded="open"
      title="设置"
      @click="open = !open"
    >
      <PhGear :size="16" weight="regular" />
    </button>

    <transition name="dd-pop">
      <div v-if="open" class="settings-menu" role="menu" aria-label="偏好设置">
        <button
          class="set-row"
          role="menuitemcheckbox"
          :aria-checked="showZh"
          @click="toggle('zh')"
        >
          <span>中文语义提示</span>
          <PhCheck :size="13" weight="bold" class="check" v-if="showZh" />
        </button>
        <button
          class="set-row"
          role="menuitemcheckbox"
          :aria-checked="showIpa"
          @click="toggle('ipa')"
        >
          <span>单词音标</span>
          <PhCheck :size="13" weight="bold" class="check" v-if="showIpa" />
        </button>
        <button
          class="set-row"
          role="menuitemcheckbox"
          :aria-checked="autoSpeak"
          @click="toggle('speak')"
        >
          <span>打完自动发音</span>
          <PhCheck :size="13" weight="bold" class="check" v-if="autoSpeak" />
        </button>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { PhGear, PhCheck } from '@phosphor-icons/vue'

const props = defineProps({
  showZh: { type: Boolean, default: true },
  showIpa: { type: Boolean, default: true },
  autoSpeak: { type: Boolean, default: true },
})
const emit = defineEmits(['toggle-zh', 'toggle-ipa', 'toggle-speak'])

const open = ref(false)
const wrap = ref(null)

function toggle(which) {
  if (which === 'zh') emit('toggle-zh')
  else if (which === 'ipa') emit('toggle-ipa')
  else emit('toggle-speak')
}

function onClickOutside(e) {
  if (wrap.value && !wrap.value.contains(e.target)) open.value = false
}
function onKeydown(e) {
  if (e.key === 'Escape' && open.value) {
    open.value = false
    const btn = wrap.value?.querySelector('.icon-btn')
    if (btn && btn === document.activeElement) btn.blur()
  }
}

onMounted(() => {
  document.addEventListener('click', onClickOutside)
  window.addEventListener('keydown', onKeydown)
})
onBeforeUnmount(() => {
  document.removeEventListener('click', onClickOutside)
  window.removeEventListener('keydown', onKeydown)
})
</script>

<style scoped>
.settings-dd { position: relative; }

.settings-menu {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  z-index: 60;
  min-width: 172px;
  padding: 6px;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: var(--radius-card);
  box-shadow: var(--shadow);
}
.set-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  width: 100%;
  padding: 7px 10px;
  border: none;
  border-radius: 8px;
  background: transparent;
  font: inherit;
  font-size: 13px;
  text-align: left;
  color: var(--text-2);
  cursor: pointer;
  transition: background-color .12s;
}
.set-row:hover { background: var(--bg-hover); }
.set-row .check { color: var(--accent); }

.dd-pop-enter-active, .dd-pop-leave-active { transition: opacity .14s ease, transform .14s ease; }
.dd-pop-enter-from, .dd-pop-leave-to { opacity: 0; transform: translateY(-4px); }
</style>
