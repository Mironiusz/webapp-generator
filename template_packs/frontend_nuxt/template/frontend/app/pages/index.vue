<script setup lang="ts">
definePageMeta({ middleware: "authenticated" });
useHead({ title: "Twoje konto" });

const session = useSessionStore();
</script>

<template>
  <section v-if="session.user" class="flex flex-col gap-4">
    <h1 class="text-2xl font-semibold">Twoje konto</h1>
    <p>Email: {{ session.user.email }}</p>
    <p v-if="session.user.username">Nazwa użytkownika: {{ session.user.username }}</p>
  </section>
</template>
