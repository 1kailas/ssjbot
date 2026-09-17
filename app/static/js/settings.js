// ==========================================================================
// SETTINGS & SYSTEM CONFIGURATION MANAGER
// ==========================================================================

class SettingsManager {
    constructor() {
        this.modal = document.getElementById('globalSettingsModal');
        this.globalStatusDot = document.getElementById('globalStatusDot');
        this.statusTitle = document.getElementById('statusTitle');
        this.statusMeta = document.getElementById('statusMeta');
        this.vaultStatsPill = document.getElementById('vaultStatsPill');
        
        this.settingOllamaUrl = document.getElementById('settingOllamaUrl');
        this.settingOllamaModel = document.getElementById('settingOllamaModel');
        this.settingThinkingMode = document.getElementById('settingThinkingMode');
        this.btnTestConnection = document.getElementById('btnTestOllamaConnection');
        this.connectionFeedback = document.getElementById('settingConnectionFeedback');
        this.settingStrictGuardrail = document.getElementById('settingStrictGuardrail');
        
        this.settingTemperature = document.getElementById('settingTemperature');
        this.sliderTempVal = document.getElementById('sliderTempVal');
        this.settingHybridAlpha = document.getElementById('settingHybridAlpha');
        this.sliderAlphaVal = document.getElementById('sliderAlphaVal');
        
        this.initEventListeners();
        this.fetchStatus();
    }

