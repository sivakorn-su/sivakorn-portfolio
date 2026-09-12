<template>
  <div>
    <!-- fixed chrome lives outside #smooth-content: ScrollSmoother transforms
         that wrapper, and position:fixed inside a transformed ancestor anchors
         to the ancestor instead of the viewport -->
    <AppHeader/>
    <AppFooter/>

    <div id="smooth-wrapper">
      <div id="smooth-content">
        <slot/>
        <!-- the page-end footer belongs in the scrolled content, unlike the
             floating chat button above, which is fixed and must stay outside -->
        <SiteFooter/>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
import {onBeforeUnmount, onMounted} from 'vue';
import AppHeader from "~/components/Layout/AppHeader.vue";
import AppFooter from "~/components/Layout/AppFooter.vue";
import SiteFooter from "~/components/Layout/SiteFooter.vue";
import gsap from 'gsap';
import {ScrollTrigger} from 'gsap/ScrollTrigger';
import {ScrollSmoother} from 'gsap/ScrollSmoother';

let smoother: ScrollSmoother | null = null;

onMounted(() => {
  gsap.registerPlugin(ScrollTrigger, ScrollSmoother);

  // native scrolling is untouched on touch devices — smoothing a thumb-driven
  // scroll fights the platform rather than helping it
  smoother = ScrollSmoother.create({
    wrapper: '#smooth-wrapper',
    content: '#smooth-content',
    smooth: 1.1,
    effects: true,        // enables data-speed / data-lag parallax
    smoothTouch: 0,
    normalizeScroll: false
  });
});

onBeforeUnmount(() => {
  smoother?.kill();
  smoother = null;
});
</script>
