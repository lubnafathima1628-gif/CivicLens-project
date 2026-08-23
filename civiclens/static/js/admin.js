/**
 * CivicLens - Municipal Intelligence & Dispatch Dashboard Logic
 */

let categoryChart = null;
let statusChart = null;
let currentIncidents = [];
let selectedIncidentId = null;

document.addEventListener('DOMContentLoaded', () => {
    loadDashboardMetrics();
    loadIncidentsTable();
    initAdminFilterHandlers();
});

// Load KPI Metrics & Analytics Data
async function loadDashboardMetrics() {
    try {
        const res = await fetch('/api/analytics/kpis');
        const data = await res.json();

        // Animate / Set KPI numbers
        document.getElementById('kpi-total-reports').innerText = data.total_reports;
        document.getElementById('kpi-unique-incidents').innerText = data.unique_incidents;
        document.getElementById('kpi-duplicate-rate').innerText = `${data.duplicate_reduction_pct}%`;
        document.getElementById('kpi-resolved').innerText = `${data.resolved_incidents}`;
        document.getElementById('kpi-hotspots').innerText = `${data.high_priority_count}`;

        // Render Charts
        renderCategoryChart(data.category_distribution);
        renderStatusChart(data.status_distribution);
        renderRecentActivity(data.recent_activity);

    } catch (e) {
        console.error("Failed to load analytics:", e);
        showToast("Error loading municipal metrics", "error");
    }
}

// Render Category Breakdown Donut Chart
function renderCategoryChart(catData) {
    const ctx = document.getElementById('category-donut-chart');
    if (!ctx) return;

    const labels = Object.keys(catData || {});
    const counts = Object.values(catData || {});

    if (categoryChart) categoryChart.destroy();

    categoryChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: counts,
                backgroundColor: [
                    '#ef4444', // Red
                    '#f59e0b', // Amber
                    '#06b6d4', // Cyan
                    '#3b82f6', // Blue
                    '#10b981', // Emerald
                    '#8b5cf6'  // Purple
                ],
                borderWidth: 2,
                borderColor: '#0f172a'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#94a3b8',
                        font: { size: 11, family: 'Inter' },
                        boxWidth: 12,
                        padding: 12
                    }
                }
            },
            cutout: '68%'
        }
    });
}

// Render Status Breakdown Bar Chart
function renderStatusChart(statusData) {
    const ctx = document.getElementById('status-bar-chart');
    if (!ctx) return;

    const labels = ['Reported', 'Verified', 'Assigned', 'In Progress', 'Resolved'];
    const counts = labels.map(l => statusData[l] || 0);

    if (statusChart) statusChart.destroy();

    statusChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Tickets',
                data: counts,
                backgroundColor: [
                    'rgba(148, 163, 184, 0.7)',
                    'rgba(59, 130, 246, 0.7)',
                    'rgba(245, 158, 11, 0.7)',
                    'rgba(139, 92, 246, 0.7)',
                    'rgba(16, 185, 129, 0.7)'
                ],
                borderColor: [
                    '#94a3b8',
                    '#3b82f6',
                    '#f59e0b',
                    '#8b5cf6',
                    '#10b981'
                ],
                borderWidth: 1.5,
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    ticks: { color: '#94a3b8', font: { size: 11 } },
                    grid: { color: 'rgba(255, 255, 255, 0.05)' }
                },
                y: {
                    beginAtZero: true,
                    ticks: { color: '#94a3b8', stepSize: 1 },
                    grid: { color: 'rgba(255, 255, 255, 0.05)' }
                }
            }
        }
    });
}

