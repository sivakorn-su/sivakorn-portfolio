<template>
  <footer class="fixed bottom-0 right-0 my-10 mx-6 sm:mx-10 z-50">
    <UPopover :popper="{ placement: 'left-start' }" class="justify-end items-end">
      <UButton
          :aria-label="$t('a11y.openChat')"
          color="primary"
          icon="i-heroicons-chat-bubble-left-right"
          size="xl"
          square
          variant="solid"
      />
      <template #panel>
        <div class="p-4">
          <ClientOnly>
            <chat-component></chat-component>
          </ClientOnly>
        </div>
      </template>
    </UPopover>
  </footer>
</template>
<script lang="ts" setup>
</script>
