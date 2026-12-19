<script setup lang="ts">
import type { NuxtError } from "#app";

const props = defineProps<{ error: NuxtError }>();
const isNotFound = computed(() => props.error.status === 404);

useHead({ title: () => (isNotFound.value ? "Nie ma takiej strony" : null) });
</script>

<template>
  <main class="flex min-h-screen flex-col items-center justify-center gap-4 bg-gray-100 p-4 text-center">
    <template v-if="isNotFound">
      <h1 class="text-2xl font-semibold">Nie ma takiej strony.</h1>
      <NuxtLink to="/" class="text-blue-600 underline">Wróć na stronę główną</NuxtLink>
    </template>
    <p v-else role="alert">{{ UNEXPECTED_ERROR_MESSAGE }}</p>
  </main>
</template>
