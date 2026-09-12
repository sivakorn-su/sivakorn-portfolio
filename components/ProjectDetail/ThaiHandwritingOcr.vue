<script lang="ts" setup>
import SectionProgress from '~/components/SectionProgress.vue'
import JourneyPath from '~/components/JourneyPath.vue'
import LoraAnatomy from '~/components/ProjectDetail/LoraAnatomy.vue'
import HowItWasTrained from '~/components/ProjectDetail/HowItWasTrained.vue'
import PromptContract from '~/components/ProjectDetail/PromptContract.vue'

/**
 * Written from the model card and the published artifacts on the Hub rather
 * than from memory. The evaluation numbers live in HowItWasTrained.vue, beside
 * the gate that decided what they meant.
 */

const pipeline = [
  {
    icon: 'chat', tag: 'Input',
    title: 'A page of Thai handwriting',
    body: 'A photograph or scan of something written by hand — the case ordinary OCR is worst at, because there is no typeface to lean on.'
  },
  {
    icon: 'vector', tag: '1024px',
    title: 'Resized to the trained regime',
    body: 'One megapixel, the resolution the adapter was evaluated at. Feeding it something else is outside what the numbers cover.'
  },
  {
    icon: 'prompt', tag: 'Prompt',
    title: 'The exact prompt it was trained on',
    body: 'A simplified template with an empty anchor, not the richer one the base package builds. Substituting that prompt makes inference disagree with training.'
  },
  {
    icon: 'chip', tag: 'Qwen2.5-VL + LoRA',
    title: 'The adapter reads it',
    body: 'A rank-16 LoRA sitting on Typhoon OCR 7B, itself a Qwen2.5-VL-7B. Greedy decoding, 512 new tokens — no sampling, so the same page gives the same answer twice.'
  },
  {
    icon: 'braces', tag: 'Output',
    title: 'One JSON key, every time',
    body: 'The transcription comes back under natural_text. Across the whole test set it parsed as valid JSON on every sample, which is what makes it callable rather than merely accurate.'
  }
]

</script>

<template>
  <div class="py-12 lg:py-24 text-black">
    <SectionProgress/>

    <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto" data-flow-section="The model">
      <section v-reveal="{ y: 40 }" class="bg-white rounded-lg border border-gray-100 p-6 md:p-8 shadow-sm">
        <p class="text-sm font-semibold text-purple-600 mb-3">
          Qwen2.5-VL · Typhoon OCR 7B · PEFT / LoRA · Transformers
        </p>
        <h1 class="text-3xl md:text-4xl font-bold text-gray-900 mb-6">
          Thai Handwriting OCR — a LoRA on Typhoon OCR 7B
        </h1>
        <p class="text-gray-700 leading-relaxed mb-4">
          Printed Thai is a solved problem. Handwritten Thai is not: there is no typeface to fall back on, the
          characters stack above and below the line, and every writer is their own font. This is a LoRA adapter
          trained on top of Typhoon OCR 7B to read a page of Thai handwriting and return the transcription as
          JSON.
        </p>
        <p class="text-gray-600 text-sm leading-relaxed">
          An adapter rather than a model: the base weights stay where they are, and what ships is the small set
          of trained matrices that sit on top of them. Published on the Hub under Apache-2.0.
        </p>
      </section>
    </div>

    <section class="mt-14" data-flow-section="From page to JSON">
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
          From a page to a JSON key
        </h2>
        <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
          Five stops, and three of them are constraints rather than steps. A fine-tuned adapter only behaves
          the way its numbers say it does when it is asked the way it was trained.
        </p>
      </div>
      <div class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
        <JourneyPath :pace="56" :stops="pipeline" hint="Scroll, and follow the page"/>
      </div>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="What a LoRA is">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        What an adapter actually is
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        Fine-tuning a seven-billion-parameter model usually means owning a seven-billion-parameter model. A
        LoRA does not: it freezes everything and trains a small pair of matrices beside a chosen few weights.
        Here is where this one attaches, and how little of the model it is.
      </p>
      <LoraAnatomy/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="How it was made">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        How this was actually made
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        From the outside, training a model sounds like one step: you train it, the score goes up, you release
        it. It is not. Most of the work is deciding what to measure, agreeing beforehand what counts as good
        enough, and then refusing to release the thing when it misses — which is exactly what happened the
        first time round.
      </p>
      <HowItWasTrained/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="The prompt trap">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-3">
        The prompt is part of the model
      </h2>
      <p v-reveal="{ y: 22 }" class="text-gray-600 leading-relaxed mb-6">
        Typhoon's own package builds a rich prompt: it runs an anchor-text pass over the page and injects the
        real page dimensions. This adapter was not trained that way. Here are both calls, side by side.
      </p>
      <PromptContract/>
    </section>

    <section class="px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto mt-16" data-flow-section="What I built">
      <h2 v-reveal:words="{ each: 0.07 }" class="text-2xl md:text-3xl font-semibold mb-8">
        What I built
      </h2>

      <div v-reveal:stagger="{ each: 0.14, y: 32 }" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">The model work</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
            <li>Chose the base to build on, prepared the pages and their true text, and trained the adapter on
              two shared GPUs, saving often enough that an interrupted run resumes instead of restarting.
            </li>
            <li>Wrote down what counted as good enough before training, then held to it when the first attempt
              cut the error rate and still failed one of the four conditions.
            </li>
            <li>Formed a guess about why, changed the resolution, the mix of the data and the length of the run,
              and measured the next attempt against the previous one rather than against nothing.
            </li>
          </ul>
        </article>

        <article class="rounded-lg bg-gray-50 p-6">
          <h3 class="text-xl font-semibold mb-4">Making it usable by someone else</h3>
          <ul class="space-y-3 text-gray-700 leading-relaxed">
            <li>Fixed how the model is to be called — one megapixel, greedy, 512 tokens — and evaluated inside
              exactly that, so the published numbers describe a way of using it rather than a hope.
            </li>
            <li>Constrained the answer to a single JSON key and measured whether it parsed, not only whether it
              read correctly, because a program on the other end cannot recover from prose.
            </li>
            <li>Shipped the trained part alone, and wrote the dataset's train and test overlap into the
              description so nobody reads the score as a promise it cannot keep.
            </li>
          </ul>
        </article>
      </div>

      <p v-reveal="{ y: 20 }" class="text-sm text-gray-500 mt-8">
        Published on the Hub as
        <a class="text-purple-600 hover:underline"
           href="https://huggingface.co/sivakorn-su/typhoon-ocr-7b-thai-handwriting-lora-v1"
           rel="noopener noreferrer" target="_blank">sivakorn-su/typhoon-ocr-7b-thai-handwriting-lora-v1</a>.
        Base model Typhoon OCR 7B; trained on TH-HANDWRITTEN-CPE-OPH2025. Apache-2.0.
      </p>
    </section>
  </div>
</template>

