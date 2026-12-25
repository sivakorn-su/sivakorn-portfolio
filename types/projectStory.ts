/**
 * The part of a project page that anyone can read: what it is, what was done,
 * what was tried, and what comes next. The technical panels follow it.
 *
 * Two kinds of trial, kept apart on purpose. A measured one has to say what it
 * was measured on and against, so a figure can never appear without its basis.
 * A choice has no figure, and the page says so rather than implying one.
 */

export type Fact = { value: string; label: string }

export type Done = {
  did: string
  got: string
  /** the technology behind it, in small print for whoever wants the name */
  tech?: string
}

export type Bar = { name: string; value: number; shown: string; best?: boolean }

export type MeasuredTrial = {
  kind: 'measured'
  title: string
  tried: string
  result: string
  so: string
  verdict: 'used' | 'dropped' | 'open'
  /** the answer to the title when that is a question; "Used" can read as "yes" */
  chip?: string
  bars?: { unit: string; rows: Bar[] }
  /** sample size, and what it was compared with */
  basis: string
  /** in place of "Measured on" when the evidence is not a measurement */
  basisLabel?: string
}

export type ChoiceTrial = {
  kind: 'choice'
  title: string
  obvious: string
  trouble: string
  instead: string
}

export type Trial = MeasuredTrial | ChoiceTrial

export type Term = { term: string; plain: string }

export type NextStep = { title: string; why: string }

export type ProjectStory = {
  analogy: string
  problem: string
  does: string
  now: string
  facts?: Fact[]
  done: Done[]
  trials: Trial[]
  /** shown in place of trials when a project recorded none */
  noTrials?: string
  /** the one sentence to remember from the trials */
  takeaway?: string
  deeper: { lead: string; terms?: Term[]; builtWith?: string }
  /** a finished project says "if I picked this up again" instead */
  nextLead: string
  next: NextStep[]
}
