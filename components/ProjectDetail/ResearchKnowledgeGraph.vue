<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import JourneyPath from '~/components/JourneyPath.vue'

/**
 * Written from the hyper-shark-kg, hyper-shark-mcp and chip-kg repositories
 * (READMEs, the claim-extraction eval and src/neo4j.ts). The repositories are
 * private and the source posts are paid content, so this page describes the
 * system only: no post text, no creator names.
 */

const pipeline = [
  {
    icon: 'braces', tag: 'Source of truth',
    title: 'Posts captured as notes',
    body: 'Creator posts from Ko-fi, X and Telegram live as notes in an Obsidian vault. The graph is never edited by hand: it is always rebuilt from the notes, a curated registry and the extraction output.'
  },
  {
    icon: 'search', tag: 'Registry',
    title: 'One id per company or asset',
    body: 'Equities, crypto, ETFs and indexes each get a stable prefixed id, with ticker variants and English and Thai names as aliases. A validator must exit clean, with zero alias collisions, before anything is loaded.'
  },
  {
    icon: 'vector', tag: 'Mentions',
    title: 'Every link keeps its evidence',
    body: 'Each post is linked to the entities it names, by cashtag, title list, alias or bare ticker. Every mention records how it was found, a confidence and the sentence that names the entity, so an answer can quote it.'
  },
  {
    icon: 'prompt', tag: 'LLM extraction',
    title: 'Claims tied to an exact quote',
    body: 'An extraction agent works to a written spec and turns posts into claims: thesis, catalyst, risk, valuation, price level, trade intent. Each claim carries the quote it came from; the validator rejects claims that are not grounded or not attributed to the creator.'
  },
  {
    icon: 'chip', tag: 'Neo4j Aura',
    title: 'Joined to the chip supply chain',
    body: 'Export fails on duplicate ids or dangling edges, then the load MERGEs into Neo4j Aura with a Thai full-text index. Companies keep their supply-chain ids, so one query can go from a post to the suppliers behind it.'
  },
  {
    icon: 'rocket', tag: 'MCP',
    title: 'Served read only to any assistant',
    body: 'A remote MCP server on Cloudflare Workers lets ChatGPT, Claude or Codex query the graph without a laptop running, and a daily portfolio brief cites claim ids and dates instead of paraphrasing.'
  }
]

const supplyChain = [
  {value: '172', label: 'companies'},
  {value: '10', label: 'supply-chain layers'},
  {value: '10', label: 'chokepoints'},
  {value: '937', label: 'relationships'}
]

const modelRows = [
  {model: 'Claude Haiku', claims: '67', attributed: '10 / 67', numbers: '4', validate: '57 errors'},
  {model: 'Codex, first default', claims: '34', attributed: '34 / 34', numbers: '1', validate: 'passed'},
  {model: 'Codex, gpt-6.1-sol (chosen)', claims: '94', attributed: '94 / 94', numbers: '0', validate: 'passed'}
]
</script>

