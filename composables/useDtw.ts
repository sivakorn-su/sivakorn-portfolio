/**
 * Dynamic Time Warping, the actual algorithm the project is about.
 *
 * The page used to explain DTW with a screenshot. These helpers compute it for
 * real in the browser so the visualisations show a genuine cost matrix and a
 * genuine optimal path rather than a drawing of one.
 */

export type Point = [number, number]

export interface DtwResult {
  /** accumulated cost matrix, cost[i][j] = cheapest alignment of a[0..i], b[0..j] */
  cost: number[][]
  /** the optimal warping path, from (0,0) to (n-1,m-1) */
  path: Point[]
  /** total alignment cost, normalised by path length so lengths stay comparable */
  distance: number
  maxCost: number
}

/** Classic O(n·m) DP with the standard three-way step pattern. */
export function dtw(a: number[], b: number[]): DtwResult {
  const n = a.length
  const m = b.length
  const cost: number[][] = Array.from({length: n}, () => new Array(m).fill(Infinity))
  const d = (i: number, j: number) => Math.abs(a[i] - b[j])

  cost[0][0] = d(0, 0)
  for (let i = 1; i < n; i++) cost[i][0] = cost[i - 1][0] + d(i, 0)
  for (let j = 1; j < m; j++) cost[0][j] = cost[0][j - 1] + d(0, j)

  for (let i = 1; i < n; i++) {
    for (let j = 1; j < m; j++) {
      cost[i][j] = d(i, j) + Math.min(cost[i - 1][j], cost[i][j - 1], cost[i - 1][j - 1])
    }
  }

  // walk back from the far corner, always stepping to the cheapest predecessor
  const path: Point[] = [[n - 1, m - 1]]
  let i = n - 1
  let j = m - 1
  while (i > 0 || j > 0) {
    if (i === 0) j--
    else if (j === 0) i--
    else {
      const diag = cost[i - 1][j - 1]
      const up = cost[i - 1][j]
      const left = cost[i][j - 1]
      const best = Math.min(diag, up, left)
      if (best === diag) { i--; j-- }
      else if (best === up) i--
      else j--
    }
    path.push([i, j])
  }
  path.reverse()

  let maxCost = 0
  for (let r = 0; r < n; r++) for (let c = 0; c < m; c++) if (cost[r][c] > maxCost) maxCost = cost[r][c]

  return {cost, path, distance: cost[n - 1][m - 1] / path.length, maxCost}
}

/**
 * Point-for-point distance: sample i against sample i, no warping. This is what
 * you get *without* DTW, and it is the whole argument for the algorithm — it
 * falls apart the moment two speakers say the same thing at different speeds.
 *
 * Mean absolute difference, matching how `dtw()` normalises its own distance,
 * so the two numbers can be compared directly.
 */
export function pointwiseDistance(a: number[], b: number[]): number {
  const len = Math.min(a.length, b.length)
  let sum = 0
  for (let i = 0; i < len; i++) sum += Math.abs(a[i] - b[i])
  return sum / len
}

/**
 * A synthetic pitch contour: five mora-like humps over a falling baseline,
 * which is the shape a Japanese utterance tends to trace. Illustrative — the
 * real pipeline reads Praat pitch tracks off the JVS_ver1 recordings.
 */
export function referenceContour(samples = 64): number[] {
  const out: number[] = []
  for (let k = 0; k < samples; k++) {
    const t = k / (samples - 1)
    const mora = Math.sin(t * Math.PI * 5) * 0.28
    const declination = 0.72 - t * 0.22
    const accent = Math.exp(-((t - 0.34) ** 2) / 0.012) * 0.3
    out.push(declination + mora + accent)
  }
  return out
}

/**
 * The same contour spoken at a different rate. `rate` > 1 is a faster speaker,
 * `< 1` slower; the stretch is deliberately non-uniform because real speakers
 * do not stretch every syllable by the same factor.
 */
export function warpedContour(base: number[], rate: number, drift = 0.02): number[] {
  const n = base.length
  const out: number[] = []
  for (let k = 0; k < n; k++) {
    const t = k / (n - 1)
    // ease the warp so the middle of the utterance stretches more than the edges
    const warped = Math.min(1, Math.max(0, (t + Math.sin(t * Math.PI) * (rate - 1) * 0.45) / rate))
    const pos = warped * (n - 1)
    const lo = Math.floor(pos)
    const hi = Math.min(n - 1, lo + 1)
    const frac = pos - lo
    out.push(base[lo] * (1 - frac) + base[hi] * frac + drift)
  }
  return out
}
