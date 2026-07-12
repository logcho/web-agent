let ws = null;
let totalPromptTokens = 0;
let totalCandidatesTokens = 0;

const logContainer = document.getElementById('log-container');
const taskInput = document.getElementById('task-input');
const startBtn = document.getElementById('start-btn');

const promptTokensEl = document.getElementById('prompt-tokens');
const candidatesTokensEl = document.getElementById('candidates-tokens');
const totalTokensEl = document.getElementById('total-tokens');

const currentUrlEl = document.getElementById('current-url');
const domStateEl = document.getElementById('dom-state');

function connect() {
    ws = new WebSocket(`ws://${window.location.host}/ws`);
    
    ws.onopen = () => {
        addMessage('system', 'Connected to Agent Server.');
        startBtn.disabled = false;
    };
    
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        handleEvent(data);
    };
    
    ws.onclose = () => {
        addMessage('error', 'Disconnected from server. Please refresh.');
        startBtn.disabled = true;
    };
}

function handleEvent(data) {
    if (data.type === 'log') {
        addMessage('system', data.message);
    } else if (data.type === 'state') {
        currentUrlEl.textContent = data.url;
        currentUrlEl.title = data.url;
        domStateEl.textContent = data.dom;
    } else if (data.type === 'thought') {
        addMessage('thought', `🧠 ${data.text}`);
    } else if (data.type === 'action') {
        let actionStr = `⚡ ${data.action.toUpperCase()}`;
        if (data.id !== null) actionStr += ` | ID: ${data.id}`;
        if (data.text) actionStr += ` | Text: "${data.text}"`;
        if (data.key) actionStr += ` | Key: [${data.key}]`;
        if (data.url) actionStr += ` | URL: ${data.url}`;
        addMessage('action', actionStr);
    } else if (data.type === 'result') {
        addMessage('result', `✅ ${data.text}`);
    } else if (data.type === 'usage') {
        updateTokens(data.prompt_tokens, data.candidates_tokens);
    } else if (data.type === 'error') {
        addMessage('error', `❌ ${data.message}`);
        startBtn.disabled = false;
    }
}

function addMessage(type, text) {
    const el = document.createElement('div');
    el.className = `message ${type}`;
    el.textContent = text;
    logContainer.appendChild(el);
    logContainer.scrollTop = logContainer.scrollHeight;
}

function updateTokens(prompt, candidates) {
    totalPromptTokens += prompt;
    totalCandidatesTokens += candidates;
    
    promptTokensEl.textContent = totalPromptTokens.toLocaleString();
    candidatesTokensEl.textContent = totalCandidatesTokens.toLocaleString();
    totalTokensEl.textContent = (totalPromptTokens + totalCandidatesTokens).toLocaleString();
}

startBtn.addEventListener('click', () => {
    const task = taskInput.value.trim();
    if (!task) return;
    
    // Reset state
    logContainer.innerHTML = '';
    domStateEl.textContent = 'Awaiting observation...';
    currentUrlEl.textContent = 'about:blank';
    totalPromptTokens = 0;
    totalCandidatesTokens = 0;
    updateTokens(0, 0);
    
    // Send task
    ws.send(JSON.stringify({ task: task }));
    addMessage('system', `Task submitted: "${task}"`);
    startBtn.disabled = true; // Disable until done/error
});

taskInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !startBtn.disabled) {
        startBtn.click();
    }
});

// Init
connect();
