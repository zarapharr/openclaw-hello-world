// Enhanced Mission Control Dashboard - JavaScript
// Production-ready with real-time updates and budget optimization

// Employee data with realistic tasks and productivity metrics
const employees = {
    development: [
        { name: "Alex Chen", role: "Frontend Dev", status: "working", task: "Building UI components", productivity: 85 },
        { name: "Sarah Kim", role: "Backend Dev", status: "working", task: "API optimization", productivity: 92 },
        { name: "Mike Johnson", role: "Full Stack", status: "break", task: "On coffee break", productivity: 78 },
        { name: "Lisa Wang", role: "DevOps", status: "working", task: "CI/CD pipeline", productivity: 88 }
    ],
    operations: [
        { name: "David Brown", role: "System Admin", status: "working", task: "Server maintenance", productivity: 90 },
        { name: "Emma Davis", role: "Network Ops", status: "working", task: "Monitoring systems", productivity: 87 },
        { name: "Tom Wilson", role: "Security", status: "idle", task: "Available for tasks", productivity: 65 },
        { name: "Anna Lee", role: "Database Admin", status: "working", task: "Database tuning", productivity: 91 }
    ],
    finance: [
        { name: "Robert Taylor", role: "Financial Analyst", status: "working", task: "Budget analysis", productivity: 83 },
        { name: "Maria Garcia", role: "Accountant", status: "working", task: "Expense reporting", productivity: 89 }
    ],
    marketing: [
        { name: "Jennifer Lopez", role: "Marketing Manager", status: "working", task: "Campaign planning", productivity: 86 },
        { name: "Kevin Smith", role: "Content Creator", status: "break", task: "Creative break", productivity: 75 },
        { name: "Rachel Green", role: "Social Media", status: "working", task: "Engagement analysis", productivity: 81 }
    ]
};

// Activity data with timestamps and categories
const activities = [
    { icon: '🤖', title: 'Agent Deployed', description: 'New AI agent "Optimizer" deployed', time: '2:30 PM', color: 'blue' },
    { icon: '⚡', title: 'API Optimization', description: 'Response time improved by 23%', time: '2:25 PM', color: 'green' },
    { icon: '💰', title: 'Budget Alert', description: '75% of daily budget used', time: '2:20 PM', color: 'orange' },
    { icon: '🔧', title: 'System Update', description: 'Gateway updated to v2.1.0', time: '2:15 PM', color: 'blue' },
    { icon: '📊', title: 'Report Generated', description: 'Weekly analytics report ready', time: '2:10 PM', color: 'purple' }
];

// Budget tracking data
const budgetData = {
    dailyBudget: 5.00,
    usedToday: 3.75,
    remaining: 1.25,
    efficiency: 92
};

// System metrics
const systemMetrics = {
    activeAgents: 12,
    apiCallsToday: 47,
    apiRemaining: 13,
    avgResponseTime: 2.3,
    neuralNodes: 24,
    neuralConnections: 156,
    neuralActivity: 87
};

// Color mapping for activity icons
const iconBackgrounds = {
    blue: 'background: var(--gradient-primary);',
    green: 'background: var(--gradient-success);',
    orange: 'background: var(--gradient-warning);',
    purple: 'background: var(--gradient-purple);'
};

// Utility functions
function getInitials(name) {
    return name.split(' ').map(n => n[0]).join('');
}

function getProductivityClass(productivity) {
    return productivity > 80 ? 'high' : productivity > 60 ? 'medium' : 'low';
}

function formatCurrency(amount) {
    return `$${amount.toFixed(2)}`;
}

function formatPercentage(value) {
    return `${Math.round(value)}%`;
}

// Create workstation element
function createWorkstation(employee) {
    const initials = getInitials(employee.name);
    const statusClass = employee.status;
    const productivityClass = getProductivityClass(employee.productivity);
    
    return `
        <div class="workstation ${statusClass}" onclick="handleWorkstationClick(this)">
            <div class="status-badge ${statusClass}"></div>
            <div class="employee-info">
                <div class="employee-avatar">${initials}</div>
                <div class="employee-details">
                    <h4>${employee.name}</h4>
                    <p>${employee.role}</p>
                </div>
            </div>
            <p class="employee-task">${employee.task}</p>
            <div class="progress-bar">
                <div class="progress-fill ${productivityClass}" style="width: ${employee.productivity}%"></div>
            </div>
        </div>
    `;
}

// Create activity item element
function createActivityItem(activity) {
    return `
        <div class="activity-item">
            <div class="activity-icon" style="${iconBackgrounds[activity.color]}">
                ${activity.icon}
            </div>
            <div class="activity-content">
                <h4>${activity.title}</h4>
                <p>${activity.description}</p>
            </div>
            <div class="activity-time">${activity.time}</div>
        </div>
    `;
}

