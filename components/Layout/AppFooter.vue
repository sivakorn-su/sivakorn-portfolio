<template>
  <footer class="fixed bottom-0 right-0 my-10 mx-10 bg-surface z-50">
    <UPopover :popper="{ placement: 'left-start' }" class="justify-end items-end">
      <UButton
          icon="i-heroicons-chat-bubble-left-right"
          size="xl"
          color="blue"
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
/**
 * The floating chat button. Switched off: nothing mounts this.
 *
 * ChatComponent calls Gemini from the browser, which means handing the API key
 * to every visitor. Before mounting this in layouts/default.vue again, move that
 * call into a server route and keep the key out of `runtimeConfig.public`.
 */
</script>
