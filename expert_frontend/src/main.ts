// main.js
import { createApp } from "vue";
import { createPinia } from "pinia";
import App from "./App.vue";
import router from "./router";

async function bootstrap() {
  // Гарантируем, что кука csrftoken появится до первого POST
  await fetch("/api/csrf/", { credentials: "include" }).catch(() => {});
  createApp(App).use(createPinia()).use(router).mount("#app");
}

bootstrap();