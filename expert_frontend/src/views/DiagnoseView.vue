<template>
  <div class="diagnose">
    <h1>Диагностика</h1>

    <p v-if="store.error" class="error">{{ store.error }}</p>

    <div v-if="store.loading && !store.current" class="hint">Загрузка...</div>

    <template v-if="store.current">
      <QuestionCard
        v-if="store.current.type === 'question'"
        :question="store.current.question_text"
        :disabled="store.loading"
        @answer="store.answer"
      />

      <div v-else-if="store.current.type === 'result'" class="result">
        <h2>Результат</h2>
        <ul>
          <li v-for="d in store.current.diagnoses" :key="d">{{ d }}</li>
        </ul>
        <div class="actions">
          <button @click="restart">Начать заново</button>
          <router-link to="/history">Посмотреть историю</router-link>
        </div>
      </div>
    </template>

    <button v-else-if="!store.loading" @click="start">Начать диагностику</button>
  </div>
</template>

<script setup>
import { onMounted } from "vue";
import { useDiagnosisStore } from "@/stores/diagnosis";
import QuestionCard from "@/components/QuestionCard.vue";

const store = useDiagnosisStore();

function start() {
  store.reset();
  store.startNew();
}

function restart() {
  start();
}

onMounted(() => {
  if (!store.sessionId) start();
});
</script>

<style scoped>
.diagnose { max-width: 720px; margin: 40px auto; display: flex; flex-direction: column; gap: 16px; }
.error { color: #c00; }
.hint { color: #666; }
.result ul { padding-left: 20px; }
.actions { display: flex; gap: 12px; margin-top: 16px; }
button, a { padding: 10px 16px; border-radius: 6px; border: 1px solid #ccc; background: #fff; cursor: pointer; text-decoration: none; color: #222; }
</style>