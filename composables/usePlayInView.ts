import {onBeforeUnmount, onMounted, type Ref} from 'vue'

/**
 * Hold an entrance animation until its section is actually on screen.
 *
 * These panels sit thousands of pixels down a long page. Firing them on mount
 * means the animation has finished long before anyone scrolls to it, so the
 * reader only ever sees the end state.
 *
 * IntersectionObserver fires straight away for anything already in view, so a
 * deep link or a short viewport still plays normally.
 */
export function usePlayInView(
  target: Ref<HTMLElement | null>,
  play: () => void,
  /** puts the panel in its hidden start state at mount, so nothing flashes
   *  into view at full opacity and then replays when it is scrolled to */
  prime?: () => void,
  threshold = 0.25
) {
  let io: IntersectionObserver | null = null

  const stop = () => {
    io?.disconnect()
    io = null
  }

  onMounted(() => {
    const el = target.value
    if (!el) return

    prime?.()

    if (typeof IntersectionObserver === 'undefined') {
      play()
      return
    }

    io = new IntersectionObserver((entries) => {
      if (entries.some(e => e.isIntersecting)) {
        stop()
        play()
      }
    }, {threshold})

    io.observe(el)
  })

  onBeforeUnmount(stop)
}
