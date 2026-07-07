<template>
  <div>
    <header class="topbar" role="banner">
      <RouterLink class="brand" to="/projects">
        <strong>唯识数据价值诊断</strong>
        <span>工作台 Alpha</span>
      </RouterLink>
      <div class="top-context">
        <span class="context-chip">角色: <b>产品/知识工程师</b></span>
        <span class="context-chip"><span class="indicator enabled"></span>LLM <b>enabled</b></span>
        <span class="context-chip">环境: <b>健康</b></span>
      </div>
    </header>

    <main class="main" role="main">
      <div class="page-head">
        <div>
          <div class="eyebrow">P02</div>
          <h1>创建项目页</h1>
          <p>创建诊断项目并建立客户数据隔离边界。</p>
        </div>
        <div class="actions">
          <RouterLink class="btn" to="/projects">取消返回</RouterLink>
        </div>
      </div>

      <!-- 前置条件提示 -->
      <div class="alert info">
        <div class="alert-icon">ℹ</div>
        <div class="alert-body">
          <strong>前置条件已满足</strong>
          <p>当前角色具备 Project:C 权限。环境健康检查通过。填写以下信息创建新的数据诊断项目。</p>
        </div>
      </div>

      <!-- 成功状态 -->
      <div v-if="createSuccess" class="alert success">
        <div class="alert-icon">✓</div>
        <div class="alert-body">
          <strong>项目创建成功</strong>
          <p>项目"{{ form.name }}"已创建，初始阶段为 draft。
            <RouterLink class="btn sm primary" :to="`/projects/${createdId}/overview`" style="margin-left:8px">进入项目</RouterLink>
          </p>
        </div>
      </div>

      <div v-if="!createSuccess" class="two-col-layout">
        <!-- 左侧：基本信息表单 -->
        <div class="card">
          <div class="card-header">
            <h2>项目基本信息</h2>
            <span class="tag info">新项目</span>
          </div>

          <div class="form-row">
            <div class="form-group" style="flex:2">
              <label>项目名称 <span style="color:var(--danger)">*</span></label>
              <input v-model="form.name" type="text" placeholder="例：核心业务运营效率诊断" :class="{ error: errors.name }">
              <div class="hint">2-64 个字符，项目内唯一</div>
              <div v-if="errors.name" style="color:var(--danger);font-size:11px;margin-top:2px">{{ errors.name }}</div>
            </div>
            <div class="form-group" style="flex:1">
              <label>客户脱敏标识 <span style="color:var(--danger)">*</span></label>
              <input v-model="form.clientName" type="text" placeholder="例：CLIENT-A" :class="{ error: errors.clientName }">
              <div class="hint">2-20 个字符，大写字母/数字/连字符，全局唯一</div>
              <div v-if="errors.clientName" style="color:var(--danger);font-size:11px;margin-top:2px">{{ errors.clientName }}</div>
            </div>
          </div>

          <div class="form-row">
            <div class="form-group" style="flex:1">
              <label>行业 <span style="color:var(--danger)">*</span></label>
              <select v-model="form.industry">
                <option value="">请选择行业</option>
                <option value="通用业务运营">通用业务运营</option>
                <option value="金融">金融</option>
                <option value="电力">电力</option>
                <option value="电力运检">电力运检</option>
                <option value="医疗">医疗</option>
                <option value="制造">制造</option>
                <option value="零售">零售</option>
                <option value="其他">其他</option>
              </select>
            </div>
            <div class="form-group" style="flex:1">
              <label>项目负责人 <span style="color:var(--danger)">*</span></label>
              <input v-model="form.owner" type="text" placeholder="例：张三">
            </div>
          </div>

          <div class="form-group">
            <label>备注</label>
            <textarea v-model="form.notes" placeholder="选填：项目背景、关注重点、特殊约束等"></textarea>
          </div>
        </div>

        <!-- 右侧：交付模式与隔离 -->
        <div>
          <div class="card">
            <div class="card-header">
              <h2>交付模式</h2>
            </div>
            <div class="form-group">
              <label>交付模式 <span style="color:var(--danger)">*</span></label>
              <select v-model="form.deliveryMode">
                <option value="standard">standard — 标准交付 (3-5 张机会卡片)</option>
                <option value="demo">demo — 演示交付 (至少 1 张机会卡片)</option>
              </select>
              <div class="hint">模式确定后不可更改，影响卡片数量门槛</div>
            </div>
          </div>

          <div class="card">
            <div class="card-header">
              <h2>数据隔离配置</h2>
            </div>
            <div class="form-group">
              <label>数据隔离方式 <span style="color:var(--danger)">*</span></label>
              <select v-model="form.isolation">
                <option value="">请选择隔离方式</option>
                <option value="schema">Schema 级隔离（PostgreSQL schema）</option>
                <option value="database">数据库级隔离</option>
              </select>
              <div class="hint">选择后需系统管理员确认隔离环境可用</div>
            </div>
            <div style="margin-top:10px;padding:10px 12px;background:var(--surface-subtle);border:1px solid var(--line);border-radius:var(--radius)">
              <div style="display:flex;justify-content:space-between;margin-bottom:6px">
                <span style="font-size:11px;color:var(--muted)">环境就绪检查</span>
                <span class="tag info">待隔离配置</span>
              </div>
              <table>
                <tr><td style="font-weight:700;padding:3px 6px">配置项</td><td style="padding:3px 6px">值</td><td style="padding:3px 6px">状态</td></tr>
                <tr><td style="padding:3px 6px">PostgreSQL 版本</td><td style="padding:3px 6px">16</td><td style="padding:3px 6px"><span class="tag confirmed">可用</span></td></tr>
                <tr><td style="padding:3px 6px">Schema 配额</td><td style="padding:3px 6px">20 / 100</td><td style="padding:3px 6px"><span class="tag confirmed">充足</span></td></tr>
                <tr><td style="padding:3px 6px">隔离环境</td><td style="padding:3px 6px">待创建</td><td style="padding:3px 6px"><span class="tag draft">未创建</span></td></tr>
              </table>
            </div>
          </div>
        </div>
      </div>

      <!-- 底部创建确认区 -->
      <div v-if="!createSuccess" class="card" style="border:2px solid var(--accent);background:var(--accent-soft)">
        <div class="card-header">
          <h2>创建确认</h2>
          <span class="tag" :class="validated ? 'confirmed' : 'info'">{{ validated ? '已校验' : '待校验' }}</span>
        </div>
        <div class="alert info" style="margin-bottom:10px">
          <div class="alert-body">
            <p>请先点击"校验项目信息"确认全部输入合法，然后点击"创建项目"提交。创建后项目阶段初始化为 <code>draft</code>。</p>
          </div>
        </div>

        <div v-if="validateError" class="alert danger" style="margin-bottom:10px">
          <div class="alert-body">
            <strong>校验失败</strong>
            <p>{{ validateError }}</p>
          </div>
        </div>

        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <button class="btn primary" type="button" @click="validate" :disabled="submitting">校验项目信息</button>
          <button class="btn" type="button" @click="createProject" :disabled="!validated || submitting">创建项目</button>
          <RouterLink class="btn" to="/projects">取消返回</RouterLink>
        </div>
      </div>
    </main>

    <div class="toast" :class="{ show: toastVisible }" role="status">{{ toastMessage }}</div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const validated = ref(false)
