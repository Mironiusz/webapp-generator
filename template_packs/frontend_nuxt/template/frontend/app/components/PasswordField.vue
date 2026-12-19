<script setup lang="ts">
defineProps<{ id: string; label: string; autocomplete: string; error?: string }>();
const value = defineModel<string>({ required: true });
const isVisible = ref(false);
</script>

<template>
  <FormField :id v-model="value" :label :type="isVisible ? 'text' : 'password'" :autocomplete :error>
    <button type="button" class="rounded border border-gray-300 px-3 text-sm" @click="isVisible = !isVisible">{{ isVisible ? "Ukryj" : "Pokaż" }}</button>
  </FormField>
</template>
