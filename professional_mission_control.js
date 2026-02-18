/**
 * Professional Mission Control Dashboard
 * Advanced real-time monitoring and data visualization system
 */

class ProfessionalMissionControl {
    constructor() {
        this.dataUpdateInterval = null;
        this.chartUpdateInterval = null;
        this.activityUpdateInterval = null;
        this.neuralNetworkUpdateInterval = null;
        
        // Data storage
        this.metrics = {
            activeAgents: 12,
            taskCompletion: 94,
            responseTime: 1.2,
            systemLoad: 68,
            budgetUsed: 3.75,
            budgetRemaining: 1.25,
            apiCalls: 47,
            apiLimit: 60
        };
        
        this.modelRouting = {
            gpt4: 45,
            claude3: 32,
            geminiPro: 23
        };
        
        this.activities = [];
        this.charts = {};
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.startRealTimeUpdates();
        this.initializeCharts();
        this.generateInitialActivities();
        this.updateAllDisplays();
        
        console.log('🚀 Professional Mission Control Initialized');
    }

    setupEventListeners() {
        // Add interactive effects
        document.querySelectorAll('.metric-card').forEach(card => {
            card.addEventListener('click', (e) => this.handleMetricCardClick(e));
            card.addEventListener('mouseenter', (e) => this.handleCardHover(e, true));
            card.addEventListener('mouseleave', (e) => this.handleCardHover(e, false));
        });

        document.querySelectorAll('.panel-section').forEach(section => {
            section.addEventListener('mouseenter', (e) => this.handlePanelHover(e, true));
            section.addEventListener('mouseleave', (e) => this.handlePanelHover(e, false));
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => this.handleKeyboardShortcuts(e));
    }

    handleMetricCardClick(e) {
        const card = e.currentTarget;
        card.style.transform = 'scale(0.95)';
        card.style.boxShadow = '0 0 30px rgba(0, 212, 255, 0.4)';
        
        setTimeout(() => {
            card.style.transform = 'scale(1)';
            card.style.boxShadow = '';
        }, 200);

        // Add ripple effect
        this.createRippleEffect(e, card);
    }

    handleCardHover(e, isEntering) {
        const card = e.currentTarget;
        if (isEntering) {
            card.style.transform = 'translateY(-2px)';
            card.style.boxShadow = '0 10px 30px rgba(0, 0, 0, 0.5)';
        } else {
            card.style.transform = 'translateY(0)';
            card.style.boxShadow = '';
        }
    }

    handlePanelHover(e, isEntering) {
        const panel = e.currentTarget;
        if (isEntering) {
            panel.style.boxShadow = '0 0 20px rgba(0, 212, 255, 0.2)';
        } else {
            panel.style.boxShadow = '';
        }
    }

    createRippleEffect(e, element) {
        const ripple = document.createElement('div');
        const rect = element.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;
        
        ripple.style.cssText = `
            position: absolute;
            width: ${size}px;
            height: ${size}px;
            left: ${x}px;
            top: ${y}px;
            background: rgba(0, 212, 255, 0.3);
            border-radius: 50%;
            transform: scale(0);
            animation: ripple 0.6s linear;
            pointer-events: none;
            z-index: 1000;
        `;
        
        element.style.position = 'relative';
        element.style.overflow = 'hidden';
        element.appendChild(ripple);
        
        setTimeout(() => ripple.remove(), 600);
    }

    handleKeyboardShortcuts(e) {
        switch(e.key) {
            case 'r':
                if (e.ctrlKey || e.metaKey) {
                    e.preventDefault();
                    this.refreshAllData();
                }
                break;
            case 'f':
                if (e.ctrlKey || e.metaKey) {
                    e.preventDefault();
                    this.toggleFullscreen();
                }
                break;
        }
    }

    startRealTimeUpdates() {
        // Update time every second
        setInterval(() => this.updateTime(), 1000);
        
        // Update metrics every 5 seconds
        setInterval(() => this.updateMetrics(), 5000);
        
        // Update model routing every 7 seconds
        setInterval(() => this.updateModelRouting(), 7000);
        
        // Add new activities every 3 seconds
        setInterval(() => this.addNewActivity(), 3000);
        
        // Update neural network visualization
        setInterval(() => this.updateNeuralNetwork(), 4000);
    }

    updateTime() {
        const now = new Date();
        const timeString = now.toLocaleTimeString('en-US', { 
            hour12: false,
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
        
        const timeElement = document.getElementById('current-time');
        if (timeElement) {
            timeElement.textContent = timeString;
        }
    }

    updateMetrics() {
        // Simulate realistic metric changes
        this.metrics.activeAgents = Math.floor(Math.random() * 5) + 10;
        this.metrics.taskCompletion = Math.floor(Math.random() * 10) + 90;
        this.metrics.responseTime = (Math.random() * 0.8 + 0.8).toFixed(1);
        this.metrics.systemLoad = Math.floor(Math.random() * 30) + 50;
        
        // Update budget metrics
        this.metrics.apiCalls = Math.floor(Math.random() * 10) + 45;
        
        this.updateMetricDisplays();
        this.updateChartData();
    }

    updateMetricDisplays() {
        const metrics = {
            'active-agents': this.metrics.activeAgents,
            'task-completion': this.metrics.taskCompletion + '%',
            'response-time': this.metrics.responseTime + 's',
            'system-load': this.metrics.systemLoad + '%'
        };
        
        Object.keys(metrics).forEach(id => {
            const element = document.getElementById(id);
            if (element && element.textContent !== metrics[id]) {
                element.textContent = metrics[id];
                element.classList.add('data-update');
                setTimeout(() => element.classList.remove('data-update'), 500);
            }
        });
    }

    updateModelRouting() {
        // Simulate model routing changes
        const total = 100;
        this.modelRouting.gpt4 = Math.floor(Math.random() * 20) + 35;
        this.modelRouting.claude3 = Math.floor(Math.random() * 15) + 25;
        this.modelRouting.geminiPro = total - this.modelRouting.gpt4 - this.modelRouting.claude3;
        
        this.updateModelRoutingDisplay();
    }

    updateModelRoutingDisplay() {
        const models = [
            { name: 'GPT-4 Turbo', value: this.modelRouting.gpt4, class: 'high' },
            { name: 'Claude 3', value: this.modelRouting.claude3, class: 'medium' },
            { name: 'Gemini Pro', value: this.modelRouting.geminiPro, class: '' }
        ];
        
        const progressBars = document.querySelectorAll('.progress-fill');
        models.forEach((model, index) => {
            if (progressBars[index]) {
                progressBars[index].style.width = model.value + '%';
                progressBars[index].className = `progress-fill ${model.class}`;
                
                // Update percentage text
                const percentageText = progressBars[index].parentElement.previousElementSibling;
                if (percentageText) {
                    percentageText.innerHTML = `<span style="color: var(--text-secondary); font-size: 0.9em;">${model.name}</span>
                        <span style="color: var(--accent-${model.class === 'high' ? 'green' : model.class === 'medium' ? 'orange' : 'blue'}); font-family: var(--font-mono); font-size: 0.9em;">${model.value}%</span>`;
                }
            }
        });
    }

    addNewActivity() {
        const activities = [
            { type: 'info', message: 'Agent processing task completed successfully' },
            { type: 'success', message: 'Budget optimization algorithm updated' },
            { type: 'warning', message: 'API rate limit approaching threshold' },
            { type: 'info', message: 'Model routing efficiency improved' },
            { type: 'success', message: 'BodyPulse monitoring data synchronized' },
            { type: 'info', message: 'System performance metrics updated' },
            { type: 'success', message: 'Neural network training cycle completed' },
            { type: 'warning', message: 'Memory usage reaching 80% capacity' },
            { type: 'info', message: 'Real-time chart data refreshed' },
            { type: 'success', message: 'Agent deployment successful' }
        ];
        
        const randomActivity = activities[Math.floor(Math.random() * activities.length)];
        const now = new Date();
        const timeString = now.toLocaleTimeString('en-US', { 
            hour12: false,
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
        
        const activityItem = document.createElement('div');
        activityItem.className = 'activity-item';
        activityItem.innerHTML = `
            <div class="activity-time">${timeString}</div>
            <div class="activity-text">${randomActivity.message}</div>
        `;
        
        const feed = document.getElementById('activity-feed');
        if (feed) {
            feed.insertBefore(activityItem, feed.firstChild);
            
            // Remove old items
            if (feed.children.length > 15) {
                feed.removeChild(feed.lastChild);
            }
            
            // Add animation
            activityItem.classList.add('data-update');
            setTimeout(() => activityItem.classList.remove('data-update'), 500);
        }
    }

    generateInitialActivities() {
        const initialActivities = [
            { time: '14:32:15', message: 'Agent Alpha completed email batch processing' },
            { time: '14:31:42', message: 'Budget threshold reached: 75% utilization' },
            { time: '14:31:15', message: 'Model routing optimized - 15% improvement' },
            { time: '14:30:38', message: 'Agent Beta initiated data analysis task' },
            { time: '14:30:12', message: 'System health check completed - all green' },
            { time: '14:29:45', message: 'Neural network training cycle completed' }
        ];
        
        const feed = document.getElementById('activity-feed');
        if (feed) {
            initialActivities.forEach(activity => {
                const activityItem = document.createElement('div');
                activityItem.className = 'activity-item';
                activityItem.innerHTML = `
                    <div class="activity-time">${activity.time}</div>
                    <div class="activity-text">${activity.message}</div>
                `;
                feed.appendChild(activityItem);
            });
        }
    }

    updateNeuralNetwork() {
        const container = document.getElementById('neural-network');
        if (!container) return;
        
        // Add new connections periodically
        if (Math.random() > 0.7) {
            const connection = document.createElement('div');
            connection.className = 'neural-connection';
            connection.style.left = Math.random() * 80 + 10 + '%';
            connection.style.top = Math.random() * 80 + 10 + '%';
            connection.style.width = Math.random() * 60 + 20 + '%';
            connection.style.transform = `rotate(${Math.random() * 360}deg)`;
            connection.style.animationDelay = Math.random() * 3 + 's';
            
            container.appendChild(connection);
            
            // Remove old connections
            const connections = container.querySelectorAll('.neural-connection');
            if (connections.length > 25) {
                connections[0].remove();
            }
        }
    }

    initializeCharts() {
        // Create canvas elements for real charts
        this.createPerformanceChart();
        this.createBodyPulseChart();
    }

    createPerformanceChart() {
        const chartContainer = document.querySelector('.chart-container');
        if (chartContainer) {
            const canvas = document.createElement('canvas');
            canvas.id = 'performance-chart';
            canvas.width = chartContainer.offsetWidth - 40;
            canvas.height = 200;
            canvas.style.cssText = `
                width: 100%;
                height: 200px;
                border-radius: 8px;
                background: rgba(0, 212, 255, 0.05);
            `;
            
            const placeholder = chartContainer.querySelector('.chart-placeholder');
            if (placeholder) {
                placeholder.replaceWith(canvas);
            }
            
            this.drawPerformanceChart(canvas);
        }
    }

    createBodyPulseChart() {
        const chartContainers = document.querySelectorAll('.chart-container');
        const bodyPulseContainer = chartContainers[chartContainers.length - 1];
        
        if (bodyPulseContainer) {
            const canvas = document.createElement('canvas');
            canvas.id = 'bodypulse-chart';
            canvas.width = bodyPulseContainer.offsetWidth - 40;
            canvas.height = 200;
            canvas.style.cssText = `
                width: 100%;
                height: 200px;
                border-radius: 8px;
                background: rgba(0, 255, 136, 0.05);
            `;
            
            const placeholder = bodyPulseContainer.querySelector('.chart-placeholder');
            if (placeholder) {
                placeholder.replaceWith(canvas);
            }
            
            this.drawBodyPulseChart(canvas);
        }
    }

    drawPerformanceChart(canvas) {
        const ctx = canvas.getContext('2d');
        const width = canvas.width;
        const height = canvas.height;
        
        // Clear canvas
        ctx.clearRect(0, 0, width, height);
        
        // Draw grid
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.1)';
        ctx.lineWidth = 1;
        
        for (let i = 0; i < 5; i++) {
            const y = (height / 4) * i;
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(width, y);
            ctx.stroke();
        }
        
        // Draw data line
        ctx.strokeStyle = '#00d4ff';
        ctx.lineWidth = 2;
        ctx.beginPath();
        
        const dataPoints = 50;
        for (let i = 0; i < dataPoints; i++) {
            const x = (width / dataPoints) * i;
            const y = height / 2 + Math.sin(i * 0.2) * 30 + Math.random() * 20 - 10;
            
            if (i === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }
        }
        
        ctx.stroke();
        
        // Add glow effect
        ctx.shadowColor = '#00d4ff';
        ctx.shadowBlur = 10;
        ctx.stroke();
        ctx.shadowBlur = 0;
    }

    drawBodyPulseChart(canvas) {
        const ctx = canvas.getContext('2d');
        const width = canvas.width;
        const height = canvas.height;
        
        // Clear canvas
        ctx.clearRect(0, 0, width, height);
        
        // Draw pulse waveform
        ctx.strokeStyle = '#00ff88';
        ctx.lineWidth = 2;
        ctx.beginPath();
        
        const dataPoints = 100;
        for (let i = 0; i < dataPoints; i++) {
            const x = (width / dataPoints) * i;
            const y = height / 2 + Math.sin(i * 0.3) * 40 * Math.exp(-i * 0.01);
            
            if (i === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }
        }
        
        ctx.stroke();
        
        // Add glow effect
        ctx.shadowColor = '#00ff88';
        ctx.shadowBlur = 10;
        ctx.stroke();
        ctx.shadowBlur = 0;
    }

    updateChartData() {
        // Redraw charts with new data
        const performanceCanvas = document.getElementById('performance-chart');
        const bodyPulseCanvas = document.getElementById('bodypulse-chart');
        
        if (performanceCanvas) {
            this.drawPerformanceChart(performanceCanvas);
        }
        
        if (bodyPulseCanvas) {
            this.drawBodyPulseChart(bodyPulseCanvas);
        }
    }

    refreshAllData() {
        // Simulate data refresh
        this.updateMetrics();
        this.updateModelRouting();
        this.addNewActivity();
        
        // Visual feedback
        document.body.style.filter = 'brightness(1.2)';
        setTimeout(() => {
            document.body.style.filter = '';
        }, 200);
    }

    toggleFullscreen() {
        if (!document.fullscreenElement) {
            document.documentElement.requestFullscreen();
        } else {
            document.exitFullscreen();
        }
    }

    updateAllDisplays() {
        this.updateMetricDisplays();
        this.updateModelRoutingDisplay();
        this.updateChartData();
    }
}

// Add CSS animations
const additionalStyles = `
    @keyframes ripple {
        0% {
            transform: scale(0);
            opacity: 1;
        }
        100% {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    .chart-canvas {
        transition: all 0.3s ease;
    }
    
    .chart-canvas:hover {
        transform: scale(1.02);
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
    }
    
    .fullscreen-mode {
        background: #000 !important;
        padding: 20px;
    }
    
    .fullscreen-mode .control-room {
        height: 100vh;
        border-radius: 0;
    }
`;

// Add styles to document
const styleSheet = document.createElement('style');
styleSheet.textContent = additionalStyles;
document.head.appendChild(styleSheet);

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.missionControl = new ProfessionalMissionControl();
});

// Export for global access
window.ProfessionalMissionControl = ProfessionalMissionControl;