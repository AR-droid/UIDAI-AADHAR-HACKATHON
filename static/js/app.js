/**
 * AIDE Platform - Main Application
 * Aadhaar Intelligence & Decision Engine
 */

const API_BASE = '';

// State
let state = {
    stats: null,
    stateData: [],
    trends: [],
    alerts: [],
    insights: {},
    charts: { trends: null, age: null },
    filters: { state: '', dataType: 'enrolment' }
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initEventListeners();
    loadDashboard();
    setInterval(refreshData, 300000); // Refresh every 5 min
});

function initTheme() {
    const saved = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', saved);
    updateThemeIcon(saved);
}

function initEventListeners() {
    document.getElementById('themeToggle').addEventListener('click', toggleTheme);
    document.getElementById('stateFilter').addEventListener('change', e => {
        state.filters.state = e.target.value;
        loadTrends();
        loadAgeDistribution();
    });
    document.getElementById('dataTypeFilter').addEventListener('change', e => {
        state.filters.dataType = e.target.value;
        loadDashboard();
    });
    document.getElementById('autonomousToggle').addEventListener('change', toggleAutonomous);
    document.getElementById('manualScanBtn').addEventListener('click', runManualScan);
    document.getElementById('chatSendBtn').addEventListener('click', sendChat);
    document.getElementById('chatInput').addEventListener('keypress', e => {
        if (e.key === 'Enter') sendChat();
    });
    document.getElementById('refreshAlerts').addEventListener('click', loadAlerts);
    document.getElementById('showForecast').addEventListener('click', toggleForecast);
    document.getElementById('runFullAnalysis').addEventListener('click', runFullAnalysis);

    document.querySelectorAll('.insight-card').forEach(card => {
        card.addEventListener('click', () => loadInsight(card.dataset.insight));
    });

    document.querySelectorAll('.agent-card').forEach(card => {
        card.addEventListener('click', () => runAgent(card.dataset.agent));
    });
}

// Data Loading
async function loadDashboard() {
    try {
        await Promise.all([
            loadStats(),
            loadStates(),
            loadTrends(),
            loadAgeDistribution(),
            loadTopDistricts(),
            loadAlerts(),
            loadAutonomousStatus()
        ]);
    } catch (e) {
        console.error('Dashboard load error:', e);
    }
}

async function loadStats() {
    try {
        const res = await fetch(`${API_BASE}/api/stats`);
        const data = await res.json();
        if (data.success) {
            state.stats = data.data;
            updateKPIs(data.data);
        }
    } catch (e) {
        console.error('Stats error:', e);
    }
}

async function loadStates() {
    try {
        const res = await fetch(`${API_BASE}/api/states?type=${state.filters.dataType}`);
        const data = await res.json();
        if (data.success) {
            state.stateData = data.data;
            populateStateFilter(data.data);
            renderHeatmap(data.data);
        }
    } catch (e) {
        console.error('States error:', e);
    }
}

async function loadTrends() {
    try {
        let url = `${API_BASE}/api/trends?type=${state.filters.dataType}`;
        if (state.filters.state) url += `&state=${encodeURIComponent(state.filters.state)}`;
        const res = await fetch(url);
        const data = await res.json();
        if (data.success) {
            state.trends = data.data;
            renderTrendsChart(data.data);
        }
    } catch (e) {
        console.error('Trends error:', e);
    }
}

async function loadAgeDistribution() {
    try {
        let url = `${API_BASE}/api/age-distribution?type=${state.filters.dataType}`;
        if (state.filters.state) url += `&state=${encodeURIComponent(state.filters.state)}`;
        const res = await fetch(url);
        const data = await res.json();
        if (data.success) renderAgeChart(data.data);
    } catch (e) {
        console.error('Age dist error:', e);
    }
}

async function loadTopDistricts() {
    try {
        const res = await fetch(`${API_BASE}/api/top-districts?n=10&type=${state.filters.dataType}`);
        const data = await res.json();
        if (data.success) renderDistrictsTable(data.data);
    } catch (e) {
        console.error('Districts error:', e);
    }
}

