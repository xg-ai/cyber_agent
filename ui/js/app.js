/**
 * ShadowMind - Cybersecurity AI Agent Frontend
 */

// === State ===
const state = {
    agents: [],
    sessions: [],
    knowledgeBases: [],
    tools: [],
    activeAgentId: null,
    activeSessionId: null,
    currentTab: 'agents',
    isProcessing: false,
    editingAgentId: null,
    sseSource: null,
};

// === API Helpers ===
const API = {
    async get(path) {
        const res = await fetch(`/api${path}`);
        const json = await res.json();
        return json.data;
    },
    async post(path, body) {
        const res = await fetch(`/api${path}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });
        const json = await res.json();
        return json.data !== undefined ? json.data : json;
    },
    async put(path, body) {
        const res = await fetch(`/api${path}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });
        const json = await res.json();
        return json.data !== undefined ? json.data : json;
    },
    async del(path) {
        const res = await fetch(`/api${path}`, { method: 'DELETE' });
        const json = await res.json();
        return json.data !== undefined ? json.data : json;
    },
};

// === Initialize ===
async function init() {
    await Promise.all([
        loadAgents(),
        loadKnowledgeBases(),
        loadTools(),
    ]);
    await loadSessions();
    // Auto-create default agent if none exist
    if (state.agents.length === 0) {
        await createDefaultAgent();
    }
    if (state.agents.length > 0 && !state.activeAgentId) {
        selectAgent(state.agents[0].id);
    }
}

async function createDefaultAgent() {
    const agent = await API.post('/agents', {
        name: 'Security Analyst',
        model: 'deepseek-chat',
        system_prompt: '',
        knowledge_bases: ['owasp_top10', 'web_security', 'network_security', 'cryptography', 'malware_analysis', 'incident_response', 'pentesting'],
        tools: [],
    });
    state.agents.push(agent);
    renderAgentList();
}

// === Data Loading ===
async function loadAgents() {
    state.agents = await API.get('/agents') || [];
    renderAgentList();
    updateAgentSelect();
}

async function loadSessions() {
    const agentId = state.activeAgentId;
    state.sessions = agentId ? (await API.get(`/sessions?agent_id=${agentId}`)) || [] : [];
    renderChatList();
}

async function loadKnowledgeBases() {
    state.knowledgeBases = await API.get('/knowledge-bases') || [];
    renderKbList();
}

async function loadTools() {
    state.tools = await API.get('/tools') || [];
    renderToolsList();
}

// === Rendering ===
function renderAgentList() {
    const el = document.getElementById('agent-list');
    if (state.agents.length === 0) {
        el.innerHTML = '<div class="text-muted" style="padding:12px;font-size:12px;text-align:center;">No agents yet</div>';
        return;
    }
    el.innerHTML = state.agents.map(a => `
        <div class="list-item ${a.id === state.activeAgentId ? 'active' : ''}" onclick="selectAgent('${a.id}')">
            <div class="list-item-icon" style="background:${a.id === state.activeAgentId ? 'var(--accent-green)' : 'var(--accent-green-dim)'}"></div>
            <div class="list-item-text">${esc(a.name)}</div>
            <div class="list-item-badge">${esc(a.model)}</div>
            <div class="list-item-actions">
                <button class="list-item-delete" onclick="event.stopPropagation(); editAgent('${a.id}')" title="Edit">&#x270E;</button>
                <button class="list-item-delete" onclick="event.stopPropagation(); deleteAgent('${a.id}')" title="Delete">&times;</button>
            </div>
        </div>
    `).join('');
}

function renderChatList() {
    const el = document.getElementById('chat-list');
    if (state.sessions.length === 0) {
        el.innerHTML = '<div class="text-muted" style="padding:12px;font-size:12px;text-align:center;">No chats yet</div>';
        return;
    }
    el.innerHTML = state.sessions.map(s => `
        <div class="list-item ${s.id === state.activeSessionId ? 'active' : ''}" onclick="selectSession('${s.id}')">
            <div class="list-item-icon" style="background:var(--accent-cyan)"></div>
            <div class="list-item-text">${esc(s.title || 'Chat')}</div>
            <div class="list-item-badge">${formatDate(s.updated_at)}</div>
            <div class="list-item-actions">
                <button class="list-item-delete" onclick="event.stopPropagation(); deleteSession('${s.id}')" title="Delete">&times;</button>
            </div>
        </div>
    `).join('');
}

