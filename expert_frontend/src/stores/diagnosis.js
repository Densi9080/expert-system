// stores/diagnosis.js
import { defineStore } from "pinia";
import { ref } from "vue";
import { apiStart, apiFirstQuestion, apiSubmitAnswer, getSessionHistory, getSessions } from "@/api";

export const useDiagnosisStore = defineStore("diagnosis", () => {
  const sessionId = ref(null);
  const current = ref(null); // { type, qid?, question_text?, facts?, parent_step?, diagnoses? }
  const loading = ref(false);
  const error = ref("");
  const sessions = ref([]);              // <-- должно быть
  const selectedSessionId = ref(null);
  const history = ref([]);
  const historyMeta = ref({ page: 1, pages: 1, total: 0 });

  async function startNew() {
    loading.value = true;
    error.value = "";
    try {
      const { session_id } = await apiStart();
      sessionId.value = session_id;
      current.value = await apiFirstQuestion(session_id);
    } catch (e) {
      error.value = e.message || "Не удалось начать диагностику";
    } finally {
      loading.value = false;
    }
  }

  async function answer(value) {
    if (!current.value || current.value.type !== "question") return;
    loading.value = true;
    error.value = "";
    try {
      current.value = await apiSubmitAnswer(sessionId.value, {
        qid: current.value.qid,
        answer: value,
        facts: current.value.facts || [],
        parent_step: current.value.parent_step ?? null,
      });
    } catch (e) {
      error.value = e.message || "Ошибка при отправке ответа";
    } finally {
      loading.value = false;
    }
  }

  async function loadHistory(page = 1, size = 50) {
    if (!sessionId.value) return;
    loading.value = true;
    try {
      const data = await getSessionHistory(sessionId.value, { page, size });
      history.value = data.steps;
      historyMeta.value = { page: data.page, pages: data.pages, total: data.total };
    } catch (e) {
      error.value = e.message || "Не удалось загрузить историю";
    } finally {
      loading.value = false;
    }
  }
  async function loadSessions() {
    loading.value = true;
    error.value = "";
    try {
      const data = await getSessions();
      sessions.value = data.sessions;
    } catch (e) {
      error.value = e.message || "Не удалось загрузить сессии";
    } finally {
      loading.value = false;
    }
  }

  async function loadHistory(sessionIdToLoad, page = 1, size = 50) {
    if (!sessionIdToLoad) return;
    loading.value = true;
    try {
      const data = await getSessionHistory(sessionIdToLoad, { page, size });
      selectedSessionId.value = sessionIdToLoad;
      history.value = data.steps;
      historyMeta.value = { page: data.page, pages: data.pages, total: data.total };
    } catch (e) {
      error.value = e.message || "Не удалось загрузить историю";
    } finally {
      loading.value = false;
    }
  }

  function reset() {
    sessionId.value = null;
    current.value = null;
    history.value = [];
    historyMeta.value = { page: 1, pages: 1, total: 0 };
    error.value = "";
  }

  return {
    sessionId, current, loading, error,
    sessions, selectedSessionId, history, historyMeta,
    startNew, answer, loadSessions, loadHistory, reset,
  };
});