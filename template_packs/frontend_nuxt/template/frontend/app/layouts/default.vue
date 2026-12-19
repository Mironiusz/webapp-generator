<script setup lang="ts">
import type { User } from "~/types/user";

const { $api } = useNuxtApp();
const session = useSessionStore();
const { data: user, error, pending, refresh } = await useAsyncData("user", () => $api<User>("/api/v1/auth/me"), { lazy: true });

watch(
  user,
  (value) => {
    if (value) session.setUser(value);
  },
  { immediate: true },
);

/**
 * Kończy sesję bez pytania backendu, bo kontrakt nie ma endpointu wylogowania.
 * Działa także w trakcie ładowania i po błędzie, bo pasek jest zawsze widoczny.
 */
async function logOut() {
  session.end();
  await navigateTo("/login");
}
</script>

<template>
  <div class="min-h-screen bg-gray-50">
    <header class="flex items-center justify-between border-b border-gray-200 bg-white px-6 py-3">
      <span class="font-semibold">Aplikacja</span>
      <button type="button" class="rounded border border-gray-300 px-3 py-1 text-sm" @click="logOut">Wyloguj się</button>
    </header>
    <main class="mx-auto max-w-3xl p-6">
      <div v-if="error && !pending" class="flex flex-col items-start gap-3">
        <p role="alert">{{ getApiErrorMessage(error) }}</p>
        <button type="button" class="rounded border border-gray-300 px-3 py-1 text-sm" @click="refresh()">Spróbuj ponownie</button>
      </div>
      <slot v-else-if="session.user" />
      <p v-else>Ładowanie...</p>
    </main>
  </div>
</template>