async function loadAlerts() {
    try {
        const res = await fetch(`${API_BASE}/api/alerts/active`);
        const data = await res.json();
        if (data.success) {
            state.alerts = data.data;
            renderAlerts(data.data);
            updateAlertKPI(data.data.length);
        }
    } catch (e) {
        console.error('Alerts error:', e);
    }
}

async function loadAutonomousStatus() {
    try {
        const res = await fetch(`${API_BASE}/api/autonomous/status`);
        const data = await res.json();
        if (data.success) updateAutonomousUI(data.data);
    } catch (e) {
        console.error('Autonomous status error:', e);
    }
}

async function loadInsight(type) {
    document.querySelectorAll('.insight-card').forEach(c => c.classList.remove('active'));
    document.querySelector(`.insight-card[data-insight="${type}"]`).classList.add('active');

    const endpoints = {
        temporal: '/api/insights/temporal',
        geographic: '/api/insights/geographic',
        demographic: '/api/insights/demographic',
        anomaly: '/api/anomalies',
        operational: '/api/insights/operational',
        forecast: '/api/forecast',
        comparative: '/api/insights/comparative',
        policy: '/api/agents/policy/report'
    };

    try {
        const res = await fetch(`${API_BASE}${endpoints[type]}`);
        const data = await res.json();
        if (data.success) {
            state.insights[type] = data.data;
            displayInsightInChat(type, data.data);
        }
    } catch (e) {
        console.error(`Insight ${type} error:`, e);
    }
}

async function runFullAnalysis() {
    const btn = document.getElementById('runFullAnalysis');
    btn.disabled = true;
    btn.textContent = 'Analyzing...';

    try {
        const res = await fetch(`${API_BASE}/api/insights/executive`);
        const data = await res.json();
        if (data.success) {
            addChatMessage('agent', formatExecutiveSummary(data.data));
        }
    } catch (e) {
        addChatMessage('agent', 'Analysis failed. Please try again.');
    } finally {
        btn.disabled = false;
        btn.textContent = 'Run Analysis';
    }
}

// UI Updates
function updateKPIs(stats) {
    document.getElementById('kpiEnrolments').textContent = formatNumber(stats.total_enrolments);
    document.getElementById('kpiBiometric').textContent = formatNumber(stats.total_biometric_updates);
    document.getElementById('kpiDemographic').textContent = formatNumber(stats.total_demographic_updates);

    const growth = stats.enrolment_growth || 0;
    const trendEl = document.getElementById('kpiEnrolmentsTrend');
    if (growth > 0) {
        trendEl.className = 'kpi-trend positive';
        trendEl.innerHTML = `<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><polyline points="18 15 12 9 6 15"/></svg><span>${growth}% growth</span>`;
    } else if (growth < 0) {
        trendEl.className = 'kpi-trend negative';
        trendEl.innerHTML = `<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg><span>${Math.abs(growth)}% decline</span>`;
    } else {
        trendEl.className = 'kpi-trend neutral';
        trendEl.innerHTML = '<span>Stable</span>';
    }
}

function updateAlertKPI(count) {
    document.getElementById('kpiAlerts').textContent = count;
    const el = document.getElementById('kpiAlertsTrend');
    if (count === 0) {
        el.className = 'kpi-trend positive';
        el.innerHTML = '<span>All Clear</span>';
    } else {
        el.className = 'kpi-trend negative';
        el.innerHTML = `<span>${count} active</span>`;
    }
}

function populateStateFilter(states) {
    const select = document.getElementById('stateFilter');
    select.innerHTML = '<option value="">All States</option>';
    states.forEach(s => {
        const opt = document.createElement('option');
        opt.value = s.state;
        opt.textContent = s.state;
        select.appendChild(opt);
    });
}

function renderHeatmap(data) {
    const container = document.getElementById('stateHeatmap');
    if (!data.length) {
        container.innerHTML = '<div class="empty-state"><p>No data</p></div>';
        return;
    }

    const max = Math.max(...data.map(s => s.total));
    let html = '';

    data.forEach(s => {
        const ratio = s.total / max;
        let intensity = 1;
        if (ratio > 0.8) intensity = 5;
        else if (ratio > 0.6) intensity = 4;
        else if (ratio > 0.4) intensity = 3;
        else if (ratio > 0.2) intensity = 2;

        html += `
            <div class="heatmap-cell intensity-${intensity}" onclick="filterByState('${s.state}')" title="${s.state}: ${formatNumber(s.total)}">
                <div class="heatmap-cell-name">${s.state}</div>
                <div class="heatmap-cell-value">${formatCompact(s.total)}</div>
            </div>
        `;
    });

    container.innerHTML = html;
}