const validateError = ref('')
const submitting = ref(false)
const createSuccess = ref(false)
const createdId = ref('')
const toastVisible = ref(false)
const toastMessage = ref('')

const form = reactive({
  name: '',
  clientName: '',
  industry: '',
  owner: '',
  deliveryMode: 'standard',
  isolation: '',
  notes: ''
})

const errors = reactive({
  name: '',
  clientName: ''
})

function validate() {
  errors.name = ''
  errors.clientName = ''
  validateError.value = ''
  validated.value = false

  const issues: string[] = []
  if (!form.name || form.name.length < 2) {
    errors.name = '项目名称至少 2 个字符'
    issues.push(errors.name)
  }
  if (!form.clientName || form.clientName.length < 2) {
    errors.clientName = '客户脱敏标识至少 2 个字符'
    issues.push(errors.clientName)
  }
  if (!form.industry) issues.push('请选择行业')

  if (issues.length) {
    validateError.value = issues.join('；')
    return
  }

  validated.value = true
  showToast('校验通过，可以创建项目')
}

async function createProject() {
  if (!validated.value) return
  submitting.value = true
  try {
    const rawInput = [
      `project_name: ${form.name}`,
      `client_name: ${form.clientName}`,
      `industry: ${form.industry}`,
      `delivery_mode: ${form.deliveryMode}`,
      `owner: ${form.owner || 'system'}`,
      `notes: ${form.notes || 'none'}`
    ].join('\n')

    const res = await fetch('/api/v1/projects', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('auth_token') || ''}`
      },
      body: JSON.stringify({
        name: form.name,
        client_name: form.clientName,
        industry: form.industry,
        delivery_mode: form.deliveryMode,
        owner: form.owner,
        raw_input: rawInput,
        goals: [form.notes || `${form.industry}数据价值诊断`]
      })
    })
    if (!res.ok) {
      const data = await res.json().catch(() => ({}))
      throw new Error(data.detail || `HTTP ${res.status}`)
    }
    const data = await res.json()
    createdId.value = data.id
    createSuccess.value = true
    showToast('项目创建成功')
  } catch (err) {
    validateError.value = err instanceof Error ? err.message : '创建失败'
  } finally {
    submitting.value = false
  }
}

function showToast(msg: string) {
  toastMessage.value = msg
  toastVisible.value = true
  setTimeout(() => { toastVisible.value = false }, 2500)
}
</script>
