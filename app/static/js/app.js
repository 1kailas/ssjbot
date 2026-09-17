/* ==========================================================================
   SAHRDAYA SILVER JUBILEE AI — PRODUCTION APPLICATION ENGINE
   Robust, Modular, Accessible Chat Architecture
   ========================================================================== */

class JubileeApp {
    constructor() {
        /* --- State --- */
        this.sessions = this.loadSessions();
        this.currentSessionId = null;
        this.currentMessages = [];
        this.isStreaming = false;
        this.abortController = null;
        this.activeCitations = [];
        this.speechSynthesis = window.speechSynthesis || null;
        this.currentUtterance = null;
        this.userScrolledUp = false;

        /* --- DOM Elements --- */
        this.sidebar = document.getElementById('sidebar');
        this.sidebarBackdrop = document.getElementById('sidebarBackdrop');
        this.btnToggleSidebar = document.getElementById('btnToggleSidebar');
        this.sidebarCloseBtn = document.getElementById('sidebarCloseBtn');

        this.messagesContainer = document.getElementById('messagesContainer');
        this.chatViewport = document.getElementById('chatViewport');
        this.welcomeHero = document.getElementById('welcomeHero');
        this.conversationTitle = document.getElementById('conversationTitle');
        this.headerBadge = document.getElementById('headerBadge');

        this.chatForm = document.getElementById('chatForm');
        this.chatInput = document.getElementById('chatInput');
        this.btnSend = document.getElementById('btnSend');
        this.btnStopStream = document.getElementById('btnStopStream');

        this.btnNewChat = document.getElementById('btnNewChat');
        this.btnHeaderNewChat = document.getElementById('btnHeaderNewChat');
        this.btnClearHistory = document.getElementById('btnClearHistory');
        this.historyList = document.getElementById('historyList');

        this.statusDot = document.getElementById('statusDot');
        this.statusModel = document.getElementById('statusModel');
        this.statusSub = document.getElementById('statusSub');

        /* Citations Drawer */
        this.citationsModal = document.getElementById('citationsModal');
        this.citationsList = document.getElementById('citationsList');
        this.btnCloseCitations = document.getElementById('btnCloseCitations');

        /* Settings Modal */
        this.settingsModal = document.getElementById('settingsModal');
        this.btnOpenSettings = document.getElementById('btnOpenSettings');
        this.btnCloseSettings = document.getElementById('btnCloseSettings');
        this.btnCancelSettings = document.getElementById('btnCancelSettings');
        this.btnSaveSettings = document.getElementById('btnSaveSettings');
        this.btnTestConnection = document.getElementById('btnTestConnection');
        this.btnRefreshModels = document.getElementById('btnRefreshModels');
        this.btnReindexVault = document.getElementById('btnReindexVault');

        this.settingOllamaUrl = document.getElementById('settingOllamaUrl');
        this.settingOllamaModel = document.getElementById('settingOllamaModel');
        this.settingThinkingMode = document.getElementById('settingThinkingMode');
        this.settingStrictGuardrail = document.getElementById('settingStrictGuardrail');
        this.settingTemperature = document.getElementById('settingTemperature');
        this.tempValueDisplay = document.getElementById('tempValueDisplay');
        this.connectionFeedback = document.getElementById('connectionFeedback');
        this.syncStatusMsg = document.getElementById('syncStatusMsg');

        this.init();
    }

    init() {
        this.bindEvents();
        this.renderHistory();
        this.fetchSystemStatus();

        // Resume last session or open clean chat
        if (this.sessions.length > 0) {
            this.switchSession(this.sessions[0].id);
        } else {
            this.startNewChat();
        }
    }

    /* ==========================================================================
       SESSION PERSISTENCE & HISTORY
       ========================================================================== */
    loadSessions() {
        try {
            return JSON.parse(localStorage.getItem('sahrdaya_jubilee_sessions') || '[]');
        } catch {
            return [];
        }
    }

