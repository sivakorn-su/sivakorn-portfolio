<script lang="ts" setup>
import {computed} from 'vue'
import SectionProgress from '~/components/SectionProgress.vue'
import ProjectHero from '~/components/ProjectDetail/ProjectHero.vue'
import ScrollSteps from '~/components/ProjectDetail/ScrollSteps.vue'
import ParallaxBlobs from '~/components/ProjectDetail/ParallaxBlobs.vue'
import GraphJoin from '~/components/ProjectDetail/GraphJoin.vue'
import ExtractorBars from '~/components/ProjectDetail/ExtractorBars.vue'
import ReadOnlyGuard from '~/components/ProjectDetail/ReadOnlyGuard.vue'
import CountUp from '~/components/ProjectDetail/CountUp.vue'
import ProjectStory from '~/components/ProjectDetail/ProjectStory.vue'
import NextSteps from '~/components/ProjectDetail/NextSteps.vue'
import type {ProjectStory as Story} from '~/types/projectStory'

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

const {tm} = useI18n()

const copy = tm({
  en: {
    title: 'An AI research assistant that shows its sources',
    lead: 'A research memory for an AI assistant. It keeps what investment writers said, links it to the companies behind it, and answers with the exact sentence and the date.',
    note: 'It holds opinions, not verified facts. The posts are paid content, so this page shows how the system works and never what they say.',
    stats: ['companies on the chip industry map', 'links between them', 'of 120 quotes checked backed up their claim', 'separate locks that keep it read only']
  },
  th: {
    title: 'ผู้ช่วยค้นคว้าการลงทุนที่บอกได้ว่าใครพูด',
    lead: 'ความจำด้านการลงทุนให้ผู้ช่วย AI เก็บว่านักเขียนสายลงทุนพูดอะไรไว้ โยงกับบริษัทที่เกี่ยวข้อง แล้วตอบพร้อมประโยคต้นฉบับและวันที่',
    note: 'ในนี้เป็นความเห็น ไม่ใช่ข้อเท็จจริงที่ตรวจแล้ว และโพสต์เป็นเนื้อหาที่ต้องจ่ายเงิน หน้านี้จึงเล่าแค่ว่าระบบทำงานยังไง ไม่เล่าว่าโพสต์พูดอะไร',
    stats: ['บริษัทบนแผนที่อุตสาหกรรมชิป', 'เส้นเชื่อมระหว่างบริษัท', 'จาก 120 ประโยคที่ตรวจ ตรงกับสิ่งที่บันทึกไว้', 'ชั้นล็อกที่กันไม่ให้ใครแก้ข้อมูล']
  }
})

const stats = computed(() => [195, 1167, 120, 3].map((value, i) => ({value, label: copy.value.stats[i]})))

