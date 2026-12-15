// src/api.js

const BASE_URL = import.meta.env.VITE_API_URL || "";

function getCookie(name) {
  const match = document.cookie.match(new RegExp("(^|;\\s*)" + name + "=([^;]*)"));
  return match ? decodeURIComponent(match[2]) : null;
}

async function request(path, options = {}) {
  const headers = new Headers(options.headers || {});

  // CSRF для POST/PUT/PATCH/DELETE
  const method = (options.method || "GET").toUpperCase();
  if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
    const token = getCookie("csrftoken");
    if (token) headers.set("X-CSRFToken", token);
  }

  // JSON по умолчанию, если тело — объект
  let body = options.body;
  if (body && typeof body === "object" && !(body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
    body = JSON.stringify(body);
  }

  const response = await fetch(`${BASE_URL}${path}`, {
    ...options,
    method,
    headers,
    body,
    credentials: "include", // важно: Django-сессия через куки
  });

  if (response.status === 401 || response.status === 403) {
    // Не авторизован / CSRF-ошибка. Можно выбросить специальную ошибку.
    const text = await response.text();
    const err = new Error(`Auth error ${response.status}: ${text}`);
    err.status = response.status;
    throw err;
  }

  if (!response.ok) {
    const text = await response.text();
    const err = new Error(`HTTP ${response.status}: ${text}`);
    err.status = response.status;
    throw err;
  }

  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    return response.json();
  }
  return response.text();
}

// ---------- Диагностика ----------

/** Создать новую сессию. Возвращает { session_id }. */
export function startSession() {
  return request("/start/", { method: "GET" });
}

/** API-версия: создать сессию (JSON). Возвращает { session_id }. */
export function apiStart() {
  return request("/api/start/", { method: "GET" });
}

/**
 * Получить первый вопрос (HTML-версия).
 * Возвращает HTML-фрагмент.
 */
export function getFirstQuestionHtml(sessionId) {
  return request(`/diagnose/${sessionId}/`, { method: "GET" });
}

/**
 * Отправить ответ (HTML-версия).
 * @param {number} sessionId
 * @param {{qid: string, answer: "yes"|"no", facts: string[], parent_step?: number|null}} payload
 */
export function submitAnswerHtml(sessionId, payload) {
  const form = new FormData();
  form.set("qid", payload.qid);
  form.set("answer", payload.answer);
  form.set("facts", JSON.stringify(payload.facts || []));
  form.set("parent_step", payload.parent_step ?? "");
  return request(`/diagnose/${sessionId}/`, {
    method: "POST",
    body: form,
  });
}

/**
 * API-версия: получить первый вопрос (JSON).
 * Возвращает { type: "question" | "result", qid?, question_text?, facts?, parent_step?, diagnoses? }
 */
export function apiFirstQuestion(sessionId) {
  return request(`/api/diagnose/${sessionId}/`, { method: "GET" });
}

/**
 * API-версия: отправить ответ (JSON).
 * @param {number} sessionId
 * @param {{qid: string, answer: "yes"|"no", facts: string[], parent_step?: number|null}} payload
 */
export function apiSubmitAnswer(sessionId, payload) {
  return request(`/api/diagnose/${sessionId}/`, {
    method: "POST",
    body: {
      qid: payload.qid,
      answer: payload.answer,
      facts: payload.facts || [],
      parent_step: payload.parent_step ?? null,
    },
  });
}

// ---------- История ----------

/**
 * Получить историю сессии (JSON).
 * @param {number} sessionId
 * @param {{page?: number, size?: number}} params
 */
export function getSessionHistory(sessionId, { page = 1, size = 50 } = {}) {
  const qs = new URLSearchParams({ page, size }).toString();
  return request(`/history/${sessionId}/json/?${qs}`, { method: "GET" });
}

export function getExplanation(sessionId) {
  return request(`/api/explain/${sessionId}/`, { method: "GET" });
}

// ---------- Авторизация ----------

/** Логин через Django-форму (если используете стандартный LoginView). */
export async function login(username, password) {
  const body = new URLSearchParams();
  body.set("username", username);
  body.set("password", password);
  const response = await fetch(`${BASE_URL}/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body,
    credentials: "include",
  });
  return response.ok;
}

/** Логаут через Django-форму. */
export async function logout() {
  const response = await fetch(`${BASE_URL}/logout/`, {
    method: "POST",
    headers: { "X-CSRFToken": getCookie("csrftoken") || "" },
    credentials: "include",
  });
  return response.ok;
}

/** Проверить, залогинен ли пользователь (можно добавить свой эндпоинт). */
export async function whoami() {
  return request("/api/me/", { method: "GET" });
}

export function getSessions() {
  return request("/api/sessions/", { method: "GET" });
}