// Render workstations for all departments
function renderWorkstations() {
    Object.keys(employees).forEach(dept => {
        const grid = document.getElementById(`${dept}-grid`);
        if (grid) {
            grid.innerHTML = employees[dept].map(emp => createWorkstation(emp)).join('');
        }
    });
}

// Render activity feed
function renderActivityFeed() {
    const feed = document.getElementById('activity-feed');
    if (feed) {
        feed.innerHTML = activities.map(activity => createActivityItem(activity)).join('');
    }
}

// Create neural network visualization
function createNeuralNetwork() {
    const container = document.getElementById('neural-network');
    if (!container) return;
    
    container.innerHTML = '';
    
    // Create nodes
    for (let i = 0; i < systemMetrics.neuralNodes; i++) {
        const node = document.createElement('div');
        node.className = 'neural-node';
        node.style.left = Math.random() * 90 + 5 + '%';
        node.style.top = Math.random() * 80 + 10 + '%';
        node.style.animationDelay = Math.random() * 2 + 's';
        container.appendChild(node);
    }
    
    // Create connections
    for (let i = 0; i < systemMetrics.neuralConnections; i++) {
        const connection = document.createElement('div');
        connection.className = 'neural-connection';
        connection.style.left = Math.random() * 80 + 10 + '%';
        connection.style.top = Math.random() * 70 + 15 + '%';
        connection.style.width = Math.random() * 60 + 20 + '%';
        connection.style.transform = `rotate(${Math.random() * 360}deg)`;
        connection.style.animationDelay = Math.random() * 3 + 's';
        container.appendChild(connection);
    }
}

// Update time display
function updateTime() {
    const now = new Date();
    const timeString = now.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit',
        second: '2-digit'
    });
    const timeElement = document.getElementById('current-time');
    if (timeElement) {
        timeElement.textContent = timeString;
    }
}

// Update KPI values
function updateKPIs() {
    // Update active agents
    const activeAgentsElement = document.getElementById('active-agents-value');
    if (activeAgentsElement) {
        activeAgentsElement.textContent = systemMetrics.activeAgents;
    }
    
    // Update API calls
    const apiCallsElement = document.getElementById('api-calls');
    const apiRemainingElement = document.getElementById('api-remaining');
    if (apiCallsElement) apiCallsElement.textContent = systemMetrics.apiCallsToday;
    if (apiRemainingElement) apiRemainingElement.textContent = systemMetrics.apiRemaining;
    
    // Update budget
    const budgetUsedElement = document.getElementById('budget-used');
    const budgetPercentElement = document.getElementById('budget-percent');
    const budgetProgressElement = document.getElementById('budget-progress');
    const budgetPercentageElement = document.getElementById('budget-percentage');
    
    if (budgetUsedElement) budgetUsedElement.textContent = formatCurrency(budgetData.usedToday);
    if (budgetPercentElement) budgetPercentElement.textContent = formatPercentage((budgetData.usedToday / budgetData.dailyBudget) * 100);
    if (budgetProgressElement) budgetProgressElement.style.width = `${(budgetData.usedToday / budgetData.dailyBudget) * 100}%`;
    if (budgetPercentageElement) budgetPercentageElement.textContent = formatPercentage((budgetData.usedToday / budgetData.dailyBudget) * 100);
    
    // Update response time
    const responseTimeElement = document.getElementById('response-time');
    if (responseTimeElement) {
        responseTimeElement.textContent = `${systemMetrics.avgResponseTime}s`;
    }
    
    // Update neural network stats
    const neuralNodesElement = document.getElementById('neural-nodes');
    const neuralConnectionsElement = document.getElementById('neural-connections');
    const neuralActivityElement = document.getElementById('neural-activity');
    
    if (neuralNodesElement) neuralNodesElement.textContent = systemMetrics.neuralNodes;
    if (neuralConnectionsElement) neuralConnectionsElement.textContent = systemMetrics.neuralConnections;
    if (neuralActivityElement) neuralActivityElement.textContent = formatPercentage(systemMetrics.neuralActivity);
}