function renderKbList() {
    const el = document.getElementById('kb-list');
    el.innerHTML = state.knowledgeBases.map(kb => `
        <div class="list-item" onclick="viewKnowledgeBase('${kb.id}')">
            <div class="list-item-icon" style="background:var(--accent-yellow)"></div>
            <div class="list-item-text">${esc(kb.name)}</div>
            <div class="list-item-badge">${kb.size_kb}KB</div>
        </div>
    `).join('');
}

function renderToolsList() {
    const el = document.getElementById('tools-list');
    const categories = {};
    state.tools.forEach(t => {
        if (!categories[t.category]) categories[t.category] = [];
        categories[t.category].push(t);
    });
    el.innerHTML = Object.entries(categories).map(([cat, tools]) => `
        <div style="padding:8px 4px 4px;">
            <span class="text-muted" style="font-size:11px;letter-spacing:1px;">${cat.toUpperCase()}</span>
        </div>
        ${tools.map(t => `
            <div class="list-item" style="font-size:12px;cursor:default;">
                <div class="list-item-icon" style="background:var(--accent-orange)"></div>
                <div class="list-item-text" title="${esc(t.description)}">${esc(t.name)}</div>
            </div>
        `).join('')}
    `).join('');
}

function updateAgentSelect() {
    const sel = document.getElementById('agent-select');
    sel.innerHTML = '<option value="">-- Select Agent --</option>' +
        state.agents.map(a => `<option value="${a.id}" ${a.id === state.activeAgentId ? 'selected' : ''}>${esc(a.name)}</option>`).join('');
}

// === Agent CRUD ===
function selectAgent(agentId) {
    state.activeAgentId = agentId;
    updateAgentSelect();
    renderAgentList();
    loadSessions();
    // Auto-select latest session or start fresh
    if (state.sessions.length > 0) {
        selectSession(state.sessions[0].id);
    } else {
        state.activeSessionId = null;
        clearMessages();
        document.getElementById('current-session-title').textContent = 'ShadowMind Chat';
        document.getElementById('welcome-screen').classList.remove('hidden');
    }
}

function onAgentChange() {
    const agentId = document.getElementById('agent-select').value;
    if (agentId) {
        selectAgent(agentId);
    }
}

async function deleteAgent(agentId) {
    if (!confirm('Delete this agent and all its chats?')) return;
    await API.del(`/agents/${agentId}`);
    if (state.activeAgentId === agentId) {
        state.activeAgentId = null;
        state.activeSessionId = null;
        clearMessages();
    }
    await loadAgents();
    await loadSessions();
}

function showAddAgentModal() {
    state.editingAgentId = null;
    document.getElementById('agent-modal-title').textContent = 'Create Agent';
    document.getElementById('agent-save-btn').textContent = 'Create';
    document.getElementById('agent-name').value = 'Security Agent';
    document.getElementById('agent-model').value = 'deepseek-chat';
    document.getElementById('agent-prompt').value = '';
    populateCheckboxes([], []);
    document.getElementById('agent-modal').classList.remove('hidden');
}

function editAgent(agentId) {
    const agent = state.agents.find(a => a.id === agentId);
    if (!agent) return;
    state.editingAgentId = agentId;
    document.getElementById('agent-modal-title').textContent = 'Edit Agent';
    document.getElementById('agent-save-btn').textContent = 'Update';
    document.getElementById('agent-name').value = agent.name;
    document.getElementById('agent-model').value = agent.model;
    document.getElementById('agent-prompt').value = agent.system_prompt || '';
    populateCheckboxes(agent.knowledge_bases || [], agent.tools || []);
    document.getElementById('agent-modal').classList.remove('hidden');
}

function closeAgentModal() {
    document.getElementById('agent-modal').classList.add('hidden');
    state.editingAgentId = null;
}

