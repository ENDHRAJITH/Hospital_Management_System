<template>
  <router-view />
</template>

<script setup>
import { onMounted } from 'vue'
import { useAuthStore } from './store/auth'

const auth = useAuthStore()
onMounted(() => {
  if (auth.isLoggedIn) auth.fetchMe()
})
</script>

<style>
:root {
  --hms-primary: #0d6efd;
  --hms-secondary: #6c757d;
}
body {
  background-color: #f8f9fa;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}
.sidebar {
  min-height: 100vh;
  background: linear-gradient(180deg, #0d6efd 0%, #0a58ca 100%);
}
.sidebar .nav-link {
  color: rgba(255,255,255,0.8);
  padding: 10px 16px;
  border-radius: 8px;
  margin-bottom: 2px;
  transition: all 0.2s;
}
.sidebar .nav-link:hover, .sidebar .nav-link.active {
  color: #fff;
  background: rgba(255,255,255,0.2);
}
.sidebar .nav-link i { margin-right: 8px; }
.card { border: none; box-shadow: 0 2px 8px rgba(0,0,0,0.08); border-radius: 12px; }
.stat-card { border-radius: 12px; }
.table { vertical-align: middle; }
.badge { font-size: 0.75em; }
</style>
