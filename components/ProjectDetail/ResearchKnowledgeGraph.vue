<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import ProjectHero from '~/components/ProjectDetail/ProjectHero.vue'
import ScrollSteps from '~/components/ProjectDetail/ScrollSteps.vue'
import ParallaxBlobs from '~/components/ProjectDetail/ParallaxBlobs.vue'
import GraphJoin from '~/components/ProjectDetail/GraphJoin.vue'
import ExtractorBars from '~/components/ProjectDetail/ExtractorBars.vue'
import ReadOnlyGuard from '~/components/ProjectDetail/ReadOnlyGuard.vue'
import CountUp from '~/components/ProjectDetail/CountUp.vue'

/**
 * Written from the hyper-shark-kg, hyper-shark-mcp and chip-kg repositories
 * (READMEs, the claim-extraction eval and src/neo4j.ts). The repositories are
 * private and the source posts are paid content, so this page describes the
 * system only: no post text, no creator names. The artifacts in the walkthrough
 * are simplified samples of each file's shape, not real records.
 */

const steps = [
  {
    tag: 'Source of truth', file: 'Sources/creator-a/2026-09-14.md',
    title: 'Posts captured as notes',
    body: 'Creator posts from Ko-fi, X and Telegram live as notes in an Obsidian vault. The graph is never edited by hand: it is always rebuilt from the notes, a curated registry and the extraction output.',
    lines: ['---', 'platform: x', 'published_at: 2026-09-14', 'url: https://…', '---', '', 'Sample post text that names $TSM and HBM …']
  },
  {
    tag: 'Registry', file: 'registry/aliases.csv',
    title: 'One id per company or asset',
    body: 'Equities, crypto, ETFs and indexes each get a stable prefixed id, with ticker variants and English and Thai names as aliases. A validator must exit clean, with zero alias collisions, before anything is loaded.',
    lines: ['id,alias', 'co:tsmc,2330.TW', 'co:tsmc,TSM', 'co:skhynix,SK Hynix', 'co:micron,ไมครอน', '', '$ validate.py', '✓ alias collisions: 0']
  },
  {
    tag: 'Mentions', file: 'data/mentions.csv',
    title: 'Every link keeps its evidence',
    body: 'Each post is linked to the entities it names, by cashtag, title list, alias or bare ticker. Every mention records how it was found, a confidence and the sentence that names the entity, so an answer can quote it.',
    lines: ['post, entity, method, confidence, snippet', 'po:…, co:tsmc, cashtag, high, "…$TSM…"', 'po:…, co:skhynix, alias-name, medium, "…SK Hynix…"', '', '# two-letter tickers count only as cashtags']
  },
  {
    tag: 'LLM extraction', file: 'data/claims.jsonl (sample shape)',
    title: 'Claims tied to an exact quote',
    body: 'An extraction agent works to a written spec and turns posts into claims: thesis, catalyst, risk, valuation, price level, trade intent. The validator rejects any claim that is not grounded in its quote or not attributed to the creator.',
    lines: ['{', '  "type": "thesis",', '  "stance": "bullish",', '  "about": ["co:tsmc"],', '  "quote": "<the exact sentence>",', '  "statement": "The creator expects …"', '}', '✓ grounded  ✓ attributed']
  },
  {
    tag: 'Neo4j Aura', file: 'export.py → load.py',
    title: 'Joined to the chip supply chain',
    body: 'Export fails on duplicate ids or dangling edges, then the load MERGEs into Neo4j Aura with a Thai full-text index. Companies keep their supply-chain ids, so one query can go from a post to the suppliers behind it.',
    lines: ['$ export.py', '✓ no duplicate ids', '✓ no dangling edges', '', '$ load.py', 'MERGE → Aura', 'prints export vs graph counts']
  },
  {
    tag: 'MCP', file: 'tools/call (sample)',
    title: 'Served read only to any assistant',
    body: 'A remote MCP server on Cloudflare Workers lets ChatGPT, Claude or Codex query the graph without a laptop running, and a daily portfolio brief cites claim ids and dates instead of paraphrasing.',
    lines: ['→ creator_claims  { ticker: "TSM" }', '', '← claim cl:…   2026-09-14', '  type: thesis · stance: bullish', '  quote: "<the exact sentence>"', '  source: post po:…', '', '# a claim is the creator\'s view, not a fact']
  }
]

