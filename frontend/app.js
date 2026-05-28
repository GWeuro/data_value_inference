document.addEventListener('DOMContentLoaded', () => {
    // Main components
    const mainApp = document.getElementById('main-app');
    const loginPanel = document.getElementById('login-panel');
    
    // Header/Profile elements
    const userProfileHeader = document.getElementById('user-profile-header');
    const headerUsername = document.getElementById('header-username');
    const logoutBtn = document.getElementById('logout-btn');

    // Main App elements
    const jobsContainer = document.getElementById('jobs-container');
    const createForm = document.getElementById('create-job-form');
    const refreshBtn = document.getElementById('refresh-jobs');
    
    // Auth elements
    const authForm = document.getElementById('auth-form');
    const authUsernameInput = document.getElementById('auth-username');
    const authPasswordInput = document.getElementById('auth-password');
    const authSignupCodeInput = document.getElementById('auth-signup-code');
    const signupCodeGroup = document.getElementById('signup-code-group');
    const tabLogin = document.getElementById('tab-login');
    const tabRegister = document.getElementById('tab-register');
    const authSubmitBtn = document.getElementById('auth-submit-btn');
    const authSpinner = document.getElementById('auth-spinner');
    const authErrorMsg = document.getElementById('auth-error-msg');
    
    // Modal elements
    const modal = document.getElementById('job-modal');
    const closeBtn = document.querySelector('.close-btn');
    const modalTitle = document.getElementById('modal-title');
    const modalBody = document.getElementById('modal-body');
    const triggerInferBtn = document.getElementById('trigger-infer-btn');
    const inferSpinner = document.getElementById('infer-spinner');
    
    let currentJobId = null;

    // Relative path for API so it works across localhost and custom domain
    const API_BASE = '/api/v1';

    // ----------------------------------------------------
    // AUTHENTICATION LOGIC & INTERCEPTED FETCH
    // ----------------------------------------------------

    // Intercept standard fetch to append JWT tokens and handle session expiration
    async function authedFetch(url, options = {}) {
        const token = localStorage.getItem('auth_token');
        if (!token) {
            logout();
            throw new Error('Not authenticated');
        }

        options.headers = {
            ...options.headers,
            'Authorization': `Bearer ${token}`
        };

        try {
            const response = await fetch(url, options);
            if (response.status === 401) {
                logout();
                throw new Error('Session expired. Please log in again.');
            }
            return response;
        } catch (err) {
            console.error('Fetch error:', err);
            throw err;
        }
    }

    // Toggle Login Tab
    tabLogin.addEventListener('click', () => {
        tabLogin.classList.add('active');
        tabRegister.classList.remove('active');
        signupCodeGroup.classList.add('hidden');
        authSignupCodeInput.removeAttribute('required');
        authSubmitBtn.querySelector('span').textContent = 'INITIALIZE SECURE LINK';
        authErrorMsg.classList.add('hidden');
        authForm.reset();
    });

    // Toggle Register Tab
    tabRegister.addEventListener('click', () => {
        tabRegister.classList.add('active');
        tabLogin.classList.remove('active');
        signupCodeGroup.classList.remove('hidden');
        authSignupCodeInput.setAttribute('required', 'required');
        authSubmitBtn.querySelector('span').textContent = 'ESTABLISH SYSTEM LINK';
        authErrorMsg.classList.add('hidden');
        authForm.reset();
    });

    // Handle Login/Register submission
    authForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = authUsernameInput.value.trim();
        const password = authPasswordInput.value;
        const signup_code = authSignupCodeInput.value.trim();
        const isLogin = tabLogin.classList.contains('active');

        authErrorMsg.classList.add('hidden');
        authSpinner.classList.remove('hidden');
        authSubmitBtn.disabled = true;

        try {
            const endpoint = isLogin ? `${API_BASE}/auth/login` : `${API_BASE}/auth/register`;
            const body = isLogin ? { username, password } : { username, password, signup_code };

            const response = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            });

            const data = await response.json();

            if (response.ok) {
                // Save access token & username to storage
                localStorage.setItem('auth_token', data.access_token);
                localStorage.setItem('auth_user', data.username);
                authForm.reset();
                checkAuth();
            } else {
                // Show localized server error message
                const msg = data.detail && data.detail.message ? data.detail.message : '操作失败，请检查输入';
                showAuthError(msg);
            }
        } catch (error) {
            console.error('Auth error:', error);
            showAuthError('网络错误，请稍后重试');
        } finally {
            authSpinner.classList.add('hidden');
            authSubmitBtn.disabled = false;
        }
    });

    function showAuthError(msg) {
        authErrorMsg.textContent = msg;
        authErrorMsg.classList.remove('hidden');
    }

    // Check login state
    function checkAuth() {
        const token = localStorage.getItem('auth_token');
        const user = localStorage.getItem('auth_user');

        if (token && user) {
            loginPanel.classList.add('hidden');
            mainApp.classList.remove('hidden');
            userProfileHeader.classList.remove('hidden');
            headerUsername.textContent = user;
            fetchJobs();
        } else {
            mainApp.classList.add('hidden');
            userProfileHeader.classList.add('hidden');
            loginPanel.classList.remove('hidden');
        }
    }

    // Log user out
    function logout() {
        localStorage.removeItem('auth_token');
        localStorage.removeItem('auth_user');
        checkAuth();
    }

    logoutBtn.addEventListener('click', logout);

    // ----------------------------------------------------
    // INFERENCE ENGINE CORE LOGIC
    // ----------------------------------------------------

    // Fetch and render jobs
    async function fetchJobs() {
        try {
            jobsContainer.innerHTML = '<div class="loading-text">加载中...</div>';
            const response = await authedFetch(`${API_BASE}/jobs?page=1&page_size=50`);
            const data = await response.json();
            
            if (data.items && data.items.length > 0) {
                jobsContainer.innerHTML = '';
                data.items.forEach(job => {
                    const el = document.createElement('div');
                    el.className = 'job-item';
                    el.onclick = () => openJobDetails(job.id);
                    
                    const date = new Date(job.created_at).toLocaleString('zh-CN', {
                        month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
                    });
                    
                    const statusClass = `status-${job.status}`;
                    
                    el.innerHTML = `
                        <button class="delete-job-btn" title="删除任务">
                            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                                <polyline points="3 6 5 6 21 6"></polyline>
                                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                                <line x1="10" y1="11" x2="10" y2="17"></line>
                                <line x1="14" y1="11" x2="14" y2="17"></line>
                            </svg>
                        </button>
                        <div class="job-name">${job.name}</div>
                        <div class="job-meta">
                            <span>${date}</span>
                            <span class="status-badge ${statusClass}">${job.status}</span>
                        </div>
                    `;
                    
                    // Attach delete button handler with event stopPropagation
                    const deleteBtn = el.querySelector('.delete-job-btn');
                    deleteBtn.onclick = async (e) => {
                        e.stopPropagation();
                        if (confirm(`确认要彻底删除推理任务 "${job.name}" 吗？\n删除后关联的底层原始字段与推理报告都将从数据库中同步永久抹除。`)) {
                            try {
                                const resp = await authedFetch(`${API_BASE}/jobs/${job.id}`, {
                                    method: 'DELETE'
                                });
                                if (resp.status === 204) {
                                    fetchJobs();
                                } else {
                                    alert('删除失败，请稍后重试');
                                }
                            } catch (err) {
                                console.error('Delete job error:', err);
                                alert('删除时网络连接异常，请重试');
                            }
                        }
                    };
                    
                    jobsContainer.appendChild(el);
                });
            } else {
                jobsContainer.innerHTML = '<div class="loading-text" style="color: var(--text-secondary)">暂无任务</div>';
            }
        } catch (error) {
            console.error('Error fetching jobs:', error);
            jobsContainer.innerHTML = '<div class="loading-text" style="color: var(--status-failed)">加载失败</div>';
        }
    }

    // Create new job
    createForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = createForm.querySelector('button[type="submit"]');
        const spinner = document.getElementById('create-spinner');
        
        const name = document.getElementById('job-name').value;
        const raw_input = document.getElementById('job-input').value;
        const goalsInput = document.getElementById('job-goals').value;
        const goals = goalsInput ? goalsInput.split(/[\n,;；，、]/).map(s => s.trim()).filter(Boolean) : [];

        try {
            btn.disabled = true;
            spinner.classList.remove('hidden');
            
            const response = await authedFetch(`${API_BASE}/jobs`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name,
                    input_type: 'paste',
                    raw_input,
                    goals
                })
            });
            
            if (response.ok) {
                createForm.reset();
                fetchJobs();
            } else {
                alert('创建任务失败');
            }
        } catch (error) {
            console.error('Error creating job:', error);
            alert('网络错误');
        } finally {
            btn.disabled = false;
            spinner.classList.add('hidden');
        }
    });

    // Open Job Details Modal
    async function openJobDetails(id) {
        currentJobId = id;
        modalTitle.textContent = '加载中...';
        modalBody.innerHTML = '';
        triggerInferBtn.style.display = 'none';
        modal.classList.remove('hidden');

        try {
            const response = await authedFetch(`${API_BASE}/jobs/${id}`);
            const job = await response.json();
            
            modalTitle.textContent = `[${job.status.toUpperCase()}] ${job.name}`;
            
            let html = `
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 15px; font-size: 0.85rem; background: rgba(255,255,255,0.02); padding: 12px; border-radius: 8px; border: 1px solid var(--glass-border);">
                    <div><strong>任务 ID:</strong> <span style="color: var(--text-secondary)">${job.id}</span></div>
                    <div><strong>创建时间:</strong> <span style="color: var(--text-secondary)">${new Date(job.created_at).toLocaleString()}</span></div>
                    <div><strong>字段数量:</strong> <span style="color: var(--text-secondary)">${job.field_count}</span></div>
                    <div><strong>推理目标:</strong> <span style="color: var(--text-secondary)">${job.goals.join(', ') || '无'}</span></div>
                </div>
            `;
            
            if (job.error_message) {
                html += `
                    <div style="color: var(--status-failed); background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.2); padding: 10px; border-radius: 8px; margin-bottom: 15px; font-size: 0.85rem;">
                        <strong>推理错误:</strong> ${job.error_message}
                    </div>
                `;
            }
            
            // ----------------------------------------------------
            // PREMIUM RENDERING FOR COMPLETED INFERENCE
            // ----------------------------------------------------
            if (job.status === 'succeeded') {
                // 1. Overall Summary
                if (job.value_summary) {
                    html += `
                        <div class="result-summary-block">
                            <h3>数据价值整体总结</h3>
                            <p>${job.value_summary}</p>
                        </div>
                    `;
                }
                
                // 2. Single Field Values
                if (job.single_field_values && job.single_field_values.length > 0) {
                    html += `
                        <div class="result-section">
                            <h3>单字段核心价值推理 (${job.single_field_values.length})</h3>
                            <div class="table-responsive">
                                <table class="result-table">
                                    <thead>
                                        <tr>
                                            <th>原始字段</th>
                                            <th>标准化定义</th>
                                            <th>价值标签</th>
                                            <th>潜在用途</th>
                                            <th>置信度</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        ${job.single_field_values.map(val => `
                                            <tr>
                                                <td><strong style="color: var(--primary-color)">${val.raw_field}</strong></td>
                                                <td>${val.normalized_meaning || '未识别'}</td>
                                                <td>${val.value_tags.map(t => `<span class="tag-pill">${t}</span>`).join('')}</td>
                                                <td>${val.potential_use || '无'}</td>
                                                <td><span class="conf-badge">${(val.confidence * 100).toFixed(0)}%</span></td>
                                            </tr>
                                        `).join('')}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    `;
                }
                
                // 3. Emergent Scenarios
                if (job.emergent_scenarios && job.emergent_scenarios.length > 0) {
                    html += `
                        <div class="result-section">
                            <h3>多字段涌现组合场景 (${job.emergent_scenarios.length})</h3>
                            <div class="scenario-grid">
                                ${job.emergent_scenarios.map(scen => `
                                    <div class="scenario-card">
                                        <div class="scenario-header">
                                            <h4>${scen.scenario_name}</h4>
                                            <span class="conf-badge">置信度: ${(scen.confidence * 100).toFixed(0)}%</span>
                                        </div>
                                        <div class="scen-meta"><strong>涉及核心字段:</strong> ${scen.fields.join(', ')}</div>
                                        <div class="scen-meta"><strong>实现业务目标:</strong> ${scen.business_goals.join(', ')}</div>
                                        <div class="scen-text"><strong>逻辑推导:</strong> ${scen.logic}</div>
                                        <div class="scen-text"><strong>预期输出数据:</strong> ${scen.outputs.join(', ')}</div>
                                        <div class="scen-text"><strong>涌现价值阐述:</strong> <em>${scen.why_combination_matmatters || scen.why_combination_matters}</em></div>
                                        ${scen.data_gaps && scen.data_gaps.length > 0 ? `
                                            <div class="scen-text text-warning" style="margin-top: 8px;">
                                                <strong>目前数据缺口:</strong> ${scen.data_gaps.join(', ')}
                                            </div>
                                        ` : ''}
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                    `;
                }
                
                // 4. Project Entry Points
                if (job.project_entry_points && job.project_entry_points.length > 0) {
                    html += `
                        <div class="result-section">
                            <h3>系统研发最佳切入点</h3>
                            <ul class="entry-list">
                                ${job.project_entry_points.map(pt => `<li>${pt}</li>`).join('')}
                            </ul>
                        </div>
                    `;
                }
            } else {
                // If job is in created, running, or failed state, fallback to displaying raw input
                html += `
                    <div style="margin-top: 15px;">
                        <strong style="color: var(--text-primary);">原始输入数据:</strong>
                        <pre style="margin-top: 8px; background: rgba(0,0,0,0.3); padding: 12px; border-radius: 8px; border: 1px solid var(--glass-border); font-size: 0.8rem; max-height: 250px; overflow-y: auto;">${job.raw_input}</pre>
                    </div>
                `;
            }
            
            modalBody.innerHTML = html;
            
            // Allow running inference for jobs that are in 'created' or 'failed' status
            if (job.status === 'created' || job.status === 'failed') {
                triggerInferBtn.style.display = 'inline-flex';
                triggerInferBtn.disabled = false;
            } else if (job.status === 'running') {
                triggerInferBtn.style.display = 'inline-flex';
                triggerInferBtn.disabled = true;
            } else {
                triggerInferBtn.style.display = 'none';
            }

        } catch (error) {
            console.error('Error fetching job details:', error);
            modalBody.innerHTML = '<div style="color: var(--status-failed); text-align: center; padding: 20px;">无法加载任务详情，请刷新重试</div>';
        }
    }

    // Trigger Inference
    triggerInferBtn.addEventListener('click', async () => {
        if (!currentJobId) return;
        
        try {
            triggerInferBtn.disabled = true;
            inferSpinner.classList.remove('hidden');
            
            const response = await authedFetch(`${API_BASE}/jobs/${currentJobId}/infer`, {
                method: 'POST'
            });
            
            if (response.ok) {
                openJobDetails(currentJobId);
                fetchJobs();
            } else {
                const data = await response.json().catch(() => null);
                const message = data?.detail?.error?.message || '推理请求失败';
                await openJobDetails(currentJobId);
                fetchJobs();
                console.warn('Inference request failed:', message);
            }
        } catch (error) {
            console.error('Inference error:', error);
            alert('网络错误');
        } finally {
            triggerInferBtn.disabled = false;
            inferSpinner.classList.add('hidden');
        }
    });

    // Modal Close logic
    closeBtn.addEventListener('click', () => modal.classList.add('hidden'));
    modal.addEventListener('click', (e) => {
        if (e.target === modal) modal.classList.add('hidden');
    });

    refreshBtn.addEventListener('click', fetchJobs);

    // Initialize rolling tech logs in login panel
    const logFeed = document.getElementById('hud-log-feed');
    if (logFeed) {
        const logTemplates = [
            "SHIELDING_PROTOCOL: ACTIVE [AES_256]",
            "SYS_LINK: SYNCHRONIZING SECURE KEY...",
            "DECRYPTOR_CORE: INITIALIZED [0x7FF09B]",
            "VERIFYING ENGINE SHIELD SIGNATURE...",
            "NETWORK_PEERS: CONNECTED TO SECURE_API",
            "INVITATION_CODE_VALIDATION: STANDBY",
            "SECURITY_STATUS: THREAT LEVEL ZERO",
            "TUNNEL: SHUTTLE LINK ONLINE [VPS_187]",
            "ENTROPY_BUFFER: COLLECTED 1024 BITS",
            "PORT_MAPPING: LOCALHOST_8080 -> TUNNEL",
            "MEM_USAGE: STABLE [CORE_ENGINE_READY]"
        ];

        let index = 0;
        setInterval(() => {
            const line = document.createElement('div');
            line.className = 'hud-log-line';
            const time = new Date().toLocaleTimeString('zh-CN', { hour12: false });
            line.textContent = `[${time}] ${logTemplates[index]}`;
            
            logFeed.appendChild(line);
            index = (index + 1) % logTemplates.length;
            
            // Keep maximum 3 lines visible to prevent container overflow
            while (logFeed.children.length > 3) {
                logFeed.removeChild(logFeed.firstChild);
            }
        }, 2200);
    }

    // Initial auth lifecycle check
    checkAuth();
});
