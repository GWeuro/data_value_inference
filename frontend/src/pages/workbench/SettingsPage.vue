<template>
  <div>
    <!-- Topbar — 简单顶部栏（非项目内页面） -->
    <header class="topbar" role="banner">
      <div class="brand">
        <strong>唯识数据价值诊断</strong>
        <span>工作台 Alpha</span>
        <span class="divider-vert"></span>
        <span class="current-page">系统设置</span>
      </div>
      <div class="top-context">
        <span class="context-chip">角色: <b>技术负责人</b></span>
        <span class="context-chip"><span class="indicator enabled"></span>LLM <b>enabled</b></span>
        <span class="context-chip">应用版本待补</span>
      </div>
    </header>

    <!-- Sidebar — 设置导航（非项目内页面） -->
    <nav class="sidebar" aria-label="系统设置导航">
      <div class="sidebar-title">系统设置</div>

      <a class="nav-item" :class="{ active: activePanel === 'rules' }" @click.prevent="activePanel = 'rules'" href="#panel-rules">
        <span class="nav-index">&#9881;</span>
        <span class="nav-label">规则引擎</span>
      </a>
      <a class="nav-item" :class="{ active: activePanel === 'llm' }" @click.prevent="activePanel = 'llm'" href="#panel-llm">
        <span class="nav-index">&#9881;</span>
        <span class="nav-label">LLM 配置</span>
      </a>
      <a class="nav-item" :class="{ active: activePanel === 'templates' }" @click.prevent="activePanel = 'templates'" href="#panel-templates">
        <span class="nav-index">&#9881;</span>
        <span class="nav-label">模板管理</span>
      </a>
      <a class="nav-item" :class="{ active: activePanel === 'system' }" @click.prevent="activePanel = 'system'" href="#panel-system">
        <span class="nav-index">&#9881;</span>
        <span class="nav-label">系统配置</span>
      </a>

      <hr class="divider">
      <div class="sidebar-title">其他</div>
      <RouterLink class="nav-item" to="/projects">
        <span class="nav-index">&#8592;</span>
        <span class="nav-label">返回项目列表</span>
      </RouterLink>
    </nav>

    <!-- Main Content -->
    <main class="main" role="main">
      <div class="page-head">
        <div>
          <div class="eyebrow">P15</div>
          <h1>系统设置</h1>
          <p>管理规则引擎、LLM Adapter、模板库和系统运行配置。配置变更将写入操作审计。</p>
        </div>
        <div class="actions right">
          <button class="btn" type="button">检查环境</button>
          <button class="btn" type="button">刷新</button>
        </div>
      </div>

      <!-- 环境健康摘要 -->
      <div class="health-grid">
        <div class="health-card">
          <span class="dot ok"></span>
          <div class="health-info"><div class="name">PostgreSQL</div><div class="status">已连接 · 响应时间待补</div></div>
        </div>
        <div class="health-card">
          <span class="dot ok"></span>
          <div class="health-info"><div class="name">规则引擎</div><div class="status">运行中 · 版本待补</div></div>
        </div>
        <div class="health-card">
          <span class="dot ok"></span>
          <div class="health-info"><div class="name">LLM Adapter</div><div class="status">已连接 · Provider 由环境变量配置</div></div>
        </div>
        <div class="health-card">
          <span class="dot ok"></span>
          <div class="health-info"><div class="name">存储</div><div class="status">正常 · 容量待补</div></div>
        </div>
      </div>

      <!-- Panel 1: 规则引擎 -->
      <section v-show="activePanel === 'rules'" class="setting-panel" id="panel-rules" aria-label="规则引擎配置">
        <div class="card">
          <div class="card-header">
            <h2>规则引擎</h2>
            <div class="actions right">
              <span class="status-badge online"><span class="dot"></span>运行中</span>
            </div>
          </div>
          <p style="margin-bottom:10px">管理诊断流程中的校验规则、评分规则和准入规则。规则采用版本化管理，支持启用/禁用切换。</p>

          <div class="section-head">
            <h3>规则列表</h3>
            <div class="actions">
              <button class="btn sm" type="button">刷新</button>
            </div>
          </div>

          <table>
            <thead>
              <tr>
                <th>名称</th>
                <th>版本</th>
                <th>类型</th>
                <th>状态</th>
                <th>最后更新</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><b>字段结构校验</b></td>
                <td><code class="config-value code">待补演示数据</code></td>
                <td>校验规则</td>
                <td><span class="tag confirmed">启用</span></td>
                <td>待补演示数据</td>
                <td>
                  <div class="actions" style="gap:3px">
                    <button class="btn sm" type="button">禁用</button>
                    <button class="btn sm" type="button">详情</button>
                  </div>
                </td>
              </tr>
              <tr>
                <td><b>字段重复检测</b></td>
                <td><code class="config-value code">待补演示数据</code></td>
                <td>校验规则</td>
                <td><span class="tag confirmed">启用</span></td>
                <td>待补演示数据</td>
                <td>
                  <div class="actions" style="gap:3px">
                    <button class="btn sm" type="button">禁用</button>
                    <button class="btn sm" type="button">详情</button>
                  </div>
                </td>
              </tr>
              <tr>
                <td><b>来源系统识别</b></td>
                <td><code class="config-value code">待补演示数据</code></td>
                <td>识别规则</td>
                <td><span class="tag confirmed">启用</span></td>
                <td>待补演示数据</td>
                <td>
                  <div class="actions" style="gap:3px">
                    <button class="btn sm" type="button">禁用</button>
                    <button class="btn sm" type="button">详情</button>
                  </div>
                </td>
              </tr>
              <tr>
                <td><b>GATE-01 准入检查</b></td>
                <td><code class="config-value code">待补演示数据</code></td>
                <td>准入规则</td>
                <td><span class="tag confirmed">启用</span></td>
                <td>待补演示数据</td>
                <td>
                  <div class="actions" style="gap:3px">
                    <button class="btn sm" type="button">禁用</button>
                    <button class="btn sm" type="button">详情</button>
                  </div>
                </td>
              </tr>
              <tr>
                <td><b>机会卡片评分</b></td>
                <td><code class="config-value code">待补演示数据</code></td>
                <td>评分规则</td>
                <td><span class="tag warning">已禁用</span></td>
                <td>待补演示数据</td>
                <td>
                  <div class="actions" style="gap:3px">
                    <button class="btn sm primary" type="button">启用</button>
                    <button class="btn sm" type="button">详情</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>

          <hr class="divider">
          <div class="actions right">
            <button class="btn primary" type="button">保存配置</button>
          </div>
        </div>
      </section>

      <!-- Panel 2: LLM 配置 -->
      <section v-show="activePanel === 'llm'" class="setting-panel" id="panel-llm" aria-label="LLM 配置">
        <div class="card">
          <div class="card-header">
            <h2>LLM Adapter 配置</h2>
            <div class="actions right">
              <span class="status-badge online"><span class="dot"></span>已连接</span>
            </div>
          </div>
          <p style="margin-bottom:10px">配置 LLM Provider、模型选择、API Key 状态和降级策略。密钥通过环境变量配置，页面不处理明文密钥。</p>

          <div class="form-row">
            <div class="form-group">
              <label>LLM 启用状态</label>
              <select>
                <option>已启用</option>
                <option>已禁用</option>
                <option>仅测试模式</option>
              </select>
              <div class="hint">关闭后页面显示"规则 + 人工模式"</div>
            </div>
            <div class="form-group">
              <label>Provider</label>
              <select>
                <option>环境变量中配置的 Provider</option>
                <option>禁用 LLM Provider</option>
              </select>
            </div>
            <div class="form-group">
              <label>模型</label>
              <select>
                <option>环境变量中配置的模型</option>
                <option>待补演示数据</option>
              </select>
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>API Key 状态</label>
              <div style="display:flex;align-items:center;gap:8px;min-height:34px;padding:6px 10px;border:1px solid var(--line-strong);border-radius:var(--radius);background:var(--surface-subtle)">
                <span class="config-value masked">环境变量已配置（不展示密钥）</span>
                <span class="tag confirmed">已配置</span>
              </div>
              <div class="hint">密钥仅通过环境变量配置，页面不显示明文</div>
            </div>
            <div class="form-group">
              <label>超时 (秒)</label>
              <input type="text" value="30">
            </div>
            <div class="form-group">
              <label>重试次数</label>
              <input type="text" value="3">
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>降级策略</label>
              <select>
                <option>自动降级为规则 + 人工模式</option>
                <option>仅降级 LLM 建议，保留生成</option>
                <option>阻止所有 LLM 操作</option>
              </select>
              <div class="hint">LLM 不可用时的系统行为</div>
            </div>
            <div class="form-group">
              <label>可用性状态</label>
              <div style="display:flex;align-items:center;gap:8px;min-height:34px;padding:6px 10px;border:1px solid var(--line-strong);border-radius:var(--radius);background:var(--surface-subtle)">
                <span class="status-badge online"><span class="dot"></span>正常运行</span>
                <span style="color:var(--muted);font-size:11px">最后检查时间和响应耗时待补演示数据</span>
              </div>
            </div>
          </div>

          <hr class="divider">
          <div class="actions right" style="gap:8px">
            <button class="btn" type="button">测试连接</button>
            <button class="btn primary" type="button">保存配置</button>
          </div>
        </div>
      </section>

      <!-- Panel 3: 模板管理 -->
      <section v-show="activePanel === 'templates'" class="setting-panel" id="panel-templates" aria-label="模板管理">
        <div class="card">
          <div class="card-header">
            <h2>模板库管理</h2>
            <div class="actions right">
              <button class="btn sm" type="button">上传模板</button>
            </div>
          </div>
          <p style="margin-bottom:10px">管理行业模板、报告模板和资产回写模板。模板采用版本化管理，支持发布和撤回。</p>

          <table>
            <thead>
              <tr>
                <th>名称</th>
                <th>版本</th>
                <th>类型</th>
                <th>状态</th>
                <th>发布时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><b>行业模板（待补名称）</b></td>
                <td><code class="config-value code">待补演示数据</code></td>
                <td>行业模板</td>
                <td><span class="tag confirmed">已发布</span></td>
                <td>待补演示数据</td>
                <td>
                  <div class="actions" style="gap:3px">
                    <button class="btn sm" type="button">编辑</button>
                    <button class="btn sm" type="button">撤回</button>
                  </div>
                </td>
              </tr>
              <tr>
                <td><b>标准报告模板</b></td>
                <td><code class="config-value code">待补演示数据</code></td>
                <td>报告模板</td>
                <td><span class="tag confirmed">已发布</span></td>
                <td>待补演示数据</td>
                <td>
                  <div class="actions" style="gap:3px">
                    <button class="btn sm" type="button">编辑</button>
                    <button class="btn sm" type="button">撤回</button>
                  </div>
                </td>
              </tr>
              <tr>
                <td><b>资产回写模板</b></td>
                <td><code class="config-value code">待补演示数据</code></td>
                <td>回写模板</td>
                <td><span class="tag draft">草稿</span></td>
                <td>—</td>
                <td>
                  <div class="actions" style="gap:3px">
                    <button class="btn sm" type="button">编辑</button>
                    <button class="btn sm primary" type="button">发布</button>
                  </div>
                </td>
              </tr>
              <tr>
                <td><b>行业模板（待补名称）</b></td>
                <td><code class="config-value code">待补演示数据</code></td>
                <td>行业模板</td>
                <td><span class="tag warning">已撤回</span></td>
                <td>待补演示数据</td>
                <td>
                  <div class="actions" style="gap:3px">
                    <button class="btn sm" type="button">编辑</button>
                    <button class="btn sm" type="button">重新发布</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>

          <hr class="divider">
          <div class="actions right">
            <button class="btn primary" type="button">保存配置</button>
          </div>
        </div>
      </section>

      <!-- Panel 4: 系统配置 -->
      <section v-show="activePanel === 'system'" class="setting-panel" id="panel-system" aria-label="系统配置">
        <div class="card">
          <div class="card-header">
            <h2>系统配置</h2>
            <span class="tag info">运行配置</span>
          </div>
          <p style="margin-bottom:10px">管理项目隔离、字段导入上限、审计日志和版本信息。</p>

          <div class="config-grid">
            <div class="config-item">
              <span class="config-label">项目隔离配置</span>
              <span class="config-value">以客户脱敏标识为边界，数据严格隔离</span>
              <span class="config-hint">每个项目独立数据库 Schema，不跨项目共享客户数据</span>
            </div>
            <div class="config-item">
              <span class="config-label">字段导入上限</span>
              <div style="display:flex;align-items:center;gap:8px">
                <input type="text" value="500" style="width:80px;min-height:30px;padding:4px 8px;font-size:12px">
                <span style="font-size:12px;color:var(--muted)">个字段 / 单次导入</span>
              </div>
              <span class="config-hint">超过上限的批次将被拒绝，不得静默截断</span>
            </div>
            <div class="config-item">
              <span class="config-label">审计日志</span>
              <span class="tag confirmed" style="display:inline-flex;width:fit-content">已启用</span>
              <span class="config-hint">所有配置变更写入 OperationAudit，保留期 180 天</span>
            </div>
            <div class="config-item">
              <span class="config-label">当前版本</span>
              <span class="config-value code" style="width:fit-content">待补演示数据</span>
              <span class="config-hint">构建号和部署时间由运行环境返回，当前不补造</span>
            </div>
            <div class="config-item full">
              <span class="config-label">默认规则/模板/Prompt 版本引用</span>
              <table style="font-size:12px;margin-top:4px">
                <thead>
                  <tr><th>类型</th><th>名称</th><th>当前引用版本</th><th>发布状态</th><th>操作</th></tr>
                </thead>
                <tbody>
                  <tr>
                    <td>规则包</td><td>诊断规则包</td>
                    <td><code class="config-value code">待补演示数据</code></td>
                    <td><span class="tag confirmed">已发布</span></td>
                    <td><button class="btn sm link" type="button">版本详情</button></td>
                  </tr>
                  <tr>
                    <td>Prompt</td><td>字段审核 Prompt</td>
                    <td><code class="config-value code">待补演示数据</code></td>
                    <td><span class="tag confirmed">已发布</span></td>
                    <td><button class="btn sm link" type="button">版本详情</button></td>
                  </tr>
                  <tr>
                    <td>Prompt</td><td>机会卡片生成 Prompt</td>
                    <td><code class="config-value code">待补演示数据</code></td>
                    <td><span class="tag confirmed">已发布</span></td>
                    <td><button class="btn sm link" type="button">版本详情</button></td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <hr class="divider">

          <div class="section-head">
            <h3>配置变更审计</h3>
            <button class="btn sm" type="button">查看全部</button>
          </div>
          <div class="audit-table-wrap">
            <table>
              <thead>
                <tr><th>时间</th><th>配置项</th><th>旧值摘要</th><th>新值摘要</th><th>操作者</th></tr>
              </thead>
              <tbody>
                <tr><td colspan="5" style="color:var(--muted)">通用演示数据未提供配置审计明细，不补造操作者、时间、版本或 Provider 变更记录。实际配置变更必须写入 OperationAudit。</td></tr>
              </tbody>
            </table>
          </div>

          <hr class="divider">
          <div class="actions right">
            <button class="btn primary" type="button">保存配置</button>
          </div>
        </div>
      </section>

      <!-- 关键状态区 -->
      <section class="state-section-idx" aria-label="关键状态索引">
        <h2 style="margin-bottom:4px;font-size:15px">关键状态索引</h2>
        <p style="margin-bottom:12px;color:var(--muted);font-size:12px">以下展示 P15 系统设置页需要覆盖的全部关键状态，用于原型评审和 Streamlit 实现参考。</p>
        <div class="state-index" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px">
          <a href="#state-empty" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">空状态（首次配置）</a>
          <a href="#state-saving" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">配置保存中</a>
          <a href="#state-test-fail" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">连接测试失败</a>
          <a href="#state-conflict" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">配置冲突</a>
          <a href="#state-readonly" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">只读（产品工程师视图）</a>
          <a href="#state-save-success" style="padding:4px 10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);text-decoration:none;color:var(--text);font-size:12px">保存成功</a>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const activePanel = ref('rules')