<template>
  <div class="py-12 lg:py-24 text-black">
    <SectionProgress/>

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto" data-flow-section="The system">
      <section v-reveal="{ y: 40 }" class="bg-white rounded-lg border border-gray-100 p-6 md:p-8 shadow-sm">
        <p class="text-sm font-semibold text-purple-600 mb-3">
          Python · Neo4j Aura · Cypher · LLM extraction · TypeScript · Cloudflare Workers · MCP
        </p>
        <h1 class="text-3xl md:text-4xl font-bold text-gray-900 mb-6">
          Investment Research Knowledge Graph + MCP Server
        </h1>
        <p class="text-gray-700 leading-relaxed mb-4">
          A knowledge graph that turns what investment creators write on Ko-fi, X and Telegram into evidence an
          AI assistant can cite, joined to a hand-built map of the semiconductor supply chain. Assistants reach
          it through a read-only MCP server, so a daily portfolio brief can say who said what, on which date, and
          where the supply chain ties two holdings together.
        </p>
        <p class="text-gray-600 text-sm leading-relaxed">
          The graph holds what creators said, not verified facts, and every answer is built to keep that line:
          a claim is cited as the creator's view, with its id and date. The source is private, and the posts
          themselves are paid content, so this page describes the system only.
        </p>
      </section>
    </div>

    <section class="mt-14" data-flow-section="From post to evidence">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          From a post to a citable claim
        </h2>
        <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
          Six stops. Most of them are checks rather than transformations, because an assistant that answers
          from this graph is only as trustworthy as the weakest link between a sentence and the node it became.
        </p>
      </div>
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <JourneyPath :pace="56" :stops="pipeline" hint="Scroll, and follow the post"/>
      </div>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="The supply-chain graph">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        The supply chain underneath
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        A second graph maps the semiconductor industry: who supplies whom, who competes, which technologies each
        company depends on, and which chokepoints a single firm controls. It was built for relationship-based
        screening, such as listing every chokepoint held by exactly one company, and a daily scheduled agent adds
        news as new nodes linked to the companies it touches, without ever editing what is already there.
      </p>
      <div v-reveal:stagger="{ each: 0.1, y: 24 }" class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div v-for="s in supplyChain" :key="s.label" class="rounded-lg bg-gray-50 p-5 text-center">
          <div class="text-3xl font-bold text-purple-600">{{ s.value }}</div>
          <div class="text-sm text-gray-600 mt-1">{{ s.label }}</div>
        </div>
      </div>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="Choosing the extractor">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        Choosing the extraction model on evidence
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        The same 40 posts, the same spec, the same validator. The cheaper model found more items, but most were
        relayed news stated as fact and few were attributed to the creator. The chosen model found the most
        claims while keeping every one attributed and never putting a number in a claim that was not in its quote.
      </p>
      <div v-reveal="{ y: 24 }" class="overflow-x-auto rounded-lg border border-gray-100">
        <table class="w-full text-sm text-left">
          <thead class="bg-gray-50 text-gray-700">
          <tr>
            <th class="px-4 py-3 font-semibold">Model</th>
            <th class="px-4 py-3 font-semibold">Claims</th>
            <th class="px-4 py-3 font-semibold">Attributed to creator</th>
            <th class="px-4 py-3 font-semibold">Numbers not in quote</th>
            <th class="px-4 py-3 font-semibold">Validator</th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="r in modelRows" :key="r.model" class="border-t border-gray-100">
            <td class="px-4 py-3 text-gray-900">{{ r.model }}</td>
            <td class="px-4 py-3 text-gray-700">{{ r.claims }}</td>
            <td class="px-4 py-3 text-gray-700">{{ r.attributed }}</td>
            <td class="px-4 py-3 text-gray-700">{{ r.numbers }}</td>
            <td class="px-4 py-3 text-gray-700">{{ r.validate }}</td>
          </tr>
          </tbody>
        </table>
      </div>
      <p class="text-gray-500 text-xs mt-3">
        A follow-up round compared reasoning effort on the same sample: medium missed real claims, extra-high
        added claims at a higher token cost, and high was kept.
      </p>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="Read only by construction">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        Read only by construction
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        The MCP server hands Cypher access to a model, so it cannot rely on the model behaving. Three independent
        layers each block a write on their own.
      </p>
      <div v-reveal:stagger="{ each: 0.12, y: 28 }" class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-lg font-semibold mb-3">1. Keyword guard</h3>
          <p class="text-gray-700 leading-relaxed text-sm">
            Write clauses such as CREATE, MERGE, SET and DELETE are rejected before the query leaves the server,
            and procedures must be on an allowlist.
          </p>
        </article>
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-lg font-semibold mb-3">2. Always rolled back</h3>
          <p class="text-gray-700 leading-relaxed text-sm">
            Every query runs inside an explicit transaction that is rolled back, so even a write that slipped
            past the guard never commits.
          </p>
        </article>
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-lg font-semibold mb-3">3. Result check</h3>
          <p class="text-gray-700 leading-relaxed text-sm">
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

      <div v-reveal:stagger="{ each: 0.14, y: 32 }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">The graphs</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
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

        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">The agent layer</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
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
</template>
