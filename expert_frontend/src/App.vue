<!-- App.vue -->
<template>
  <nav class="nav">
    <router-link to="/">Главная</router-link>
    <router-link to="/diagnose">Диагностика</router-link>
    <router-link to="/history">История</router-link>
  </nav>
  <router-view />
</template>

<style>
body { font-family: system-ui, sans-serif; margin: 0; padding: 0; }
.nav { display: flex; gap: 16px; padding: 12px 24px; border-bottom: 1px solid #eee; }
.nav a { text-decoration: none; color: #333; }
.nav a.router-link-active { font-weight: 600; }
</style>