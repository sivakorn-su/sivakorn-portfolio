<script lang="ts" setup>
import {onBeforeUnmount, onMounted, ref} from 'vue'
import * as THREE from 'three'
import {animate} from 'animejs'
import {dtw, referenceContour, warpedContour} from '~/composables/useDtw'

/**
 * The accumulated cost matrix as terrain. Every (i, j) cell is how expensive
 * the cheapest alignment of the first i and first j samples is, so the surface
 * climbs away from the origin and DTW's answer is simply the lowest route
 * across it — which is the line traced over the top.
 */

const N = 56
const host = ref<HTMLElement | null>(null)

let renderer: THREE.WebGLRenderer | null = null
let frame = 0
let cleanup: (() => void)[] = []

onMounted(() => {
  const el = host.value
  if (!el) return

  const base = referenceContour(N)
  const other = warpedContour(base, 1.3)
  const {cost, path, maxCost} = dtw(base, other)

  const scene = new THREE.Scene()
  scene.background = new THREE.Color(themeColor('surface', '#ffffff'))

  const camera = new THREE.PerspectiveCamera(42, el.clientWidth / el.clientHeight, 0.1, 100)
  camera.position.set(2.6, 2.4, 3.0)
  camera.lookAt(0, 0.25, 0)

  renderer = new THREE.WebGLRenderer({antialias: true, alpha: false})
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  renderer.setSize(el.clientWidth, el.clientHeight)
  el.appendChild(renderer.domElement)

  // --- the surface -------------------------------------------------------
  const geo = new THREE.PlaneGeometry(3, 3, N - 1, N - 1)
  geo.rotateX(-Math.PI / 2)

  const pos = geo.attributes.position as THREE.BufferAttribute
  const colors = new Float32Array(pos.count * 3)
  const low = new THREE.Color(themeColor('chart-2', '#a5b4fc'))
  const mid = new THREE.Color(themeColor('chart-1', '#6366f1'))
  const high = new THREE.Color(themeColor('warn-solid', '#f59e0b'))
  const tmp = new THREE.Color()

  const heightAt = (i: number, j: number) => (cost[i][j] / maxCost) * 1.15

  for (let v = 0; v < pos.count; v++) {
    const j = v % N
    const i = Math.floor(v / N)
    const t = cost[i][j] / maxCost
    pos.setY(v, heightAt(i, j))
    tmp.copy(t < 0.5 ? low.clone().lerp(mid, t * 2) : mid.clone().lerp(high, (t - 0.5) * 2))
    colors[v * 3] = tmp.r
    colors[v * 3 + 1] = tmp.g
    colors[v * 3 + 2] = tmp.b
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3))
  geo.computeVertexNormals()

  const surface = new THREE.Mesh(
    geo,
    new THREE.MeshStandardMaterial({vertexColors: true, flatShading: true, roughness: 0.85, metalness: 0.05})
  )
  scene.add(surface)

  const wire = new THREE.Mesh(
    geo,
    new THREE.MeshBasicMaterial({color: themeColor('ink-2', '#1f2937'), wireframe: true, transparent: true, opacity: 0.12})
  )
  scene.add(wire)

  // --- the optimal path --------------------------------------------------
  // plane spans -1.5..1.5 on both axes, matching the geometry above
  const toWorld = (i: number, j: number) =>
    new THREE.Vector3((j / (N - 1)) * 3 - 1.5, heightAt(i, j) + 0.05, (i / (N - 1)) * 3 - 1.5)

  const pts = path.map(([i, j]) => toWorld(i, j))
  const pathGeo = new THREE.BufferGeometry().setFromPoints(pts)
  pathGeo.setDrawRange(0, 1)
  const pathLine = new THREE.Line(
    pathGeo,
    // depthTest off: a 1px WebGL line otherwise vanishes into the terrain
    new THREE.LineBasicMaterial({color: themeColor('ok-text', '#047857'), depthTest: false, transparent: true})
  )
  pathLine.renderOrder = 2
  scene.add(pathLine)

  const head = new THREE.Mesh(
    new THREE.SphereGeometry(0.06, 16, 16),
    new THREE.MeshBasicMaterial({color: themeColor('ok-deep', '#065f46'), depthTest: false})
  )
  head.renderOrder = 3
  head.position.copy(pts[0])
  scene.add(head)

  scene.add(new THREE.AmbientLight(0xffffff, 0.7))
  const key = new THREE.DirectionalLight(0xffffff, 0.9)
  key.position.set(3, 5, 2)
  scene.add(key)

  // anime.js walks the draw range so the route is laid down rather than shown
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (reduced) {
    pathGeo.setDrawRange(0, pts.length)
    head.position.copy(pts[pts.length - 1])
  } else {
    const walker = {i: 0}
    const walk = animate(walker, {
      i: pts.length,
      duration: 2600,
      ease: 'inOutSine',
      loop: true,
      loopDelay: 700,
      onUpdate: () => {
        const n = Math.max(1, Math.round(walker.i))
        pathGeo.setDrawRange(0, n)
        head.position.copy(pts[Math.min(n, pts.length) - 1])
      }
    })
    cleanup.push(() => walk.pause())
  }

  // --- drag to orbit, idle spin otherwise --------------------------------
  let angle = 0.9
  let dragging = false
  let lastX = 0
  const onDown = (e: PointerEvent) => { dragging = true; lastX = e.clientX; el.setPointerCapture(e.pointerId) }
  const onMove = (e: PointerEvent) => {
    if (!dragging) return
    angle -= (e.clientX - lastX) * 0.008
    lastX = e.clientX
  }
  const onUp = () => { dragging = false }
  el.addEventListener('pointerdown', onDown)
  el.addEventListener('pointermove', onMove)
  el.addEventListener('pointerup', onUp)
  el.addEventListener('pointerleave', onUp)
  cleanup.push(() => {
    el.removeEventListener('pointerdown', onDown)
    el.removeEventListener('pointermove', onMove)
    el.removeEventListener('pointerup', onUp)
    el.removeEventListener('pointerleave', onUp)
  })

  const onResize = () => {
    if (!renderer || !el.clientWidth) return
    camera.aspect = el.clientWidth / el.clientHeight
    camera.updateProjectionMatrix()
    renderer.setSize(el.clientWidth, el.clientHeight)
  }
  const ro = new ResizeObserver(onResize)
  ro.observe(el)
  cleanup.push(() => ro.disconnect())

  // only render while the canvas is actually on screen
  let visible = true
  const io = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting })
  io.observe(el)
  cleanup.push(() => io.disconnect())

  const render = () => {
    frame = requestAnimationFrame(render)
    if (!visible || !renderer) return
    if (!dragging && !reduced) angle += 0.0016
    camera.position.set(Math.sin(angle) * 4.0, 2.6, Math.cos(angle) * 4.0)
    camera.lookAt(0, 0.3, 0)
    renderer.render(scene, camera)
  }
  render()

  cleanup.push(() => {
    cancelAnimationFrame(frame)
    geo.dispose()
    pathGeo.dispose()
    surface.material.dispose()
    wire.material.dispose()
    ;(pathLine.material as THREE.Material).dispose()
    head.geometry.dispose()
    ;(head.material as THREE.Material).dispose()
    renderer?.dispose()
    renderer?.domElement.remove()
    renderer = null
  })
})

onBeforeUnmount(() => {
  cleanup.forEach(fn => fn())
  cleanup = []
})
</script>

<template>
  <figure class="surface">
    <div ref="host" class="surface__canvas"></div>
    <figcaption class="surface__caption">
      Accumulated cost matrix for the same pair of contours at rate ×1.30, rendered as terrain — height is how expensive the cheapest
      alignment up to that pair of samples is. The green route is the path DTW backtracks: the least-cost way from the
      first pair of samples to the last. <span class="surface__hint">Drag to orbit.</span>
    </figcaption>
  </figure>
</template>

<style scoped>
.surface {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 0.75rem;
  overflow: hidden;
}

.surface__canvas {
  width: 100%;
  height: clamp(280px, 46vw, 420px);
  cursor: grab;
  touch-action: pan-y;
}

.surface__canvas:active {
  cursor: grabbing;
}

.surface__caption {
  padding: 1rem 1.25rem 1.25rem;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--ink-muted);
  border-top: 1px solid var(--border-soft);
}

.surface__hint {
  color: var(--ink-faint);
}
</style>
