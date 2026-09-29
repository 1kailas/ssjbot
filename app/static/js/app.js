/* ==========================================================================
   SAHRDAYA SILVER JUBILEE AI — PRODUCTION APPLICATION ENGINE
   Robust, Modular, Accessible Chat Architecture
   ========================================================================== */

// Configure DOMPurify to open links in a new tab safely
if (window.DOMPurify && DOMPurify.addHook) {
    DOMPurify.addHook('afterSanitizeAttributes', function (node) {
        if ('target' in node && node.tagName === 'A') {
            node.setAttribute('target', '_blank');
            node.setAttribute('rel', 'noopener noreferrer');
        }
    });
}

const EVENT_DETAILS_DATA = {
    jubilee: {
        badge: 'ESTD. 2002 · 25 YEARS OF EXCELLENCE',
        title: 'Sahrdaya Silver Jubilee (2002–2026)',
        prompt: 'Tell me all about Sahrdaya\'s Silver Jubilee (2002–2026), its 25-year institutional legacy, and the 10 milestone flagship projects being launched.',
        summary: 'Sahrdaya College of Engineering and Technology celebrates 25 years of educational and technological excellence (2002–2026). Managed by the Irinjalakuda Diocesan Educational Trust (IDET), the college has grown into an autonomous institution accredited with NAAC "A" Grade and NBA.',
        facts: [
            { label: 'Founded', value: '2002 · Diocese of Irinjalakuda' },
            { label: 'Status', value: 'UGC Autonomous Engineering College' },
            { label: 'Accreditation', value: 'NAAC "A" Grade · NBA Accredited' },
            { label: 'Eco Roadmap', value: 'Net-Zero Carbon Neutral Campus by 2030' }
        ],
        listTitle: '10 Milestone Flagship Projects',
        items: [
            '<strong>1. CelerSCET ERP:</strong> In-house unified academic and institutional management platform.',
            '<strong>2. Sahrdayam Social Housing:</strong> Constructing homes for underprivileged local community families.',
            '<strong>3. International Sports Complex:</strong> FIFA-standard turf, synthetic track, and multi-sport indoor courts.',
            '<strong>4. Carbon Neutral 2030:</strong> Solar power expansion, biogas generation, and institution-wide green audit.',
            '<strong>5. Smart Kerala Hackathon:</strong> State-level ideathon providing youth solutions for civic challenges.',
            '<strong>6. Advanced AI & Robotics Labs:</strong> Industry-partnered research facilities for deep tech and automation.',
            '<strong>7. Technology Business Incubator (TBI):</strong> Accelerated seed funding and incubation for campus startups.',
            '<strong>8. Community Water Project:</strong> Clean drinking water supply outreach for neighboring rural areas.',
            '<strong>9. Global Alumni Mentorship Network:</strong> Worldwide chapter endowments and student scholarships.',
            '<strong>10. Centers of Excellence:</strong> Specialized R&D units in Biomedical Engineering and Clean Tech.'
        ]
    },
    summit: {
        badge: 'MON, 28 SEPT 2026 · SAHRDAYA CAMPUS',
        title: 'IEDC Summit 2026',
        prompt: 'What is IEDC Summit 2026? Give me all the details about the event, date, venue, 29+ workshops, pitch competitions, and highlights at Sahrdaya campus.',
        summary: 'Asia\'s largest student entrepreneurship conclave, hosted by Sahrdaya College of Engineering & Technology in strategic collaboration with Kerala Startup Mission (KSUM). A gathering of 10,000+ young innovators, student founders, and tech pioneers.',
        facts: [
            { label: 'Date & Timing', value: 'Mon, 28 Sept 2026 · 07:15 AM – 09:00 PM' },
            { label: 'Attendance', value: '10,000+ delegates from 400+ institutions' },
            { label: 'Workshops', value: '29+ hands-on technology & founder masterclasses' },
            { label: 'Prize Pool', value: '₹7,00,000+ across Pitch 100 & hackathons' }
        ],
        listTitle: 'Key Summit Highlights & Activities',
        items: [
            '<strong>Hands-on Masterclasses:</strong> Generative AI, Autonomous Robotics, Web3, MedTech devices, and EV design.',
            '<strong>Pitch 100 Finale:</strong> Selected student startups pitch live in front of 50+ VCs, Angel Investors, and Seed Funds.',
            '<strong>Inker Robotics Expo:</strong> Live interactive demonstrations of humanoid robots, drones, and cobots.',
            '<strong>Startup Showcase:</strong> 80+ student and alumni technology venture stalls.',
            '<strong>Panel Discussions:</strong> Kerala startup ecosystem leaders and global tech alumni sharing insights.',
            '<strong>Pro Show Finale:</strong> Grand evening musical performance by Harisankar and live campus band.'
        ]
    },
    inauguration: {
        badge: 'SAT, 26 SEPT 2026 · 2:30 PM',
        title: 'Silver Jubilee Inaugural Ceremony',
        prompt: 'Tell me all about the Silver Jubilee Inaugural Ceremony on September 26, 2026: venue, timing, chief guests, dignitaries, and the complete 15-point program schedule.',
        summary: 'The formal grand inauguration of the year-long Silver Jubilee celebrations at Sahrdaya College of Engineering & Technology, graced by distinguished dignitaries from government, judiciary, church, and academia.',
        facts: [
            { label: 'Date & Time', value: 'Saturday, 26 September 2026 at 2:30 PM' },
            { label: 'Venue', value: 'Main Block Central Auditorium, SCET Kodakara' },
            { label: 'Chief Guest', value: 'Hon\'ble Shri V. D. Satheesan (Leader of Opposition)' },
            { label: 'Presidential Address', value: 'Mar Pauly Kannookadan (Bishop & Patron)' }
        ],
        listTitle: '15-Point Program Schedule Highlights',
        items: [
            '<strong>02:30 PM:</strong> Prayer Song by Sahrdaya Choir',
            '<strong>02:35 PM:</strong> Welcome Address by Executive Director Rev. Fr. Dr. Anto Chungath',
            '<strong>02:45 PM:</strong> Presidential Address by Patron Bishop Mar Pauly Kannookadan',
            '<strong>03:00 PM:</strong> Inauguration & Lighting of the Silver Jubilee Lamp by Chief Guest Shri V. D. Satheesan',
            '<strong>03:15 PM:</strong> Inaugural Keynote Address by Hon\'ble Chief Guest',
            '<strong>03:35 PM:</strong> Launch of Silver Jubilee Commemorative Logo & Theme Video',
            '<strong>03:45 PM:</strong> Official Unveiling of 10 Flagship Projects (CelerSCET, Sahrdayam Housing, Sports Complex)',
            '<strong>04:05 PM:</strong> Felicitation by Guest of Honour Shri K. K. Ramachandran MLA',
            '<strong>04:15 PM:</strong> Felicitation by Local Civic & Panchayat Leaders',
            '<strong>04:25 PM:</strong> Honoring Founding Members, Former Principals & Long-serving Faculty',
            '<strong>04:40 PM:</strong> Declaration of Carbon Neutral 2030 Campus Commitment',
            '<strong>04:50 PM:</strong> Presentation of Jubilee Mementos to Dignitaries',
            '<strong>05:00 PM:</strong> Vote of Thanks by Principal Dr. Nixon Kuruvila',
            '<strong>05:10 PM:</strong> National Anthem',
            '<strong>05:15 PM:</strong> High Tea & Commemorative Photo Session'
        ]
    }
};

