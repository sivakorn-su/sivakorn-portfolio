<template>
  <div>
    <!-- fixed chrome lives outside #smooth-content: ScrollSmoother transforms
         that wrapper, and position:fixed inside a transformed ancestor anchors
         to the ancestor instead of the viewport -->
    <AppHeader/>

    <div id="smooth-wrapper">
      <!-- keyed on the language: a word reveal replaces its element's children
           with its own spans, so Vue has nothing left to patch when a heading's
           text changes underneath it. Rebuilding the subtree is what makes every
           translated string switch, animations included, rather than only the
           ones nothing has rewritten. -->
      <div id="smooth-content" :key="locale">
        <slot/>
        <!-- the page-end footer belongs in the scrolled content, unlike the
             header above, which is fixed and must stay outside -->
        <SiteFooter/>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
import {nextTick, onBeforeUnmount, onMounted, watch} from 'vue';
import AppHeader from "~/components/Layout/AppHeader.vue";
import SiteFooter from "~/components/Layout/SiteFooter.vue";
import gsap from 'gsap';
import {ScrollTrigger} from 'gsap/ScrollTrigger';
import {ScrollSmoother} from 'gsap/ScrollSmoother';

const {locale} = useI18n();

let smoother: ScrollSmoother | null = null;

const createSmoother = () => {
  // native scrolling is untouched on touch devices — smoothing a thumb-driven
  // scroll fights the platform rather than helping it
  smoother = ScrollSmoother.create({
    wrapper: '#smooth-wrapper',
    content: '#smooth-content',
    smooth: 1.1,
    effects: true,        // enables data-speed / data-lag parallax
    smoothTouch: 0,
    normalizeScroll: false,
    // by default anything focused off screen is scrolled to the centre. A section
    // with tabindex -1 is only ever focused by a link that has already scrolled
    // to it (see useJumpTo), so leave those where they are
    onFocusIn: (_self: ScrollSmoother, e: Event) => !(e.target as HTMLElement).matches?.('section[tabindex="-1"]')
  });
};

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger, ScrollSmoother);
  createSmoother();
});

// the content div is keyed on the language, so a switch replaces the very
// element the smoother was given. It has to be rebuilt against the new one.
watch(locale, async () => {
  smoother?.kill();
  smoother = null;
  await nextTick();
  createSmoother();
  ScrollTrigger.refresh();
});

onBeforeUnmount(() => {
  smoother?.kill();
  smoother = null;
});
</script>
