// stores/auth.js
import { defineStore } from "pinia";
import { ref, computed } from "vue";

export const useAuthStore = defineStore("auth", () => {
  const user = ref(null);
  const loading = ref(false);
  const error = ref("");

  const isAuthenticated = computed(() => !!user.value);

  function getCookie(name) {
  const match = document.cookie.match(new RegExp("(^|;\\s*)" + name + "=([^;]*)"));
  return match ? decodeURIComponent(match[2]) : null;
}

  async function fetchMe() {
    try {
      const res = await fetch("/api/me/", { credentials: "include" });
      if (!res.ok) {
        user.value = null;
        return false;
      }
      user.value = await res.json();
      return true;
    } catch {
      user.value = null;
      return false;
    }
  }

 async function login(username, password) {
  loading.value = true;
  error.value = "";
  try {
    const res = await fetch("/api/login/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken") || "",
      },
      credentials: "include",
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      error.value = data.error || "Неверный логин или пароль";
      return false;
    }
    await fetchMe();
    return true;
  } catch (e) {
    error.value = "Ошибка сети";
    return false;
  } finally {
    loading.value = false;
  }
}

  

async function register(username, password, password2) {
  loading.value = true;
  error.value = "";
  try {
    const res = await fetch("/api/register/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken") || "",
      },
      credentials: "include",
      body: JSON.stringify({ username, password, password2 }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      error.value = data.error || `Ошибка регистрации (${res.status})`;
      return false;
    }
    await fetchMe();
    return true;
  } catch {
    error.value = "Ошибка сети";
    return false;
  } finally {
    loading.value = false;
  }
}

  async function logout() {
    await fetch("/logout/", {
      method: "POST",
      credentials: "include",
    }).catch(() => {});
    user.value = null;
  }

  return { user, loading, error, isAuthenticated, fetchMe, login, register, logout };
});