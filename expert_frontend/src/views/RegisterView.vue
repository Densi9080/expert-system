<template>
  <div class="auth-page">
    <h1>Регистрация</h1>
    <form @submit.prevent="onSubmit">
      <label>
        Логин
        <input v-model="username" autocomplete="username" required />
      </label>
      <label>
        Пароль
        <input v-model="password" type="password" autocomplete="new-password" required />
      </label>
      <label>
        Повторите пароль
        <input v-model="password2" type="password" autocomplete="new-password" required />
      </label>
      <p v-if="localError" class="error">{{ localError }}</p>
      <p v-if="auth.error" class="error">{{ auth.error }}</p>
      <button :disabled="auth.loading" type="submit">
        {{ auth.loading ? "Создаём..." : "Зарегистрироваться" }}
      </button>
    </form>
    <p>Уже есть аккаунт? <router-link to="/login">Войти</router-link></p>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();

const username = ref("");
const password = ref("");
const password2 = ref("");
const localError = ref("");

async function onSubmit() {
  localError.value = "";
  if (password.value !== password2.value) {
    localError.value = "Пароли не совпадают";
    return;
  }
  const ok = await auth.register(username.value, password.value, password2.value);
  if (ok) router.push("/");
}
</script>

<style scoped>
.auth-page { max-width: 360px; margin: 60px auto; display: flex; flex-direction: column; gap: 12px; }
label { display: flex; flex-direction: column; gap: 4px; }
.error { color: #c00; }
</style>