const chainStats = [
  {value: 10, label: 'supply-chain layers'},
  {value: 10, label: 'chokepoints'},
  {value: 10, label: 'technologies'},
  {value: 15, label: 'countries'}
]

const blobs = [
  {top: '4%', left: '-12%', size: 420, color: '#c4b5fd', speed: 0.5},
  {top: '28%', left: '70%', size: 380, color: '#99f6e4', speed: -0.4},
  {top: '55%', left: '-8%', size: 360, color: '#fde68a', speed: 0.35},
  {top: '78%', left: '65%', size: 420, color: '#ddd6fe', speed: -0.3}
]
</script>

<template>
  <div class="kgp relative py-12 lg:py-24 text-ink">
    <ParallaxBlobs :blobs="blobs"/>
    <SectionProgress/>

    <div class="relative z-10">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto" data-flow-section="The system">
        <ProjectHero
            :kicker="['Python', 'Neo4j Aura', 'Cypher', 'LLM extraction', 'TypeScript', 'Cloudflare Workers', 'MCP']"
            :stats="[
              { value: 172, label: 'companies in the supply chain' },
              { value: 937, label: 'supply-chain relationships' },
              { value: 40, label: 'posts in the model benchmark' },
              { value: 3, label: 'read-only layers on the server' }
            ]"
            title="Investment Research Knowledge Graph + MCP Server"
            variant="graph">
          <p class="text-ink-2 leading-relaxed mb-4">
            A knowledge graph that turns what investment creators write on Ko-fi, X and Telegram into evidence an
            AI assistant can cite, joined to a hand-built map of the semiconductor supply chain. Assistants reach
            it through a read-only MCP server, so a daily portfolio brief can say who said what, on which date,
            and where the supply chain ties two holdings together.
          </p>
          <p class="text-ink-muted text-sm leading-relaxed">
            The graph holds what creators said, not verified facts, and every answer keeps that line: a claim is
            cited as the creator's view, with its id and date. The source is private and the posts are paid
            content, so this page describes the system only.
          </p>
        </ProjectHero>
      </div>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="From post to evidence">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          From a post to a citable claim
        </h2>
        <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
          Six stops, each shown as the file it produces (simplified samples, not real records). Most of them are
          checks rather than transformations, because an assistant answering from this graph is only as
          trustworthy as the weakest link between a sentence and the node it became.
        </p>
        <ScrollSteps :steps="steps" hint="Keep scrolling: each step writes out what it produces"/>
      </section>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="The supply-chain graph">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          The supply chain underneath
        </h2>
        <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
          A second graph maps the semiconductor industry: who supplies whom, who competes, which technologies
          each company depends on, and which chokepoints a single firm controls. It was built for
          relationship-based screening, such as listing every chokepoint held by exactly one company, and a daily
          scheduled agent adds news as new nodes without ever editing what is already there.
        </p>
        <div v-reveal:stagger="{ each: 0.1, y: 24, clear: true }" class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div v-for="s in chainStats" :key="s.label" class="kgp-card rounded-lg bg-surface-sunken p-5 text-center">
            <div class="text-3xl font-bold text-accent-link"><CountUp :value="s.value"/></div>
            <div class="text-sm text-ink-muted mt-1">{{ s.label }}</div>
          </div>
        </div>
        <div v-reveal:wipe>
          <GraphJoin/>
        </div>
      </section>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="Choosing the extractor">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          Choosing the extraction model on evidence
        </h2>
        <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
          Before running the whole archive, I benchmarked extraction models against the validator. The chosen
          model found the most claims while keeping every one attributed and never putting a number in a claim
          that was not in its quote.
        </p>
        <div v-reveal:wipe>
          <ExtractorBars/>
        </div>
      </section>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="Read only by construction">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          Read only by construction
        </h2>
        <p v-reveal="{ y: 22 }" class="text-ink-muted leading-relaxed mb-6">
          The MCP server hands Cypher access to a model, so it cannot rely on the model behaving. Three
          independent layers each block a write on their own.
        </p>
        <div v-reveal:wipe class="mb-8">
          <ReadOnlyGuard/>
        </div>
        <div v-reveal:stagger="{ each: 0.12, y: 28, clear: true }" class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <article class="kgp-card rounded-lg bg-surface-sunken p-6">
            <span class="kgp-num">1</span>
            <h3 class="text-lg font-semibold mb-3">Keyword guard</h3>
            <p class="text-ink-2 leading-relaxed text-sm">
              Write clauses such as CREATE, MERGE, SET and DELETE are rejected before the query leaves the
              server, and procedures must be on an allowlist.
            </p>
          </article>
          <article class="kgp-card rounded-lg bg-surface-sunken p-6">
            <span class="kgp-num">2</span>
            <h3 class="text-lg font-semibold mb-3">Always rolled back</h3>
            <p class="text-ink-2 leading-relaxed text-sm">
              Every query runs inside an explicit transaction that is rolled back, so even a write that slipped
              past the guard never commits.
            </p>
          </article>
          <article class="kgp-card rounded-lg bg-surface-sunken p-6">
            <span class="kgp-num">3</span>
            <h3 class="text-lg font-semibold mb-3">Result check</h3>
            <p class="text-ink-2 leading-relaxed text-sm">
              Neo4j reports a query type with each result. Anything not marked as read is discarded and reported
              instead of returned.
            </p>
          </article>
        </div>
      </section>

      <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="What I built">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-8">
          What I built
        </h2>

        <div v-reveal:stagger="{ each: 0.14, y: 32, clear: true }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <article class="kgp-card rounded-lg bg-surface-sunken p-6">
            <h3 class="text-xl font-semibold mb-4">The graphs</h3>
            <ul v-reveal:stagger="{ each: 0.1, x: -16, y: 0 }" class="space-y-3 text-ink-2 leading-relaxed">
              <li>Designed the ontology for both graphs (creators, posts, claims, trades, companies, layers,
                technologies, chokepoints) and the join that lets a question cross from one to the other.
              </li>
              <li>Built the Python pipeline from vault notes to Neo4j: registry, mention linking with evidence,
                export checks and an idempotent load.
              </li>
              <li>Wrote the claim-extraction spec and the validator that enforces grounding and attribution, then
                benchmarked extraction models against it before running the full archive.
              </li>
            </ul>
          </article>

          <article class="kgp-card rounded-lg bg-surface-sunken p-6">
            <h3 class="text-xl font-semibold mb-4">The agent layer</h3>
            <ul v-reveal:stagger="{ each: 0.1, x: -16, y: 0 }" class="space-y-3 text-ink-2 leading-relaxed">
              <li>Built a remote MCP server in TypeScript on Cloudflare Workers with bearer-token auth and
                purpose-built tools for freshness, entity resolution, claims, stance history, price levels and
                supply-chain paths, plus a guarded Cypher tool.
              </li>
              <li>Wrote the answer rules the tools return with: cite every point with an id and a date, keep a
                creator's view apart from other people's text, and say when the newest evidence is old.
              </li>
              <li>Designed scheduled agent runs around the graph: a daily task that adds news to the supply-chain
                graph, and the query set a pre-market portfolio brief uses for its creator sections.
              </li>
            </ul>
          </article>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.kgp {
  overflow-x: clip;
}

.kgp-card {
  position: relative;
  transition: transform 0.3s ease, box-shadow 0.3s ease, background 0.3s ease;
}

.kgp-card:hover {
  transform: translateY(-4px);
  background: var(--surface);
  box-shadow: 0 18px 36px -18px rgba(124, 58, 237, 0.45);
}

.kgp-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 1.8rem;
  height: 1.8rem;
  border-radius: 999px;
  background: var(--accent-fill);
  color: var(--accent-text);
  font-weight: 800;
  font-size: 0.85rem;
  margin-bottom: 0.75rem;
  transition: transform 0.3s ease, background 0.3s ease, color 0.3s ease;
}

.kgp-card:hover .kgp-num {
  transform: rotate(-12deg) scale(1.1);
  background: #7c3aed;
  color: #fff;
}
</style>
