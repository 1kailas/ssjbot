// ==========================================================================
// COLLEGE JUBILEE AI ASSISTANT (SSJ-V3) - PROFESSIONAL APPLICATION CONTROLLER
// ==========================================================================

class JubileeApp {
    constructor() {
        this.history = [];
        this.sessions = this.loadStoredSessions();
        this.currentSessionId = Date.now().toString();
        this.isVoiceReadingEnabled = false;
        this.activeNotePath = null;
        this.isEditingVaultNote = false;

        // Cache DOM elements
        this.appSidebar = document.getElementById('appSidebar');
        this.messagesContainer = document.getElementById('messagesContainer');
        this.chatQueryInput = document.getElementById('chatQueryInput');
        this.mainChatForm = document.getElementById('mainChatForm');
        this.btnSendMessage = document.getElementById('btnSendMessage');
        this.btnVoiceReadToggle = document.getElementById('btnVoiceReadToggle');
        this.chatHistoryList = document.getElementById('chatHistoryList');
        
        this.citationsCardsList = document.getElementById('citationsCardsList');
        this.sourcesCounterBadge = document.getElementById('sourcesCounterBadge');
        this.connectedTopicsBox = document.getElementById('connectedTopicsBox');
        this.connectedNotesCloud = document.getElementById('connectedNotesCloud');
        
        this.initSidebar();
        this.initTabs();
        this.initChat();
        this.initTimeline();
        this.initVaultExplorer();
        this.renderHistoryList();
    }

