<template>
  <div class="home">
    <h1>Диагностика BMC</h1>
    <p>Привет, {{ auth.user?.username }}!</p>

    <div class="actions">
      <router-link to="/diagnose" class="btn primary">Начать диагностику</router-link>
      <router-link to="/history" class="btn">История</router-link>
      <button class="btn" @click="onLogout">Выйти</button>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();

async function onLogout() {
  await auth.logout();
  router.push("/login");
}
</script>

<style scoped>
.home { max-width: 640px; margin: 60px auto; }
.actions { display: flex; gap: 12px; margin-top: 24px; }
.btn { padding: 10px 16px; border: 1px solid #ccc; background: #fff; cursor: pointer; text-decoration: none; color: #222; border-radius: 6px; }
.btn.primary { background: #2563eb; color: #fff; border-color: #2563eb; }
</style>