/**
 * CivicLens - Interactive Full-Screen Incident Map & Hotspot Explorer
 */

let map = null;
let markersLayer = null;
let heatLayer = null;
let allIncidents = [];
let isHeatmapActive = false;
let currentTileLayer = null;
let isDarkTheme = true;

const MAP_CENTER = [37.7749, -122.4194]; // Downtown Metropolis

document.addEventListener('DOMContentLoaded', () => {
    initMap();
    initFilterControls();
    loadIncidents();
});

function initMap() {
    map = L.map('civic-map', {
        zoomControl: false
    }).setView(MAP_CENTER, 14);

    // Custom Zoom Control top-right
    L.control.zoom({ position: 'topright' }).addTo(map);

    // Dark Tile Layer (CartoDB Dark Matter)
    setTileTheme(true);

    // Marker Cluster Layer
    markersLayer = L.markerClusterGroup({
        maxClusterRadius: 40,
        spiderfyOnMaxZoom: true,
        showCoverageOnHover: false,
        zoomToBoundsOnClick: true
    });
    map.addLayer(markersLayer);

    // Floating Map Control Buttons
    const heatmapToggleBtn = document.getElementById('toggle-heatmap-btn');
    if (heatmapToggleBtn) {
        heatmapToggleBtn.addEventListener('click', toggleHeatmap);
    }

    const resetViewBtn = document.getElementById('reset-view-btn');
    if (resetViewBtn) {
        resetViewBtn.addEventListener('click', () => {
            map.setView(MAP_CENTER, 14);
        });
    }

    const tileThemeBtn = document.getElementById('toggle-map-theme-btn');
    if (tileThemeBtn) {
        tileThemeBtn.addEventListener('click', () => {
            isDarkTheme = !isDarkTheme;
            setTileTheme(isDarkTheme);
            tileThemeBtn.innerText = isDarkTheme ? "🌙 Dark Map" : "☀️ Light Map";
        });
    }
}

function setTileTheme(dark) {
    if (currentTileLayer) {
        map.removeLayer(currentTileLayer);
    }

    if (dark) {
        currentTileLayer = L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
            subdomains: 'abcd',
            maxZoom: 19
        });
    } else {
        currentTileLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; OpenStreetMap contributors',
            maxZoom: 19
        });
    }
    currentTileLayer.addTo(map);
}

// Fetch Incidents from Backend API
async function loadIncidents() {
    try {
        const res = await fetch('/api/incidents/');
        allIncidents = await res.json();
        renderMarkers(allIncidents);
        updateIncidentCounter(allIncidents.length);
    } catch (e) {
        console.error("Error loading incidents:", e);
        showToast("Failed to load map incidents", "error");
    }
}

function renderMarkers(incidents) {
    markersLayer.clearLayers();

    incidents.forEach(inc => {
        const marker = createCustomMarker(inc);
        markersLayer.addLayer(marker);
    });
}

function createCustomMarker(inc) {
    const score = inc.civic_score || 50;
    let markerClass = 'pulse-marker-normal';
    let iconEmoji = '📍';

    if (inc.status === 'Resolved') {
        markerClass = 'pulse-marker-resolved';
        iconEmoji = '✓';
    } else if (score >= 80) {
        markerClass = 'pulse-marker-critical';
        iconEmoji = '🔥';
    } else if (score >= 60) {
        markerClass = 'pulse-marker-high';
        iconEmoji = '⚡';
    }

    const customIcon = L.divIcon({
        className: 'custom-leaflet-marker',
        html: `
            <div class="${markerClass}" title="${inc.title} - Score: ${inc.civic_score}">
                <span class="text-xs font-bold">${iconEmoji}</span>
            </div>
        `,
        iconSize: [30, 30],
        iconAnchor: [15, 15]
    });

    const marker = L.marker([inc.latitude, inc.longitude], { icon: customIcon });

    // Popup Content
    const popupContent = `
        <div class="p-1 max-w-xs text-slate-100">
            <div class="relative h-32 rounded-lg overflow-hidden mb-2 bg-slate-900 border border-slate-700">
                <img src="${inc.primary_image_url || '/static/sample_images/pothole_main_st.jpg'}" 
                     class="w-full h-full object-cover" alt="${inc.title}">
                <div class="absolute top-2 right-2">
                    ${getCivicScoreBadge(inc.civic_score)}
                </div>
                <div class="absolute bottom-2 left-2">
                    ${getCategoryBadge(inc.category)}
                </div>
            </div>

            <h4 class="font-bold text-sm text-white mb-1 line-clamp-1">${inc.title}</h4>
            <p class="text-xs text-slate-400 mb-2 flex items-center gap-1">
                📍 <span>${inc.address}</span>
            </p>

            <div class="flex items-center justify-between text-xs py-1.5 px-2 bg-slate-800/80 rounded-lg mb-3">
                <span class="text-slate-300">Citizen Reports: <strong class="text-cyan-400 font-bold">${inc.report_count}</strong></span>
                <span>${getStatusBadge(inc.status)}</span>
            </div>

            <button onclick="openIncidentDrawer(${inc.id})" 
                    class="w-full py-1.5 px-3 rounded-lg text-xs font-semibold bg-cyan-600 hover:bg-cyan-500 text-white transition-all shadow-md shadow-cyan-900/40">
                🔍 View Detailed Intelligence Brief
            </button>
        </div>
    `;

    marker.bindPopup(popupContent, { maxWidth: 300 });
    return marker;
}