class JubileeApp {
    constructor() {
        /* --- State --- */
        this.appVersion = '2.2.0';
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

        this.chatForm = document.getElementById('chatForm');
        this.chatInput = document.getElementById('chatInput');
        this.btnSend = document.getElementById('btnSend');
        this.btnStopStream = document.getElementById('btnStopStream');

        /* Inline Ghost Autocomplete & Predictive Text */
        this.chatInputGhost = document.getElementById('chatInputGhost');
        this.btnGhostAccept = document.getElementById('btnGhostAccept');
        this.ghostContinuation = '';
        this.ghostDebounceTimer = null;
        this.ghostAbortController = null;
        this.ghostCache = new Map();

        this.btnNewChat = document.getElementById('btnNewChat');
        this.btnClearHistory = document.getElementById('btnClearHistory');
        this.historyList = document.getElementById('historyList');

        this.statusDot = document.getElementById('statusDot');
        this.statusModel = document.getElementById('statusModel');
        this.statusSub = document.getElementById('statusSub');

        /* Citations Drawer */
        this.citationsModal = document.getElementById('citationsModal');
        this.citationsList = document.getElementById('citationsList');
        this.btnCloseCitations = document.getElementById('btnCloseCitations');

        /* Event Details Modal */
        this.eventDetailsModal = document.getElementById('eventDetailsModal');
        this.detailsModalBadge = document.getElementById('detailsModalBadge');
        this.detailsModalTitle = document.getElementById('detailsModalTitle');
        this.detailsModalBody = document.getElementById('detailsModalBody');
        this.btnCloseDetailsModal = document.getElementById('btnCloseDetailsModal');
        this.btnCloseDetailsFooter = document.getElementById('btnCloseDetailsFooter');
        this.btnDetailsAskAI = document.getElementById('btnDetailsAskAI');
        this.currentDetailsTopic = null;

        /* Campus Map Modal */
        this.mapModal = document.getElementById('mapModal');
        this.btnCampusMap = document.getElementById('btnCampusMap');
        this.btnCloseMap = document.getElementById('btnCloseMap');
        this.btnCloseMapFooter = document.getElementById('btnCloseMapFooter');

        /* Header Home & Navigation */
        this.btnHeaderHome = document.getElementById('btnHeaderHome');
        this.btnSidebarHome = document.getElementById('btnSidebarHome');
        this.sidebarBrand = document.getElementById('sidebarBrand');
        this.enableHomeButton = true;
        this.enableSidebarHome = true;
        this.homeUrl = '';

        /* Settings Modal */
        this.settingsModal = document.getElementById('settingsModal');
        this.btnOpenSettings = document.getElementById('btnOpenSettings');
        this.btnCloseSettings = document.getElementById('btnCloseSettings');
        this.btnCancelSettings = document.getElementById('btnCancelSettings');
        this.btnSaveSettings = document.getElementById('btnSaveSettings');
        this.btnTestConnection = document.getElementById('btnTestConnection');
        this.btnRefreshModels = document.getElementById('btnRefreshModels');
        this.btnReindexVault = document.getElementById('btnReindexVault');

        this.settingShowPortal = document.getElementById('settingShowPortal');
        this.systemStatus = document.getElementById('systemStatus');
        this.statusClickCount = 0;
        this.statusClickTimer = null;
        this.enableSettings = false; // Synchronized from server .env

        this.settingOllamaUrl = document.getElementById('settingOllamaUrl');
        this.settingOllamaModel = document.getElementById('settingOllamaModel');
        this.settingThinkingMode = document.getElementById('settingThinkingMode');
        this.settingStrictGuardrail = document.getElementById('settingStrictGuardrail');
        this.settingTemperature = document.getElementById('settingTemperature');
        this.tempValueDisplay = document.getElementById('tempValueDisplay');
        this.settingTopK = document.getElementById('settingTopK');
        this.topKValueDisplay = document.getElementById('topKValueDisplay');
        this.settingHybridAlpha = document.getElementById('settingHybridAlpha');
        this.alphaValueDisplay = document.getElementById('alphaValueDisplay');
        this.settingReportEmail = document.getElementById('settingReportEmail');
        this.settingEnableHomeButton = document.getElementById('settingEnableHomeButton');
        this.settingEnableSidebarHome = document.getElementById('settingEnableSidebarHome');
        this.settingHomeUrl = document.getElementById('settingHomeUrl');
        this.enableAutocomplete = true; // Synchronized from server ENABLE_AUTOCOMPLETE
        this.settingEnableAutocomplete = document.getElementById('settingEnableAutocomplete');
        this.connectionFeedback = document.getElementById('connectionFeedback');
        this.syncStatusMsg = document.getElementById('syncStatusMsg');

        this.init();
    }

    init() {
        this.bindEvents();
        this.initVisualViewport();
        this.initTouchGestures();
        this.renderHistory();
        this.fetchSystemStatus();

        // Resume last session or open clean chat
        if (this.sessions.length > 0) {
            this.switchSession(this.sessions[0].id);
        } else {
            this.startNewChat();
        }
    }

    applySettingsPortalVisibility() {
        if (!this.enableSettings) {
            if (this.btnOpenSettings) {
                this.btnOpenSettings.style.display = 'none';
            }
            return;
        }

        const urlParams = new URLSearchParams(window.location.search);
        const forceAdmin = urlParams.get('admin') === '1' || urlParams.get('settings') === '1';
        const isVisible = forceAdmin || localStorage.getItem('show_settings_portal') !== 'false';

        if (this.btnOpenSettings) {
            this.btnOpenSettings.style.display = isVisible ? 'flex' : 'none';
        }
        if (this.settingShowPortal) {
            this.settingShowPortal.checked = isVisible;
        }
    }