const story = tm<Story>({
  en: {
    analogy: 'It is a librarian with a very good memory. Ask what someone said about a company, and they hand you the sentence, the date, and a map of who supplies whom.',
    problem: 'Useful opinions are scattered over more than a thousand posts on three platforms. An ordinary AI assistant can mix up who said what, or repeat an opinion as if it were a fact.',
    does: 'It breaks each post into small claims, ties every claim to the sentence it came from, and joins them to a map of the chip industry. An assistant can then search it and quote it.',
    now: 'It works, and assistants can query it. Posts are kept up to date, but the claims stop in mid-October 2026. Newer ones are waiting to be merged.',
    done: [
      {did: 'Turned posts into claims, each with the exact sentence it came from.', got: 'In an audit of 120 claims, every quote backed up its claim.', tech: 'Python · LLM extraction'},
      {did: 'Joined those claims to a map of the chip industry. The map began as a public one with 171 companies, and I extended it.', got: 'One question can go from an opinion to the suppliers behind that company.', tech: 'Neo4j Aura · Cypher'},
      {did: 'Put it all behind a server that AI assistants can read from but never write to.', got: 'It can be used at any hour without my computer being on, and nothing an assistant does can change the data.', tech: 'TypeScript · Cloudflare Workers · MCP'},
      {did: 'Wrote rules for how an answer must be given.', got: 'Each point comes with a source and a date, and an opinion stays labelled as an opinion.'}
    ],
    trials: [
      {
        kind: 'measured', verdict: 'used', chip: 'The third one',
        title: 'Which AI model should read the posts?',
        tried: 'Gave the same 40 posts to three models and checked every claim they came back with.',
        result: 'The cheap one found 67, but most were news the writer had passed on, told as if it were fact. The second was careful but found just 34. The third found 94, and never used a number that was not in the quote.',
        so: 'Chose the third, and only then ran it over the whole archive.',
        bars: {unit: 'Claims found, higher is better', rows: [
          {name: 'Cheap model', value: 67, shown: '67'},
          {name: 'First default', value: 34, shown: '34'},
          {name: 'Chosen model', value: 94, shown: '94', best: true}
        ]},
        basis: '40 posts. The rule that every claim must name its writer was added after the first two had run, so they are not scored on it here.'
      },
      {
        kind: 'measured', verdict: 'used', chip: 'Yes',
        title: 'Is it worth letting the model think longer?',
        tried: 'Ran the chosen model at three levels of effort.',
        result: 'Medium missed real claims. Extra-high found about 20% more than High, and took about 40% longer.',
        so: 'Kept High for the months already done, and used Extra-high for the rest.',
        bars: {unit: 'Claims found, higher is better', rows: [
          {name: 'Medium', value: 92, shown: '92'},
          {name: 'High', value: 94, shown: '94'},
          {name: 'Extra-high', value: 113, shown: '113', best: true}
        ]},
        basis: 'the same 40 posts. They took 254, 530 and 745 seconds.'
      },
      {
        kind: 'measured', verdict: 'open', chip: 'Only 57% so far',
        title: 'The quotes are right. Are they useful?',
        tried: 'Checked whether each claim helps to explain the company it is attached to.',
        result: 'Only 397 of 695 did, which is 57%. The rest were accurate but said little about that company.',
        so: 'Being accurate is not enough. The new target is 90% useful.',
        basis: 'an audit of 695 claims attached to a company, October 2026.'
      }
    ],
    takeaway: 'In the samples I checked, getting the quote right is solved. What is still open is picking out the sentences that matter.',
    deeper: {
      lead: 'This half follows one post through six steps, shows the chip industry map, the model comparison, and the locks that keep the data safe.',
      builtWith: 'Python · Neo4j Aura · Cypher · LLM extraction · TypeScript · Cloudflare Workers · MCP',
      terms: [
        {term: 'Knowledge graph', plain: 'Information stored as things and the links between them, like a map instead of a list.'},
        {term: 'Claim', plain: 'One thing a writer said, kept with the sentence it came from.'},
        {term: 'MCP server', plain: 'A standard plug that lets AI assistants use an outside source.'},
        {term: 'Validator', plain: 'An automatic check that refuses anything that breaks the rules.'},
        {term: 'Supply chain', plain: 'Who makes what for whom, from raw material to finished product.'},
        {term: 'Read only', plain: 'It can be looked at, but not changed.'}
      ]
    },
    nextLead: 'In the order I would do them.',
    next: [
      {title: 'Bring the claims up to date', why: 'the merged ones stop in mid-October 2026, and an assistant cannot quote what is not there yet.'},
      {title: 'Group claims into one view per company, with the reasons and what would prove it wrong', why: 'only 57% of single claims helped to explain a company. The target is 90%.'},
      {title: 'Have a person check the news layer before it joins the main graph', why: 'an AI linked the news to the companies and an AI marked the work. Until someone reviews it, it stays separate.'}
    ]
  },
  th: {
    analogy: 'เหมือนบรรณารักษ์ที่ความจำดีมาก ถามว่าใครเคยพูดอะไรถึงบริษัทหนึ่ง ก็หยิบประโยคนั้นมาให้ พร้อมวันที่ และแผนที่ว่าใครส่งของให้ใคร',
    problem: 'ความเห็นดีๆ กระจายอยู่ในโพสต์กว่าพันโพสต์บนสามแพลตฟอร์ม ผู้ช่วย AI ทั่วไปอาจจำสลับว่าใครพูด หรือเล่าความเห็นเหมือนเป็นข้อเท็จจริง',
    does: 'แตกแต่ละโพสต์เป็นข้อความสั้นๆ ทีละประเด็น ผูกทุกประเด็นไว้กับประโยคต้นฉบับ แล้วโยงเข้ากับแผนที่อุตสาหกรรมชิป ผู้ช่วย AI จึงค้นและยกมาอ้างได้',
    now: 'ใช้งานได้แล้ว ผู้ช่วย AI เข้ามาค้นได้ โพสต์อัปเดตอยู่ตลอด แต่ประเด็นที่แตกไว้หยุดอยู่ที่กลางเดือนตุลาคม 2569 ส่วนที่ใหม่กว่านั้นยังรอรวมเข้าไป',
    done: [
      {did: 'แตกโพสต์เป็นประเด็น แต่ละประเด็นมีประโยคต้นฉบับติดอยู่', got: 'สุ่มตรวจ 120 ประเด็น ประโยคที่ยกมาตรงกับประเด็นทุกอัน', tech: 'Python · LLM extraction'},
      {did: 'โยงประเด็นเข้ากับแผนที่อุตสาหกรรมชิป ตัวแผนที่เริ่มจากของสาธารณะที่มี 171 บริษัท แล้วผมต่อยอดเพิ่ม', got: 'ถามครั้งเดียวไล่จากความเห็นไปถึงคนที่ส่งของให้บริษัทนั้นได้', tech: 'Neo4j Aura · Cypher'},
      {did: 'วางทั้งหมดไว้หลังเซิร์ฟเวอร์ที่ผู้ช่วย AI อ่านได้ แต่เขียนไม่ได้', got: 'ใช้ได้ทุกเวลาโดยไม่ต้องเปิดคอมผมทิ้งไว้ และผู้ช่วย AI ทำอะไรก็เปลี่ยนข้อมูลไม่ได้', tech: 'TypeScript · Cloudflare Workers · MCP'},
      {did: 'เขียนกติกาว่าต้องตอบแบบไหน', got: 'ทุกข้อมีที่มาและวันที่ และความเห็นก็ยังถูกเรียกว่าความเห็น'}
    ],
    trials: [
      {
        kind: 'measured', verdict: 'used', chip: 'เลือกตัวที่สาม',
        title: 'ให้ AI ตัวไหนอ่านโพสต์ดี?',
        tried: 'เอา 40 โพสต์เดียวกันให้สามโมเดลอ่าน แล้วตรวจทุกประเด็นที่ได้กลับมา',
        result: 'ตัวราคาถูกเจอ 67 ประเด็น แต่ส่วนใหญ่เป็นข่าวที่นักเขียนเอามาเล่าต่อ แล้วมันเล่าเหมือนเป็นข้อเท็จจริง ตัวที่สองระวังดีแต่เจอแค่ 34 ตัวที่สามเจอ 94 และไม่เคยใช้ตัวเลขที่ไม่มีในประโยคต้นฉบับ',
        so: 'เลือกตัวที่สาม แล้วค่อยรันกับโพสต์ทั้งคลัง',
        bars: {unit: 'จำนวนประเด็นที่เจอ ยิ่งมากยิ่งดี', rows: [
          {name: 'โมเดลราคาถูก', value: 67, shown: '67'},
          {name: 'ตัวตั้งต้นตัวแรก', value: 34, shown: '34'},
          {name: 'ตัวที่เลือก', value: 94, shown: '94', best: true}
        ]},
        basis: '40 โพสต์ กติกาที่ว่าทุกประเด็นต้องระบุคนพูดเพิ่มมาหลังจากสองตัวแรกรันไปแล้ว ตรงนี้จึงไม่เอาข้อนั้นมาให้คะแนน'
      },
      {
        kind: 'measured', verdict: 'used', chip: 'คุ้ม',
        title: 'ให้โมเดลคิดนานขึ้น คุ้มไหม?',
        tried: 'รันโมเดลที่เลือกด้วยความพยายามสามระดับ',
        result: 'Medium พลาดประเด็นจริงไปบ้าง ส่วน Extra-high เจอมากกว่า High ราว 20% แต่ใช้เวลานานขึ้นราว 40%',
        so: 'เดือนที่ทำไปแล้วใช้ High ต่อ ส่วนที่เหลือใช้ Extra-high',
        bars: {unit: 'จำนวนประเด็นที่เจอ ยิ่งมากยิ่งดี', rows: [
          {name: 'Medium', value: 92, shown: '92'},
          {name: 'High', value: 94, shown: '94'},
          {name: 'Extra-high', value: 113, shown: '113', best: true}
        ]},
        basis: '40 โพสต์ชุดเดิม ใช้เวลา 254, 530 และ 745 วินาที'
      },
      {
        kind: 'measured', verdict: 'open', chip: 'ตอนนี้แค่ 57%',
        title: 'ยกมาถูกแล้ว แต่มีประโยชน์ไหม?',
        tried: 'ตรวจว่าแต่ละประเด็นช่วยอธิบายบริษัทที่มันผูกอยู่หรือเปล่า',
        result: 'ช่วยได้แค่ 397 จาก 695 คือ 57% ที่เหลือถูกต้อง แต่แทบไม่ได้บอกอะไรเกี่ยวกับบริษัทนั้น',
        so: 'แค่ถูกยังไม่พอ เป้าใหม่คือต้องมีประโยชน์ 90%',
        basis: 'การตรวจ 695 ประเด็นที่ผูกกับบริษัท เมื่อตุลาคม 2569'
      }
    ],
    takeaway: 'จากตัวอย่างที่ตรวจ เรื่องยกประโยคมาให้ถูกแก้ได้แล้ว ที่ยังไม่จบคือเลือกประโยคที่สำคัญจริงๆ ออกมา',
    deeper: {
      lead: 'ครึ่งนี้ตามโพสต์หนึ่งโพสต์ผ่านหกขั้น โชว์แผนที่อุตสาหกรรมชิป ผลเทียบโมเดล และตัวล็อกที่กันข้อมูลไว้ (ส่วนนี้เป็นภาษาอังกฤษ)',
      builtWith: 'Python · Neo4j Aura · Cypher · LLM extraction · TypeScript · Cloudflare Workers · MCP',
      terms: [
        {term: 'Knowledge graph', plain: 'การเก็บข้อมูลเป็นสิ่งต่างๆ กับเส้นที่โยงถึงกัน เหมือนแผนที่ ไม่ใช่รายการยาวๆ'},
        {term: 'Claim', plain: 'หนึ่งประเด็นที่นักเขียนพูด เก็บไว้คู่กับประโยคต้นฉบับ'},
        {term: 'MCP server', plain: 'ปลั๊กมาตรฐานที่ให้ผู้ช่วย AI ต่อไปใช้แหล่งข้อมูลข้างนอกได้'},
        {term: 'Validator', plain: 'ตัวตรวจอัตโนมัติที่ไม่ยอมรับอะไรที่ผิดกติกา'},
        {term: 'Supply chain', plain: 'ใครทำอะไรให้ใคร ตั้งแต่วัตถุดิบจนเป็นสินค้า'},
        {term: 'Read only', plain: 'ดูได้ แต่แก้ไม่ได้'}
      ]
    },
    nextLead: 'เรียงตามลำดับที่จะทำ',
    next: [
      {title: 'รวมประเด็นใหม่ๆ เข้าไปให้ทันปัจจุบัน', why: 'ที่รวมแล้วหยุดอยู่กลางเดือนตุลาคม 2569 ผู้ช่วย AI อ้างสิ่งที่ยังไม่อยู่ในนั้นไม่ได้'},
      {title: 'รวมประเด็นเป็นมุมมองเดียวต่อบริษัท พร้อมเหตุผลและสิ่งที่จะพิสูจน์ว่าผิด', why: 'ประเด็นเดี่ยวๆ ช่วยอธิบายบริษัทได้แค่ 57% เป้าคือ 90%'},
      {title: 'ให้คนตรวจชั้นข่าวก่อนรวมเข้ากราฟหลัก', why: 'AI เป็นคนโยงข่าวกับบริษัท และ AI เป็นคนให้คะแนนงานนั้นเอง จนกว่าจะมีคนตรวจ ชั้นนี้ต้องแยกไว้ก่อน'}
    ]
  }
})

