<template>
  <nav class="fixed top-0 left-0 right-0 bg-raised border-b border-edge z-50">
    <div class="max-w-4xl mx-auto px-4">
      <div class="flex items-center justify-between gap-2 h-16">
        <!-- Logo -->
        <NuxtLink :to="localePath('/')" class="flex items-center shrink-0">
          <span class="text-content font-bold py-2 text-sm sm:text-base whitespace-nowrap">
            <span aria-hidden="true">🧑‍💻</span>
            <span class="hidden sm:inline">&nbsp;{{ $t('nav.brand') }}</span>
          </span>
        </NuxtLink>

        <!-- Navigation Links -->
        <div class="flex items-center gap-3 sm:gap-6">
          <NuxtLink
              v-for="item in navItems"
              :key="item.path"
              :class="isCurrent(item.path) ? 'text-accent' : 'text-content-muted hover:text-accent'"
              :to="localePath(item.path)"
              class="text-xs sm:text-sm transition-colors whitespace-nowrap"
          >
            {{ $t(item.labelKey) }}
          </NuxtLink>

          <div class="flex items-center gap-2 shrink-0">
            <LayoutLanguageSwitcher/>
            <LayoutThemeToggle/>
          </div>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import {useRoute} from 'vue-router';

const route = useRoute();
const localePath = useLocalePath();

const navItems = [
  {labelKey: 'nav.home', path: '/'},
  {labelKey: 'nav.about', path: '/about-my-self'},
  {labelKey: 'nav.projects', path: '/projects'}
];

// Compare against the localised path so the active link survives a locale switch.
const isCurrent = (path) => route.path === localePath(path);
</script>