function renderDistrictsTable(districts) {
    const tbody = document.getElementById('districtsTableBody');
    if (!districts.length) {
        tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:var(--text-muted);padding:24px;">No data</td></tr>';
        return;
    }

    tbody.innerHTML = districts.map((d, i) => `
        <tr>
            <td><span class="rank-badge">${i + 1}</span></td>
            <td>${d.district}</td>
            <td>${d.state}</td>
            <td style="text-align:right;font-variant-numeric:tabular-nums;">${formatNumber(d.total)}</td>
        </tr>
    `).join('');
}

function renderAlerts(alerts) {
    const container = document.getElementById('alertsPanel');
    if (!alerts.length) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">
                    <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
                        <polyline points="22 4 12 14.01 9 11.01"/>
                    </svg>
                </div>
                <p>No active alerts</p>
            </div>
        `;
        return;
    }

    container.innerHTML = alerts.map(a => {
        const cls = a.severity === 'critical' ? 'critical' : a.severity === 'warning' || a.severity === 'alert' ? 'warning' : 'info';
        return `
            <div class="alert-item ${cls}">
                <div class="alert-indicator"></div>
                <div class="alert-content">
                    <div class="alert-title">${a.type}</div>
                    <div class="alert-message">${a.message}</div>
                    <div class="alert-time">${formatTime(a.timestamp)}</div>
                </div>
                <button class="alert-dismiss" onclick="acknowledgeAlert('${a.id}')">×</button>
            </div>
        `;
    }).join('');
}

function updateAutonomousUI(status) {
    document.getElementById('autonomousToggle').checked = status.is_running;
    const statusEl = document.getElementById('autonomousStatus');
    statusEl.textContent = status.is_running ? 'Active' : 'Inactive';
    statusEl.className = 'stat-value ' + (status.is_running ? 'active' : 'inactive');
    document.getElementById('lastScan').textContent = status.last_run ? formatTime(status.last_run) : 'Never';
    document.getElementById('nextScan').textContent = status.next_run ? formatTime(status.next_run) : '--';
    document.getElementById('alertsGenerated').textContent = status.alert_summary?.active || 0;
}

// Charts
function renderTrendsChart(trends, forecast = null) {
    const ctx = document.getElementById('trendsChart').getContext('2d');
    if (state.charts.trends) state.charts.trends.destroy();

    const labels = trends.map(t => t.date);
    const data = trends.map(t => t.total);

    const datasets = [{
        label: 'Activity',
        data: data,
        borderColor: '#0ea5e9',
        backgroundColor: 'rgba(14, 165, 233, 0.1)',
        fill: true,
        tension: 0.4,
        pointRadius: 0,
        pointHoverRadius: 4,
        borderWidth: 2
    }];

    if (forecast?.length) {
        labels.push(...forecast.map(f => f.date));
        datasets.push({
            label: 'Forecast',
            data: [...Array(data.length).fill(null), ...forecast.map(f => f.predicted)],
            borderColor: '#8b5cf6',
            backgroundColor: 'rgba(139, 92, 246, 0.1)',
            fill: true,
            tension: 0.4,
            pointRadius: 0,
            borderDash: [4, 4],
            borderWidth: 2
        });
    }

    const textColor = getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim();
    const gridColor = getComputedStyle(document.documentElement).getPropertyValue('--border-color').trim();

    state.charts.trends = new Chart(ctx, {
        type: 'line',
        data: { labels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { intersect: false, mode: 'index' },
            plugins: {
                legend: { display: forecast !== null, position: 'top', labels: { color: textColor, usePointStyle: true, boxWidth: 6 } }
            },
            scales: {
                x: { display: true, grid: { display: false }, ticks: { color: textColor, maxTicksLimit: 8, font: { size: 10 } } },
                y: { display: true, grid: { color: gridColor }, ticks: { color: textColor, callback: v => formatCompact(v), font: { size: 10 } } }
            }
        }
    });
}

function renderAgeChart(ageData) {
    const ctx = document.getElementById('ageChart').getContext('2d');
    if (state.charts.age) state.charts.age.destroy();

    let labels, data;
    if (ageData.age_0_5 !== undefined) {
        labels = ['0-5 years', '5-17 years', '18+ years'];
        data = [ageData.age_0_5, ageData.age_5_17, ageData.age_18_greater];
    } else {
        labels = ['5-17 years', '17+ years'];
        data = [ageData.age_5_17 || 0, ageData.age_17_plus || 0];
    }

    const textColor = getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim();

    state.charts.age = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data,
                backgroundColor: ['#0ea5e9', '#10b981', '#f59e0b'],
                borderWidth: 0,
                hoverOffset: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: { position: 'bottom', labels: { color: textColor, padding: 16, usePointStyle: true, boxWidth: 6, font: { size: 11 } } }
            }
        }
    });
}

// Event Handlers
function toggleTheme() {
    const current = document.documentElement.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    updateThemeIcon(next);
    if (state.trends.length) renderTrendsChart(state.trends);
    loadAgeDistribution();
}

function updateThemeIcon(theme) {
    const icon = document.getElementById('themeIcon');
    icon.innerHTML = theme === 'dark'
        ? '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>'
        : '<circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>';
}

function filterByState(stateName) {
    state.filters.state = stateName;
    document.getElementById('stateFilter').value = stateName;
    loadTrends();
    loadAgeDistribution();
}

async function toggleAutonomous() {
    const toggle = document.getElementById('autonomousToggle');
    try {
        const res = await fetch(`${API_BASE}/api/autonomous/toggle`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ interval_hours: 24 })
        });
        const data = await res.json();
        if (data.success) loadAutonomousStatus();
        else toggle.checked = !toggle.checked;
    } catch (e) {
        toggle.checked = !toggle.checked;
    }
}

async function runManualScan() {
    const btn = document.getElementById('manualScanBtn');
    btn.disabled = true;
    btn.innerHTML = '<div class="loading-spinner" style="width:16px;height:16px;"></div> Scanning...';

    try {
        const res = await fetch(`${API_BASE}/api/autonomous/scan`, { method: 'POST' });
        const data = await res.json();
        if (data.success) {
            loadAlerts();
            loadAutonomousStatus();
            addChatMessage('agent', `Manual scan completed. Alerts generated: ${data.data.result?.alerts_generated || 0}`);
        }
    } catch (e) {
        console.error('Scan error:', e);
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg> Run Manual Scan';
    }
}

async function toggleForecast() {
    const btn = document.getElementById('showForecast');

    if (btn.classList.contains('active')) {
        btn.classList.remove('active');
        btn.textContent = 'Show Forecast';
        renderTrendsChart(state.trends);
        return;
    }

    btn.disabled = true;
    btn.textContent = 'Loading...';

    try {
        const res = await fetch(`${API_BASE}/api/forecast?type=${state.filters.dataType}&days=30`);
        const data = await res.json();
        if (data.success && data.data.forecast) {
            btn.classList.add('active');
            btn.textContent = 'Hide Forecast';
            renderTrendsChart(state.trends, data.data.forecast);
        }
    } catch (e) {
        console.error('Forecast error:', e);
    } finally {
        btn.disabled = false;
    }
}

async function acknowledgeAlert(id) {
    try {
        await fetch(`${API_BASE}/api/alerts/${id}/acknowledge`, { method: 'POST' });
        loadAlerts();
    } catch (e) {
        console.error('Acknowledge error:', e);
    }
}

async function runAgent(type) {
    const card = document.querySelector(`.agent-card[data-agent="${type}"]`);
    const status = card.querySelector('.agent-card-status');
    status.textContent = 'Running...';

    try {
        const res = await fetch(`${API_BASE}/api/agents/${type}/summary`);
        const data = await res.json();
        if (data.success) {
            status.textContent = 'Done';
            addChatMessage('agent', data.data);
            setTimeout(() => { status.textContent = 'Click to run'; }, 3000);
        }
    } catch (e) {
        status.textContent = 'Error';
    }
}

// Chat
async function sendChat() {
    const input = document.getElementById('chatInput');
    const query = input.value.trim();
    if (!query) return;

    input.value = '';
    addChatMessage('user', query);
    showTyping();

    try {
        const res = await fetch(`${API_BASE}/api/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });
        const data = await res.json();
        hideTyping();
        addChatMessage('agent', data.success ? data.data.answer : 'Error processing request.');
    } catch (e) {
        hideTyping();
        addChatMessage('agent', 'Connection error. Please try again.');
    }
}

