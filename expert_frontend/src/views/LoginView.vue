<template>
  <div class="auth-page">
    <h1>Вход</h1>
    <form @submit.prevent="onSubmit">
      <label>
        Логин
        <input v-model="username" autocomplete="username" required />
      </label>
      <label>
        Пароль
        <input v-model="password" type="password" autocomplete="current-password" required />
      </label>
      <p v-if="auth.error" class="error">{{ auth.error }}</p>
      <button :disabled="auth.loading" type="submit">
        {{ auth.loading ? "Входим..." : "Войти" }}
      </button>
    </form>
    <p>Нет аккаунта? <router-link to="/register">Зарегистрироваться</router-link></p>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();
const route = useRoute();

const username = ref("");
const password = ref("");

async function onSubmit() {
  const ok = await auth.login(username.value, password.value);
  if (ok) {
    router.push(route.query.next || "/");
  }
}
</script>

<style scoped>
.auth-page { max-width: 360px; margin: 60px auto; display: flex; flex-direction: column; gap: 12px; }
label { display: flex; flex-direction: column; gap: 4px; }
.error { color: #c00; }
</style>