function populateCheckboxes(selectedKbs, selectedTools) {
    const kbEl = document.getElementById('agent-kb-checkboxes');
    kbEl.innerHTML = state.knowledgeBases.map(kb => `
        <label class="checkbox-item">
            <input type="checkbox" value="${kb.id}" ${selectedKbs.includes(kb.id) ? 'checked' : ''}>
            <span>${esc(kb.name)}</span>
        </label>
    `).join('');

    const toolEl = document.getElementById('agent-tool-checkboxes');
    toolEl.innerHTML = state.tools.filter(t => t.name !== 'terminate').map(t => `
        <label class="checkbox-item">
            <input type="checkbox" value="${t.name}" ${selectedTools.includes(t.name) ? 'checked' : ''}>
            <span>${esc(t.name)}</span>
            <span class="text-muted" style="font-size:10px;">(${t.category})</span>
        </label>
    `).join('');
}

async function saveAgent() {
    const name = document.getElementById('agent-name').value.trim();
    if (!name) return;

    const kbCheckboxes = document.querySelectorAll('#agent-kb-checkboxes input[type="checkbox"]:checked');
    const toolCheckboxes = document.querySelectorAll('#agent-tool-checkboxes input[type="checkbox"]:checked');

    const data = {
        name,
        model: document.getElementById('agent-model').value,
        system_prompt: document.getElementById('agent-prompt').value.trim(),
        knowledge_bases: Array.from(kbCheckboxes).map(cb => cb.value),
        tools: Array.from(toolCheckboxes).map(cb => cb.value),
    };

    if (state.editingAgentId) {
        await API.put(`/agents/${state.editingAgentId}`, data);
    } else {
        await API.post('/agents', data);
    }

    closeAgentModal();
    await loadAgents();
    await loadSessions();
}

// === Session Management ===
async function selectSession(sessionId) {
    state.activeSessionId = sessionId;
    renderChatList();

    // Close existing SSE
    if (state.sseSource) {
        state.sseSource.close();
        state.sseSource = null;
    }

    // Load messages
    const messages = await API.get(`/sessions/${sessionId}/messages`) || [];
    const session = state.sessions.find(s => s.id === sessionId);
    document.getElementById('current-session-title').textContent = session?.title || 'Chat';
    document.getElementById('welcome-screen').classList.add('hidden');

    // Render messages
    const msgList = document.getElementById('messages-list');
    msgList.innerHTML = '';
    messages.forEach(m => renderMessage(m));

    // Reconnect SSE
    connectSSE(sessionId);

    scrollToBottom();
}

async function newChat() {
    if (!state.activeAgentId) {
        alert('Please select an agent first.');
        return;
    }
    state.activeSessionId = null;
    if (state.sseSource) {
        state.sseSource.close();
        state.sseSource = null;
    }
    clearMessages();
    document.getElementById('current-session-title').textContent = 'New Chat';
    document.getElementById('welcome-screen').classList.remove('hidden');
    renderChatList();
}

async function clearChat() {
    if (state.activeSessionId && !confirm('Clear all messages in this chat?')) return;
    if (state.activeSessionId) {
        await API.del(`/sessions/${state.activeSessionId}`);
    }
    state.activeSessionId = null;
    clearMessages();
    document.getElementById('welcome-screen').classList.remove('hidden');
    await loadSessions();
}

async function deleteSession(sessionId) {
    if (!confirm('Delete this chat?')) return;
    await API.del(`/sessions/${sessionId}`);
    if (state.activeSessionId === sessionId) {
        state.activeSessionId = null;
        clearMessages();
        document.getElementById('welcome-screen').classList.remove('hidden');
    }
    await loadSessions();
}

// === SSE Connection ===
function connectSSE(sessionId) {
    const url = `/api/chat/connect/${sessionId}`;
    state.sseSource = new EventSource(url);

    state.sseSource.onmessage = (event) => {
        try {
            const msg = JSON.parse(event.data);
            handleSseMessage(msg);
        } catch (e) {
            console.error('SSE parse error:', e);
        }
    };

    state.sseSource.onerror = () => {
        // Will auto-reconnect
    };
}