function addChatMessage(type, content) {
    const container = document.getElementById('chatMessages');
    const msg = document.createElement('div');
    msg.className = `chat-message ${type}`;

    if (type === 'agent') {
        msg.innerHTML = `<div class="agent-label">AIDE Agent</div><div class="chat-bubble">${formatMarkdown(content)}</div>`;
    } else {
        msg.innerHTML = `<div class="chat-bubble">${content}</div>`;
    }

    container.appendChild(msg);
    container.scrollTop = container.scrollHeight;
}

function showTyping() {
    const container = document.getElementById('chatMessages');
    const typing = document.createElement('div');
    typing.id = 'typingIndicator';
    typing.className = 'chat-message agent';
    typing.innerHTML = '<div class="typing-dots"><span></span><span></span><span></span></div>';
    container.appendChild(typing);
    container.scrollTop = container.scrollHeight;
}

function hideTyping() {
    const el = document.getElementById('typingIndicator');
    if (el) el.remove();
}

function displayInsightInChat(type, data) {
    const labels = {
        temporal: 'Temporal Analysis',
        geographic: 'Geographic Analysis',
        demographic: 'Demographic Analysis',
        anomaly: 'Anomaly Detection',
        operational: 'Operational Health',
        forecast: 'Demand Forecasting',
        comparative: 'Comparative Analysis',
        policy: 'Policy Intelligence'
    };

    let summary = `**${labels[type]}**\n\n`;

    if (type === 'temporal' && data.trend_direction) {
        summary += `**Finding:** The overall trend is ${data.trend_direction}.\n\n`;
        summary += `**Reasoning:**\n`;
        summary += `- Compared activity in first half vs second half of data period\n`;
        summary += `- Weekday activity is ${data.weekday_weekend_ratio}x higher than weekends\n`;
        summary += `- Weekday avg: ${formatCompact(data.weekday_avg)} | Weekend avg: ${formatCompact(data.weekend_avg)}\n`;
        if (data.sudden_spikes?.length) {
            summary += `- Detected ${data.sudden_spikes.length} sudden spikes (values > 2 std deviations)\n`;
        }
        summary += `\n**Data:** ${data.total_days || 'N/A'} days analyzed`;
    } else if (type === 'geographic' && data.high_growth_states) {
        summary += `**Finding:** Significant regional variation in adoption.\n\n`;
        summary += `**High Growth:** ${data.high_growth_states.slice(0, 5).join(', ')}\n`;
        summary += `**Low Penetration:** ${data.low_penetration_states?.slice(0, 3).join(', ')}\n\n`;
        summary += `**Reasoning:**\n`;
        summary += `- States ranked by total activity volume\n`;
        summary += `- High growth = top 25th percentile by share\n`;
        summary += `- Low penetration = bottom 25th percentile\n`;
        summary += `- ${data.total_states || 0} states, ${data.total_districts || 0} districts analyzed`;
    } else if (type === 'demographic' && data.age_percentages) {
        const pct = data.age_percentages;
        const dominant = pct.adults_18_plus > 50 ? 'adults (18+)' : 'children and youth';
        summary += `**Finding:** ${dominant.charAt(0).toUpperCase() + dominant.slice(1)} dominate enrolments.\n\n`;
        summary += `**Distribution:**\n`;
        summary += `- Children (0-5): ${pct.children_0_5}%\n`;
        summary += `- Youth (5-17): ${pct.youth_5_17}%\n`;
        summary += `- Adults (18+): ${pct.adults_18_plus}%\n\n`;
        summary += `**Reasoning:** Calculated from sum of age-group columns across all records.`;
    } else if (type === 'anomaly') {
        summary += `**Finding:** Risk level is ${(data.risk_level || 'unknown').toUpperCase()}.\n\n`;
        summary += `**Reasoning:**\n`;
        summary += `- Analyzed daily activity per state for statistical outliers\n`;
        summary += `- Anomaly = value > 2.5 standard deviations from state mean\n`;
        summary += `- Total anomalies detected: ${data.total_count || data.total_anomalies || 0}\n`;
        summary += `- Risk thresholds: Low (<3), Medium (3-10), High (>10)`;
    } else if (type === 'forecast' && data.predicted_change !== undefined) {
        const direction = data.predicted_change > 0 ? 'increase' : 'decrease';
        summary += `**Finding:** Predicted ${direction} of ${Math.abs(data.predicted_change)}% in next 30 days.\n\n`;
        summary += `**Reasoning:**\n`;
        summary += `- Used 7-day moving average as baseline\n`;
        summary += `- Calculated daily trend from recent 30-day pattern\n`;
        summary += `- Trend direction: ${data.trend_direction}\n`;
        summary += `- Daily trend factor: ${data.daily_trend || 'N/A'}`;
    } else if (type === 'comparative' && data.child_vs_adult) {
        summary += `**Finding:** Child to adult enrolment ratio is ${data.child_vs_adult.ratio}.\n\n`;
        summary += `**Reasoning:**\n`;
        summary += `- Compared sum of 0-17 age groups vs 18+ group\n`;
        summary += `- ${data.above_average_states?.length || 0} states perform above national average\n`;
        summary += `- ${data.below_average_states?.length || 0} states perform below average`;
    } else if (type === 'policy') {
        summary += `**Finding:** ${data.triggers?.length || 0} policy triggers identified.\n\n`;
        summary += `**Reasoning:**\n`;
        summary += `- Analyzed growth rates, coverage gaps, and anomaly patterns\n`;
        summary += `- Each trigger maps to specific policy recommendations\n`;
        summary += data.summary ? `\n${data.summary}` : '';
    } else if (type === 'operational') {
        summary += `**Finding:** ${data.congestion_zones?.length || 0} congestion zones, ${data.underutilized_zones?.length || 0} underutilized areas.\n\n`;
        summary += `**Reasoning:**\n`;
        summary += `- Congestion = top 10% districts by volume\n`;
        summary += `- Underutilized = bottom 10% districts\n`;
        summary += `- Load imbalance measured by coefficient of variation`;
    }

    addChatMessage('agent', summary);
}