// Simulate real-time activity
function simulateActivity() {
    // Randomly update employee status
    const allEmployees = Object.values(employees).flat();
    const randomEmployee = allEmployees[Math.floor(Math.random() * allEmployees.length)];
    
    const statuses = ['working', 'idle', 'break'];
    const randomStatus = statuses[Math.floor(Math.random() * statuses.length)];
    
    if (randomEmployee.status !== randomStatus) {
        randomEmployee.status = randomStatus;
        randomEmployee.task = randomStatus === 'working' ? 
            ['Processing data', 'Analyzing metrics', 'Optimizing performance', 'Generating reports'][Math.floor(Math.random() * 4)] :
            randomStatus === 'break' ? 
            ['On coffee break', 'Taking a walk', 'In meeting', 'Lunch break'][Math.floor(Math.random() * 4)] :
            'Available for tasks';
        
        renderWorkstations();
    }
    
    // Occasionally add new activity
    if (Math.random() < 0.3) {
        const newActivity = {
            icon: ['🤖', '⚡', '💰', '🔧', '📊'][Math.floor(Math.random() * 5)],
            title: 'System Event',
            description: ['New task assigned', 'Performance optimized', 'Budget alert triggered', 'System update completed', 'Report generated'][Math.floor(Math.random() * 5)],
            time: new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' }),
            color: ['blue', 'green', 'orange', 'purple'][Math.floor(Math.random() * 4)]
        };
        
        activities.unshift(newActivity);
        if (activities.length > 8) activities.pop();
        renderActivityFeed();
    }
    
    // Update system metrics
    systemMetrics.neuralActivity = Math.max(50, Math.min(100, systemMetrics.neuralActivity + (Math.random() - 0.5) * 10));
    systemMetrics.avgResponseTime = Math.max(1.0, Math.min(5.0, systemMetrics.avgResponseTime + (Math.random() - 0.5) * 0.2));
    
    updateKPIs();
}

// Handle workstation clicks
function handleWorkstationClick(element) {
    element.style.transform = 'scale(1.02)';
    setTimeout(() => {
        element.style.transform = '';
    }, 200);
    
    // Could add modal or detailed view here
    console.log('Workstation clicked:', element.querySelector('h4').textContent);
}

// Initialize dashboard
function initializeDashboard() {
    renderWorkstations();
    renderActivityFeed();
    createNeuralNetwork();
    updateTime();
    updateKPIs();
    
    // Start real-time updates
    setInterval(updateTime, 1000);
    setInterval(simulateActivity, 8000); // Reduced frequency for budget optimization
    
    console.log('🧠 Mission Control Dashboard initialized');
    console.log('💰 Budget optimization active - $20/week limit');
    console.log('📊 Real-time monitoring enabled');
}

// Enhanced initialization with performance monitoring
function initializeWithPerformanceTracking() {
    const startTime = performance.now();
    
    initializeDashboard();
    
    const endTime = performance.now();
    const loadTime = (endTime - startTime).toFixed(2);
    
    console.log(`⚡ Dashboard loaded in ${loadTime}ms`);
    console.log(`🔋 Optimized for $${budgetData.dailyBudget}/day budget`);
    
    // Add performance monitoring
    if ('performance' in window) {
        window.addEventListener('load', () => {
            const perfData = performance.getEntriesByType('navigation')[0];
            console.log(`📈 DOM Content Loaded: ${perfData.domContentLoadedEventEnd - perfData.domContentLoadedEventStart}ms`);
            console.log(`🚀 Load Complete: ${perfData.loadEventEnd - perfData.loadEventStart}ms`);
        });
    }
}

// Mobile optimization
function optimizeForMobile() {
    const isMobile = window.innerWidth <= 768;
    
    if (isMobile) {
        // Reduce animation complexity on mobile
        document.documentElement.style.setProperty('--transition-normal', '0.2s ease');
        document.documentElement.style.setProperty('--transition-slow', '0.3s ease');
        
        // Reduce neural network nodes for better performance
        systemMetrics.neuralNodes = 12;
        systemMetrics.neuralConnections = 48;
        
        console.log('📱 Mobile optimizations applied');
    }
}

// Budget-aware updates
function budgetAwareUpdate() {
    const budgetUsage = budgetData.usedToday / budgetData.dailyBudget;
    
    if (budgetUsage > 0.9) {
        // Reduce update frequency when budget is nearly exhausted
        console.log('⚠️ Budget alert: Reducing update frequency');
        return false;
    }
    
    return true;
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    initializeWithPerformanceTracking();
    optimizeForMobile();
    
    // Add resize listener for mobile optimization
    window.addEventListener('resize', optimizeForMobile);
    
    console.log('🎯 Mission Control ready for Monday operations');
});

// Export functions for external use
window.MissionControl = {
    updateBudget: (used, total) => {
        budgetData.usedToday = used;
        budgetData.dailyBudget = total;
        updateKPIs();
    },
    addActivity: (activity) => {
        activities.unshift(activity);
        if (activities.length > 8) activities.pop();
        renderActivityFeed();
    },
    updateEmployeeStatus: (dept, name, status, task) => {
        const employee = employees[dept].find(emp => emp.name === name);
        if (employee) {
            employee.status = status;
            employee.task = task;
            renderWorkstations();
        }
    }
};