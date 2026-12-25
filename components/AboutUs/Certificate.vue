<template>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto py-6 text-ink">
    <!-- Main Content -->
    <div class="py-12">
      <h1 v-reveal:words="{ each: 0.06 }" class="text-5xl font-medium leading-tight mb-16 text-center">
        {{ copy.heading }}
      </h1>

      <div v-reveal:stagger="{ each: 0.14, y: 30 }" class="space-y-6 text-xl justify-center items-center px-5">
        <div class="flex items-center justify-between border-b pb-4">
          <div class="flex items-center space-x-6">
            <img alt="ARIT Logo" class="w-16 h-16 object-contain" src="/icons/arit.png">
            <div class="px-4">
              <div class="font-semibold">💻 &nbsp; System Design Analyst Certificate</div>
              <div class="text-ink-muted">ARIT Company Limited</div>
            </div>
          </div>
          <NuxtLink
              class="text-info hover:underline"
              target="_blank"
              to="https://tpqi-net.tpqi.go.th/cer/print/MTMwODU2"
          >
            {{ copy.view }}
          </NuxtLink>
        </div>
        <div class="flex items-center justify-between border-b pb-4">
          <div class="flex items-center space-x-4">
            <img alt="ICDL Logo" class="w-16 h-16 object-contain" src="/icons/ICDL.svg.png">
            <div class="px-4">
              <div class="font-semibold">📱 &nbsp; Application Essentials</div>
              <div class="text-ink-muted">ICDL</div>
            </div>
          </div>
          <NuxtLink
              class="text-info hover:underline"
              target="_blank"
              to="https://profile.icdlasia.org/fa3cc120-7a61-4b21-817c-af74b2f4a850"
          >
            {{ copy.view }}
          </NuxtLink>
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
const {tm} = useI18n()

/** the certificate names and the bodies that issued them are proper names */
const copy = tm({
  en: {heading: '📜\u00a0 Certificates & Awards \u00a0🏆', view: '🔗\u00a0 View Certificate'},
  th: {heading: '📜\u00a0 ใบรับรองและรางวัล \u00a0🏆', view: '🔗\u00a0 ดูใบรับรอง'}
})

// No additional logic needed for this component
</script>