    applyHomeButtonVisibility() {
        const isMasterEnabled = (this.enableHomeButton !== false);
        const isSidebarEnabled = isMasterEnabled && (this.enableSidebarHome !== false);

        document.body.classList.toggle('home-disabled', !isMasterEnabled);
        document.body.classList.toggle('sidebar-home-disabled', !isSidebarEnabled);

        if (this.btnHeaderHome) {
            this.btnHeaderHome.classList.toggle('home-disabled', !isMasterEnabled);
            this.btnHeaderHome.style.display = ''; // Clear inline styles so responsive CSS media queries take full control
        }
        if (this.btnSidebarHome) {
            this.btnSidebarHome.classList.toggle('home-disabled', !isSidebarEnabled);
            this.btnSidebarHome.style.display = ''; // Clear inline styles so responsive CSS media queries take full control
        }

        const title = (this.homeUrl && this.homeUrl.trim() !== '' && this.homeUrl !== '/' && this.homeUrl !== '#')
            ? `Go to ${this.homeUrl}`
            : 'Go back to Home';

        if (this.btnHeaderHome) this.btnHeaderHome.setAttribute('title', title);
        if (this.btnSidebarHome) this.btnSidebarHome.setAttribute('title', title);
        if (this.sidebarBrand) this.sidebarBrand.setAttribute('title', title);
    }

    goHome() {
        if (this.homeUrl && this.homeUrl.trim() !== '' && this.homeUrl !== '/' && this.homeUrl !== '#') {
            window.location.href = this.homeUrl;
            return;
        }

        // Return from current chat back to the home/welcome screen
        if (this.isStreaming) {
            this.stopGeneration();
        }

        this.startNewChat();
        this.closeSidebarOnMobile();
        this.scrollToBottom();
    }

