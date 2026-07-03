<template>
  <main class="auth-screen">
    <section class="auth-panel">
      <div>
        <p class="eyebrow">唯识科技</p>
        <h1>数据价值诊断工作台 Alpha</h1>
        <p class="muted">登录后进入 15 页诊断流程。当前版本接入真实认证与任务接口，其余业务闭环使用演示数据。</p>
      </div>

      <div class="segmented" role="tablist">
        <button :class="{ active: mode === 'login' }" @click="mode = 'login'">登录</button>
        <button :class="{ active: mode === 'register' }" @click="mode = 'register'">注册</button>
      </div>

      <form class="form-grid" @submit.prevent="submit">
        <label>
          <span>账户</span>
          <input v-model.trim="username" autocomplete="username" required minlength="3" />
        </label>
        <label>
          <span>密码</span>
          <input v-model="password" type="password" autocomplete="current-password" required minlength="6" />
        </label>
        <label v-if="mode === 'register'">
          <span>注册校验码</span>
          <input v-model.trim="signupCode" required />
        </label>
        <p v-if="error" class="error-text">{{ error }}</p>
        <button class="primary-action" :disabled="loading">{{ loading ? '处理中...' : mode === 'login' ? '进入工作台' : '创建账户并进入' }}</button>
      </form>
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../services/api'

const route = useRoute()
const router = useRouter()
const mode = ref<'login' | 'register'>('login')
const username = ref('')
const password = ref('')
const signupCode = ref('')
const loading = ref(false)
const error = ref('')

async function submit() {
  loading.value = true
  error.value = ''
  try {
    const response = mode.value === 'login'
      ? await api.login(username.value, password.value)
      : await api.register(username.value, password.value, signupCode.value)
    localStorage.setItem('auth_token', response.access_token)
    localStorage.setItem('auth_user', response.username)
    router.push(String(route.query.redirect || '/projects'))
  } catch (err) {
    error.value = err instanceof Error ? err.message : '登录失败'
  } finally {
    loading.value = false
  }
}
</script>
