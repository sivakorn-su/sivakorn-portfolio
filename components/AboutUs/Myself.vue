<template>
  <div class="justify-center items-center px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto text-content">
    <!-- Main Content -->
    <div class="py-16">
      <h1 class="text-4xl md:text-5xl font-medium leading-tight mb-12 text-center">
        {{ $t('myself.name') }}
      </h1>
      <h2 class="text-3xl md:text-3xl font-medium leading-tight mb-12 text-center">
        {{ $t('myself.nickname') }} &nbsp; <span aria-hidden="true">🎵</span>
      </h2>
      <div class="flex flex-col space-y-6 text-xl max-w-4xl px-5 text-center">
        <p class="text-center">
          <span aria-hidden="true">🖥️</span> &nbsp; {{ $t('myself.roleLine') }} &nbsp; <span aria-hidden="true">🇹🇭</span>
        </p>
        <p>{{ $t('myself.bio') }}</p>
        <p class="flex items-center gap-2">
          <span aria-hidden="true">🎓</span> &nbsp; {{ $t('myself.education') }}
        </p>
      </div>
    </div>
  </div>
</template>
<script lang="ts" setup>
</script>