// Side Drawer Inspector
window.openIncidentDrawer = async function(incidentId) {
    const drawer = document.getElementById('incident-drawer');
    if (!drawer) return;

    try {
        const res = await fetch(`/api/incidents/${incidentId}`);
        const inc = await res.json();

        document.getElementById('drawer-title').innerText = inc.title;
        document.getElementById('drawer-ticket').innerText = inc.ticket_number;
        document.getElementById('drawer-category').innerHTML = getCategoryBadge(inc.category);
        document.getElementById('drawer-status').innerHTML = getStatusBadge(inc.status);
        document.getElementById('drawer-score').innerHTML = getCivicScoreBadge(inc.civic_score);
        document.getElementById('drawer-address').innerText = inc.address;
        document.getElementById('drawer-department').innerText = inc.department;
        document.getElementById('drawer-time').innerText = `Reported: ${timeAgo(inc.created_at)}`;
        document.getElementById('drawer-reports-count').innerText = `${inc.report_count} Submissions Consolidating Priority`;

        // Render child reports carousel / list
        const reportsContainer = document.getElementById('drawer-reports-list');
        reportsContainer.innerHTML = inc.reports.map((rep, idx) => `
            <div class="p-3 bg-slate-900/70 border border-slate-800 rounded-xl mb-2">
                <div class="flex items-center justify-between text-xs text-slate-400 mb-1">
                    <span class="font-medium text-slate-200">#${idx + 1} Submitted by ${rep.citizen_name}</span>
                    <span class="text-[11px]">${timeAgo(rep.submitted_at)}</span>
                </div>
                <p class="text-xs text-slate-300 italic mb-2">"${rep.description || 'No comment provided'}"</p>
                <div class="flex items-center gap-2 text-[11px]">
                    <span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-semibold">Valid: ${rep.evidence_validity_score}%</span>
                    <span class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 font-semibold">Severity: ${rep.severity_score}/10</span>
                    ${rep.is_duplicate ? '<span class="px-2 py-0.5 rounded bg-cyan-500/20 text-cyan-300 font-semibold">⚡ Duplicate Linked</span>' : '<span class="px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 font-semibold">Founding Report</span>'}
                </div>
            </div>
        `).join('');

        // Action Buttons
        const actionContainer = document.getElementById('drawer-actions');
        actionContainer.innerHTML = `
            <select id="drawer-status-select" class="glass-input text-xs px-3 py-2 rounded-lg flex-1">
                <option value="Reported" ${inc.status === 'Reported' ? 'selected' : ''}>Status: Reported</option>
                <option value="Verified" ${inc.status === 'Verified' ? 'selected' : ''}>Status: Verified</option>
                <option value="Assigned" ${inc.status === 'Assigned' ? 'selected' : ''}>Status: Assigned</option>
                <option value="In Progress" ${inc.status === 'In Progress' ? 'selected' : ''}>Status: In Progress</option>
                <option value="Resolved" ${inc.status === 'Resolved' ? 'selected' : ''}>Status: Resolved</option>
            </select>
            <button onclick="updateIncidentStatusFromDrawer(${inc.id})" class="px-4 py-2 rounded-lg text-xs font-bold bg-cyan-600 hover:bg-cyan-500 text-white transition-all">
                Update Status
            </button>
        `;

        drawer.classList.remove('translate-x-full');

    } catch (e) {
        console.error("Error opening drawer:", e);
        showToast("Could not load incident details", "error");
    }
};