    initEventListeners() {
        document.getElementById('sidebarStatusCard')?.addEventListener('click', () => this.openModal());
        document.getElementById('btnOpenSettingsModal')?.addEventListener('click', () => this.openModal());
        document.getElementById('btnCloseModal')?.addEventListener('click', () => this.closeModal());
        document.getElementById('btnCancelModal')?.addEventListener('click', () => this.closeModal());
        
        this.btnTestConnection?.addEventListener('click', () => this.testConnection());
        document.getElementById('btnRefreshModelsDropdown')?.addEventListener('click', () => this.fetchModelsList());
        document.getElementById('btnApplyModalSettings')?.addEventListener('click', () => this.saveSettings());
        
        document.getElementById('btnReindexVault')?.addEventListener('click', () => this.reindexVault());

        this.settingTemperature?.addEventListener('input', (e) => {
            if (this.sliderTempVal) this.sliderTempVal.textContent = e.target.value;
        });

        this.settingHybridAlpha?.addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            const label = val >= 0.5 ? `${val} (Semantic Vector)` : `${val} (BM25 Keyword)`;
            if (this.sliderAlphaVal) this.sliderAlphaVal.textContent = label;
        });
    }

    openModal() {
        this.modal?.classList.add('open');
        this.fetchStatus();
        this.fetchModelsList();
    }

    closeModal() {
        this.modal?.classList.remove('open');
    }

    async fetchStatus() {
        try {
            const resp = await fetch('/api/status');
            if (!resp.ok) return;
            const data = await resp.json();
            
            const health = data.ollama.health;
            if (health.status === 'online') {
                this.globalStatusDot.className = 'status-indicator-dot online';
                this.statusTitle.textContent = `Ollama (Online - ${health.latency_ms || 2}ms)`;
            } else {
                this.globalStatusDot.className = 'status-indicator-dot offline';
                this.statusTitle.textContent = 'Ollama (Offline)';
            }

            const thinkModeLabel = data.config.thinking ? 'Reasoning On' : 'Direct (No Think)';
            this.statusMeta.textContent = `${data.ollama.active_model} • ${thinkModeLabel} • ${data.vault.total_notes} Vault Notes`;
            
            if (this.vaultStatsPill) {
                this.vaultStatsPill.innerHTML = `
                    <i class="fa-solid fa-database"></i>
                    <span>${data.vault.total_notes} Notes</span>
                    <span class="sep">•</span>
                    <span>${data.vault.total_links} Links</span>
                `;
            }

            // Populate form values
            if (this.settingOllamaUrl) this.settingOllamaUrl.value = data.ollama.base_url || 'http://100.117.204.55:11434';
            if (this.settingThinkingMode) this.settingThinkingMode.checked = (data.config.thinking === true);
            if (this.settingStrictGuardrail) this.settingStrictGuardrail.checked = data.config.strict_mode;
            if (this.settingTemperature) {
                this.settingTemperature.value = data.config.temperature;
                if (this.sliderTempVal) this.sliderTempVal.textContent = data.config.temperature;
            }
            if (this.settingHybridAlpha) {
                this.settingHybridAlpha.value = data.config.hybrid_alpha;
                if (this.sliderAlphaVal) this.sliderAlphaVal.textContent = `${data.config.hybrid_alpha} (Semantic)`;
            }

        } catch (e) {
            console.error('Failed to load status:', e);
        }
    }

    async testConnection() {
        const url = this.settingOllamaUrl.value.trim();
        if (!url) return;

        this.connectionFeedback.innerHTML = '<span style="color: var(--gold-primary);"><i class="fa-solid fa-spinner fa-spin"></i> Testing Ollama connection...</span>';
        
        try {
            const resp = await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ ollama_base_url: url })
            });
            const data = await resp.json();
            const health = data.ollama.health;

            if (health.status === 'online') {
                this.connectionFeedback.innerHTML = `<span style="color: var(--accent-emerald);"><i class="fa-solid fa-circle-check"></i> Connected! Ollama ${health.version} (${health.latency_ms}ms ping)</span>`;
                this.fetchModelsList();
                this.fetchStatus();
            } else {
                this.connectionFeedback.innerHTML = `<span style="color: #EF4444;"><i class="fa-solid fa-triangle-exclamation"></i> ${health.message || 'Cannot reach host.'}</span>`;
            }
        } catch (e) {
            this.connectionFeedback.innerHTML = `<span style="color: #EF4444;"><i class="fa-solid fa-circle-xmark"></i> Connection error: ${e.message}</span>`;
        }
    }

    async fetchModelsList() {
        try {
            const resp = await fetch('/api/models');
            if (!resp.ok) return;
            const data = await resp.json();
            
            if (this.settingOllamaModel) {
                this.settingOllamaModel.innerHTML = '';
                if (data.models && data.models.length > 0) {
                    data.models.forEach(m => {
                        const opt = document.createElement('option');
                        opt.value = m.name;
                        opt.textContent = `${m.name} (${(m.size / (1024 * 1024 * 1024)).toFixed(1)} GB)`;
                        if (m.name === data.active) opt.selected = true;
                        this.settingOllamaModel.appendChild(opt);
                    });
                } else {
                    const opt = document.createElement('option');
                    opt.value = data.active || 'qwen3:8b';
                    opt.textContent = `${data.active || 'qwen3:8b'} (Active Default)`;
                    this.settingOllamaModel.appendChild(opt);
                }
            }
        } catch (e) {
            console.error('Failed to fetch models list:', e);
        }
    }

    async saveSettings() {
        const payload = {
            ollama_base_url: this.settingOllamaUrl.value.trim(),
            ollama_model: this.settingOllamaModel.value,
            ollama_thinking: this.settingThinkingMode ? this.settingThinkingMode.checked : false,
            temperature: parseFloat(this.settingTemperature.value),
            strict_college_guardrail: this.settingStrictGuardrail.checked,
            hybrid_alpha: parseFloat(this.settingHybridAlpha.value)
        };

        try {
            const resp = await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (resp.ok) {
                await this.fetchStatus();
                this.closeModal();
            }
        } catch (e) {
            alert('Failed to save settings: ' + e.message);
        }
    }

    async reindexVault() {
        const btn = document.getElementById('btnReindexVault');
        if (btn) btn.innerHTML = '<i class="fa-solid fa-arrows-rotate fa-spin"></i> <span class="btn-label-desktop">Syncing...</span>';

        try {
            const resp = await fetch('/api/reindex', { method: 'POST' });
            const data = await resp.json();
            
            if (btn) btn.innerHTML = '<i class="fa-solid fa-arrows-rotate"></i> <span class="btn-label-desktop">Sync Index</span>';
            
            await this.fetchStatus();
            
            if (window.graphVisualizer) {
                window.graphVisualizer.loadGraphData();
            }
            if (window.appInstance) {
                window.appInstance.loadVaultTree();
            }

            // Trigger festive celebratory confetti on successful knowledge synchronization!
            if (window.confetti) {
                window.confetti({
                    particleCount: 60,
                    spread: 70,
                    origin: { y: 0.2 }
                });
            }

            alert(`✨ Knowledge Vault Synchronized!\n\n• ${data.stats.total_notes} Documents\n• ${data.stats.total_chunks} Semantic Chunks\n• ${data.stats.total_links} Link Graph Edges`);
        } catch (e) {
            if (btn) btn.innerHTML = '<i class="fa-solid fa-arrows-rotate"></i> <span class="btn-label-desktop">Sync Index</span>';
            alert('Reindex error: ' + e.message);
        }
    }
}