function handleSseMessage(msg) {
    const type = msg.type;

    switch (type) {
        case 'heartbeat':
            break;

        case 'ai_thinking':
            showLoading(`Thinking... (step ${msg.data.step}/${msg.data.max_steps})`);
            break;

        case 'ai_executing':
            showLoading(`Executing: ${msg.data.tools.join(', ')}...`);
            break;

        case 'ai_tool_start':
            addStatusMessage(`Running tool: ${msg.data.tool}...`);
            break;

        case 'ai_tool_result':
            addToolCallMessage(msg.data.tool, msg.data.result);
            break;

        case 'ai_done':
            hideLoading();
            setStatus('ready');
            // Render the final answer as assistant message
            if (msg.data?.answer && msg.data.answer.trim()) {
                renderMessage({role: 'assistant', content: msg.data.answer});
            }
            break;

        case 'ai_error':
        case 'error':
            hideLoading();
            setStatus('error');
            addErrorMessage(msg.data?.message || msg.message || 'An error occurred');
            break;
    }
}

// === Message Rendering ===
function renderMessage(msg) {
    const msgList = document.getElementById('messages-list');
    const div = document.createElement('div');
    div.className = `message ${msg.role}`;

    if (msg.role === 'user') {
        div.innerHTML = `
            <div class="message-avatar">&#x25CF;</div>
            <div class="message-content">${formatContent(msg.content)}</div>
        `;
    } else if (msg.role === 'assistant') {
        div.innerHTML = `
            <div class="message-avatar">&#x2623;</div>
            <div class="message-content">${formatContent(msg.content)}</div>
        `;
    } else if (msg.role === 'tool') {
        div.className = 'message assistant';
        div.innerHTML = `
            <div class="message-avatar">&#x2699;</div>
            <div class="message-content">
                <div class="tool-call">
                    <div class="tool-call-header" onclick="this.nextElementSibling.classList.toggle('open')">
                        <span class="tool-icon">&#x2699;</span>
                        Tool: ${esc(msg.tool_name || 'unknown')}
                    </div>
                    <div class="tool-call-body">${formatContent(msg.content)}</div>
                </div>
            </div>
        `;
    }

    msgList.appendChild(div);
    scrollToBottom();
}

function addToolCallMessage(toolName, result) {
    // Check if there's already a tool call for this (debounce)
    const msgList = document.getElementById('messages-list');
    const existing = msgList.querySelectorAll('.tool-call-header');
    for (const el of existing) {
        if (el.textContent.includes(toolName)) {
            // Update existing
            const body = el.nextElementSibling;
            if (body && body.classList.contains('tool-call-body')) {
                body.textContent = result;
                body.classList.add('open');
            }
            return;
        }
    }

    renderMessage({
        role: 'tool',
        content: result,
        tool_name: toolName,
    });
}

function addStatusMessage(text) {
    const msgList = document.getElementById('messages-list');
    const div = document.createElement('div');
    div.className = 'status-message';
    div.innerHTML = `<span class="status-dot-sm"></span>${esc(text)}`;
    div.id = 'temp-status-' + Date.now();
    msgList.appendChild(div);
    scrollToBottom();

    // Auto-remove after 5 seconds
    setTimeout(() => {
        const el = document.getElementById(div.id);
        if (el) el.remove();
    }, 5000);
}

function addErrorMessage(text) {
    const msgList = document.getElementById('messages-list');
    const div = document.createElement('div');
    div.className = 'message assistant';
    div.innerHTML = `
        <div class="message-avatar" style="border-color:var(--accent-red);color:var(--accent-red);">!</div>
        <div class="message-content" style="border-color:var(--accent-red);color:var(--accent-red);">${esc(text)}</div>
    `;
    msgList.appendChild(div);
    scrollToBottom();
}

function clearMessages() {
    document.getElementById('messages-list').innerHTML = '';
    hideLoading();
}