    saveSessions() {
        try {
            localStorage.setItem('sahrdaya_jubilee_sessions', JSON.stringify(this.sessions));
        } catch (e) {
            console.warn('Failed to save chat sessions to storage:', e);
        }
    }

    startNewChat() {
        if (this.isStreaming) this.stopGeneration();

        this.currentSessionId = null;
        this.currentMessages = [];
        this.conversationTitle.textContent = 'New Consultation';
        this.messagesContainer.innerHTML = '';
        this.messagesContainer.appendChild(this.getWelcomeHeroClone());
        this.renderHistory();

        this.chatInput.value = '';
        this.chatInput.style.height = 'auto';
        this.btnSend.disabled = true;
        this.chatInput.focus();

        this.closeSidebarOnMobile();
    }

    getWelcomeHeroClone() {
        const wrap = document.createElement('div');
        wrap.className = 'welcome-hero';
        wrap.id = 'welcomeHero';
        wrap.innerHTML = `
            <div class="welcome-crest">
                <img src="/static/images/logo.png" alt="Sahrdaya Crest" class="welcome-logo">
            </div>
            <div class="welcome-tag">OFFICIAL KNOWLEDGE ENGINE</div>
            <h2 class="welcome-title">Sahrdaya Silver Jubilee Assistant</h2>
            <p class="welcome-desc">
                Ask anything about the 25-year milestone celebration: 3-day event schedules, chief guests,
                cultural concerts, tech symposium, departments, venues, and campus guidelines.
            </p>
            <div class="starter-cards-grid">
                <button class="starter-card" data-prompt="What is the complete schedule of events for Day 1 of the Jubilee?">
                    <div class="starter-icon">📅</div>
                    <div class="starter-content">
                        <div class="starter-title">Day 1 Schedule</div>
                        <div class="starter-sub">Inauguration, MedTech &amp; AI expos</div>
                    </div>
                </button>
                <button class="starter-card" data-prompt="Who is the Chief Guest for the Jubilee Inauguration Ceremony?">
                    <div class="starter-icon">🌟</div>
                    <div class="starter-content">
                        <div class="starter-title">Chief Guests</div>
                        <div class="starter-sub">ISRO scientists &amp; keynote dignitaries</div>
                    </div>
                </button>
                <button class="starter-card" data-prompt="Tell me about Sahrdaya College's history, founding year, and accreditations.">
                    <div class="starter-icon">🏛️</div>
                    <div class="starter-content">
                        <div class="starter-title">College Heritage</div>
                        <div class="starter-sub">Founded 2002, NAAC, NBA, and milestones</div>
                    </div>
                </button>
                <button class="starter-card" data-prompt="What technical competitions, hackathons, and prize pools are organized?">
                    <div class="starter-icon">🏆</div>
                    <div class="starter-content">
                        <div class="starter-title">Competitions &amp; Hackathon</div>
                        <div class="starter-sub">24h Hackathon, registration rules &amp; awards</div>
                    </div>
                </button>
            </div>
        `;

        wrap.querySelectorAll('.starter-card').forEach(card => {
            card.addEventListener('click', () => {
                const prompt = card.getAttribute('data-prompt');
                if (prompt) {
                    this.chatInput.value = prompt;
                    this.sendMessage();
                }
            });
        });

        return wrap;
    }

    switchSession(sessionId) {
        if (this.isStreaming) this.stopGeneration();

        const session = this.sessions.find(s => s.id === sessionId);
        if (!session) return;

        this.currentSessionId = sessionId;
        this.currentMessages = [...session.messages];
        this.conversationTitle.textContent = session.title || 'Conversation';

        this.messagesContainer.innerHTML = '';
        if (this.currentMessages.length === 0) {
            this.messagesContainer.appendChild(this.getWelcomeHeroClone());
        } else {
            for (const msg of this.currentMessages) {
                if (msg.role === 'user') {
                    this.appendUserMessageUI(msg.content);
                } else if (msg.role === 'assistant') {
                    this.appendAIMessageUI(msg.content, msg.citations, msg.elapsed_s);
                }
            }
        }

        this.renderHistory();
        this.closeSidebarOnMobile();
        this.scrollToBottom();
    }