function formatExecutiveSummary(data) {
    let summary = '**Executive Summary**\n\n';

    if (data.key_metrics) {
        const m = data.key_metrics;
        summary += `Total Enrolments: ${formatNumber(m.total_enrolments)}\n`;
        summary += `Growth Rate: ${m.enrolment_growth}%\n`;
    }

    summary += `\nTrend: ${data.trend_direction || 'N/A'}\n`;
    summary += `Risk Level: ${data.risk_level || 'N/A'}\n`;
    summary += `Forecast: ${data.forecast_outlook || 'N/A'}\n`;

    if (data.action_items?.length) {
        summary += '\n**Action Items:**\n';
        data.action_items.forEach(a => {
            summary += `- [${a.priority.toUpperCase()}] ${a.action}: ${a.detail}\n`;
        });
    }

    return summary;
}

// Utilities
function formatNumber(n) {
    if (n == null) return '--';
    return new Intl.NumberFormat('en-IN').format(n);
}

function formatCompact(n) {
    if (n == null) return '--';
    if (n >= 10000000) return (n / 10000000).toFixed(1) + 'Cr';
    if (n >= 100000) return (n / 100000).toFixed(1) + 'L';
    if (n >= 1000) return (n / 1000).toFixed(1) + 'K';
    return n.toString();
}

function formatTime(ts) {
    if (!ts) return '--';
    const d = new Date(ts);
    const now = new Date();
    const diff = now - d;
    if (diff < 60000) return 'Just now';
    if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
    if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;
    return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
}

function formatMarkdown(text) {
    if (!text) return '';
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    text = text.replace(/^- (.*)$/gm, '<li>$1</li>');
    text = text.replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>');
    text = text.replace(/\n/g, '<br>');
    return text;
}

function refreshData() {
    loadStats();
    loadAlerts();
    loadAutonomousStatus();
}

window.filterByState = filterByState;
window.acknowledgeAlert = acknowledgeAlert;
