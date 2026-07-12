<template>
  <section class="login-view">
    <div class="login-card glass">
      <div>
        <h1>AIA 智能电商推荐</h1>
        <p>登录后自动读取用户画像、库存和商品数据，生成首页推荐。</p>
      </div>
      
      <form @submit.prevent="handleLogin" class="form-group" style="gap: 1.5rem;">
        <div class="form-group">
          <label>用户名</label>
          <input v-model="loginForm.username" required placeholder="输入用户名" />
        </div>
        <div class="form-group">
          <label>密码</label>
          <input v-model="loginForm.password" type="password" required placeholder="默认密码：123456" />
        </div>
        <button type="submit" class="btn btn-primary" :disabled="loading">
          <span v-if="loading" class="loading-spinner"></span>
          <span v-else>登录并查看推荐</span>
        </button>
        <div v-if="error" class="error-msg">{{ error }}</div>
      </form>

      <div>
        <p>测试账号体验：</p>
        <div class="demo-accounts">
          <button v-for="user in ['alice', 'judy21', 'david99']" :key="user" 
                  @click="setDemoUser(user)" class="demo-chip" type="button">
            {{ user }}
          </button>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { apiFetch, TOKEN_KEY } from '../utils/api.js'

const emit = defineEmits(['login-success'])

const loginForm = reactive({ username: 'alice', password: '123456' })
const loading = ref(false)
const error = ref('')

const setDemoUser = (username) => {
  loginForm.username = username;
  loginForm.password = '123456';
}

const handleLogin = async () => {
  loading.value = true;
  error.value = '';
  try {
    const payload = {
      username: loginForm.username.trim(),
      password: loginForm.password,
    };
    const data = await apiFetch("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    localStorage.setItem(TOKEN_KEY, data.access_token);
    emit('login-success', data.user);
  } catch (err) {
    error.value = err.message || "登录失败";
  } finally {
    loading.value = false;
  }
}
</script>
