<template>
  <main class="auth-screen">
    <section class="auth-shell">
      <aside class="auth-intro">
        <div class="brand-lockup">
          <span class="brand-mark">唯识</span>
          <div>
            <strong>唯识科技</strong>
            <span>数据价值诊断平台</span>
          </div>
        </div>

        <div class="intro-copy">
          <p class="intro-kicker">DATA VALUE INFERENCE</p>
          <h1>让基础数据成为<br />可验证的业务资产</h1>
          <p>围绕字段语义、业务对象、价值机会和资产回写，形成可审核、可追溯的数据价值推理闭环。</p>
        </div>

        <div class="intro-points" aria-label="平台能力">
          <div><span>01</span><p><strong>真实数据连接</strong>基于项目数据与 PostgreSQL 持久化</p></div>
          <div><span>02</span><p><strong>全流程审核</strong>关键结论保留证据与人工闸门</p></div>
          <div><span>03</span><p><strong>安全会话</strong>短期访问令牌与自动安全续期</p></div>
        </div>

        <p class="intro-foot">内部测试环境 · Alpha</p>
      </aside>

      <section class="auth-entry" aria-labelledby="auth-title">
        <div class="auth-card">
          <div class="auth-heading">
            <span class="auth-status"><i></i> 系统在线</span>
            <h2 id="auth-title">{{ mode === 'login' ? '登录工作台' : '创建内部账户' }}</h2>
            <p>{{ mode === 'login' ? '使用内部账户继续数据价值诊断工作。' : '注册后将直接进入项目工作台。' }}</p>
          </div>

          <div class="auth-tabs" role="tablist" aria-label="账户操作">
            <button type="button" role="tab" :aria-selected="mode === 'login'" :class="{ active: mode === 'login' }" @click="switchMode('login')">登录</button>
            <button type="button" role="tab" :aria-selected="mode === 'register'" :class="{ active: mode === 'register' }" @click="switchMode('register')">注册</button>
          </div>

          <form class="auth-form" @submit.prevent="submit">
            <label>
              <span>账户</span>
              <input v-model.trim="username" autocomplete="username" placeholder="请输入账户名" required minlength="3" />
            </label>
            <label>
              <span>密码</span>
              <input v-model="password" type="password" :autocomplete="mode === 'login' ? 'current-password' : 'new-password'" placeholder="请输入密码" required minlength="6" />
            </label>
            <label v-if="mode === 'register'">
              <span>注册校验码</span>
              <input v-model.trim="signupCode" autocomplete="off" placeholder="请输入内部注册校验码" required />
            </label>
            <div v-if="error" class="auth-error" role="alert">
              <span>!</span>
              <p>{{ error }}</p>
            </div>
            <button class="auth-submit" :disabled="loading">
              <span>{{ loading ? '正在验证...' : mode === 'login' ? '进入工作台' : '创建账户并进入' }}</span>
              <span aria-hidden="true">→</span>
            </button>
          </form>

          <p class="session-note">登录状态将自动安全续期；连续 30 天未使用或达到 90 天上限后需重新登录。</p>
        </div>
      </section>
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

function switchMode(nextMode: 'login' | 'register') {
  mode.value = nextMode
  error.value = ''
}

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

<style scoped>
.auth-screen {
  min-height: 100vh;
  padding: 28px;
  background:
    linear-gradient(rgba(53, 93, 122, 0.035) 1px, transparent 1px),
    linear-gradient(90deg, rgba(53, 93, 122, 0.035) 1px, transparent 1px),
    #e9edf0;
  background-size: 28px 28px;
}

.auth-shell {
  display: grid;
  grid-template-columns: minmax(470px, 0.95fr) minmax(520px, 1.05fr);
  width: min(1320px, calc(100vw - 56px));
  min-height: calc(100vh - 56px);
  margin: 0 auto;
  overflow: hidden;
  background: #fff;
  border: 1px solid #c7d0d7;
  border-radius: 10px;
  box-shadow: 0 18px 45px rgba(31, 43, 52, 0.12);
}

.auth-intro {
  position: relative;
  display: flex;
  flex-direction: column;
  padding: 44px 52px 38px;
  overflow: hidden;
  color: #f4f7f9;
  background: #26343e;
}

.auth-intro::after {
  position: absolute;
  right: -150px;
  bottom: -190px;
  width: 430px;
  height: 430px;
  border: 74px solid rgba(160, 190, 209, 0.08);
  border-radius: 50%;
  content: '';
}

