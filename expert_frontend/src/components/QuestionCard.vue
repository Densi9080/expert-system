<template>
  <div class="card">
    <p class="question">{{ question }}</p>
    <div class="buttons">
      <button class="yes" :disabled="disabled" @click="$emit('answer', 'yes')">Да</button>
      <button class="no" :disabled="disabled" @click="$emit('answer', 'no')">Нет / Не знаю</button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  question: { type: String, required: true },
  disabled: { type: Boolean, default: false },
});
defineEmits(["answer"]);
</script>

<style scoped>
.card { border: 1px solid #ddd; border-radius: 10px; padding: 24px; }
.question { font-size: 18px; margin-bottom: 16px; }
.buttons { display: flex; gap: 12px; }
button { padding: 10px 18px; border-radius: 6px; cursor: pointer; border: 1px solid #ccc; }
.yes { background: #16a34a; color: #fff; border-color: #16a34a; }
.no { background: #fff; }
button:disabled { opacity: 0.6; cursor: not-allowed; }
</style>