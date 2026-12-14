<template>
  <div class="history-page">
    <h1>История диагностики</h1>

    <p v-if="store.error" class="error">{{ store.error }}</p>

    <div class="layout">
      <!-- Список сессий -->
      <aside class="sessions">
        <h2>Сессии</h2>
        <p v-if="store.loading && store.sessions.length === 0">Загрузка...</p>
        <p v-else-if="store.sessions.length === 0">Пока нет ни одной сессии.</p>
        <ul v-else>
          <li
            v-for="s in store.sessions"
            :key="s.id"
            :class="{ active: s.id === store.selectedSessionId }"
            @click="selectSession(s.id)"
          >
            <div class="row">
              <span class="id">#{{ s.id }}</span>
              <span class="date">{{ formatDate(s.created_at) }}</span>
            </div>
            <div class="row">
              <span class="badge" :class="s.finished ? 'done' : 'open'">
                {{ s.finished ? "завершена" : "в процессе" }}
              </span>
              <span class="steps">{{ s.steps_count }} шагов</span>
            </div>
            <div v-if="s.final_diagnosis" class="diagnosis">
              {{ s.final_diagnosis }}
            </div>
          </li>
        </ul>
      </aside>

      <!-- Шаги выбранной сессии -->
      <section class="steps">
        <h2>
          Шаги
          <span v-if="store.selectedSessionId">сессии #{{ store.selectedSessionId }}</span>
        </h2>
        <p v-if="!store.selectedSessionId" class="hint">Выберите сессию слева.</p>
        <template v-else>
          <HistoryTree :steps="store.history" />
          <div v-if="store.historyMeta.pages > 1" class="pager">
            <button :disabled="store.historyMeta.page <= 1" @click="loadPage(store.historyMeta.page - 1)">←</button>
            <span>Стр. {{ store.historyMeta.page }} из {{ store.historyMeta.pages }}</span>
            <button :disabled="store.historyMeta.page >= store.historyMeta.pages" @click="loadPage(store.historyMeta.page + 1)">→</button>
          </div>
        </template>
      </section>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from "vue";
import { useDiagnosisStore } from "@/stores/diagnosis";
import HistoryTree from "@/components/HistoryTree.vue";

const store = useDiagnosisStore();

function formatDate(iso) {
  return new Date(iso).toLocaleString();
}

function selectSession(id) {
  store.loadHistory(id, 1, 50);
}

function loadPage(page) {
  store.loadHistory(store.selectedSessionId, page, 50);
}

onMounted(() => {
  store.loadSessions();
});
</script>

<style scoped>
.history-page { max-width: 1100px; margin: 40px auto; }
.layout { display: grid; grid-template-columns: 320px 1fr; gap: 24px; }
.sessions ul { list-style: none; padding: 0; margin: 0; }
.sessions li { border: 1px solid #ddd; border-radius: 8px; padding: 10px 12px; margin-bottom: 8px; cursor: pointer; }
.sessions li.active { border-color: #2563eb; background: #eff6ff; }
.row { display: flex; justify-content: space-between; gap: 8px; margin-bottom: 4px; font-size: 13px; }
.id { font-weight: 600; }
.date { color: #666; }
.badge { padding: 1px 6px; border-radius: 4px; font-size: 12px; }
.badge.done { background: #dcfce7; color: #166534; }
.badge.open { background: #fef9c3; color: #854d0e; }
.diagnosis { font-size: 12px; color: #444; margin-top: 6px; }
.hint { color: #666; }
.error { color: #c00; }
.pager { display: flex; gap: 12px; align-items: center; margin-top: 16px; }
button { padding: 6px 12px; border: 1px solid #ccc; border-radius: 6px; background: #fff; cursor: pointer; }
</style>