.brand-lockup {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-mark {
  display: grid;
  width: 44px;
  height: 44px;
  place-items: center;
  color: #26343e;
  background: #eef3f6;
  border-radius: 5px;
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 0.08em;
}

.brand-lockup strong,
.brand-lockup span { display: block; }
.brand-lockup strong { font-size: 15px; letter-spacing: 0.04em; }
.brand-lockup div > span { margin-top: 2px; color: #aebdc8; font-size: 11px; }

.intro-copy {
  position: relative;
  z-index: 1;
  margin-top: clamp(72px, 12vh, 132px);
}

.intro-kicker {
  margin-bottom: 16px;
  color: #94afc1;
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0.2em;
}

.intro-copy h1 {
  margin-bottom: 20px;
  color: #fff;
  font-size: clamp(32px, 3vw, 46px);
  font-weight: 680;
  letter-spacing: -0.03em;
  line-height: 1.3;
}

.intro-copy > p:last-child {
  max-width: 470px;
  color: #bdc9d1;
  font-size: 14px;
  line-height: 1.85;
}

.intro-points {
  position: relative;
  z-index: 1;
  display: grid;
  gap: 13px;
  margin-top: 42px;
}

.intro-points > div {
  display: grid;
  grid-template-columns: 34px 1fr;
  gap: 13px;
  align-items: start;
}

.intro-points > div > span {
  padding-top: 3px;
  color: #7f9caf;
  font-family: var(--mono);
  font-size: 10px;
}

.intro-points p { color: #aebdc8; font-size: 12px; }
.intro-points strong { display: block; margin-bottom: 2px; color: #eef3f6; font-size: 13px; }
.intro-foot { position: relative; z-index: 1; margin-top: auto; color: #8296a5; font-size: 11px; }

.auth-entry {
  display: grid;
  align-items: center;
  padding: 58px clamp(54px, 6vw, 94px);
  background: #f9fafb;
}

.auth-card { width: min(100%, 440px); margin: 0 auto; }
.auth-heading { margin-bottom: 27px; }
.auth-heading h2 { margin: 15px 0 7px; color: #202a33; font-size: 27px; letter-spacing: -0.02em; }
.auth-heading p { color: #6b7883; font-size: 13px; }

.auth-status {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: #456452;
  font-size: 11px;
  font-weight: 700;
}

.auth-status i { width: 7px; height: 7px; background: #638d70; border-radius: 50%; box-shadow: 0 0 0 4px #e7f0ea; }

.auth-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 4px;
  margin-bottom: 24px;
  background: #e9edf0;
  border-radius: 6px;
}

.auth-tabs button {
  min-height: 36px;
  color: #68757f;
  background: transparent;
  border: 0;
  border-radius: 4px;
  font-weight: 650;
}

.auth-tabs button.active {
  color: #294d67;
  background: #fff;
  box-shadow: 0 1px 3px rgba(31, 43, 52, 0.12);
}

.auth-form { display: grid; gap: 17px; }
.auth-form label > span { display: block; margin-bottom: 6px; color: #3d4952; font-size: 12px; font-weight: 700; }
.auth-form input { min-height: 45px; padding: 10px 12px; background: #fff; border-color: #b8c3cb; }
.auth-form input::placeholder { color: #9aa5ad; }

.auth-error {
  display: grid;
  grid-template-columns: 22px 1fr;
  gap: 8px;
  align-items: start;
  padding: 10px 12px;
  color: #744b4b;
  background: #f5eded;
  border: 1px solid #dbc3c3;
  border-radius: 5px;
}

.auth-error > span {
  display: grid;
  width: 18px;
  height: 18px;
  place-items: center;
  color: #fff;
  background: #8a5b5b;
  border-radius: 50%;
  font-size: 11px;
  font-weight: 800;
}

.auth-error p { color: inherit; font-size: 12px; line-height: 1.55; }

.auth-submit {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 47px;
  padding: 0 17px;
  color: #fff;
  background: #355d7a;
  border: 1px solid #355d7a;
  border-radius: 5px;
  font-weight: 750;
  transition: background 0.15s ease, transform 0.15s ease;
}

.auth-submit:hover:not(:disabled) { background: #294b63; transform: translateY(-1px); }
.auth-submit:disabled { opacity: 0.55; cursor: wait; }

.session-note {
  padding-top: 18px;
  margin-top: 24px;
  color: #7c8892;
  border-top: 1px solid #d8dee3;
  font-size: 11px;
  line-height: 1.65;
}

@media (max-width: 1100px) {
  .auth-screen { padding: 0; }
  .auth-shell { grid-template-columns: 1fr; width: 100%; min-height: 100vh; border: 0; border-radius: 0; }
  .auth-intro { display: none; }
  .auth-entry { padding: 40px 24px; }
}
</style>
