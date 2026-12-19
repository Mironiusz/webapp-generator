<script setup lang="ts">
import { registerSchema } from "~/schemas/auth";

definePageMeta({ layout: "public", middleware: "guest" });
useHead({ title: "Rejestracja" });

const { $api } = useNuxtApp();
const session = useSessionStore();
const values = reactive({ email: "", username: "", password: "" });

const { fieldErrors, formError, isSubmitting, submit, clearFieldError } = useForm(registerSchema, async (newUser) => {
  await $api("/api/v1/auth/register", { method: "POST", body: newUser });
  session.finishRegistration(newUser.email);
  await navigateTo("/login");
});
</script>

<template>
  <section class="flex flex-col gap-6">
    <h1 class="text-2xl font-semibold">Rejestracja</h1>
    <p v-if="formError" role="alert" class="rounded bg-gray-100 p-3 text-sm">{{ formError }}</p>
    <form class="flex flex-col gap-4" novalidate @submit.prevent="submit(values)">
      <FormField id="email" v-model="values.email" label="Email" type="email" autocomplete="email" :error="fieldErrors.get('email')" @update:model-value="clearFieldError('email')" />
      <FormField
        id="username"
        v-model="values.username"
        label="Nazwa użytkownika (opcjonalnie)"
        type="text"
        autocomplete="username"
        :error="fieldErrors.get('username')"
        @update:model-value="clearFieldError('username')"
      />
      <PasswordField id="password" v-model="values.password" label="Hasło" autocomplete="new-password" :error="fieldErrors.get('password')" @update:model-value="clearFieldError('password')" />
      <button type="submit" :disabled="isSubmitting" class="rounded bg-blue-600 px-4 py-2 font-medium text-white disabled:opacity-50">Zarejestruj się</button>
    </form>
    <p class="text-sm">Masz już konto? <NuxtLink to="/login" class="text-blue-600 underline">Zaloguj się</NuxtLink></p>
  </section>
</template>