// Render Recent System Activity Feed
function renderRecentActivity(activities) {
    const container = document.getElementById('recent-activity-list');
    if (!container) return;

    if (!activities || activities.length === 0) {
        container.innerHTML = '<p class="text-xs text-slate-500 py-4 text-center">No recent audit logs</p>';
        return;
    }

    container.innerHTML = activities.map(act => {
        let actionColor = 'text-cyan-400';
        let actionIcon = '📝';
        if (act.action === 'DUPLICATE_LINKED') {
            actionColor = 'text-amber-400';
            actionIcon = '⚡';
        } else if (act.action === 'RESOLVED') {
            actionColor = 'text-emerald-400';
            actionIcon = '✅';
        } else if (act.action === 'WORK_IN_PROGRESS') {
            actionColor = 'text-purple-400';
            actionIcon = '🔧';
        }

        return `
            <div class="flex items-start gap-3 p-2.5 rounded-lg hover:bg-slate-800/40 transition-all border-b border-slate-800/50">
                <span class="text-base">${actionIcon}</span>
                <div class="flex-1">
                    <div class="flex items-center justify-between text-xs">
                        <span class="font-semibold ${actionColor}">${act.action}</span>
                        <span class="text-[11px] text-slate-400">${act.timestamp}</span>
                    </div>
                    <p class="text-xs text-slate-300 mt-0.5">${act.notes || 'Status updated by system.'}</p>
                    <span class="text-[10px] text-slate-500">By: ${act.actor}</span>
                </div>
            </div>
        `;
    }).join('');
}

