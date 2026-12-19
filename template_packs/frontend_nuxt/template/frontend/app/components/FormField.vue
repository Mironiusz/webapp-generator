<script setup lang="ts">
const props = defineProps<{ id: string; label: string; type: string; autocomplete: string; error?: string }>();
const value = defineModel<string>({ required: true });
const errorId = computed(() => `${props.id}-error`);
</script>

<template>
  <div class="flex flex-col gap-1">
    <label :for="id" class="text-sm font-medium text-gray-700">{{ label }}</label>
    <div class="flex gap-2">
      <input :id v-model="value" :type :autocomplete :aria-invalid="error ? true : undefined" :aria-describedby="error ? errorId : undefined" class="w-full rounded border border-gray-300 px-3 py-2" />
      <slot />
    </div>
    <p v-if="error" :id="errorId" class="text-sm text-red-600">{{ error }}</p>
  </div>
</template>