    // --- SIDEBAR & SESSION MANAGEMENT ---
    initSidebar() {
        document.getElementById('btnToggleSidebar')?.addEventListener('click', () => {
            this.appSidebar?.classList.toggle('collapsed');
        });

        document.getElementById('btnMobileMenu')?.addEventListener('click', () => {
            this.appSidebar?.classList.toggle('mobile-open');
        });

        document.getElementById('btnNewChat')?.addEventListener('click', () => {
            this.startNewChat();
        });

        document.getElementById('btnClearHistory')?.addEventListener('click', () => {
            if (confirm('Clear all conversation history?')) {
                this.sessions = [];
                localStorage.removeItem('jubilee_chat_sessions');
                this.renderHistoryList();
                this.startNewChat();
            }
        });

        // Fast Topic jump buttons
        document.querySelectorAll('.nav-item-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const topic = btn.getAttribute('data-topic');
                this.handleTopicJump(topic);
            });
        });
    }

    handleTopicJump(topic) {
        // Switch to Chat tab
        const chatTab = document.querySelector('.seg-tab[data-view="chat"]');
        if (chatTab) chatTab.click();

        const prompts = {
            'schedule': 'What is the full schedule for Day 1, Day 2, and Day 3 of the Jubilee?',
            'inauguration': 'Tell me about the Inauguration Ceremony and Chief Guest Dr. A. S. Kiran.',
            'cultural': 'Where and when is the Grand Cultural Night happening and who is performing?',
            'hackathon': 'What are the rules, tracks, and prizes for the 24-Hour Jubilee Hackathon?',
            'history': 'Tell me about the founding year, milestones, and NAAC A++ accreditation of our college.',
            'venues': 'Give me an overview of the main campus venues: Main Auditorium, OAT, Sports Complex, and Gates.',
            'faq': 'What are the essential guidelines for dress code, ID badges, accommodation, and parking?'
        };

        if (prompts[topic]) {
            this.chatQueryInput.value = prompts[topic];
            this.sendMessage();
        }
    }

    startNewChat() {
        this.history = [];
        this.currentSessionId = Date.now().toString();
        
        // Reset messages view to hero
        this.messagesContainer.innerHTML = `
            <div class="jubilee-hero-card" id="jubileeHero">
                <div class="hero-badge">
                    <i class="fa-solid fa-certificate"></i>
                    <span>25TH SILVER JUBILEE CELEBRATION</span>
                </div>
                <h2 class="hero-title">Honoring Legacy, Igniting the Future</h2>
                <p class="hero-desc">
                    Welcome to the official <strong>College Jubilee AI Assistant</strong>. Ask any question regarding our celebration schedule, historical milestones, dignitaries, departments, cultural concerts, and campus facilities.
                </p>
                <div class="hero-stats-row">
                    <div class="hero-stat-card"><div class="stat-num">25+</div><div class="stat-label">Years of Excellence</div></div>
                    <div class="hero-stat-card"><div class="stat-num">3 Days</div><div class="stat-label">Oct 24 - 26, 2024</div></div>
                    <div class="hero-stat-card"><div class="stat-num">NAAC A++</div><div class="stat-label">Institutional Rank</div></div>
                    <div class="hero-stat-card"><div class="stat-num">₹15L+</div><div class="stat-label">Prize Pool</div></div>
                </div>
                <div class="prompt-cards-grid">
                    <button class="action-prompt-card" data-prompt="What is the complete schedule and timeline for Day 1 of the Jubilee?">
                        <div class="prompt-card-icon" style="color: #F59E0B; background: rgba(245, 158, 11, 0.12);"><i class="fa-solid fa-calendar-day"></i></div>
                        <div class="prompt-card-body"><div class="prompt-card-title">Day 1 Inauguration Schedule</div><div class="prompt-card-sub">Timings, lamp lighting & keynotes</div></div>
                    </button>
                    <button class="action-prompt-card" data-prompt="Who is the Chief Guest for the Inauguration Ceremony and what are their credentials?">
                        <div class="prompt-card-icon" style="color: #3B82F6; background: rgba(59, 130, 246, 0.12);"><i class="fa-solid fa-user-tie"></i></div>
                        <div class="prompt-card-body"><div class="prompt-card-title">Chief Guest Profile</div><div class="prompt-card-sub">ISRO Visionary Dr. A. S. Kiran</div></div>
                    </button>
                    <button class="action-prompt-card" data-prompt="Where and when is the Grand Cultural Night happening, and who is performing?">
                        <div class="prompt-card-icon" style="color: #EC4899; background: rgba(236, 72, 153, 0.12);"><i class="fa-solid fa-microphone-lines"></i></div>
                        <div class="prompt-card-body"><div class="prompt-card-title">Grand Cultural Concert</div><div class="prompt-card-sub">Celebrity concert at Open Air Theatre</div></div>
                    </button>
                    <button class="action-prompt-card" data-prompt="What are the details, tracks, and cash prizes for the 24-Hour Jubilee Hackathon?">
                        <div class="prompt-card-icon" style="color: #10B981; background: rgba(16, 185, 129, 0.12);"><i class="fa-solid fa-laptop-code"></i></div>
                        <div class="prompt-card-body"><div class="prompt-card-title">24-Hour Hackathon</div><div class="prompt-card-sub">AI & IoT tracks, ₹1.5L 1st prize</div></div>
                    </button>
                </div>
            </div>
        `;

        this.initHeroPromptCards();
        this.resetCitationsSidebar();
    }

    loadStoredSessions() {
        try {
            return JSON.parse(localStorage.getItem('jubilee_chat_sessions') || '[]');
        } catch (e) {
            return [];
        }
    }

    saveSession(firstQuery) {
        const existing = this.sessions.find(s => s.id === this.currentSessionId);
        if (!existing) {
            this.sessions.unshift({
                id: this.currentSessionId,
                title: firstQuery.slice(0, 32) + (firstQuery.length > 32 ? '...' : ''),
                time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            });
            if (this.sessions.length > 20) this.sessions.pop();
            localStorage.setItem('jubilee_chat_sessions', JSON.stringify(this.sessions));
            this.renderHistoryList();
        }
    }

    renderHistoryList() {
        if (!this.chatHistoryList) return;
        this.chatHistoryList.innerHTML = '';
        
        if (this.sessions.length === 0) {
            this.chatHistoryList.innerHTML = `<span style="font-size: 0.72rem; color: var(--text-muted); padding: 6px 10px;">No recent inquiries</span>`;
            return;
        }

        this.sessions.forEach(s => {
            const btn = document.createElement('button');
            btn.className = 'history-item-btn';
            btn.innerHTML = `
                <span><i class="fa-regular fa-message" style="margin-right: 6px; opacity: 0.6;"></i>${this.escapeHtml(s.title)}</span>
                <span style="font-size: 0.65rem; opacity: 0.5;">${s.time}</span>
            `;
            btn.addEventListener('click', () => {
                this.chatQueryInput.value = s.title;
                this.chatQueryInput.focus();
            });
            this.chatHistoryList.appendChild(btn);
        });
    }

    // --- TAB SWITCHING ---
    initTabs() {
        const tabs = document.querySelectorAll('.seg-tab');
        tabs.forEach(tab => {
            tab.addEventListener('click', () => {
                tabs.forEach(t => t.classList.remove('active'));
                tab.classList.add('active');

                const targetView = tab.getAttribute('data-view');
                document.querySelectorAll('.viewport-view').forEach(v => v.classList.remove('active'));
                
                const activeEl = document.getElementById(`view-${targetView}`);
                if (activeEl) activeEl.classList.add('active');

                if (targetView === 'graph' && window.graphVisualizer) {
                    window.graphVisualizer.resize();
                    window.graphVisualizer.loadGraphData();
                } else if (targetView === 'vault') {
                    this.loadVaultTree();
                } else if (targetView === 'timeline') {
                    this.renderTimelineDay(1);
                }
            });
        });
    }

    // --- CHAT & STREAMING LOGIC ---
    initChat() {
        this.initHeroPromptCards();

        this.mainChatForm?.addEventListener('submit', (e) => {
            e.preventDefault();
            this.sendMessage();
        });

        this.chatQueryInput?.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Voice TTS Toggle
        this.btnVoiceReadToggle?.addEventListener('click', () => {
            this.isVoiceReadingEnabled = !this.isVoiceReadingEnabled;
            this.btnVoiceReadToggle.classList.toggle('active', this.isVoiceReadingEnabled);
        });
    }

    initHeroPromptCards() {
        document.querySelectorAll('.action-prompt-card').forEach(card => {
            card.addEventListener('click', () => {
                const prompt = card.getAttribute('data-prompt');
                if (prompt) {
                    this.chatQueryInput.value = prompt;
                    this.sendMessage();
                }
            });
        });
    }

    appendUserMessage(text) {
        const hero = document.getElementById('jubileeHero');
        if (hero) hero.remove();

        const row = document.createElement('div');
        row.className = 'message-bubble-row user';
        row.innerHTML = `
            <div class="bubble-content-wrap">
                <div class="bubble-body">${this.escapeHtml(text)}</div>
            </div>
            <div class="bubble-avatar"><i class="fa-solid fa-user"></i></div>
        `;
        this.messagesContainer.appendChild(row);
        this.scrollToBottom();
    }

    appendAssistantPlaceholder() {
        const row = document.createElement('div');
        row.className = 'message-bubble-row bot';
        row.innerHTML = `
            <div class="bubble-avatar"><i class="fa-solid fa-crown"></i></div>
            <div class="bubble-content-wrap">
                <div class="bubble-body markdown-rendered">
                    <span class="typing-pulse"><i class="fa-solid fa-circle-notch fa-spin"></i> Retrieving college records & traversing graph...</span>
                </div>
                <div class="bubble-meta-bar">
                    <span>Jubilee Knowledge Engine (SSJ-V3)</span>
                    <button class="btn-meta-action btn-copy" title="Copy message"><i class="fa-regular fa-copy"></i> Copy</button>
                    <button class="btn-meta-action btn-speak" title="Read Aloud"><i class="fa-solid fa-volume-high"></i> Speak</button>
                </div>
            </div>
        `;
        this.messagesContainer.appendChild(row);
        this.scrollToBottom();

        const bubble = row.querySelector('.bubble-body');
        const copyBtn = row.querySelector('.btn-copy');
        const speakBtn = row.querySelector('.btn-speak');
        let accumulatedText = '';

        copyBtn.addEventListener('click', () => {
            navigator.clipboard.writeText(accumulatedText);
            copyBtn.innerHTML = '<i class="fa-solid fa-check"></i> Copied!';
            setTimeout(() => copyBtn.innerHTML = '<i class="fa-regular fa-copy"></i> Copy', 2000);
        });

        speakBtn.addEventListener('click', () => {
            this.speakText(accumulatedText);
        });

        return {
            updateText: (token) => {
                accumulatedText += token;
                const cleanText = accumulatedText.replace(/<think>[\s\S]*?<\/think>/gi, '').replace(/<think>[\s\S]*/gi, '').trimStart();
                bubble.innerHTML = DOMPurify.sanitize(marked.parse(cleanText));
                this.scrollToBottom();
            },
            setError: (errMsg) => {
                bubble.innerHTML = `<div style="color: #EF4444;"><i class="fa-solid fa-triangle-exclamation"></i> ${this.escapeHtml(errMsg)}</div>`;
            },
            finish: () => {
                const cleanText = accumulatedText.replace(/<think>[\s\S]*?<\/think>/gi, '').replace(/<think>[\s\S]*/gi, '').trim();
                if (!cleanText) {
                    bubble.innerHTML = '<em>No response generated.</em>';
                } else {
                    bubble.innerHTML = DOMPurify.sanitize(marked.parse(cleanText));
                    if (this.isVoiceReadingEnabled) {
                        this.speakText(cleanText);
                    }
                }
            },
            getText: () => accumulatedText.replace(/<think>[\s\S]*?<\/think>/gi, '').replace(/<think>[\s\S]*/gi, '').trim()
        };
    }

    async sendMessage() {
        const query = this.chatQueryInput.value.trim();
        if (!query) return;

        this.saveSession(query);
        this.chatQueryInput.value = '';
        this.chatQueryInput.style.height = 'auto';
        this.btnSendMessage.disabled = true;

        this.appendUserMessage(query);
        const assistantMsg = this.appendAssistantPlaceholder();

        try {
            const resp = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: query,
                    history: this.history
                })
            });

            if (!resp.ok) {
                assistantMsg.setError(`Server Error: HTTP ${resp.status}`);
                this.btnSendMessage.disabled = false;
                return;
            }

            const reader = resp.body.getReader();
            const decoder = new TextDecoder('utf-8');
            let buffer = '';

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n\n');
                buffer = lines.pop();

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.substring(6));
                            if (data.type === 'start') {
                                if (data.citations) this.renderCitations(data.citations);
                                if (data.graph_notes) this.renderConnectedNotes(data.graph_notes);
                            } else if (data.type === 'chunk') {
                                assistantMsg.updateText(data.content);
                            } else if (data.type === 'error') {
                                assistantMsg.setError(data.error);
                            } else if (data.type === 'end') {
                                assistantMsg.finish();
                                if (data.citations && data.citations.length > 0) this.renderCitations(data.citations);
                                if (data.graph_notes) this.renderConnectedNotes(data.graph_notes);
                            }
                        } catch (e) {
                            console.error('Error parsing SSE event:', e);
                        }
                    }
                }
            }

            assistantMsg.finish();
            this.history.push({ role: 'user', content: query });
            this.history.push({ role: 'assistant', content: assistantMsg.getText() });

        } catch (err) {
            assistantMsg.setError('Network communication failed: ' + err.message);
        } finally {
            this.btnSendMessage.disabled = false;
            this.chatQueryInput.focus();
        }
    }

    renderCitations(citations) {
        if (!citations || citations.length === 0) {
            this.sourcesCounterBadge.textContent = '0 sources';
            this.citationsCardsList.innerHTML = `
                <div class="sidebar-empty-state">
                    <div class="empty-icon-wrap"><i class="fa-solid fa-circle-check" style="color: var(--accent-emerald);"></i></div>
                    <h4>Guardrail & System Answer</h4>
                    <p>Response served directly from verified system rules.</p>
                </div>
            `;
            return;
        }

        this.sourcesCounterBadge.textContent = `${citations.length} sources`;
        this.citationsCardsList.innerHTML = '';

        citations.forEach((c, idx) => {
            const card = document.createElement('div');
            card.className = 'citation-card-widget';
            card.innerHTML = `
                <div class="citation-widget-top">
                    <span class="citation-title-text" title="${this.escapeHtml(c.note_title)}">${this.escapeHtml(c.note_title)}</span>
                    <span class="citation-score-pill">${Math.round(c.score * 100)}% match</span>
                </div>
                <div class="citation-breadcrumb">
                    <i class="fa-solid fa-hashtag"></i>
                    <span>${this.escapeHtml(c.section || 'General')}</span>
                </div>
                <div class="citation-snippet">${this.escapeHtml(c.preview)}</div>
            `;

            card.addEventListener('click', () => {
                this.openNoteInVault(c.rel_path);
            });

            this.citationsCardsList.appendChild(card);
        });
    }

    renderConnectedNotes(graphNotes) {
        if (!graphNotes || graphNotes.length === 0) {
            this.connectedTopicsBox.style.display = 'none';
            return;
        }

        this.connectedTopicsBox.style.display = 'block';
        this.connectedNotesCloud.innerHTML = '';

        graphNotes.forEach(gn => {
            const chip = document.createElement('span');
            chip.className = 'topic-tag-chip';
            chip.innerHTML = `<i class="fa-solid fa-link" style="font-size: 0.65rem;"></i> ${this.escapeHtml(gn.title)}`;
            chip.title = gn.preview;
            chip.addEventListener('click', () => {
                this.openNoteInVault(gn.rel_path);
            });
            this.connectedNotesCloud.appendChild(chip);
        });
    }

    resetCitationsSidebar() {
        this.sourcesCounterBadge.textContent = '0 sources';
        this.citationsCardsList.innerHTML = `
            <div class="sidebar-empty-state">
                <div class="empty-icon-wrap"><i class="fa-solid fa-network-wired"></i></div>
                <h4>No Active References</h4>
                <p>When you ask a question, matching document chunks and confidence scores will appear here.</p>
            </div>
        `;
        this.connectedTopicsBox.style.display = 'none';
    }

    speakText(text) {
        if (!window.speechSynthesis) return;
        window.speechSynthesis.cancel();
        // Strip markdown characters for smooth speech
        const cleanText = text.replace(/[*#_`\[\]]/g, '').slice(0, 300);
        const utterance = new SpeechSynthesisUtterance(cleanText);
        utterance.rate = 1.0;
        window.speechSynthesis.speak(utterance);
    }

    scrollToBottom() {
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }

    escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    // --- TIMELINE TAB ---
    initTimeline() {
        document.querySelectorAll('.btn-day-tab').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.btn-day-tab').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                const day = parseInt(btn.getAttribute('data-day'), 10);
                this.renderTimelineDay(day);
            });
        });
    }

    renderTimelineDay(day) {
        const container = document.getElementById('timelineEventsContainer');
        if (!container) return;

        const timelineData = {
            1: [
                { time: '08:30 - 09:30 AM', venue: 'Registration Lounge', title: 'Delegate Registration & Kit Distribution', desc: 'Badge collection, RFID wristband issue, and commemorative Jubilee welcome bags.', tag: 'Entry' },
                { time: '09:30 - 11:30 AM', venue: 'Main Auditorium', title: 'Grand Inauguration Ceremony & Lamp Lighting', desc: 'Inaugural Address by Chief Guest Dr. A. S. Kiran (Former ISRO Chairman) and Presidential remarks.', tag: 'Inauguration' },
                { time: '11:30 - 12:00 PM', venue: 'Central Quadrangle', title: 'Jubilee High Tea & Networking', desc: 'Refreshments and networking for all dignitaries, alumni, and registered delegates.', tag: 'Hospitality' },
                { time: '12:00 - 01:30 PM', venue: 'Main Auditorium', title: 'Keynote Address: "AI & Next-Gen Frontiers"', desc: 'Distinguished lecture by Dr. Priya Sharma on autonomous intelligent systems.', tag: 'Keynote' },
                { time: '02:30 - 05:00 PM', venue: 'CSE Innovation Block', title: '24-Hour National Hackathon Kick-Off', desc: 'Over 80 top collegiate coding teams begin the 24-hour sprint for ₹1.5L prize pool.', tag: 'Hackathon' },
                { time: '06:30 - 09:00 PM', venue: 'Open Air Theatre', title: 'Classical Fusion Symphony Night', desc: '120-piece student orchestra performing classical fusion harmonies.', tag: 'Cultural' }
            ],
            2: [
                { time: '08:30 - 12:30 PM', venue: 'Sports Complex', title: 'Jubilee Sports Gala Finals', desc: 'Inter-departmental and alumni cricket, football, and athletic finals.', tag: 'Sports' },
                { time: '09:30 - 01:00 PM', venue: 'Seminar Halls A & B', title: 'National Paper Presentation Tracks', desc: 'Research presentation tracks on AI/ML, Green Energy, and Smart Cities.', tag: 'Research' },
                { time: '10:00 - 04:00 PM', venue: 'Sports Arena', title: 'Clash of Titans: RoboWars & Drone Prix', desc: '15kg combat bot arena battles and FPV obstacle drone racing.', tag: 'Robotics' },
                { time: '03:00 - 06:00 PM', venue: 'Main Auditorium', title: 'Inter-Collegiate Battle of Bands', desc: 'Top university music bands compete for the Jubilee Rock Trophy.', tag: 'Cultural' },
                { time: '06:30 - 09:30 PM', venue: 'Open Air Theatre', title: 'Stand-Up Comedy & Youth Rock Night', desc: 'Celebrity stand-up comedian performance followed by collegiate rock showcases.', tag: 'Entertainment' }
            ],
            3: [
                { time: '09:00 - 11:30 AM', venue: 'Heritage Quadrangle', title: 'Grand Alumni Homecoming & Nostalgia Walk', desc: 'Reunion of 2,000+ alumni (Batches 1999–2024), batch photos, and memories exchange.', tag: 'Alumni' },
                { time: '11:30 - 01:00 PM', venue: 'Main Auditorium', title: 'Distinguished Alumni Awards 2024', desc: 'Honoring 25 prominent leaders across tech, entrepreneurship, and public service.', tag: 'Awards' },
                { time: '01:00 - 02:30 PM', venue: 'Royal Dining Lawns', title: 'Grand Jubilee Alumni Banquet Lunch', desc: 'Multi-cuisine grand feast honoring faculty, dignitaries, and returning alumni.', tag: 'Dining' },
                { time: '02:30 - 04:30 PM', venue: 'Main Auditorium', title: 'Grand Valedictory & Prize Distribution', desc: 'Chief Guest Mr. Rajesh Gopinath presents the ₹15L championship trophies.', tag: 'Valedictory' },
                { time: '06:00 - 10:30 PM', venue: 'Open Air Theatre', title: 'GRAND CULTURAL NIGHT & CELEBRITY CONCERT', desc: 'Mega live playback concert, choreography show, laser light spectacle, and grand fireworks!', tag: 'Grand Finale' }
            ]
        };

        const events = timelineData[day] || [];
        container.innerHTML = '';

        events.forEach(evt => {
            const card = document.createElement('div');
            card.className = 'timeline-event-card';
            card.innerHTML = `
                <div class="event-time-col">
                    <span class="event-time-pill">${evt.time}</span>
                    <span class="event-venue-text"><i class="fa-solid fa-location-dot" style="color: var(--gold-primary);"></i> ${this.escapeHtml(evt.venue)}</span>
                </div>
                <div class="event-body-col">
                    <h3 class="event-title-h3">${this.escapeHtml(evt.title)}</h3>
                    <p class="event-desc-p">${this.escapeHtml(evt.desc)}</p>
                    <div class="event-tags-row">
                        <span class="event-badge-tag">${evt.tag}</span>
                        <button class="btn-ask-event" data-query="Tell me in detail about the event: ${evt.title} on Day ${day}">
                            <i class="fa-solid fa-sparkles"></i> Ask AI about this
                        </button>
                    </div>
                </div>
            `;

            card.querySelector('.btn-ask-event')?.addEventListener('click', (e) => {
                const query = e.currentTarget.getAttribute('data-query');
                const chatTab = document.querySelector('.seg-tab[data-view="chat"]');
                if (chatTab) chatTab.click();
                this.chatQueryInput.value = query;
                this.sendMessage();
            });

            container.appendChild(card);
        });
    }

    // --- VAULT EXPLORER & EDITOR ---
    initVaultExplorer() {
        const searchInput = document.getElementById('vaultFilterInput');
        searchInput?.addEventListener('input', (e) => {
            const q = e.target.value.toLowerCase();
            document.querySelectorAll('.tree-note-item').forEach(el => {
                const title = el.getAttribute('data-title')?.toLowerCase() || '';
                el.style.display = title.includes(q) ? 'flex' : 'none';
            });
        });

        document.getElementById('btnToggleNoteEdit')?.addEventListener('click', () => this.toggleVaultEditMode());
        document.getElementById('btnSaveNoteChanges')?.addEventListener('click', () => this.saveVaultNote());
        document.getElementById('btnCreateNewNote')?.addEventListener('click', () => this.promptCreateNote());
    }

    async loadVaultTree() {
        const container = document.getElementById('vaultTreeContainer');
        if (!container) return;

        try {
            const resp = await fetch('/api/notes');
            if (!resp.ok) return;
            const data = await resp.json();

            // Group notes by category
            const groups = {};
            data.notes.forEach(n => {
                const cat = n.category || 'General';
                if (!groups[cat]) groups[cat] = [];
                groups[cat].push(n);
            });

            container.innerHTML = '';
            for (const [cat, notes] of Object.entries(groups)) {
                const folder = document.createElement('div');
                folder.className = 'tree-folder';
                folder.innerHTML = `
                    <div class="folder-title"><i class="fa-regular fa-folder-open"></i> ${this.escapeHtml(cat)}</div>
                `;

                notes.forEach(n => {
                    const item = document.createElement('div');
                    item.className = 'tree-note-item';
                    item.setAttribute('data-title', n.title);
                    item.setAttribute('data-path', n.rel_path);
                    item.innerHTML = `
                        <i class="fa-regular fa-file-lines"></i>
                        <span>${this.escapeHtml(n.title)}</span>
                    `;
                    item.addEventListener('click', () => this.openNoteInVault(n.rel_path));
                    folder.appendChild(item);
                });

                container.appendChild(folder);
            }
        } catch (e) {
            console.error('Failed to load vault tree:', e);
        }
    }

    async openNoteInVault(relPath) {
        const vaultTab = document.querySelector('.seg-tab[data-view="vault"]');
        if (vaultTab && !vaultTab.classList.contains('active')) {
            vaultTab.click();
        }

        this.activeNotePath = relPath;
        document.getElementById('activeNotePathDisplay').textContent = relPath;

        document.querySelectorAll('.tree-note-item').forEach(el => {
            el.classList.toggle('active', el.getAttribute('data-path') === relPath);
        });

        try {
            const resp = await fetch(`/api/notes/${encodeURIComponent(relPath)}`);
            if (resp.ok) {
                const data = await resp.json();
                document.getElementById('vaultNotePreviewArea').innerHTML = DOMPurify.sanitize(marked.parse(data.raw_content));
                document.getElementById('vaultRawEditor').value = data.raw_content;

                this.isEditingVaultNote = false;
                document.getElementById('vaultNotePreviewArea').style.display = 'block';
                document.getElementById('vaultRawEditor').style.display = 'none';
                document.getElementById('btnToggleNoteEdit').innerHTML = '<i class="fa-solid fa-pen-to-square"></i> Edit Note';
                document.getElementById('btnSaveNoteChanges').style.display = 'none';
            }
        } catch (e) {
            console.error('Failed to fetch note:', e);
        }
    }

    toggleVaultEditMode() {
        if (!this.activeNotePath) return;
        this.isEditingVaultNote = !this.isEditingVaultNote;

        const previewArea = document.getElementById('vaultNotePreviewArea');
        const rawEditor = document.getElementById('vaultRawEditor');
        const btnToggle = document.getElementById('btnToggleNoteEdit');
        const btnSave = document.getElementById('btnSaveNoteChanges');

        if (this.isEditingVaultNote) {
            previewArea.style.display = 'none';
            rawEditor.style.display = 'block';
            btnToggle.innerHTML = '<i class="fa-solid fa-eye"></i> Preview';
            btnSave.style.display = 'inline-flex';
            rawEditor.focus();
        } else {
            previewArea.innerHTML = DOMPurify.sanitize(marked.parse(rawEditor.value));
            previewArea.style.display = 'block';
            rawEditor.style.display = 'none';
            btnToggle.innerHTML = '<i class="fa-solid fa-pen-to-square"></i> Edit Note';
            btnSave.style.display = 'none';
        }
    }

    async saveVaultNote() {
        if (!this.activeNotePath) return;
        const content = document.getElementById('vaultRawEditor').value;

        try {
            const resp = await fetch('/api/notes', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    rel_path: this.activeNotePath,
                    content: content
                })
            });

            if (resp.ok) {
                alert('✅ Note updated and Knowledge Base re-indexed!');
                this.toggleVaultEditMode();
                this.loadVaultTree();
            }
        } catch (e) {
            alert('Failed to save note: ' + e.message);
        }
    }

    async promptCreateNote() {
        const path = prompt('Enter note path (e.g. Jubilee/Special_Show.md or Dignitaries/Honored_Guest.md):');
        if (!path) return;

        const initialContent = `---
title: ${path.replace(/\.md$/, '').split('/').pop().replace(/_/g, ' ')}
tags: [jubilee, update]
category: General
---

# ${path.replace(/\.md$/, '').split('/').pop().replace(/_/g, ' ')}

Enter notes and details here. Use [[Index]] or [[Jubilee/Schedule_Day_1]] to link to other events.
`;

        try {
            const resp = await fetch('/api/notes', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    rel_path: path,
                    content: initialContent
                })
            });

            if (resp.ok) {
                await this.loadVaultTree();
                this.openNoteInVault(path);
                this.toggleVaultEditMode();
            }
        } catch (e) {
            alert('Error creating note: ' + e.message);
        }
    }
}

// Global App Bootstrapping
document.addEventListener('DOMContentLoaded', () => {
    window.graphVisualizer = new ObsidianGraphVisualizer('obsidianGraphCanvas');
    window.settingsManager = new SettingsManager();
    window.appInstance = new JubileeApp();
});
