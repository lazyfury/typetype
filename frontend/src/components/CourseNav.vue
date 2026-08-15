<template>
  <nav class="nav-dd" aria-label="课程与文章导航">
    <!-- 课程下拉 -->
    <div ref="courseWrap" class="dd">
      <button
        type="button"
        class="dd-btn"
        :aria-expanded="openWhich === 'course'"
        aria-haspopup="listbox"
        :title="'当前课程：' + currentCourseTitle"
        @click="toggle('course')"
      >
        <PhBookOpen :size="14" weight="bold" />
        <span class="dd-label">课程</span>
        <span class="dd-value">{{ currentCourseTitle }}</span>
        <PhCaretDown :size="12" weight="bold" class="caret" :class="{ up: openWhich === 'course' }" />
      </button>

      <transition name="dd-pop">
        <ul v-if="openWhich === 'course'" class="dd-menu" role="listbox" aria-label="选择课程">
          <li v-for="(c, i) in courses" :key="c.id">
            <button
              type="button"
              class="dd-item"
              role="option"
              :class="{ active: i === courseIdx }"
              :aria-selected="i === courseIdx"
              @click="pick('course', i)"
            >
              <span class="idx">{{ String(i + 1).padStart(2, '0') }}</span>
              <span class="body">
                <span class="title" :title="c.title">{{ c.title }}</span>
                <span class="meta">{{ courseMeta(c) }}</span>
              </span>
              <PhCheck v-if="i === courseIdx" :size="14" weight="bold" class="check" />
            </button>
          </li>
          <li v-if="!courses.length" class="dd-empty">暂无课程</li>
        </ul>
      </transition>
    </div>

    <!-- 文章下拉 -->
    <div ref="articleWrap" class="dd">
      <button
        type="button"
        class="dd-btn"
        :aria-expanded="openWhich === 'article'"
        aria-haspopup="listbox"
        :title="'当前文章：' + currentArticleTitle"
        @click="toggle('article')"
      >
        <PhArticle :size="14" weight="bold" />
        <span class="dd-label">文章</span>
        <span class="dd-value">{{ currentArticleTitle }}</span>
        <PhCaretDown :size="12" weight="bold" class="caret" :class="{ up: openWhich === 'article' }" />
      </button>

      <transition name="dd-pop">
        <ul v-if="openWhich === 'article'" class="dd-menu" role="listbox" aria-label="选择文章">
          <li v-for="(a, i) in articles" :key="a.id">
            <button
              type="button"
              class="dd-item"
              role="option"
              :class="{ active: i === articleIdx }"
              :aria-selected="i === articleIdx"
              @click="pick('article', i)"
            >
              <span class="idx">{{ String(i + 1).padStart(2, '0') }}</span>
              <span class="body">
                <span class="title" :title="a.title">{{ a.title }}</span>
                <span class="meta">{{ articleMeta(a) }}</span>
              </span>
              <PhCheck v-if="i === articleIdx" :size="14" weight="bold" class="check" />
            </button>
          </li>
          <li v-if="!articles.length" class="dd-empty">当前课程暂无文章</li>
        </ul>
      </transition>
    </div>
  </nav>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { PhBookOpen, PhArticle, PhCaretDown, PhCheck } from '@phosphor-icons/vue'

const props = defineProps({
  courses: { type: Array, default: () => [] },
  courseIdx: { type: Number, default: 0 },
  articleIdx: { type: Number, default: 0 },
  me: { type: Object, default: null },
})
const emit = defineEmits(['select-course', 'select-article'])

const openWhich = ref(null)      // null | 'course' | 'article'
const courseWrap = ref(null)
const articleWrap = ref(null)

const articles = computed(() => {
  const c = props.courses[props.courseIdx]
  return c ? c.articles || [] : []
})
const currentCourseTitle = computed(() =>
  props.courses[props.courseIdx]?.title || '未选择'
)
const currentArticleTitle = computed(() =>
  articles.value[props.articleIdx]?.title || '未选择'
)

function courseMeta(c) {
  const arts = c.articles || []
  const paras = arts.reduce((s, a) => s + (a.paragraphs ? a.paragraphs.length : 0), 0)
  let who = '系统'
  if (c.owner) who = props.me && c.owner.id === props.me.id ? '我的' : c.owner.username
  return `${who} · ${arts.length} 文章 · ${paras} 段`
}

function articleMeta(a) {
  const base = `${a.paragraphs ? a.paragraphs.length : 0} 段`
  return a.user ? `${base} · by ${a.user.username}` : base
}

function toggle(which) {
  openWhich.value = openWhich.value === which ? null : which
}

function pick(which, i) {
  emit(which === 'course' ? 'select-course' : 'select-article', i)
  openWhich.value = null
}

/* 点击下拉外部关闭 */
function onClickOutside(e) {
  const wraps = [courseWrap.value, articleWrap.value]
  if (wraps.every(w => w && !w.contains(e.target))) openWhich.value = null
}

/* Esc 关闭并把焦点还给触发按钮（blur 到 body，保证后续可直接打字） */
function onKeydown(e) {
  if (e.key !== 'Escape' || !openWhich.value) return
  const wrap = openWhich.value === 'course' ? courseWrap.value : articleWrap.value
  openWhich.value = null
  const btn = wrap?.querySelector('.dd-btn')
  if (btn && btn === document.activeElement) btn.blur()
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
.nav-dd { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }

.dd { position: relative; }

.dd-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  max-width: 240px;
  border: 1px solid var(--border);
  background: var(--bg-inset);
  color: var(--text-2);
  padding: 6px 12px;
  border-radius: var(--radius-btn);
  font: inherit;
  font-size: 12.5px;
  cursor: pointer;
  transition: background-color .15s, border-color .15s, color .15s;
}
.dd-btn:hover { border-color: var(--border-strong); color: var(--text); background: var(--bg-hover); }
.dd-btn[aria-expanded="true"] { border-color: var(--accent-border); color: var(--text); background: var(--accent-soft); }
.dd-label { color: var(--muted); flex-shrink: 0; }
.dd-value { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.caret { color: var(--muted); flex-shrink: 0; transition: transform .15s; }
.caret.up { transform: rotate(180deg); }

.dd-menu {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  z-index: 60;
  min-width: 280px;
  max-width: min(360px, calc(100vw - 32px));
  max-height: 340px;
  overflow-y: auto;
  list-style: none;
  margin: 0;
  padding: 6px;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: var(--radius-card);
  box-shadow: var(--shadow);
}

.dd-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 8px 10px;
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
.dd-item:hover { background: var(--bg-hover); }
.dd-item.active { background: var(--accent-soft); }
.dd-item .idx {
  font-family: var(--mono);
  font-size: 10.5px;
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 1px 5px;
  flex-shrink: 0;
}
.dd-item.active .idx { color: var(--accent); border-color: var(--accent-border); }
.dd-item .body { display: flex; flex-direction: column; gap: 2px; min-width: 0; flex: 1; }
.dd-item .title { color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.dd-item.active .title { color: var(--accent); font-weight: 600; }
.dd-item .meta { font-family: var(--mono); font-size: 10.5px; color: var(--muted); }
.dd-item .check { color: var(--accent); flex-shrink: 0; }
.dd-empty { padding: 14px; text-align: center; font-size: 12.5px; color: var(--muted); }

.dd-pop-enter-active, .dd-pop-leave-active { transition: opacity .14s ease, transform .14s ease; }
.dd-pop-enter-from, .dd-pop-leave-to { opacity: 0; transform: translateY(-4px); }
</style>