</script>

<style scoped>
/* Scoped styles since it is a standalone layout page */
.topbar { position: fixed; z-index: 20; inset: 0 0 auto 0; height: var(--topbar-height, 64px); display: flex; align-items: center; gap: 18px; padding: 0 24px; color: #f7f9fb; background: #26333d; border-bottom: 1px solid #172129; }
.brand { flex: 0 0 auto; display: flex; align-items: baseline; gap: 14px; }
.brand strong { display: block; font-size: 15px; letter-spacing: 0.02em; }
.brand span { color: #b9c5ce; font-size: 11px; }
.brand .divider-vert { display: inline-block; width: 1px; height: 20px; background: #4a5c69; }
.brand .current-page { color: #ffffff; font-size: 13px; font-weight: 600; }
.top-context { min-width: 0; flex: 1; display: flex; align-items: center; gap: 8px; justify-content: flex-end; overflow: hidden; }
.context-chip { display: inline-flex; align-items: center; gap: 5px; min-height: 26px; padding: 3px 8px; color: #dce5eb; background: #33434f; border: 1px solid #4a5c69; border-radius: 3px; white-space: nowrap; }
.context-chip b { color: #ffffff; font-weight: 650; }
.context-chip .indicator { display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 3px; }
.context-chip .indicator.enabled { background: #6eab7a; }

.sidebar { position: fixed; z-index: 10; inset: var(--topbar-height, 64px) auto 0 0; width: var(--sidebar-width, 210px); padding: 18px 12px 24px; overflow-y: auto; background: #f7f8f9; border-right: 1px solid var(--line); }
.sidebar-title { margin: 14px 8px 8px; color: var(--soft); font-size: 10px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; }
.sidebar-title:first-child { margin-top: 0; }
.nav-item { display: grid; grid-template-columns: 20px minmax(0, 1fr); gap: 7px; align-items: center; min-height: 35px; margin-bottom: 2px; padding: 6px 8px; color: var(--text); text-decoration: none; border: 1px solid transparent; border-radius: 4px; cursor: pointer; }
.nav-item:hover { background: #edf0f2; }
.nav-item.active { color: #1e4058; background: var(--accent-soft); border-color: #b8cbd8; font-weight: 700; }
.nav-index { color: var(--soft); font-size: 10px; font-variant-numeric: tabular-nums; }
.nav-label { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.main { margin-left: var(--sidebar-width, 210px); padding: calc(var(--topbar-height, 64px) + 18px) 24px 48px; }

.page-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 20px; margin-bottom: 14px; }
.eyebrow { margin-bottom: 3px; color: var(--accent); font-size: 11px; font-weight: 750; letter-spacing: 0.08em; text-transform: uppercase; }
h1, h2, h3, p { margin-top: 0; }
h1 { margin-bottom: 5px; font-size: 24px; line-height: 1.25; }
h2 { margin-bottom: 3px; font-size: 15px; }
h3 { margin-bottom: 4px; font-size: 13px; }
p { margin-bottom: 0; color: var(--muted); }

.actions { display: flex; flex-wrap: wrap; gap: 8px; }
.actions.right { justify-content: flex-end; }
.actions.center { justify-content: center; }

.card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px 18px; margin-bottom: 14px; box-shadow: var(--shadow); }
.card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.card-header h2 { margin: 0; font-size: 15px; }
.card-body { min-height: 0; }

.tag { display: inline-flex; align-items: center; gap: 4px; padding: 2px 7px; border-radius: 3px; font-size: 11px; font-weight: 600; background: var(--surface-subtle); border: 1px solid var(--line); }
.tag.draft { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.confirmed { background: var(--success-soft); color: var(--success); border-color: #bed5c6; }
.tag.failed { background: var(--danger-soft); color: var(--danger); border-color: #d5bebe; }
.tag.info { background: var(--accent-soft); color: var(--accent); border-color: #b8cbd8; }
.tag.warning { background: var(--warning-soft); color: var(--warning); border-color: #d5c9ae; }
.tag.locked { background: #f0f0f0; color: var(--muted); border-color: var(--line); }
.tag.readonly { background: #eef0f2; color: #55626d; border-color: #c8d0d6; }
.tag.disabled { background: #eef0f2; color: var(--soft); border-color: #d0d6db; }

table { width: 100%; border-collapse: collapse; font-size: 12px; }
th { padding: 8px 9px; color: var(--muted); font-weight: 700; font-size: 11px; text-align: left; border-bottom: 2px solid var(--line); white-space: nowrap; }
td { padding: 7px 9px; border-bottom: 1px solid var(--line); vertical-align: middle; }
tr:hover td { background: #f9fafb; }

.form-group { margin-bottom: 12px; }
.form-group label { display: block; margin-bottom: 4px; font-weight: 700; font-size: 12px; }
.form-group .hint { color: var(--soft); font-size: 11px; margin-top: 2px; }
.form-row { display: flex; gap: 12px; flex-wrap: wrap; }
.form-row .form-group { flex: 1; min-width: 160px; }
input, select { width: 100%; min-height: 34px; padding: 6px 10px; border: 1px solid var(--line-strong); border-radius: var(--radius); font-size: 13px; background: var(--surface); box-sizing: border-box; }
input:focus, select:focus { border-color: var(--accent); outline: none; box-shadow: 0 0 0 2px var(--accent-soft); }
input:disabled, select:disabled { background: var(--surface-subtle); color: var(--soft); cursor: not-allowed; }

.divider { border: none; border-top: 1px solid var(--line); margin: 16px 0; }

.section-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.section-head h3 { margin: 0; font-size: 13px; }

.status-badge { display: inline-flex; align-items: center; gap: 5px; padding: 4px 10px; border-radius: 3px; font-size: 12px; font-weight: 600; }
.status-badge.online { background: var(--success-soft); color: var(--success); border: 1px solid #bed5c6; }
.status-badge.offline { background: var(--danger-soft); color: var(--danger); border: 1px solid #d5bebe; }
.status-badge.degraded { background: var(--warning-soft); color: var(--warning); border: 1px solid #d5c9ae; }
.status-badge.unknown { background: var(--surface-subtle); color: var(--muted); border: 1px solid var(--line); }
.status-badge .dot { display: inline-block; width: 6px; height: 6px; border-radius: 50%; }
.status-badge.online .dot { background: var(--success); }
.status-badge.offline .dot { background: var(--danger); }
.status-badge.degraded .dot { background: var(--warning); }
.status-badge.unknown .dot { background: var(--muted); }

.setting-panel { display: block; }
.setting-panel.hidden { display: none; }

.config-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px 24px; }
.config-item { display: flex; flex-direction: column; gap: 4px; padding: 8px 0; }
.config-item.full { grid-column: 1 / -1; }
.config-item .config-label { font-size: 11px; color: var(--muted); font-weight: 700; }
.config-item .config-value { font-size: 13px; color: var(--text); }
.config-item .config-value.masked { font-family: var(--mono); color: var(--soft); }
.config-item .config-value.code { font-family: var(--mono); font-size: 12px; background: var(--surface-subtle); padding: 2px 6px; border: 1px solid var(--line); border-radius: 3px; display: inline-block; }
.config-item .config-hint { font-size: 11px; color: var(--soft); }

.health-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 10px; margin-bottom: 14px; }
.health-card { display: flex; align-items: center; gap: 10px; padding: 10px 14px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); }
.health-card .dot { width: 10px; height: 10px; border-radius: 50%; flex: 0 0 auto; }
.health-card .dot.ok { background: var(--success); }
.health-card .dot.warn { background: var(--warning); }
.health-card .dot.err { background: var(--danger); }
.health-card .health-info { min-width: 0; }
.health-card .health-info .name { font-size: 12px; font-weight: 700; }
.health-card .health-info .status { font-size: 11px; color: var(--muted); }

.audit-table-wrap { max-height: 240px; overflow-y: auto; border: 1px solid var(--line); border-radius: var(--radius); }
.state-section-idx { margin-top: 32px; padding-top: 20px; border-top: 2px solid var(--line-strong); padding-bottom: 48px; }
</style>