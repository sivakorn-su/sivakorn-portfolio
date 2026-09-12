<template>
  <div class="py-12 lg:py-24 text-black">
    <SectionProgress/>

    <div data-flow-section="The platform" class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
      <section v-reveal="{ y: 40 }" class="bg-white rounded-lg border border-gray-100 p-6 md:p-8 shadow-sm">
        <p class="text-sm font-semibold text-purple-600 mb-3">FastAPI · Svelte · LightRAG · Qdrant · LiteLLM · vLLM ·
          LMCache</p>
        <h1 class="text-3xl md:text-4xl font-bold text-gray-900 mb-6">
          AI Chatbot Platform
        </h1>
        <p class="text-gray-700 leading-relaxed">
          A chatbot platform built for concurrent business use: answers grounded in a private knowledge base,
          image generation, credit-based usage, and agentic function calling. A Svelte front end sits on a
          FastAPI backend, with a separate gateway layer deciding which model serves each request.
        </p>
      </section>
    </div>

    <section data-flow-section="How an answer gets grounded" class="mt-14">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        How an answer gets grounded
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        A model on its own answers from whatever it absorbed in training. Everything below exists to put the
        company's own documents in front of it instead. Twelve stops, in two halves: the first runs long before
        anyone asks, the second while someone watches a cursor blink. Keep scrolling and they travel past
        sideways, one at a time, from the moment a question is typed to the moment the answer comes back.
      </p>
      </div>
      <SystemFlow/>
    </section>

    <section data-flow-section="Text into numbers"
             class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        What "turning text into numbers" means
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        Two of the stops above hand text to a model and get back a list of numbers. That step carries the whole
        idea, so it is worth watching happen once.
      </p>
      <TokenStream/>
    </section>

    <section data-flow-section="One question, end to end"
             class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        One question, end to end
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        The map above is the system. This is one question moving through it — six stops, spread far enough
        apart that the distance between them reads as distance. Follow it down, then see what actually came
        back when it arrived: how close each passage scored, and which of them the answer leaned on.
      </p>
      <QuestionPath/>
      <QueryJourney/>
    </section>

    <section data-flow-section="The gateway and the cache"
             class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        The gateway, and why self-hosting pays off
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        Serving every request from one hosted model is neither the cheapest nor the most private option.
        A gateway in front of the model pool makes that a routing decision. Running part of the pool in-house
        buys something a hosted endpoint cannot: with LMCache behind vLLM, a passage already processed stays
        a cache hit even when retrieval brings it back in a different position.
      </p>
      <ModelRouting/>
    </section>

    <section data-flow-section="What I built"
             class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-8">
        What I built
      </h2>

      <div v-reveal:stagger="{ each: 0.14, y: 32 }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">The platform</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
            <li>Designed the chatbot platform to hold up under high concurrent usage.</li>
            <li>Added image generation and a credit-based usage system covering every paid action.</li>
            <li>Built agentic behaviour on function calling, so the assistant can act rather than only answer.</li>
          </ul>
        </article>

        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">The retrieval layer</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
            <li>Built the integration layer between the chatbot and its knowledge base on LightRAG: ingestion,
              entity and relationship extraction, retrieval at query time, and prompt augmentation before
              the request reaches the model.
            </li>
            <li>Improved answer quality by assessing correctness and feeding the gaps back into the
              knowledge base, rather than only tuning prompts.
            </li>
            <li>Put a LiteLLM gateway in front of the model pool so hosted and self-hosted models could serve
              different traffic without changes upstream, and paired vLLM with LMCache so a passage already
              processed is reused wherever retrieval puts it next, rather than only when the prompt happens
              to start the same way.
            </li>
          </ul>
        </article>
      </div>
    </section>
  </div>
</template>

<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import SystemFlow from '~/components/ProjectDetail/SystemFlow.vue'
import TokenStream from '~/components/ProjectDetail/TokenStream.vue'
import QuestionPath from '~/components/ProjectDetail/QuestionPath.vue'
import QueryJourney from '~/components/ProjectDetail/QueryJourney.vue'
import ModelRouting from '~/components/ProjectDetail/ModelRouting.vue'
</script>
