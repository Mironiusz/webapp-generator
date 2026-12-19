<script setup lang="ts">
import { loginSchema } from "~/schemas/auth";
import type { AccessToken } from "~/types/user";

definePageMeta({ layout: "public", middleware: "guest" });
useHead({ title: "Logowanie" });

const { $api } = useNuxtApp();
const route = useRoute();
const session = useSessionStore();
const values = reactive({ email: session.registeredEmail, password: "" });

const { fieldErrors, formError, isSubmitting, submit, clearFieldError } = useForm(loginSchema, async (credentials) => {
  session.clearNotice();
  const { access_token: token } = await $api<AccessToken>("/api/v1/auth/login", { method: "POST", body: credentials });
  session.start(token);
  await navigateTo(getRedirectPath(route.query.redirect));
});

const message = computed(() => formError.value ?? session.notice);
</script>

<template>
  <section class="flex flex-col gap-6">
    <h1 class="text-2xl font-semibold">Logowanie</h1>
    <p v-if="message" role="alert" class="rounded bg-gray-100 p-3 text-sm">{{ message }}</p>
    <form class="flex flex-col gap-4" novalidate @submit.prevent="submit(values)">
      <FormField id="email" v-model="values.email" label="Email" type="email" autocomplete="email" :error="fieldErrors.get('email')" @update:model-value="clearFieldError('email')" />
      <PasswordField id="password" v-model="values.password" label="Hasło" autocomplete="current-password" :error="fieldErrors.get('password')" @update:model-value="clearFieldError('password')" />
      <button type="submit" :disabled="isSubmitting" class="rounded bg-blue-600 px-4 py-2 font-medium text-white disabled:opacity-50">Zaloguj się</button>
    </form>
    <p class="text-sm">Nie masz konta? <NuxtLink to="/register" class="text-blue-600 underline">Zarejestruj się</NuxtLink></p>
  </section>
</template>