const chainStats = [
  {value: 12, label: 'supply-chain layers'},
  {value: 10, label: 'chokepoints'},
  {value: 18, label: 'technologies'},
  {value: 16, label: 'countries'}
]

const blobs = [
  {top: '4%', left: '-12%', size: 420, color: '#c4b5fd', speed: 0.5},
  {top: '28%', left: '70%', size: 380, color: '#99f6e4', speed: -0.4},
  {top: '55%', left: '-8%', size: 360, color: '#fde68a', speed: 0.35},
  {top: '78%', left: '65%', size: 420, color: '#ddd6fe', speed: -0.3}
]
</script>

<template>
  <div class="kgp relative pt-24 pb-12 lg:pb-24 text-ink">
    <ParallaxBlobs :blobs="blobs"/>
    <SectionProgress/>

    <div class="relative z-10">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <ProjectHero :stats="stats" :title="copy.title" variant="graph">
          <p class="text-sm font-semibold text-ink-dim mb-3">Investment Research Knowledge Graph + MCP Server</p>
          <p class="text-lg text-ink-2 leading-relaxed mb-4">{{ copy.lead }}</p>
          <p class="text-ink-muted text-sm leading-relaxed">{{ copy.note }}</p>
        </ProjectHero>

        <ProjectStory :story="story"/>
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
          each company depends on, and which chokepoints a single firm controls. It started from a public graph of
          171 companies and 869 relationships, and has since grown to 195 and 1,167. It is used for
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

      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <NextSteps :lead="story.nextLead" :steps="story.next"/>
      </div>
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