// Load Ranked Priority Incidents Table
async function loadIncidentsTable() {
    const tableBody = document.getElementById('incidents-table-body');
    if (!tableBody) return;

    tableBody.innerHTML = `
        <tr>
            <td colspan="7" class="text-center py-8 text-slate-400 text-xs">
                <div class="inline-block animate-spin rounded-full h-5 w-5 border-b-2 border-cyan-500 mr-2"></div>
                Loading Priority Dispatch Queue...
            </td>
        </tr>
    `;

    try {
        const cat = document.getElementById('admin-filter-category').value;
        const st = document.getElementById('admin-filter-status').value;
        const q = document.getElementById('admin-search-input').value;
        const sortBy = document.getElementById('admin-sort-by').value;

        const params = new URLSearchParams();
        if (cat !== 'all') params.append('category', cat);
        if (st !== 'all') params.append('status', st);
        if (q) params.append('search', q);
        if (sortBy) params.append('sort_by', sortBy);

        const res = await fetch(`/api/incidents/?${params.toString()}`);
        currentIncidents = await res.json();

        if (currentIncidents.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center py-10 text-slate-400 text-xs">
                        No civic incidents found matching your filter criteria.
                    </td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = currentIncidents.map(inc => `
            <tr class="border-b border-slate-800/80 hover:bg-slate-800/50 transition-all cursor-pointer" onclick="openLifecycleModal(${inc.id})">
                <td class="py-3 px-4 font-mono text-xs font-bold text-cyan-400">
                    ${inc.ticket_number}
                </td>
                <td class="py-3 px-4">
                    <div class="font-medium text-xs text-white line-clamp-1">${inc.title}</div>
                    <div class="text-[11px] text-slate-400 line-clamp-1">📍 ${inc.address}</div>
                </td>
                <td class="py-3 px-4">
                    ${getCategoryBadge(inc.category)}
                </td>
                <td class="py-3 px-4 text-center">
                    ${getCivicScoreBadge(inc.civic_score)}
                </td>
                <td class="py-3 px-4 text-center">
                    <span class="px-2 py-1 rounded-full text-xs font-bold ${inc.report_count > 1 ? 'bg-amber-500/20 text-amber-300 border border-amber-500/40' : 'bg-slate-800 text-slate-300'}">
                        ${inc.report_count} ${inc.report_count > 1 ? '👥' : '👤'}
                    </span>
                </td>
                <td class="py-3 px-4">
                    ${getStatusBadge(inc.status)}
                </td>
                <td class="py-3 px-4 text-right">
                    <button onclick="event.stopPropagation(); openLifecycleModal(${inc.id})" 
                            class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-cyan-600/80 hover:bg-cyan-500 text-white transition-all">
                        Dispatch ⚡
                    </button>
                </td>
            </tr>
        `).join('');

    } catch (e) {
        console.error("Table error:", e);
        tableBody.innerHTML = `<tr><td colspan="7" class="text-center py-6 text-rose-400 text-xs">Failed to load incidents.</td></tr>`;
    }
}

// Open Lifecycle Management Modal
window.openLifecycleModal = async function(incidentId) {
    selectedIncidentId = incidentId;
    const modal = document.getElementById('lifecycle-modal');
    if (!modal) return;

    try {
        const res = await fetch(`/api/incidents/${incidentId}`);
        const inc = await res.json();

        document.getElementById('modal-ticket-title').innerText = `${inc.ticket_number} - ${inc.title}`;
        document.getElementById('modal-field-address').innerText = inc.address;
        document.getElementById('modal-field-score').innerHTML = getCivicScoreBadge(inc.civic_score);
        document.getElementById('modal-field-category').innerHTML = getCategoryBadge(inc.category);
        document.getElementById('modal-status-select').value = inc.status;
        document.getElementById('modal-department-input').value = inc.department;
        document.getElementById('modal-notes-input').value = '';

        // Photos gallery
        const gallery = document.getElementById('modal-photos-gallery');
        gallery.innerHTML = inc.reports.map((r, i) => `
            <div class="relative rounded-lg overflow-hidden border border-slate-700 bg-slate-900 group">
                <img src="${r.image_url}" class="w-full h-24 object-cover" alt="Report photo">
                <div class="absolute bottom-0 inset-x-0 p-1 bg-black/70 text-[10px] text-white">
                    #${i+1} by ${r.citizen_name} (${r.evidence_validity_score}% valid)
                </div>
            </div>
        `).join('');

        // Audit Trail
        const auditList = document.getElementById('modal-audit-trail');
        auditList.innerHTML = inc.audit_logs.map(log => `
            <li class="mb-2 ml-4">
                <div class="absolute w-2 h-2 bg-cyan-400 rounded-full mt-1.5 -left-1.5 border border-slate-900"></div>
                <div class="flex items-center justify-between text-xs">
                    <span class="font-bold text-slate-200">${log.action}</span>
                    <span class="text-[10px] text-slate-400">${timeAgo(log.timestamp)}</span>
                </div>
                <p class="text-xs text-slate-300 mt-0.5">${log.notes || ''}</p>
                <span class="text-[10px] text-slate-500">By ${log.actor}</span>
            </li>
        `).join('');

        modal.classList.remove('hidden');

    } catch (e) {
        console.error("Modal load error:", e);
        showToast("Failed to load incident detail", "error");
    }
};

window.closeLifecycleModal = function() {
    const modal = document.getElementById('lifecycle-modal');
    if (modal) modal.classList.add('hidden');
};

// Save Lifecycle Status Changes
window.saveLifecycleStatus = async function() {
    if (!selectedIncidentId) return;

    const newStatus = document.getElementById('modal-status-select').value;
    const department = document.getElementById('modal-department-input').value;
    const notes = document.getElementById('modal-notes-input').value;

    const saveBtn = document.getElementById('modal-save-btn');
    saveBtn.disabled = true;
    saveBtn.innerText = "Updating...";

    try {
        const res = await fetch(`/api/incidents/${selectedIncidentId}/status`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                status: newStatus,
                department: department,
                notes: notes || `Admin updated status to ${newStatus}`,
                actor: 'Municipal Dispatch Admin'
            })
        });

        if (!res.ok) throw new Error("Status update failed");

        showToast(`Incident status updated to '${newStatus}'!`, "success");
        closeLifecycleModal();
        loadDashboardMetrics();
        loadIncidentsTable();

    } catch (e) {
        console.error("Status update error:", e);
        showToast("Error updating lifecycle status", "error");
    } finally {
        saveBtn.disabled = false;
        saveBtn.innerText = "Save & Dispatch";
    }
};

// Filter Handlers
function initAdminFilterHandlers() {
    const catFilter = document.getElementById('admin-filter-category');
    const stFilter = document.getElementById('admin-filter-status');
    const searchInput = document.getElementById('admin-search-input');
    const sortSelect = document.getElementById('admin-sort-by');

    if (catFilter) catFilter.addEventListener('change', loadIncidentsTable);
    if (stFilter) stFilter.addEventListener('change', loadIncidentsTable);
    if (sortSelect) sortSelect.addEventListener('change', loadIncidentsTable);
    
    if (searchInput) {
        let debounceTimer;
        searchInput.addEventListener('input', () => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(loadIncidentsTable, 300);
        });
    }
}