window.closeIncidentDrawer = function() {
    const drawer = document.getElementById('incident-drawer');
    if (drawer) drawer.classList.add('translate-x-full');
};

window.updateIncidentStatusFromDrawer = async function(incidentId) {
    const statusSelect = document.getElementById('drawer-status-select');
    const newStatus = statusSelect.value;

    try {
        const res = await fetch(`/api/incidents/${incidentId}/status`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                status: newStatus,
                notes: `Updated via Live Map Inspector`,
                actor: 'Municipal Dispatch Officer'
            })
        });

        if (!res.ok) throw new Error("Update failed");

        showToast(`Status updated to ${newStatus}!`, "success");
        loadIncidents();
        openIncidentDrawer(incidentId); // Refresh drawer

    } catch (e) {
        console.error("Failed to update status:", e);
        showToast("Error updating status", "error");
    }
};

// Heatmap Toggle
async function toggleHeatmap() {
    isHeatmapActive = !isHeatmapActive;
    const btn = document.getElementById('toggle-heatmap-btn');

    if (isHeatmapActive) {
        try {
            const res = await fetch('/api/analytics/hotspots');
            const hotspots = await res.json();

            const heatPoints = hotspots.map(h => [h.lat, h.lng, h.intensity]);

            if (heatLayer) map.removeLayer(heatLayer);

            // Leaflet heat layer
            if (typeof L.heatLayer === 'function') {
                heatLayer = L.heatLayer(heatPoints, {
                    radius: 35,
                    blur: 20,
                    maxZoom: 17,
                    gradient: { 0.2: '#06b6d4', 0.5: '#f59e0b', 0.8: '#ef4444' }
                }).addTo(map);
            } else {
                showToast("Heatmap module active", "info");
            }

            if (btn) {
                btn.classList.add('bg-rose-600', 'text-white');
                btn.innerText = "🔥 Hotspots Active";
            }
            showToast("Civic Heatmap Visualization Enabled", "info");

        } catch (e) {
            console.error("Heatmap load error:", e);
        }
    } else {
        if (heatLayer) map.removeLayer(heatLayer);
        if (btn) {
            btn.classList.remove('bg-rose-600', 'text-white');
            btn.innerText = "🗺️ Toggle Heatmap";
        }
    }
}

// Filter Controls Handler
function initFilterControls() {
    const categorySelect = document.getElementById('map-category-filter');
    const statusSelect = document.getElementById('map-status-filter');
    const severitySlider = document.getElementById('map-severity-slider');
    const severityVal = document.getElementById('map-severity-value');
    const searchInput = document.getElementById('map-search-input');

    const applyFilters = () => {
        const cat = categorySelect ? categorySelect.value : 'all';
        const st = statusSelect ? statusSelect.value : 'all';
        const minSev = severitySlider ? parseInt(severitySlider.value) : 1;
        const q = (searchInput ? searchInput.value : '').toLowerCase();

        if (severityVal && severitySlider) {
            severityVal.innerText = `${severitySlider.value}+`;
        }

        const filtered = allIncidents.filter(inc => {
            if (cat !== 'all' && !inc.category.toLowerCase().includes(cat.toLowerCase())) return false;
            if (st !== 'all' && inc.status !== st) return false;
            if (inc.base_severity < minSev) return false;
            if (q && !inc.title.toLowerCase().includes(q) && !inc.address.toLowerCase().includes(q)) return false;
            return true;
        });

        renderMarkers(filtered);
        updateIncidentCounter(filtered.length);
    };

    if (categorySelect) categorySelect.addEventListener('change', applyFilters);
    if (statusSelect) statusSelect.addEventListener('change', applyFilters);
    if (severitySlider) severitySlider.addEventListener('input', applyFilters);
    if (searchInput) searchInput.addEventListener('input', applyFilters);
}

function updateIncidentCounter(count) {
    const counter = document.getElementById('map-incident-count');
    if (counter) counter.innerText = `${count} Active Map Markers`;
}