    /* ==========================================================================
       SESSION PERSISTENCE & HISTORY
       ========================================================================== */
    loadSessions() {
        try {
            const list = JSON.parse(localStorage.getItem('sahrdaya_jubilee_sessions') || '[]');
            return Array.isArray(list) ? list.filter(s => s && Array.isArray(s.messages) && s.messages.length > 0) : [];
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
        this.clearGhost();

        this.currentSessionId = null;
        this.currentMessages = [];
        this.conversationTitle.textContent = 'New Consultation';
        this.messagesContainer.innerHTML = '';
        this.messagesContainer.appendChild(this.getWelcomeHeroClone());
        this.renderHistory();

        this.chatInput.value = '';
        this.chatInput.style.height = 'auto';
        this.chatInput.style.overflowY = 'hidden';
        this.btnSend.disabled = true;
        if (window.innerWidth > 768) {
            this.chatInput.focus();
        } else {
            this.chatInput.blur();
        }

        this.closeSidebarOnMobile();
    }

    getWelcomeHeroClone() {
        const wrap = document.createElement('div');
        wrap.className = 'welcome-hero';
        wrap.id = 'welcomeHero';
        wrap.innerHTML = `
            <div class="welcome-crest">
                <img src="/static/images/logo-emblem.png" alt="Sahrdaya Silver Jubilee 25 Years" class="welcome-logo">
            </div>
            <div class="welcome-tag">
                <span class="welcome-tag-pulse"></span>
                <span>ESTD. 2002 · SILVER JUBILEE CELEBRATIONS</span>
            </div>
            <h2 class="welcome-title">Sahrdaya Silver Jubilee Portal</h2>
            <p class="welcome-desc">
                Official Institutional Information Portal for the 25th Anniversary Celebrations. Inquire about schedules, guest dignitaries, campus facilities, and academic departments.
            </p>

            <div class="starter-cards-grid">
                <!-- Box 1 (Row 1): Silver Jubilee (2 Columns Full Width) -->
                <button type="button" class="starter-card starter-card-featured" data-topic="jubilee" title="Click to view Silver Jubilee details">
                    <div class="starter-icon starter-icon-gold">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <circle cx="12" cy="8" r="7"></circle>
                            <polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline>
                        </svg>
                    </div>
                    <div class="starter-content">
                        <div class="starter-title">Sahrdaya Silver Jubilee (2002–2026)</div>
                        <div class="starter-sub">25 years of institutional excellence &amp; 10 milestone flagship projects</div>
                    </div>
                    <div class="starter-arrow">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"></polyline></svg>
                    </div>
                </button>

                <!-- Box 2 (Row 2, Column 1): Summit (IEDC Summit 2026) -->
                <button type="button" class="starter-card starter-card-summit" data-topic="summit" title="Click to view IEDC Summit details">
                    <div class="starter-icon starter-icon-cyan">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                        </svg>
                    </div>
                    <div class="starter-content">
                        <div class="starter-title">IEDC Summit 2026</div>
                        <div class="starter-sub">Mon, 28 Sept 2026 · 10,000+ delegates &amp; 29+ workshops</div>
                    </div>
                    <div class="starter-arrow">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"></polyline></svg>
                    </div>
                </button>

                <!-- Box 3 (Row 2, Column 2): Inauguration (Silver Jubilee Inaugural Ceremony) -->
                <button type="button" class="starter-card starter-card-inauguration" data-topic="inauguration" title="Click to view Inaugural Ceremony details">
                    <div class="starter-icon starter-icon-purple">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                            <line x1="16" y1="2" x2="16" y2="6"></line>
                            <line x1="8" y1="2" x2="8" y2="6"></line>
                            <line x1="3" y1="10" x2="21" y2="10"></line>
                        </svg>
                    </div>
                    <div class="starter-content">
                        <div class="starter-title">Inaugural Ceremony</div>
                        <div class="starter-sub">Sat, 26 Sept 2026, 2:30 PM · Chief Guest &amp; 15-point schedule</div>
                    </div>
                    <div class="starter-arrow">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"></polyline></svg>
                    </div>
                </button>
            </div>
        `;

        const crest = wrap.querySelector('.welcome-crest');
        if (crest) {
            crest.style.cursor = 'pointer';
            crest.setAttribute('title', 'Go back to Home');
            crest.addEventListener('click', () => this.goHome());
        }

        this.bindStarterCardEvents(wrap);

        return wrap;
    }

    switchSession(sessionId) {
        if (this.isStreaming) this.stopGeneration();
        this.clearGhost();

        const session = this.sessions.find(s => s.id === sessionId);
        if (!session || !session.messages || session.messages.length === 0) {
            this.startNewChat();
            return;
        }

        this.currentSessionId = sessionId;
        this.currentMessages = [...session.messages];
        this.conversationTitle.textContent = session.title || 'Conversation';

        this.messagesContainer.innerHTML = '';
        for (const msg of this.currentMessages) {
            if (msg.role === 'user') {
                this.appendUserMessageUI(msg.content);
            } else if (msg.role === 'assistant') {
                this.appendAIMessageUI(msg.content, msg.citations, msg.elapsed_s);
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
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="history-item-icon"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>
                <span class="history-item-title">${this.escapeHTML(session.title)}</span>
                <span class="history-item-delete" title="Delete conversation" aria-label="Delete">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
                </span>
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

        this.clearGhost();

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
        this.chatInput.style.overflowY = 'hidden';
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
                let errText = `Server Error: HTTP ${response.status}`;
                if (response.status === 429) {
                    try {
                        const errJson = await response.json();
                        errText = errJson.detail || 'Rate limit reached: You are asking questions too quickly. Please wait a moment.';
                    } catch {
                        errText = 'Rate limit reached: You are asking questions too quickly. Please wait a moment.';
                    }
                } else if (response.status === 503) {
                    try {
                        const errJson = await response.json();
                        errText = errJson.detail || 'High Traffic: Server is currently busy processing other questions. Please retry in a few seconds.';
                    } catch {
                        errText = 'High Traffic: Server is currently busy processing other questions. Please retry in a few seconds.';
                    }
                }
                assistantPlaceholder.setError(errText);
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

                            if (data.type === 'queue_status') {
                                assistantPlaceholder.setQueueStatus(data.position, data.estimated_wait_s);
                            } else if (data.type === 'start') {
                                if (!accumulatedResponse) {
                                    assistantPlaceholder.resetTypingIndicator();
                                }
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
            <div class="ai-avatar">
                <img src="/static/images/logo-emblem.png" alt="Sahrdaya Silver Jubilee" class="ai-avatar-logo" width="28" height="28" style="width: 28px; height: 28px; max-width: 28px; max-height: 28px; object-fit: contain;">
            </div>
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
            <div class="ai-avatar">
                <img src="/static/images/logo-emblem.png" alt="Sahrdaya Silver Jubilee" class="ai-avatar-logo" width="28" height="28" style="width: 28px; height: 28px; max-width: 28px; max-height: 28px; object-fit: contain;">
            </div>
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
            setQueueStatus: (position, estimatedWaitS) => {
                bubble.innerHTML = `
                    <div class="ai-queue-banner">
                        <div class="queue-spinner"></div>
                        <div class="queue-info">
                            <span class="queue-title">High Traffic · Position #${position} in queue</span>
                            <span class="queue-sub">Estimated wait: ~${estimatedWaitS}s. Please keep this tab open...</span>
                        </div>
                    </div>
                `;
            },
            resetTypingIndicator: () => {
                bubble.innerHTML = `
                    <div class="typing-indicator">
                        <span class="typing-dot"></span>
                        <span class="typing-dot"></span>
                        <span class="typing-dot"></span>
                    </div>
                `;
            },
            setError: (errMsg) => {
                bubble.innerHTML = `<div class="ai-error-banner"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg><span>${this.escapeHTML(errMsg)}</span></div>`;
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
                        <span class="citation-note-title">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
                            <span>${this.escapeHTML(c.note_title || 'College Record')}</span>
                        </span>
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
       CAMPUS LOCATION & GOOGLE MAP MODAL
       ========================================================================== */
    openMapModal() {
        if (!this.mapModal) return;
        this.mapModal.classList.add('open');
        this.closeSidebarOnMobile();
    }

    closeMapModal() {
        if (!this.mapModal) return;
        this.mapModal.classList.remove('open');
    }

    /* ==========================================================================
       EVENT DETAILS MODAL & STARTER CARDS
       ========================================================================== */
    openDetailsModal(topicKey) {
        const data = EVENT_DETAILS_DATA[topicKey];
        if (!data || !this.eventDetailsModal) return;

        this.currentDetailsTopic = topicKey;

        if (this.detailsModalBadge) {
            this.detailsModalBadge.textContent = data.badge || 'EVENT OVERVIEW';
        }
        if (this.detailsModalTitle) {
            this.detailsModalTitle.textContent = data.title || 'Event Details';
        }

        if (this.detailsModalBody) {
            const factsHtml = (data.facts || []).map(f => `
                <div class="detail-fact-card">
                    <span class="detail-fact-label">${this.escapeHTML(f.label)}</span>
                    <span class="detail-fact-val">${this.escapeHTML(f.value)}</span>
                </div>
            `).join('');

            const itemsHtml = (data.items || []).map(item => `
                <div class="details-list-item">${item}</div>
            `).join('');

            this.detailsModalBody.innerHTML = `
                <div>
                    <h4 class="details-section-title">Overview</h4>
                    <p class="details-text">${this.escapeHTML(data.summary)}</p>
                </div>

                <div>
                    <h4 class="details-section-title">Key Information</h4>
                    <div class="details-grid-facts">
                        ${factsHtml}
                    </div>
                </div>

                <div>
                    <h4 class="details-section-title">${this.escapeHTML(data.listTitle || 'Key Highlights')}</h4>
                    <div class="details-items-list">
                        ${itemsHtml}
                    </div>
                </div>
            `;
        }

        this.eventDetailsModal.classList.add('open');
        this.closeSidebarOnMobile();
    }

    closeDetailsModal() {
        if (!this.eventDetailsModal) return;
        this.eventDetailsModal.classList.remove('open');
        this.currentDetailsTopic = null;
    }

    bindStarterCardEvents(container = document) {
        if (!container) return;

        // Support optional quick details buttons if present
        container.querySelectorAll('.btn-card-details').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation();
                const topic = btn.getAttribute('data-topic');
                if (topic) {
                    this.openDetailsModal(topic);
                }
            });
        });

        // Clicking the starter card directly shows more details in the modal
        container.querySelectorAll('.starter-card').forEach(card => {
            const handleCardSelect = (e) => {
                if (e.target.closest('.btn-card-details')) return;
                const topic = card.getAttribute('data-topic');
                if (topic) {
                    this.openDetailsModal(topic);
                } else {
                    const prompt = card.getAttribute('data-prompt');
                    if (prompt) {
                        this.chatInput.value = prompt;
                        this.sendMessage();
                    }
                }
            };

            card.addEventListener('click', handleCardSelect);
            card.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    if (!e.target.closest('.btn-card-details')) {
                        e.preventDefault();
                        handleCardSelect(e);
                    }
                }
            });
        });
    }

    /* ==========================================================================
       SETTINGS & SYSTEM STATUS
       ========================================================================== */
    async fetchSystemStatus() {
        try {
            const resp = await fetch('/api/status');
            if (!resp.ok) return;
            const data = await resp.json();
            if (data.app_version) this.appVersion = data.app_version;

            this.enableSettings = (data.enable_settings === true);
            this.applySettingsPortalVisibility();

            this.enableHomeButton = (data.enable_home_button !== false);
            this.enableSidebarHome = (data.enable_sidebar_home !== false);
            this.homeUrl = data.home_url || '';
            this.applyHomeButtonVisibility();

            this.enableAutocomplete = (data.enable_autocomplete !== false && data.config?.enable_autocomplete !== false);
            if (!this.enableAutocomplete) {
                this.clearGhost();
            }

            if (data.mailto_url) {
                this.updateReportEmailLinks(data.mailto_url);
            }

            const health = data.ollama?.health;
            if (health?.status === 'online') {
                this.statusDot.className = 'status-indicator-dot online';
                this.statusModel.textContent = data.app_title || 'Campus Knowledge Portal';
                if (this.enableSettings) {
                    this.statusSub.textContent = `Active: ${data.ollama?.active_model || 'Online'} (Dev Mode)`;
                } else {
                    this.statusSub.textContent = data.app_subtitle || 'Silver Jubilee 2002 – 2026';
                }
            } else {
                this.statusDot.className = 'status-indicator-dot offline';
                this.statusModel.textContent = data.app_title || 'Campus Knowledge Portal';
                this.statusSub.textContent = 'Reconnecting...';
            }
        } catch {
            this.statusDot.className = 'status-indicator-dot offline';
            this.statusModel.textContent = 'Campus Knowledge Portal';
            this.statusSub.textContent = 'Offline';
        }
    }

    updateReportEmailLinks(mailtoUrl) {
        if (!mailtoUrl) return;
        const reportLinks = document.querySelectorAll('.btn-report-issue, .inline-report-link, [data-report-issue]');
        reportLinks.forEach(el => {
            el.setAttribute('href', mailtoUrl);
        });
    }

    openSettings() {
        if (!this.enableSettings) return;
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
        if (!this.enableSettings) return;
        try {
            if (this.settingShowPortal) {
                this.settingShowPortal.checked = localStorage.getItem('show_settings_portal') !== 'false';
            }

            const resp = await fetch('/api/status');
            if (!resp.ok) return;
            const data = await resp.json();

            if (this.settingOllamaUrl) this.settingOllamaUrl.value = data.ollama?.base_url || 'http://100.117.204.55:11435';
            if (this.settingThinkingMode) this.settingThinkingMode.checked = (data.config?.thinking === true);
            if (this.settingStrictGuardrail) this.settingStrictGuardrail.checked = (data.config?.strict_mode !== false);
            if (this.settingTemperature) {
                this.settingTemperature.value = data.config?.temperature ?? 0.2;
                if (this.tempValueDisplay) this.tempValueDisplay.textContent = data.config?.temperature ?? 0.2;
            }
            if (this.settingTopK) {
                this.settingTopK.value = data.config?.top_k ?? 5;
                if (this.topKValueDisplay) this.topKValueDisplay.textContent = data.config?.top_k ?? 5;
            }
            if (this.settingHybridAlpha) {
                this.settingHybridAlpha.value = data.config?.hybrid_alpha ?? 0.65;
                if (this.alphaValueDisplay) this.alphaValueDisplay.textContent = data.config?.hybrid_alpha ?? 0.65;
            }
            if (this.settingReportEmail) {
                this.settingReportEmail.value = data.report_email || data.config?.report_email || '';
            }
            if (this.settingEnableHomeButton) {
                this.settingEnableHomeButton.checked = (data.enable_home_button !== false);
            }
            if (this.settingEnableSidebarHome) {
                this.settingEnableSidebarHome.checked = (data.enable_sidebar_home === true);
            }
            if (this.settingEnableAutocomplete) {
                this.settingEnableAutocomplete.checked = (data.enable_autocomplete !== false && data.config?.enable_autocomplete !== false);
            }
            if (this.settingHomeUrl) {
                this.settingHomeUrl.value = data.home_url || data.config?.home_url || '';
            }
        } catch (e) {
            console.warn('Failed to load settings data:', e);
        }
    }

    async loadAvailableModels() {
        if (!this.enableSettings) return;
        try {
            const resp = await fetch('/api/models');
            if (!resp.ok) return;
            const data = await resp.json();

            this.settingOllamaModel.innerHTML = '';
            let foundActive = false;
            if (data.models && data.models.length > 0) {
                for (const m of data.models) {
                    const opt = document.createElement('option');
                    opt.value = m.name;
                    const gb = (m.size / (1024 * 1024 * 1024)).toFixed(1);
                    opt.textContent = `${m.name} (${gb} GB)`;
                    if (m.name === data.active) {
                        opt.selected = true;
                        foundActive = true;
                    }
                    this.settingOllamaModel.appendChild(opt);
                }
            }
            if (!foundActive && data.active) {
                const opt = document.createElement('option');
                opt.value = data.active;
                opt.textContent = `${data.active} (Active)`;
                opt.selected = true;
                this.settingOllamaModel.prepend(opt);
            }
        } catch (e) {
            console.warn('Failed to load models list:', e);
        }
    }

    async testOllamaConnection() {
        const url = this.settingOllamaUrl.value.trim();
        if (!url) return;

        this.connectionFeedback.textContent = 'Verifying connection...';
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
                this.connectionFeedback.textContent = `Connected successfully (${health.latency_ms}ms latency)`;
                this.connectionFeedback.className = 'connection-feedback success';
                this.loadAvailableModels();
                this.fetchSystemStatus();
            } else {
                this.connectionFeedback.textContent = health?.message || 'Unable to connect to service host';
                this.connectionFeedback.className = 'connection-feedback error';
            }
        } catch (err) {
            this.connectionFeedback.textContent = `Connection failure: ${err.message}`;
            this.connectionFeedback.className = 'connection-feedback error';
        }
    }

    async saveSettings() {
        if (!this.enableSettings) return;

        if (this.settingShowPortal) {
            localStorage.setItem('show_settings_portal', this.settingShowPortal.checked ? 'true' : 'false');
            this.applySettingsPortalVisibility();
        }

        const payload = {
            ollama_base_url: this.settingOllamaUrl.value.trim(),
            ollama_model: this.settingOllamaModel.value,
            ollama_thinking: this.settingThinkingMode.checked,
            strict_college_guardrail: this.settingStrictGuardrail.checked,
            temperature: parseFloat(this.settingTemperature.value),
            top_k_chunks: this.settingTopK ? parseInt(this.settingTopK.value, 10) : 5,
            hybrid_alpha: this.settingHybridAlpha ? parseFloat(this.settingHybridAlpha.value) : 0.65,
            report_email: this.settingReportEmail ? this.settingReportEmail.value.trim() : undefined,
            enable_home_button: this.settingEnableHomeButton ? this.settingEnableHomeButton.checked : undefined,
            enable_sidebar_home: this.settingEnableSidebarHome ? this.settingEnableSidebarHome.checked : undefined,
            enable_autocomplete: this.settingEnableAutocomplete ? this.settingEnableAutocomplete.checked : undefined,
            home_url: this.settingHomeUrl ? this.settingHomeUrl.value.trim() : undefined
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
            } else {
                const errData = await resp.json().catch(() => ({ detail: `HTTP ${resp.status}` }));
                alert(`Failed to save settings: ${errData.detail || resp.statusText}`);
            }
        } catch (e) {
            alert('Failed to save settings: ' + e.message);
        }
    }

    async reindexVault() {
        this.btnReindexVault.disabled = true;
        const origContent = this.btnReindexVault.innerHTML;
        this.btnReindexVault.innerHTML = '<span>Indexing Knowledge Graph...</span>';
        this.syncStatusMsg.textContent = '';

        try {
            const resp = await fetch('/api/reindex', { method: 'POST' });
            const data = await resp.json();
            this.syncStatusMsg.textContent = `Knowledge Base updated: ${data.stats.total_notes} documents, ${data.stats.total_chunks} chunks, ${data.stats.total_links} graph links.`;
            this.btnReindexVault.innerHTML = '<span>Indexed</span>';
            setTimeout(() => {
                this.btnReindexVault.innerHTML = origContent;
                this.btnReindexVault.disabled = false;
            }, 3000);
        } catch (e) {
            this.syncStatusMsg.textContent = `Error: ${e.message}`;
            this.btnReindexVault.innerHTML = origContent;
            this.btnReindexVault.disabled = false;
        }
    }

    /* ==========================================================================
       SIDEBAR & MOBILE HELPERS
       ========================================================================== */
    toggleSidebar() {
        if (window.innerWidth <= 768) {
            this.sidebar.classList.toggle('open');
            this.sidebarBackdrop.classList.toggle('active', this.sidebar.classList.contains('open'));
        } else {
            this.sidebar.classList.toggle('collapsed');
        }
    }

    closeSidebarOnMobile() {
        if (window.innerWidth <= 768) {
            this.sidebar.classList.remove('open');
            this.sidebarBackdrop.classList.remove('active');
        }
    }

    initVisualViewport() {
        if (!window.visualViewport) return;

        const handleResize = () => {
            const vh = window.visualViewport.height;
            document.documentElement.style.setProperty('--vvh', `${vh}px`);
            if (this.chatViewport && !this.userScrolledUp) {
                this.scrollToBottom();
            }
        };

        window.visualViewport.addEventListener('resize', handleResize);
        window.visualViewport.addEventListener('scroll', handleResize);
        handleResize();
    }

    initTouchGestures() {
        let touchStartX = 0;
        let touchStartY = 0;
        let touchTracking = false;

        // Touch Swipe to Open/Close Sidebar Drawer
        document.addEventListener('touchstart', (e) => {
            if (e.touches.length !== 1) return;
            touchStartX = e.touches[0].clientX;
            touchStartY = e.touches[0].clientY;
            // Track if drawer is open or user starts near left edge (< 25px)
            touchTracking = this.sidebar.classList.contains('open') || touchStartX < 25;
        }, { passive: true });

        document.addEventListener('touchend', (e) => {
            if (!touchTracking || e.changedTouches.length !== 1) return;
            touchTracking = false;
            const endX = e.changedTouches[0].clientX;
            const endY = e.changedTouches[0].clientY;
            const diffX = endX - touchStartX;
            const diffY = endY - touchStartY;

            // Must be predominantly horizontal gesture (> 45px)
            if (Math.abs(diffX) > Math.abs(diffY) && Math.abs(diffX) > 45) {
                if (diffX < 0 && this.sidebar.classList.contains('open')) {
                    this.closeSidebarOnMobile();
                } else if (diffX > 0 && !this.sidebar.classList.contains('open') && touchStartX < 25) {
                    this.toggleSidebar();
                }
            }
        }, { passive: true });

        // Touch Swipe Down to Dismiss Citations Bottom Sheet
        if (this.citationsModal) {
            let sheetStartY = 0;
            let sheetTracking = false;

            this.citationsModal.addEventListener('touchstart', (e) => {
                if (e.touches.length !== 1) return;
                const sheet = this.citationsModal.querySelector('.citations-sheet');
                if (sheet && sheet.contains(e.target)) {
                    sheetStartY = e.touches[0].clientY;
                    sheetTracking = true;
                }
            }, { passive: true });

            this.citationsModal.addEventListener('touchend', (e) => {
                if (!sheetTracking || e.changedTouches.length !== 1) return;
                sheetTracking = false;
                const diffY = e.changedTouches[0].clientY - sheetStartY;
                const list = this.citationsList;
                if (diffY > 60 && (!list || list.scrollTop <= 5)) {
                    this.closeCitationsSheet();
                }
            }, { passive: true });
        }
    }

    /* ==========================================================================
       EVENT BINDINGS
       ========================================================================== */
    bindEvents() {
        // Chat Form Submission & Send Button Click
        this.chatForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.sendMessage();
        });
        if (this.btnSend) {
            this.btnSend.addEventListener('click', (e) => {
                e.preventDefault();
                this.sendMessage();
            });
        }

        // Input Auto-resizing, Inline Ghost Autocomplete & Scroll Synchronization
        this.chatInput.addEventListener('input', () => {
            const hasText = !!this.chatInput.value.trim();
            this.btnSend.disabled = !hasText || this.isStreaming;
            this.chatInput.style.height = 'auto';
            const maxHeight = window.innerWidth <= 768 ? 120 : 160;
            const newHeight = Math.min(this.chatInput.scrollHeight, maxHeight);
            this.chatInput.style.height = newHeight + 'px';
            this.chatInput.style.overflowY = this.chatInput.scrollHeight > maxHeight ? 'auto' : 'hidden';

            // Trigger inline ghost autocomplete
            this.handleGhostInput();
        });

        this.chatInput.addEventListener('scroll', () => {
            if (this.chatInputGhost) {
                this.chatInputGhost.scrollTop = this.chatInput.scrollTop;
            }
        });

        // Scroll to bottom on focus for mobile virtual keyboard
        this.chatInput.addEventListener('focus', () => {
            setTimeout(() => {
                if (!this.userScrolledUp) this.scrollToBottom();
            }, 280);
        });

        // Clear ghost completion when user clicks away
        this.chatInput.addEventListener('blur', () => {
            setTimeout(() => {
                if (document.activeElement !== this.chatInput && document.activeElement !== this.btnGhostAccept) {
                    this.clearGhost();
                }
            }, 200);
        });

        // Maintain scroll on screen orientation change
        window.addEventListener('orientationchange', () => {
            setTimeout(() => {
                if (this.chatViewport && !this.userScrolledUp) {
                    this.scrollToBottom();
                }
            }, 200);
        });

        // Keydown handling for chat input and inline Tab completion
        this.chatInput.addEventListener('keydown', (e) => {
            if (e.key === 'Tab') {
                if (this.ghostContinuation) {
                    e.preventDefault();
                    this.acceptGhostCompletion();
                    return;
                }
            }

            if (e.key === 'ArrowRight') {
                // If cursor is at the end of the text, accept the ghost completion!
                if (this.ghostContinuation && this.chatInput.selectionStart === this.chatInput.value.length) {
                    e.preventDefault();
                    this.acceptGhostCompletion();
                    return;
                }
            }

            if (e.key === 'Escape') {
                if (this.ghostContinuation) {
                    e.preventDefault();
                    this.clearGhost();
                    return;
                }
            }

            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.clearGhost();
                this.sendMessage();
            }
        });

        // Ghost complete button click
        if (this.btnGhostAccept) {
            this.btnGhostAccept.addEventListener('click', (e) => {
                e.preventDefault();
                this.acceptGhostCompletion();
            });
        }

        // Stop stream
        this.btnStopStream.addEventListener('click', () => {
            this.stopGeneration();
        });

        // Sidebar Actions
        this.btnNewChat.addEventListener('click', () => this.startNewChat());
        this.btnClearHistory.addEventListener('click', () => this.clearAllHistory());
        this.btnToggleSidebar.addEventListener('click', () => this.toggleSidebar());
        this.sidebarCloseBtn.addEventListener('click', () => this.toggleSidebar());
        this.sidebarBackdrop.addEventListener('click', () => this.toggleSidebar());

        // Citations Sheet
        this.btnCloseCitations.addEventListener('click', () => this.closeCitationsSheet());
        this.citationsModal.addEventListener('click', (e) => {
            if (e.target === this.citationsModal) this.closeCitationsSheet();
        });

        // Header & Sidebar Home Buttons & Brand Logo Navigation
        if (this.btnHeaderHome) {
            this.btnHeaderHome.addEventListener('click', (e) => {
                e.preventDefault();
                this.goHome();
            });
        }
        if (this.btnSidebarHome) {
            this.btnSidebarHome.addEventListener('click', (e) => {
                e.preventDefault();
                this.goHome();
            });
        }

        const triggerLogoHome = (e) => {
            if (e) {
                e.preventDefault();
                e.stopPropagation();
            }
            this.goHome();
        };

        if (this.sidebarBrand) {
            this.sidebarBrand.style.cursor = 'pointer';
            this.sidebarBrand.setAttribute('title', 'Go to Home / Sahrdaya Silver Jubilee');
            this.sidebarBrand.addEventListener('click', triggerLogoHome);
            this.sidebarBrand.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    triggerLogoHome(e);
                }
            });
        }

        // Welcome Crest Logo in main hero on initial load
        const welcomeCrest = document.querySelector('.welcome-crest');
        if (welcomeCrest) {
            welcomeCrest.style.cursor = 'pointer';
            welcomeCrest.setAttribute('title', 'Go to Home / Sahrdaya Silver Jubilee');
            welcomeCrest.addEventListener('click', triggerLogoHome);
        }

        // Starter Cards & Event Details Modal initial bindings
        this.bindStarterCardEvents(document);

        if (this.btnCloseDetailsModal) {
            this.btnCloseDetailsModal.addEventListener('click', () => this.closeDetailsModal());
        }
        if (this.btnCloseDetailsFooter) {
            this.btnCloseDetailsFooter.addEventListener('click', () => this.closeDetailsModal());
        }
        if (this.eventDetailsModal) {
            this.eventDetailsModal.addEventListener('click', (e) => {
                if (e.target === this.eventDetailsModal) this.closeDetailsModal();
            });
        }
        if (this.btnDetailsAskAI) {
            this.btnDetailsAskAI.addEventListener('click', () => {
                if (!this.currentDetailsTopic) return;
                const topicData = EVENT_DETAILS_DATA[this.currentDetailsTopic];
                const prompt = topicData ? topicData.prompt : null;
                this.closeDetailsModal();
                if (prompt) {
                    this.chatInput.value = prompt;
                    this.sendMessage();
                }
            });
        }

        // Campus Map Modal
        if (this.btnCampusMap) this.btnCampusMap.addEventListener('click', () => this.openMapModal());
        if (this.btnCloseMap) this.btnCloseMap.addEventListener('click', () => this.closeMapModal());
        if (this.btnCloseMapFooter) this.btnCloseMapFooter.addEventListener('click', () => this.closeMapModal());
        if (this.mapModal) {
            this.mapModal.addEventListener('click', (e) => {
                if (e.target === this.mapModal) this.closeMapModal();
            });
        }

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

        if (this.settingTemperature) {
            this.settingTemperature.addEventListener('input', (e) => {
                if (this.tempValueDisplay) this.tempValueDisplay.textContent = e.target.value;
            });
        }

        if (this.settingTopK) {
            this.settingTopK.addEventListener('input', (e) => {
                if (this.topKValueDisplay) this.topKValueDisplay.textContent = e.target.value;
            });
        }

        if (this.settingHybridAlpha) {
            this.settingHybridAlpha.addEventListener('input', (e) => {
                if (this.alphaValueDisplay) this.alphaValueDisplay.textContent = e.target.value;
            });
        }

        // Keyboard Shortcuts (Ctrl+K for new chat, Ctrl+Shift+S for settings portal)
        document.addEventListener('keydown', (e) => {
            if ((e.metaKey || e.ctrlKey) && e.shiftKey && e.key.toLowerCase() === 's') {
                e.preventDefault();
                if (this.enableSettings) {
                    this.openSettings();
                }
            } else if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
                e.preventDefault();
                this.startNewChat();
            } else if (e.key === 'Escape') {
                this.closeSettings();
                this.closeCitationsSheet();
                this.closeMapModal();
                this.closeDetailsModal();
                this.closeSidebarOnMobile();
            }
        });

        // Discreet Admin Backdoor: Triple click system status to access settings if enabled
        if (this.systemStatus) {
            this.systemStatus.addEventListener('click', () => {
                if (!this.enableSettings) return;
                this.statusClickCount++;
                clearTimeout(this.statusClickTimer);
                this.statusClickTimer = setTimeout(() => {
                    this.statusClickCount = 0;
                }, 500);

                if (this.statusClickCount >= 3) {
                    this.statusClickCount = 0;
                    this.openSettings();
                }
            });
        }

        // Detect user scroll up in viewport
        this.chatViewport.addEventListener('scroll', () => {
            const distanceToBottom = this.chatViewport.scrollHeight - this.chatViewport.scrollTop - this.chatViewport.clientHeight;
            this.userScrolledUp = distanceToBottom > 80;
        });
    }

    /* ==========================================================================
       INLINE GHOST AUTOCOMPLETE & PREDICTIVE TEXT ENGINE (SMART COMPOSE)
       ========================================================================== */
    handleGhostInput() {
        if (this.enableAutocomplete === false) {
            this.clearGhost();
            return;
        }

        const typed = this.chatInput.value;
        if (!typed || !typed.trim() || this.isStreaming) {
            this.clearGhost();
            return;
        }

        // If we already have a ghost completion, check if user typed the next character
        if (this.ghostContinuation) {
            if (this.ghostContinuation.startsWith(typed.slice(-1))) {
                // User typed the next letter of the ghost completion!
                this.ghostContinuation = this.ghostContinuation.slice(1);
                this.renderGhost(typed, this.ghostContinuation);
                if (!this.ghostContinuation) {
                    this.clearGhost();
                }
                return;
            } else {
                // User typed something else (e.g. backspace or different letter): clear stale ghost immediately
                this.clearGhost();
            }
        }

        // Debounce fetching dynamic predictive completion (75ms for instant snappy response)
        clearTimeout(this.ghostDebounceTimer);
        this.ghostDebounceTimer = setTimeout(async () => {
            if (this.enableAutocomplete === false) {
                this.clearGhost();
                return;
            }

            const currentTyped = this.chatInput.value;
            if (!currentTyped || !currentTyped.trim() || this.isStreaming) {
                this.clearGhost();
                return;
            }

            // Check client-side fast cache
            const cacheKey = currentTyped.toLowerCase().trim();
            if (this.ghostCache && this.ghostCache.has(cacheKey)) {
                const cachedContinuation = this.ghostCache.get(cacheKey);
                if (cachedContinuation && this.chatInput.value === currentTyped) {
                    this.ghostContinuation = cachedContinuation;
                    this.renderGhost(currentTyped, cachedContinuation);
                    return;
                }
            }

            // Abort previous in-flight request
            if (this.ghostAbortController) {
                this.ghostAbortController.abort();
            }
            this.ghostAbortController = new AbortController();
            const signal = this.ghostAbortController.signal;

            try {
                const res = await fetch(`/api/autocomplete?q=${encodeURIComponent(currentTyped)}`, { signal });
                if (!res.ok) return;
                const data = await res.json();

                if (data && data.enabled === false) {
                    this.enableAutocomplete = false;
                    this.clearGhost();
                    return;
                }

                // Extract continuation with fallback support
                let continuation = data && data.continuation ? data.continuation : '';
                if (!continuation && data && Array.isArray(data.suggestions) && data.suggestions.length > 0) {
                    const firstSuggestion = data.suggestions[0].text || '';
                    if (firstSuggestion.toLowerCase().startsWith(currentTyped.toLowerCase())) {
                        continuation = firstSuggestion.slice(currentTyped.length);
                    }
                }

                // Ensure input hasn't changed while request was in flight
                if (this.chatInput.value === currentTyped && continuation) {
                    this.ghostContinuation = continuation;
                    if (this.ghostCache) {
                        if (this.ghostCache.size > 200) this.ghostCache.clear();
                        this.ghostCache.set(cacheKey, continuation);
                    }
                    this.renderGhost(currentTyped, continuation);
                } else if (this.chatInput.value === currentTyped && !continuation) {
                    this.clearGhost();
                }
            } catch (e) {
                if (e.name === 'AbortError') return;
                // Ignore network errors silently for inline completion
            }
        }, 75);
    }

    renderGhost(typed, continuation) {
        if (!this.chatInputGhost) return;
        if (!typed || !continuation) {
            this.clearGhost();
            return;
        }

        this.chatInputGhost.innerHTML = `<span class="ghost-typed">${this.escapeHTML(typed)}</span><span class="ghost-text">${this.escapeHTML(continuation)}</span>`;
        this.chatInputGhost.scrollTop = this.chatInput.scrollTop;

        if (this.btnGhostAccept) {
            this.btnGhostAccept.style.display = 'inline-flex';
        }
    }

    acceptGhostCompletion() {
        if (!this.ghostContinuation) return;

        this.chatInput.value += this.ghostContinuation;
        this.clearGhost();

        // Auto-resize input to fit new text
        this.chatInput.style.height = 'auto';
        const maxHeight = window.innerWidth <= 768 ? 120 : 160;
        const newHeight = Math.min(this.chatInput.scrollHeight, maxHeight);
        this.chatInput.style.height = newHeight + 'px';
        this.chatInput.style.overflowY = this.chatInput.scrollHeight > maxHeight ? 'auto' : 'hidden';
        this.btnSend.disabled = false;

        this.chatInput.focus();
        this.chatInput.setSelectionRange(this.chatInput.value.length, this.chatInput.value.length);
    }

    clearGhost() {
        this.ghostContinuation = '';
        if (this.chatInputGhost) {
            this.chatInputGhost.innerHTML = '';
        }
        if (this.btnGhostAccept) {
            this.btnGhostAccept.style.display = 'none';
        }
        if (this.ghostAbortController) {
            this.ghostAbortController.abort();
            this.ghostAbortController = null;
        }
        clearTimeout(this.ghostDebounceTimer);
    }

    hideAutocomplete() {
        this.clearGhost();
    }
}

/* ==========================================================================
   APPLICATION ENTRY POINT
   ========================================================================== */
document.addEventListener('DOMContentLoaded', () => {
    window.jubileeApp = new JubileeApp();
});
