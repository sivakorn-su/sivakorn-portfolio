import {ScrollSmoother} from 'gsap/ScrollSmoother'

/**
 * Follow an in-page link while ScrollSmoother owns the scroll position. The
 * browser's own jump lands in the wrong place, because the content it measures
 * is being moved by a transform and pinned sections add height it cannot see.
 */
export function useJumpTo() {
  return (e: MouseEvent, id: string) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return
    const el = document.getElementById(id)
    if (!el) return

    e.preventDefault()
    const smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const smoother = ScrollSmoother.get()
    if (smoother) smoother.scrollTo(el, smooth, 'top 96px')
    else el.scrollIntoView({behavior: smooth ? 'smooth' : 'auto'})

    // the keyboard follows the eye: the next Tab starts from the section. The
    // layout tells ScrollSmoother to leave this focus alone, or it would centre
    // the section and undo the scroll above
    el.focus({preventScroll: true})
  }
}