    deleteSession(sessionId, e) {
        if (e) e.stopPropagation();
        this.sessions = this.sessions.filter(s => s.id !== sessionId);
        this.saveSessions();

        if (this.currentSessionId === sessionId) {
            if (this.sessions.length > 0) {
                this.switchSession(this.sessions[0].id);
            } else {
                this.startNewChat();
            }
        } else {
            this.renderHistory();
        }
    }

    clearAllHistory() {
        if (!confirm('Are you sure you want to clear all consultation history?')) return;
        this.sessions = [];
        this.saveSessions();
        this.startNewChat();
    }

    renderHistory() {
        if (!this.historyList) return;

        if (this.sessions.length === 0) {
            this.historyList.innerHTML = '<div class="history-empty">No previous conversations</div>';
            return;
        }

        this.historyList.innerHTML = '';
        for (const session of this.sessions) {
            const btn = document.createElement('button');
            btn.className = 'history-item' + (session.id === this.currentSessionId ? ' active' : '');
            btn.innerHTML = `
                <span class="history-item-title">${this.escapeHTML(session.title)}</span>
                <span class="history-item-delete" title="Delete conversation">×</span>
            `;

            btn.querySelector('.history-item-title').addEventListener('click', () => {
                this.switchSession(session.id);
            });

            btn.querySelector('.history-item-delete').addEventListener('click', (e) => {
                this.deleteSession(session.id, e);
            });

            this.historyList.appendChild(btn);
        }
    }

