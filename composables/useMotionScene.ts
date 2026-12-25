import {onBeforeUnmount, onMounted, ref, type Ref} from 'vue'
import gsap from 'gsap'

/**
 * The transport behind the motion graphic at the top of each project page.
 *
 * A scene is one paused timeline cut into beats. It plays once when it is
 * actually on screen, stops when it is scrolled away, and can be paused,
 * replayed, or jumped to any beat.
 *
 * The rule every scene follows: the markup is the FINISHED picture, and the
 * timeline only says where things came from (`from`) or what passed through on
 * the way (elements that are hidden in CSS). So the server render, a reader with
 * scripts off, and reduced motion all get a complete diagram instead of a blank
 * one waiting to be animated.
 */

export type SceneTools = {
  tl: gsap.core.Timeline
  q: gsap.utils.SelectorFunc
  /** opens beat `i`, never sooner than the previous one has had time to be read,
   *  and returns the time it starts at */
  beat: (i: number) => number
  /** draws a `.ms-pipe` and sends its packet down it; `back` sends one home
   *  along a wire that has already been drawn */
  pipe: (target: gsap.TweenTarget, at: number, opts?: { duration?: number; back?: boolean }) => void
}

export type SceneBuild = (tools: SceneTools) => void

/** the shortest a beat may last: long enough to read its caption */
const MIN_BEAT = 3.4

export function useMotionScene(
  stage: Ref<HTMLElement | null>,
  build: SceneBuild,
  /** called on every frame with the beat that is showing and how far through it is */
  onProgress: (beat: number, progress: number) => void
) {
  const beat = ref(0)
  const playing = ref(false)
  const finished = ref(false)
  const reduced = ref(false)

  let ctx: gsap.Context | null = null
  let tl: gsap.core.Timeline | null = null
  let starts: number[] = []
  let io: IntersectionObserver | null = null
  let ro: ResizeObserver | null = null
  let raf = 0
  let visible = false
  let started = false
  /** the reader pressed pause, so scrolling back must not start it again */
  let held = false

  const sync = () => {
    if (!tl) return
    const t = tl.time()
    let i = 0
    while (i < starts.length - 1 && t >= starts[i + 1] - 0.001) i++
    const end = starts[i + 1] ?? tl.duration()
    beat.value = i
    onProgress(i, gsap.utils.clamp(0, 1, (t - starts[i]) / (end - starts[i])))
  }

  /** build (or rebuild) the timeline at a given time; scenes measure the DOM */
  const make = (time = 0) => {
    const el = stage.value
    if (!el) return
    ctx?.revert()
    starts = []

    ctx = gsap.context(() => {
      const t = gsap.timeline({
        paused: true,
        defaults: {ease: 'power2.out', duration: 0.5},
        onUpdate: sync,
        onComplete: () => {
          playing.value = false
          finished.value = true
        }
      })

      const open = (i: number) => {
        const at = i === 0 ? 0 : Math.max(t.duration(), starts[i - 1] + MIN_BEAT)
        starts[i] = at
        return at
      }

      build({
        tl: t,
        q: gsap.utils.selector(el),
        beat: open,
        pipe: (target, at, {duration = 0.7, back = false} = {}) => {
          if (!back) t.fromTo(target, {'--d': 0}, {'--d': 1, duration, ease: 'power1.inOut'}, at)
          t.fromTo(target, {'--p': back ? 1 : 0, '--o': 1}, {
            '--p': back ? 0 : 1, duration, ease: 'power1.inOut', immediateRender: false
          }, at)
           .to(target, {'--o': 0, duration: 0.15}, at + duration)
        }
      })

      // the last beat gets its reading time too
      t.set({}, {}, Math.max(t.duration(), starts[starts.length - 1] + MIN_BEAT))
      tl = t
    }, el)

    if (time) tl!.time(Math.min(time, tl!.duration()))
    sync()
  }

  const play = () => {
    if (!tl) return
    playing.value = true
    finished.value = false
    tl.play()
  }

  const pause = () => {
    playing.value = false
    tl?.pause()
  }

  const maybePlay = () => {
    if (!visible || held || reduced.value) return
    if (!started) {
      // measured again at the last moment, once fonts and layout have settled
      started = true
      make()
    } else if (finished.value) return
    play()
  }

  const toggle = () => {
    if (!tl) return
    if (playing.value) {
      held = true
      pause()
      return
    }
    held = false
    started = true
    if (tl.progress() === 1) make()
    play()
  }

  /** jump to a beat: play it from its start, or show its end state when still */
  const seek = (i: number) => {
    if (!tl) return
    started = true
    if (reduced.value) {
      tl.pause().time((starts[i + 1] ?? tl.duration()) - 0.01)
      sync()
      return
    }
    held = false
    tl.time(starts[i])
    play()
  }

  onMounted(() => {
    const el = stage.value
    if (!el) return

    reduced.value = window.matchMedia('(prefers-reduced-motion: reduce)').matches

    make()
    if (reduced.value) {
      tl!.progress(1)
      sync()
    }

    io = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting && entry.intersectionRatio >= 0.35
      if (visible) maybePlay()
      else if (!entry.isIntersecting && playing.value) pause()
    }, {threshold: [0, 0.35]})
    io.observe(el)

    // positions are measured, so a new width invalidates them; keep the place
    let size = `${el.offsetWidth}x${el.offsetHeight}`
    ro = new ResizeObserver(() => {
      const next = `${el.offsetWidth}x${el.offsetHeight}`
      if (next === size || !tl) return
      size = next
      cancelAnimationFrame(raf)
      raf = requestAnimationFrame(() => {
        if (!tl) return
        const resume = playing.value
        make(tl.time())
        if (resume) tl.play()
      })
    })
    ro.observe(el)
  })

  onBeforeUnmount(() => {
    cancelAnimationFrame(raf)
    io?.disconnect()
    ro?.disconnect()
    ctx?.revert()
    ctx = null
    tl = null
  })

  return {beat, playing, finished, reduced, toggle, seek}
}
