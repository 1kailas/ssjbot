// ==========================================================================
// OBSIDIAN FORCE GRAPH 2D VISUALIZER (PHYSICS SIMULATION & INTERACTION)
// ==========================================================================

class ObsidianGraphVisualizer {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        if (!this.canvas) return;
        this.ctx = this.canvas.getContext('2d');
        
        this.nodes = [];
        this.links = [];
        this.nodeMap = new Map();
        
        this.transform = { x: 0, y: 0, k: 1 };
        this.isDragging = false;
        this.dragNode = null;
        this.dragStart = { x: 0, y: 0 };
        this.hoverNode = null;
        this.searchQuery = '';
        
        this.tooltip = document.getElementById('canvasTooltip');
        this.drawer = document.getElementById('graphDrawer');
        this.activeInspectedNote = null;
        
        this.initControls();
        this.resize();
        window.addEventListener('resize', () => this.resize());
    }

    resize() {
        if (!this.canvas || !this.canvas.parentElement) return;
        const rect = this.canvas.parentElement.getBoundingClientRect();
        this.canvas.width = rect.width;
        this.canvas.height = rect.height;
        this.render();
    }

    async loadGraphData() {
        try {
            const resp = await fetch('/api/graph');
            if (!resp.ok) return;
            const data = await resp.json();
            this.loadData(data);
        } catch (e) {
            console.error('Failed to fetch graph data:', e);
        }
    }

    loadData(data) {
        if (!this.canvas) return;
        const cx = this.canvas.width / 2;
        const cy = this.canvas.height / 2;

        this.nodes = data.nodes.map(n => ({
            ...n,
            x: (Math.random() - 0.5) * 900 + cx,
            y: (Math.random() - 0.5) * 700 + cy,
            vx: 0,
            vy: 0
        }));

        this.nodeMap.clear();
        this.nodes.forEach(n => this.nodeMap.set(n.id, n));

        this.links = data.links.map(l => ({
            source: this.nodeMap.get(l.source),
            target: this.nodeMap.get(l.target),
            type: l.type
        })).filter(l => l.source && l.target);

        // Update Counter Badges
        const nodesCountEl = document.getElementById('graphNodesCount');
        const edgesCountEl = document.getElementById('graphEdgesCount');
        if (nodesCountEl) nodesCountEl.textContent = `${this.nodes.length} Notes`;
        if (edgesCountEl) edgesCountEl.textContent = `${this.links.length} Relationships`;

        this.startSimulation();
    }

    startSimulation() {
        let step = 0;
        const maxSteps = 400;

        const animate = () => {
            // Much wider spread: 4x repulsion, 3x spring length, weaker gravity
            const repulsion = 4500;
            const springLen = 220;
            const springK = 0.02;
            const gravity = 0.005;
            const cx = this.canvas.width / 2;
            const cy = this.canvas.height / 2;

            // 1. Node Repulsion — larger interaction radius
            for (let i = 0; i < this.nodes.length; i++) {
                for (let j = i + 1; j < this.nodes.length; j++) {
                    const n1 = this.nodes[i];
                    const n2 = this.nodes[j];
                    const dx = n2.x - n1.x;
                    const dy = n2.y - n1.y;
                    const dist = Math.sqrt(dx * dx + dy * dy) || 1;
                    if (dist < 600) {
                        const force = repulsion / (dist * dist);
                        const fx = (dx / dist) * force;
                        const fy = (dy / dist) * force;
                        n1.vx -= fx;
                        n1.vy -= fy;
                        n2.vx += fx;
                        n2.vy += fy;
                    }
                }
            }

            // 2. Link Spring Attraction — softer springs
            for (const l of this.links) {
                const dx = l.target.x - l.source.x;
                const dy = l.target.y - l.source.y;
                const dist = Math.sqrt(dx * dx + dy * dy) || 1;
                const force = (dist - springLen) * springK;
                const fx = (dx / dist) * force;
                const fy = (dy / dist) * force;
                l.source.vx += fx;
                l.source.vy += fy;
                l.target.vx -= fx;
                l.target.vy -= fy;
            }

            // 3. Center Gravity & Damping — more damping for stability
            for (const n of this.nodes) {
                if (n === this.dragNode) continue;
                n.vx += (cx - n.x) * gravity;
                n.vy += (cy - n.y) * gravity;
                
                n.vx *= 0.88;
                n.vy *= 0.88;

                n.x += n.vx;
                n.y += n.vy;
            }

            this.render();
            step++;
            if (step < maxSteps || this.dragNode) {
                requestAnimationFrame(animate);
            }
        };

        requestAnimationFrame(animate);
    }

    render() {
        if (!this.ctx || !this.canvas) return;
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        this.ctx.save();
        this.ctx.translate(this.transform.x, this.transform.y);
        this.ctx.scale(this.transform.k, this.transform.k);

        // Draw Links
        for (const link of this.links) {
            const isConnectedToHover = (this.hoverNode && (link.source === this.hoverNode || link.target === this.hoverNode));
            
            if (isConnectedToHover) {
                this.ctx.strokeStyle = '#182668';
                this.ctx.lineWidth = 2.2;
            } else {
                this.ctx.strokeStyle = 'rgba(79, 99, 172, 0.2)';
                this.ctx.lineWidth = 1.0;
            }
            
            this.ctx.beginPath();
            this.ctx.moveTo(link.source.x, link.source.y);
            this.ctx.lineTo(link.target.x, link.target.y);
            this.ctx.stroke();
        }

        // Draw Nodes
        for (const node of this.nodes) {
            const isHover = (node === this.hoverNode);
            const isSearchMatch = this.searchQuery && node.label.toLowerCase().includes(this.searchQuery);
            const r = node.val || 8;

            // Search Match Halo
            if (isSearchMatch) {
                this.ctx.beginPath();
                this.ctx.arc(node.x, node.y, r + 10, 0, Math.PI * 2);
                this.ctx.fillStyle = 'rgba(197, 166, 78, 0.4)';
                this.ctx.fill();
            }

            // Hover Halo
            if (isHover) {
                this.ctx.beginPath();
                this.ctx.arc(node.x, node.y, r + 7, 0, Math.PI * 2);
                this.ctx.fillStyle = 'rgba(24, 38, 104, 0.2)';
                this.ctx.fill();
            }

            // Node Circle
            this.ctx.beginPath();
            this.ctx.arc(node.x, node.y, r, 0, Math.PI * 2);
            this.ctx.fillStyle = node.color || '#182668';
            this.ctx.fill();
            this.ctx.strokeStyle = isHover ? '#182668' : '#FFFFFF';
            this.ctx.lineWidth = isHover ? 2 : 1.5;
            this.ctx.stroke();

            // Label
            if (this.transform.k > 0.55 || isHover || isSearchMatch || (node.val && node.val > 14)) {
                this.ctx.font = `${isHover ? 'bold 12px' : '10px'} 'Plus Jakarta Sans', sans-serif`;
                this.ctx.fillStyle = isHover ? '#182668' : (isSearchMatch ? '#C5A64E' : '#6B7280');
                this.ctx.textAlign = 'center';
                this.ctx.fillText(node.label, node.x, node.y + r + 12);
            }
        }

        this.ctx.restore();
    }

    initControls() {
        if (!this.canvas) return;

        this.canvas.addEventListener('mousedown', (e) => this.onMouseDown(e));
        this.canvas.addEventListener('mousemove', (e) => this.onMouseMove(e));
        window.addEventListener('mouseup', () => this.onMouseUp());
        this.canvas.addEventListener('wheel', (e) => this.onWheel(e), { passive: false });
        this.canvas.addEventListener('click', (e) => this.onClick(e));

        document.getElementById('btnCenterGraph')?.addEventListener('click', () => {
            this.transform = { x: 0, y: 0, k: 1 };
            this.render();
        });

        document.getElementById('btnReloadGraph')?.addEventListener('click', () => {
            this.loadGraphData();
        });

        document.getElementById('btnCloseDrawer')?.addEventListener('click', () => {
            this.drawer?.classList.remove('open');
        });

        document.getElementById('graphSearchInput')?.addEventListener('input', (e) => {
            this.searchQuery = e.target.value.trim().toLowerCase();
            this.render();
        });

        document.getElementById('btnOpenInVaultFromDrawer')?.addEventListener('click', () => {
            if (this.activeInspectedNote && window.appInstance) {
                this.drawer?.classList.remove('open');
                window.appInstance.openNoteInVault(this.activeInspectedNote);
            }
        });
    }

    getMousePos(e) {
        const rect = this.canvas.getBoundingClientRect();
        const clientX = e.clientX - rect.left;
        const clientY = e.clientY - rect.top;
        const worldX = (clientX - this.transform.x) / this.transform.k;
        const worldY = (clientY - this.transform.y) / this.transform.k;
        return { clientX, clientY, worldX, worldY };
    }

    findNodeAt(wx, wy) {
        for (let i = this.nodes.length - 1; i >= 0; i--) {
            const n = this.nodes[i];
            const dx = n.x - wx;
            const dy = n.y - wy;
            const r = (n.val || 8) + 4;
            if (dx * dx + dy * dy < r * r) return n;
        }
        return null;
    }

    onMouseDown(e) {
        const { clientX, clientY, worldX, worldY } = this.getMousePos(e);
        const hit = this.findNodeAt(worldX, worldY);
        if (hit) {
            this.dragNode = hit;
        } else {
            this.isDragging = true;
            this.dragStart = { x: clientX - this.transform.x, y: clientY - this.transform.y };
        }
    }

    onMouseMove(e) {
        const { clientX, clientY, worldX, worldY } = this.getMousePos(e);
        
        if (this.dragNode) {
            this.dragNode.x = worldX;
            this.dragNode.y = worldY;
            this.dragNode.vx = 0;
            this.dragNode.vy = 0;
            this.render();
            return;
        }

        if (this.isDragging) {
            this.transform.x = clientX - this.dragStart.x;
            this.transform.y = clientY - this.dragStart.y;
            this.render();
            return;
        }

        const hit = this.findNodeAt(worldX, worldY);
        if (hit !== this.hoverNode) {
            this.hoverNode = hit;
            if (hit && this.tooltip) {
                this.tooltip.style.display = 'block';
                this.tooltip.style.left = `${clientX + 14}px`;
                this.tooltip.style.top = `${clientY - 14}px`;
                this.tooltip.innerHTML = `<strong>${hit.label}</strong><br><span style="color:#F59E0B">${hit.category}</span> • ${hit.inDegree + hit.outDegree} Links`;
            } else if (this.tooltip) {
                this.tooltip.style.display = 'none';
            }
            this.render();
        }
    }

    onMouseUp() {
        this.isDragging = false;
        this.dragNode = null;
    }

    onWheel(e) {
        e.preventDefault();
        const zoom = e.deltaY < 0 ? 1.1 : 0.9;
        const newK = Math.max(0.25, Math.min(3.5, this.transform.k * zoom));
        
        const rect = this.canvas.getBoundingClientRect();
        const mouseX = e.clientX - rect.left;
        const mouseY = e.clientY - rect.top;

        this.transform.x = mouseX - (mouseX - this.transform.x) * (newK / this.transform.k);
        this.transform.y = mouseY - (mouseY - this.transform.y) * (newK / this.transform.k);
        this.transform.k = newK;

        this.render();
    }

    async onClick(e) {
        const { worldX, worldY } = this.getMousePos(e);
        const hit = this.findNodeAt(worldX, worldY);
        if (hit && this.drawer) {
            this.activeInspectedNote = hit.id;
            try {
                const resp = await fetch(`/api/notes/${encodeURIComponent(hit.id)}`);
                if (resp.ok) {
                    const data = await resp.json();
                    document.getElementById('drawerNoteTitle').textContent = data.title;
                    
                    const tags = (data.tags || []).map(t => `<span class="topic-tag-chip">#${t}</span>`).join(' ');
                    document.getElementById('drawerNoteMeta').innerHTML = `
                        <span class="badge-tag">${hit.category}</span>
                        ${tags}
                    `;
                    
                    document.getElementById('drawerNoteBody').innerHTML = DOMPurify.sanitize(marked.parse(data.content));
                    this.drawer.classList.add('open');
                }
            } catch (err) {
                console.error('Failed to open note drawer:', err);
            }
        }
    }
}
