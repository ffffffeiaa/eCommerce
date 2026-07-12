<template>
  <div class="app-container">
    <transition name="fade" mode="out-in">
      <Login v-if="!isLoggedIn" @login-success="onLoginSuccess" />
      <Home v-else :user="user" @logout="onLogout" />
    </transition>
  </div>
</template>


<script setup>
import { ref, onMounted } from 'vue'
import Login from './components/Login.vue'
import Home from './components/Home.vue'
import { apiFetch, TOKEN_KEY } from './utils/api.js'

const isLoggedIn = ref(false)
const user = ref(null)

const onLoginSuccess = (userData) => {
  user.value = userData
  isLoggedIn.value = true
}

const onLogout = () => {
  localStorage.removeItem(TOKEN_KEY)
  isLoggedIn.value = false
  user.value = null
}

onMounted(async () => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    try {
      const data = await apiFetch("/api/v1/auth/me")
      user.value = data
      isLoggedIn.value = true
    } catch (err) {
      console.warn("Auto-login failed:", err)
      onLogout()
    }
  }
})
</script>
