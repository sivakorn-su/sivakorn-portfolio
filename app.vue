<script setup>
import { Analytics } from '@vercel/analytics/nuxt';

const head = useLocaleHead()
</script>
<template>
  <Html :dir="head.htmlAttrs?.dir" :lang="head.htmlAttrs?.lang">
    <Head>
      <template v-for="link in head.link" :key="link.id">
        <Link :href="link.href" :hreflang="link.hreflang" :rel="link.rel"/>
      </template>
      <template v-for="meta in head.meta" :key="meta.id">
        <Meta :content="meta.content" :property="meta.property"/>
      </template>
    </Head>
    <Body>
      <NuxtLoadingIndicator/>
      <NuxtLayout>
        <NuxtPage/>
      </NuxtLayout>
      <Analytics/>
    </Body>
  </Html>
</template>
