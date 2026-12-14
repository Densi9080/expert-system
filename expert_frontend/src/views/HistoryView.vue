<template>
  <div class="history-page">
    <h1>История диагностики</h1>

    <p v-if="store.error" class="error">{{ store.error }}</p>

    <div v-if="!store.sessionId" class="hint">
      Нет активной сессии. <router-link to="/diagnose">Начать диагностику</router-link>
    </div>

    <template v-else>
      <div class="meta">
        Сессия #{{ store.sessionId }} · шагов: {{ store.historyMeta.total }}
      </div>
      <HistoryTree :steps="store.history" />

      <div v-if="store.historyMeta.pages > 1" class="pager">
        <button :disabled="store.historyMeta.page <= 1" @click="load(store.historyMeta.page - 1)">←</button>
        <span>Стр. {{ store.historyMeta.page }} из {{ store.historyMeta.pages }}</span>
        <button :disabled="store.historyMeta.page >= store.historyMeta.pages" @click="load(store.historyMeta.page + 1)">→</button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { onMounted } from "vue";
import { useDiagnosisStore } from "@/stores/diagnosis";
import HistoryTree from "@/components/HistoryTree.vue";

const store = useDiagnosisStore();

function load(page) {
  store.loadHistory(page, 50);
}

onMounted(() => {
  if (store.sessionId) load(1);
});
</script>

<style scoped>
.history-page { max-width: 820px; margin: 40px auto; }
.error { color: #c00; }
.hint { color: #666; }
.meta { color: #555; margin-bottom: 12px; }
.pager { display: flex; gap: 12px; align-items: center; margin-top: 16px; }
button { padding: 6px 12px; border: 1px solid #ccc; border-radius: 6px; background: #fff; cursor: pointer; }
</style>