    /* ==========================================================================
       CHAT & SSE STREAMING ENGINE
       ========================================================================== */
    async sendMessage() {
        const text = this.chatInput.value.trim();
        if (!text || this.isStreaming) return;

        // Remove welcome hero if present
        const welcome = document.getElementById('welcomeHero');
        if (welcome) welcome.remove();

        // Create new session if none is active
        if (!this.currentSessionId) {
            const newId = 'session_' + Date.now();
            const cleanTitle = text.length > 40 ? text.substring(0, 40) + '…' : text;
            this.currentSessionId = newId;
            this.conversationTitle.textContent = cleanTitle;
            this.sessions.unshift({
                id: newId,
                title: cleanTitle,
                messages: [],
                createdAt: new Date().toISOString()
            });
            if (this.sessions.length > 30) this.sessions.pop();
            this.saveSessions();
        }

        // 1. Append User Message
        this.appendUserMessageUI(text);
        this.currentMessages.push({ role: 'user', content: text });

        // Reset input box
        this.chatInput.value = '';
        this.chatInput.style.height = 'auto';
        this.btnSend.disabled = true;

        // 2. Set streaming state & show Stop button
        this.isStreaming = true;
        this.btnSend.style.display = 'none';
        this.btnStopStream.style.display = 'flex';
        this.abortController = new AbortController();

        // 3. Create Assistant Message UI placeholder
        const assistantPlaceholder = this.createAIBubblePlaceholder();

        // Prepare conversation history payload
        const historyPayload = this.currentMessages
            .slice(0, -1)
            .map(m => ({ role: m.role, content: m.content }));

        let accumulatedResponse = '';
        let streamCitations = [];
        let elapsedSeconds = null;

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: text,
                    history: historyPayload
                }),
                signal: this.abortController.signal
            });

            if (!response.ok) {
                assistantPlaceholder.setError(`Server Error: HTTP ${response.status}`);
                this.finalizeStream();
                return;
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder('utf-8');
            let buffer = '';

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n\n');
                buffer = lines.pop() || '';

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.substring(6));

                            if (data.type === 'start') {
                                if (data.citations && data.citations.length > 0) {
                                    streamCitations = data.citations;
                                }
                            } else if (data.type === 'chunk') {
                                const token = data.content || '';
                                accumulatedResponse += token;
                                assistantPlaceholder.update(accumulatedResponse);
                                if (!this.userScrolledUp) this.scrollToBottom();
                            } else if (data.type === 'error') {
                                assistantPlaceholder.setError(data.error);
                            } else if (data.type === 'end') {
                                elapsedSeconds = data.elapsed_s;
                                if (data.citations && data.citations.length > 0) {
                                    streamCitations = data.citations;
                                }
                            }
                        } catch (err) {
                            console.warn('Error parsing SSE event:', err);
                        }
                    }
                }
            }
        } catch (err) {
            if (err.name === 'AbortError') {
                if (!accumulatedResponse) {
                    assistantPlaceholder.setError('Response stopped by user.');
                }
            } else {
                assistantPlaceholder.setError(`Connection Error: ${err.message}`);
            }
        }

        // Finalize assistant message
        const cleanedText = this.stripThinkTags(accumulatedResponse).trim();
        assistantPlaceholder.finish(cleanedText, streamCitations, elapsedSeconds);

        // Save assistant response to session
        this.currentMessages.push({
            role: 'assistant',
            content: cleanedText,
            citations: streamCitations,
            elapsed_s: elapsedSeconds
        });

        // Update stored session
        const currentSess = this.sessions.find(s => s.id === this.currentSessionId);
        if (currentSess) {
            currentSess.messages = [...this.currentMessages];
            this.saveSessions();
        }

        this.renderHistory();
        this.finalizeStream();
    }

    stopGeneration() {
        if (this.abortController) {
            this.abortController.abort();
            this.abortController = null;
        }
        this.finalizeStream();
    }

    finalizeStream() {
        this.isStreaming = false;
        this.btnStopStream.style.display = 'none';
        this.btnSend.style.display = 'flex';
        this.btnSend.disabled = !this.chatInput.value.trim();
        this.chatInput.focus();
    }

    /* ==========================================================================
       UI RENDERING HELPERS
       ========================================================================== */
    appendUserMessageUI(text) {
        const row = document.createElement('div');
        row.className = 'message-row user';
        row.innerHTML = `
            <div class="message-content-wrap">
                <div class="user-bubble">${this.escapeHTML(text)}</div>
            </div>
        `;
        this.messagesContainer.appendChild(row);
        this.scrollToBottom();
    }

    appendAIMessageUI(markdownText, citations = [], elapsed = null) {
        const row = document.createElement('div');
        row.className = 'message-row ai';

        const cleaned = this.stripThinkTags(markdownText);
        const parsedHTML = DOMPurify.sanitize(marked.parse(cleaned));

        row.innerHTML = `
            <div class="ai-avatar">🎓</div>
            <div class="message-content-wrap">
                <div class="ai-bubble">${parsedHTML}</div>
                <div class="ai-meta-row"></div>
            </div>
        `;

        const metaRow = row.querySelector('.ai-meta-row');

        // Citations Pill
        if (citations && citations.length > 0) {
            const btnSources = document.createElement('button');
            btnSources.className = 'btn-citations-pill';
            btnSources.innerHTML = `
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>
                <span>Sources (${citations.length})</span>
            `;
            btnSources.addEventListener('click', () => {
                this.openCitationsSheet(citations);
            });
            metaRow.appendChild(btnSources);
        }

        // Elapsed time
        if (elapsed) {
            const timeSpan = document.createElement('span');
            timeSpan.className = 'meta-stats';
            timeSpan.textContent = `· ${elapsed}s`;
            metaRow.appendChild(timeSpan);
        }

        // Actions: Copy & Speak
        const actionsBar = document.createElement('div');
        actionsBar.className = 'message-actions-bar';

        const btnCopy = document.createElement('button');
        btnCopy.className = 'btn-msg-action';
        btnCopy.innerHTML = `
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
            <span>Copy</span>
        `;
        btnCopy.addEventListener('click', () => {
            navigator.clipboard.writeText(cleaned);
            btnCopy.querySelector('span').textContent = 'Copied!';
            setTimeout(() => btnCopy.querySelector('span').textContent = 'Copy', 2000);
        });
        actionsBar.appendChild(btnCopy);

        if (this.speechSynthesis) {
            const btnSpeak = document.createElement('button');
            btnSpeak.className = 'btn-msg-action';
            btnSpeak.innerHTML = `
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"></path></svg>
                <span>Speak</span>
            `;
            btnSpeak.addEventListener('click', () => {
                this.toggleSpeech(cleaned, btnSpeak);
            });
            actionsBar.appendChild(btnSpeak);
        }

        metaRow.appendChild(actionsBar);
        this.messagesContainer.appendChild(row);
    }

    createAIBubblePlaceholder() {
        const row = document.createElement('div');
        row.className = 'message-row ai';
        row.innerHTML = `
            <div class="ai-avatar">🎓</div>
            <div class="message-content-wrap">
                <div class="ai-bubble">
                    <div class="typing-indicator">
                        <span class="typing-dot"></span>
                        <span class="typing-dot"></span>
                        <span class="typing-dot"></span>
                    </div>
                </div>
                <div class="ai-meta-row"></div>
            </div>
        `;
        this.messagesContainer.appendChild(row);
        this.scrollToBottom();

        const bubble = row.querySelector('.ai-bubble');
        const metaRow = row.querySelector('.ai-meta-row');

        return {
            update: (accumulated) => {
                const clean = this.stripThinkTags(accumulated);
                bubble.innerHTML = DOMPurify.sanitize(marked.parse(clean));
            },
            setError: (errMsg) => {
                bubble.innerHTML = `<span style="color: #dc2626;">⚠️ ${this.escapeHTML(errMsg)}</span>`;
            },
            finish: (finalMarkdown, citations = [], elapsed = null) => {
                if (!finalMarkdown) {
                    if (!bubble.querySelector('span[style]')) {
                        bubble.innerHTML = '<em style="color: var(--text-muted);">No response generated.</em>';
                    }
                    return;
                }

                bubble.innerHTML = DOMPurify.sanitize(marked.parse(finalMarkdown));

                // Add sources pill
                if (citations && citations.length > 0) {
                    const btnSources = document.createElement('button');
                    btnSources.className = 'btn-citations-pill';
                    btnSources.innerHTML = `
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>
                        <span>Sources (${citations.length})</span>
                    `;
                    btnSources.addEventListener('click', () => {
                        this.openCitationsSheet(citations);
                    });
                    metaRow.appendChild(btnSources);
                }

                // Elapsed time
                if (elapsed) {
                    const timeSpan = document.createElement('span');
                    timeSpan.className = 'meta-stats';
                    timeSpan.textContent = `· ${elapsed}s`;
                    metaRow.appendChild(timeSpan);
                }

                // Copy action
                const actionsBar = document.createElement('div');
                actionsBar.className = 'message-actions-bar';

                const btnCopy = document.createElement('button');
                btnCopy.className = 'btn-msg-action';
                btnCopy.innerHTML = `
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
                    <span>Copy</span>
                `;
                btnCopy.addEventListener('click', () => {
                    navigator.clipboard.writeText(finalMarkdown);
                    btnCopy.querySelector('span').textContent = 'Copied!';
                    setTimeout(() => btnCopy.querySelector('span').textContent = 'Copy', 2000);
                });
                actionsBar.appendChild(btnCopy);

                // Speech
                if (this.speechSynthesis) {
                    const btnSpeak = document.createElement('button');
                    btnSpeak.className = 'btn-msg-action';
                    btnSpeak.innerHTML = `
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"></path></svg>
                        <span>Speak</span>
                    `;
                    btnSpeak.addEventListener('click', () => {
                        this.toggleSpeech(finalMarkdown, btnSpeak);
                    });
                    actionsBar.appendChild(btnSpeak);
                }

                metaRow.appendChild(actionsBar);
            }
        };
    }

    scrollToBottom() {
        requestAnimationFrame(() => {
            if (this.chatViewport) {
                this.chatViewport.scrollTop = this.chatViewport.scrollHeight;
            }
        });
    }

    stripThinkTags(text) {
        if (!text) return '';
        return text
            .replace(/<think>[\s\S]*?<\/think>/gi, '')
            .replace(/<think>[\s\S]*/gi, '')
            .trim();
    }

    escapeHTML(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    toggleSpeech(text, btn) {
        if (!this.speechSynthesis) return;

        if (this.speechSynthesis.speaking) {
            this.speechSynthesis.cancel();
            btn.querySelector('span').textContent = 'Speak';
            return;
        }

        // Strip markdown syntax for natural speech
        const cleanSpeech = text
            .replace(/[*_#`~\[\]\(\)]/g, '')
            .replace(/\n+/g, ' ');

        this.currentUtterance = new SpeechSynthesisUtterance(cleanSpeech);
        this.currentUtterance.rate = 1.0;
        this.currentUtterance.pitch = 1.0;

        this.currentUtterance.onend = () => {
            btn.querySelector('span').textContent = 'Speak';
        };

        this.currentUtterance.onerror = () => {
            btn.querySelector('span').textContent = 'Speak';
        };

        btn.querySelector('span').textContent = 'Stop';
        this.speechSynthesis.speak(this.currentUtterance);
    }

    /* ==========================================================================
       CITATIONS SHEET MODAL
       ========================================================================== */
    openCitationsSheet(citations) {
        this.citationsList.innerHTML = '';
        if (!citations || citations.length === 0) {
            this.citationsList.innerHTML = '<div class="history-empty">No source details available</div>';
        } else {
            for (const c of citations) {
                const card = document.createElement('div');
                card.className = 'citation-card';
                card.innerHTML = `
                    <div class="citation-card-header">
                        <span class="citation-note-title">📖 ${this.escapeHTML(c.note_title || 'College Record')}</span>
                        <span class="citation-score-badge">Match: ${Math.round((c.score || 0) * 100)}%</span>
                    </div>
                    <div class="citation-section-path">Section: ${this.escapeHTML(c.heading_path || c.section || 'General')}</div>
                    <div class="citation-preview">${this.escapeHTML(c.preview || 'Context snippet')}</div>
                `;
                this.citationsList.appendChild(card);
            }
        }
        this.citationsModal.classList.add('open');
    }

    closeCitationsSheet() {
        this.citationsModal.classList.remove('open');
    }

    /* ==========================================================================
       SETTINGS & SYSTEM STATUS
       ========================================================================== */
    async fetchSystemStatus() {
        try {
            const resp = await fetch('/api/status');
            if (!resp.ok) return;
            const data = await resp.json();

            const health = data.ollama?.health;
            if (health?.status === 'online') {
                this.statusDot.className = 'status-indicator-dot online';
                this.statusModel.textContent = 'Campus Knowledge Portal';
                this.statusSub.textContent = 'System Active · Online';
                if (this.headerBadge) {
                    this.headerBadge.querySelector('.badge-label').textContent = 'Official Jubilee Guide';
                }
            } else {
                this.statusDot.className = 'status-indicator-dot offline';
                this.statusModel.textContent = 'Campus Knowledge Portal';
                this.statusSub.textContent = 'Reconnecting...';
                if (this.headerBadge) {
                    this.headerBadge.querySelector('.badge-label').textContent = 'Connecting...';
                }
            }
        } catch {
            this.statusDot.className = 'status-indicator-dot offline';
            this.statusModel.textContent = 'Campus Knowledge Portal';
            this.statusSub.textContent = 'Offline';
            if (this.headerBadge) {
                this.headerBadge.querySelector('.badge-label').textContent = 'Offline';
            }
        }
    }

    openSettings() {
        this.settingsModal.classList.add('open');
        this.connectionFeedback.textContent = '';
        this.syncStatusMsg.textContent = '';
        this.loadSettingsForm();
        this.loadAvailableModels();
        this.closeSidebarOnMobile();
    }

    closeSettings() {
        this.settingsModal.classList.remove('open');
    }

    async loadSettingsForm() {
        try {
            const resp = await fetch('/api/status');
            if (!resp.ok) return;
            const data = await resp.json();

            if (this.settingOllamaUrl) this.settingOllamaUrl.value = data.ollama?.base_url || 'http://100.117.204.55:11434';
            if (this.settingThinkingMode) this.settingThinkingMode.checked = (data.config?.thinking === true);
            if (this.settingStrictGuardrail) this.settingStrictGuardrail.checked = (data.config?.strict_mode !== false);
            if (this.settingTemperature) {
                this.settingTemperature.value = data.config?.temperature ?? 0.2;
                this.tempValueDisplay.textContent = data.config?.temperature ?? 0.2;
            }
        } catch (e) {
            console.warn('Failed to load settings data:', e);
        }
    }

    async loadAvailableModels() {
        try {
            const resp = await fetch('/api/models');
            if (!resp.ok) return;
            const data = await resp.json();

            this.settingOllamaModel.innerHTML = '';
            if (data.models && data.models.length > 0) {
                for (const m of data.models) {
                    const opt = document.createElement('option');
                    opt.value = m.name;
                    const gb = (m.size / (1024 * 1024 * 1024)).toFixed(1);
                    opt.textContent = `${m.name} (${gb} GB)`;
                    if (m.name === data.active) opt.selected = true;
                    this.settingOllamaModel.appendChild(opt);
                }
            } else {
                const opt = document.createElement('option');
                opt.value = data.active || 'qwen3:8b';
                opt.textContent = `${data.active || 'qwen3:8b'} (Active)`;
                this.settingOllamaModel.appendChild(opt);
            }
        } catch (e) {
            console.warn('Failed to load models list:', e);
        }
    }

    async testOllamaConnection() {
        const url = this.settingOllamaUrl.value.trim();
        if (!url) return;

        this.connectionFeedback.textContent = 'Testing connection...';
        this.connectionFeedback.className = 'connection-feedback';

        try {
            const resp = await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ ollama_base_url: url })
            });
            const data = await resp.json();
            const health = data.ollama?.health;

            if (health?.status === 'online') {
                this.connectionFeedback.textContent = `✓ Connected! Ollama ${health.version} (${health.latency_ms}ms ping)`;
                this.connectionFeedback.className = 'connection-feedback success';
                this.loadAvailableModels();
                this.fetchSystemStatus();
            } else {
                this.connectionFeedback.textContent = `✗ ${health?.message || 'Cannot reach host'}`;
                this.connectionFeedback.className = 'connection-feedback error';
            }
        } catch (err) {
            this.connectionFeedback.textContent = `✗ Connection error: ${err.message}`;
            this.connectionFeedback.className = 'connection-feedback error';
        }
    }

    async saveSettings() {
        const payload = {
            ollama_base_url: this.settingOllamaUrl.value.trim(),
            ollama_model: this.settingOllamaModel.value,
            ollama_thinking: this.settingThinkingMode.checked,
            strict_college_guardrail: this.settingStrictGuardrail.checked,
            temperature: parseFloat(this.settingTemperature.value)
        };

        try {
            const resp = await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (resp.ok) {
                this.closeSettings();
                this.fetchSystemStatus();
            }
        } catch (e) {
            alert('Failed to save settings: ' + e.message);
        }
    }

    async reindexVault() {
        this.btnReindexVault.disabled = true;
        const origContent = this.btnReindexVault.innerHTML;
        this.btnReindexVault.innerHTML = '<span>Syncing Knowledge Graph...</span>';
        this.syncStatusMsg.textContent = '';

        try {
            const resp = await fetch('/api/reindex', { method: 'POST' });
            const data = await resp.json();
            this.syncStatusMsg.textContent = `✓ Synchronized! ${data.stats.total_notes} documents, ${data.stats.total_chunks} semantic chunks, ${data.stats.total_links} graph edges.`;
            this.btnReindexVault.innerHTML = '<span>✓ Complete</span>';
            setTimeout(() => {
                this.btnReindexVault.innerHTML = origContent;
                this.btnReindexVault.disabled = false;
            }, 3000);
        } catch (e) {
            this.syncStatusMsg.textContent = `✗ Error: ${e.message}`;
            this.btnReindexVault.innerHTML = origContent;
            this.btnReindexVault.disabled = false;
        }
    }

    /* ==========================================================================
       SIDEBAR & MOBILE HELPERS
       ========================================================================== */
    toggleSidebar() {
        this.sidebar.classList.toggle('open');
        this.sidebarBackdrop.classList.toggle('active', this.sidebar.classList.contains('open'));
    }

    closeSidebarOnMobile() {
        if (window.innerWidth <= 768) {
            this.sidebar.classList.remove('open');
            this.sidebarBackdrop.classList.remove('active');
        }
    }

    /* ==========================================================================
       EVENT BINDINGS
       ========================================================================== */
    bindEvents() {
        // Chat Form Submission
        this.chatForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.sendMessage();
        });

        // Input Auto-resizing & Enter key handling
        this.chatInput.addEventListener('input', () => {
            this.btnSend.disabled = !this.chatInput.value.trim() || this.isStreaming;
            this.chatInput.style.height = 'auto';
            this.chatInput.style.height = Math.min(this.chatInput.scrollHeight, 160) + 'px';
        });

        this.chatInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Stop stream
        this.btnStopStream.addEventListener('click', () => {
            this.stopGeneration();
        });

        // Sidebar Actions
        this.btnNewChat.addEventListener('click', () => this.startNewChat());
        this.btnHeaderNewChat.addEventListener('click', () => this.startNewChat());
        this.btnClearHistory.addEventListener('click', () => this.clearAllHistory());
        this.btnToggleSidebar.addEventListener('click', () => this.toggleSidebar());
        this.sidebarCloseBtn.addEventListener('click', () => this.toggleSidebar());
        this.sidebarBackdrop.addEventListener('click', () => this.toggleSidebar());

        // Citations Sheet
        this.btnCloseCitations.addEventListener('click', () => this.closeCitationsSheet());
        this.citationsModal.addEventListener('click', (e) => {
            if (e.target === this.citationsModal) this.closeCitationsSheet();
        });

        // Settings Modal
        this.btnOpenSettings.addEventListener('click', () => this.openSettings());
        this.btnCloseSettings.addEventListener('click', () => this.closeSettings());
        this.btnCancelSettings.addEventListener('click', () => this.closeSettings());
        this.btnSaveSettings.addEventListener('click', () => this.saveSettings());
        this.btnTestConnection.addEventListener('click', () => this.testOllamaConnection());
        this.btnRefreshModels.addEventListener('click', () => this.loadAvailableModels());
        this.btnReindexVault.addEventListener('click', () => this.reindexVault());
        this.settingsModal.addEventListener('click', (e) => {
            if (e.target === this.settingsModal) this.closeSettings();
        });

        this.settingTemperature.addEventListener('input', (e) => {
            this.tempValueDisplay.textContent = e.target.value;
        });

        // Keyboard Shortcuts
        document.addEventListener('keydown', (e) => {
            if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
                e.preventDefault();
                this.startNewChat();
            } else if (e.key === 'Escape') {
                this.closeSettings();
                this.closeCitationsSheet();
                this.closeSidebarOnMobile();
            }
        });

        // Detect user scroll up in viewport
        this.chatViewport.addEventListener('scroll', () => {
            const distanceToBottom = this.chatViewport.scrollHeight - this.chatViewport.scrollTop - this.chatViewport.clientHeight;
            this.userScrolledUp = distanceToBottom > 80;
        });
    }
}

/* ==========================================================================
   APPLICATION ENTRY POINT
   ========================================================================== */
document.addEventListener('DOMContentLoaded', () => {
    window.jubileeApp = new JubileeApp();
});
