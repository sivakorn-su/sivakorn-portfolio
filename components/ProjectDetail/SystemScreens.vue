<script lang="ts" setup>
import {computed, onMounted, ref} from 'vue'

/**
 * Screenshots of the real system, under the animation that explains it.
 *
 * Nothing here needs editing to add one: any image put in `assets/ui/<slug>/`
 * shows up, in filename order, and its caption is its filename, so
 * `01-chat-window.png` reads "Chat window".
 *
 * The page passes the images in, rather than this file collecting all of them:
 * collected here they would share one chunk, and every project page would
 * prefetch every other project's screenshots.
 *
 * Until a project has one, the space is held only while developing. A visitor
 * to the live site sees nothing rather than an empty frame.
 */

const props = defineProps<{ slug: string, files: Record<string, string> }>()

const {tm} = useI18n()

const copy = tm({
  en: {title: 'The real interface', empty: 'Space held for real screenshots', drop: 'Put images in', dev: 'Only visible in development.'},
  th: {title: 'หน้าจอจริงของระบบ', empty: 'เว้นไว้สำหรับภาพหน้าจอจริง', drop: 'วางไฟล์ภาพไว้ที่', dev: 'เห็นเฉพาะตอน dev'}
})

const folder = computed(() => `assets/ui/${props.slug}/`)

const shots = computed(() => Object.entries(props.files)
    .sort(([a], [b]) => a.localeCompare(b, undefined, {numeric: true}))
    .map(([path, src]) => {
      const name = path.split('/').pop()!.replace(/\.\w+$/, '').replace(/^\d+[-_ ]*/, '').replace(/[-_]+/g, ' ')
      return {src, caption: name.charAt(0).toUpperCase() + name.slice(1)}
    }))

const isDev = import.meta.dev

// While developing, the server keeps the file list it started with, so an image
// added since then is known to the browser only and the two would not hydrate.
// Waiting for mount avoids that; the built site renders this on the server.
const ready = ref(!isDev)
onMounted(() => { ready.value = true })
</script>

<template>
  <section v-if="ready && (shots.length || isDev)" class="scr">
    <h2 class="scr__title">{{ copy.title }}</h2>

    <div v-if="shots.length" :class="['scr__grid', shots.length > 1 && 'is-many']">
      <figure v-for="s in shots" :key="s.src" class="scr__shot">
        <a :href="s.src" rel="noopener" target="_blank"><img :alt="s.caption" :src="s.src" decoding="async" loading="lazy"></a>
        <figcaption>{{ s.caption }}</figcaption>
      </figure>
    </div>

    <div v-else class="scr__empty">
      <strong>{{ copy.empty }}</strong>
      <span>{{ copy.drop }} <code>{{ folder }}</code></span>
      <span>{{ copy.dev }}</span>
    </div>
  </section>
</template>

<style scoped>
.scr__title {
  margin: 0 0 0.75rem;
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: 0;
  color: var(--ink);
}

.scr__grid {
  display: grid;
  gap: 1rem;
}

.scr__shot {
  margin: 0;
}

/* the frame has a fixed shape so that an image arriving late cannot move the
   page: sections further down some of these pages are pinned by position */
.scr__shot a,
.scr__empty {
  aspect-ratio: 16 / 10;
  border-radius: 0.75rem;
  background: var(--surface-well);
}

.scr__shot a {
  display: block;
  border: 1px solid var(--border);
  overflow: hidden;
}

.scr__shot a:focus-visible {
  outline: 2px solid var(--accent-link);
  outline-offset: 2px;
}

.scr__shot img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.scr__shot figcaption {
  margin-top: 0.5rem;
  font-size: 0.82rem;
  color: var(--ink-muted);
}

.scr__empty {
  display: grid;
  place-content: center;
  justify-items: center;
  gap: 0.35rem;
  max-height: 16rem;
  width: 100%;
  border: 2px dashed var(--border-strong);
  padding: 1rem;
  text-align: center;
  font-size: 0.85rem;
  color: var(--ink-dim);
}

.scr__empty strong {
  font-weight: 600;
  color: var(--ink-2);
}

.scr__empty code {
  overflow-wrap: anywhere;
  color: var(--accent-text);
}

@media (min-width: 768px) {
  .scr__grid.is-many {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  /* an odd one out leads, at full width */
  .scr__grid.is-many .scr__shot:first-child:nth-last-child(odd) {
    grid-column: 1 / -1;
  }
}
</style>