// === Send Message ===
async function sendMessage(text) {
    if (state.isProcessing) return;

    const input = document.getElementById('chat-input');
    const userText = text || input.value.trim();
    if (!userText) return;

    if (!state.activeAgentId) {
        alert('Please select or create an agent first.');
        return;
    }

    // Hide welcome screen
    document.getElementById('welcome-screen').classList.add('hidden');

    // Render user message
    renderMessage({ role: 'user', content: userText });
    input.value = '';
    autoResize();

    // Create session if needed
    if (!state.activeSessionId) {
        const session = await API.post('/sessions', {
            agent_id: state.activeAgentId,
            title: userText.substring(0, 40),
        });
        state.activeSessionId = session.id;
        document.getElementById('current-session-title').textContent = userText.substring(0, 40) + '...';
        connectSSE(session.id);
        await loadSessions();
    }

    // Set processing state
    state.isProcessing = true;
    setStatus('processing');
    document.getElementById('send-btn').disabled = true;
    showLoading('Analyzing...');

    // Send to backend
    try {
        await API.post('/chat/send', {
            agent_id: state.activeAgentId,
            message: userText,
            session_id: state.activeSessionId,
        });
    } catch (e) {
        hideLoading();
        setStatus('error');
        addErrorMessage('Failed to send message: ' + e.message);
        state.isProcessing = false;
        document.getElementById('send-btn').disabled = false;
    }
}

function sendPreset(text) {
    document.getElementById('chat-input').value = text;
    sendMessage();
}

// === UI Helpers ===
function showLoading(text) {
    const el = document.getElementById('loading-indicator');
    el.classList.remove('hidden');
    document.getElementById('loading-text').textContent = text || 'Thinking...';
}

function hideLoading() {
    document.getElementById('loading-indicator').classList.add('hidden');
    state.isProcessing = false;
    document.getElementById('send-btn').disabled = false;
}

function setStatus(status) {
    const dot = document.getElementById('status-dot');
    const text = document.getElementById('status-text');
    dot.className = 'status-indicator';
    if (status === 'processing') {
        dot.classList.add('processing');
        text.textContent = 'Processing...';
    } else if (status === 'error') {
        dot.classList.add('error');
        text.textContent = 'Error';
    } else {
        text.textContent = 'Ready';
    }
}

function scrollToBottom() {
    const container = document.getElementById('messages-container');
    setTimeout(() => {
        container.scrollTop = container.scrollHeight;
    }, 100);
}

function formatContent(text) {
    if (!text) return '';
    let formatted = esc(text);

    // Code blocks
    formatted = formatted.replace(/```(\w*)\n?([\s\S]*?)```/g, '<pre><code>$2</code></pre>');
    // Inline code
    formatted = formatted.replace(/`([^`]+)`/g, '<code>$1</code>');
    // Bold
    formatted = formatted.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    // Links
    formatted = formatted.replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" style="color:var(--accent-cyan);">$1</a>');
    // Newlines
    formatted = formatted.replace(/\n/g, '<br>');

    return formatted;
}

function esc(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(iso) {
    if (!iso) return '';
    const d = new Date(iso);
    const now = new Date();
    const diff = now - d;
    if (diff < 60000) return 'Just now';
    if (diff < 3600000) return Math.floor(diff / 60000) + 'm ago';
    if (diff < 86400000) return Math.floor(diff / 3600000) + 'h ago';
    return d.toLocaleDateString();
}

// === Input Handling ===
function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

function autoResize() {
    const input = document.getElementById('chat-input');
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 120) + 'px';
}

// === Tab Switching ===
function switchTab(tabName) {
    state.currentTab = tabName;
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelector(`.tab-btn[data-tab="${tabName}"]`).classList.add('active');
    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
    document.getElementById(`tab-${tabName}`).classList.add('active');

    if (tabName === 'chats') loadSessions();
}

// === Sidebar Toggle ===
function toggleSidebar() {
    document.getElementById('sidebar').classList.toggle('collapsed');
}

// === Knowledge Base Viewer ===
async function viewKnowledgeBase(kbId) {
    const kb = state.knowledgeBases.find(k => k.id === kbId);
    if (!kb) return;
    document.getElementById('kb-modal-title').textContent = kb.name;
    document.getElementById('kb-modal-content').textContent = 'Loading...';
    document.getElementById('kb-modal').classList.remove('hidden');

    const data = await API.get(`/knowledge-bases/${kbId}`);
    if (data && data.content) {
        document.getElementById('kb-modal-content').textContent = data.content;
    }
}

function closeKbModal() {
    document.getElementById('kb-modal').classList.add('hidden');
}

// === Initialize on load ===
document.addEventListener('DOMContentLoaded', init);

// Close modals on overlay click
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('modal-overlay')) {
        e.target.classList.add('hidden');
    }
});

// Auto-select agent from URL hash
if (window.location.hash) {
    // Can be used for deep linking later
}
