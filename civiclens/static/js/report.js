/**
 * CivicLens - Citizen Reporting Studio Logic
 */

let selectedFile = null;
let selectedPresetUrl = null;
let currentCoords = { lat: 37.7749, lng: -122.4194 };
let miniMap = null;
let marker = null;
let currentAIResult = null;

// Demo Presets with realistic sample locations
const DEMO_PRESETS = {
    pothole: {
        name: "Deep Road Pothole",
        image: "/static/sample_images/pothole_main_st.jpg",
        description: "Severe deep crater on Market St near 5th. Heavy vehicular hazard.",
        lat: 37.7794,
        lng: -122.4186,
        address: "Market St & 5th St, Downtown Metropolis"
    },
    pothole_duplicate: {
        name: "Pothole (Duplicate Test - 12m away)",
        image: "/static/sample_images/pothole_main_st.jpg",
        description: "Dangerous pothole at 5th & Market popped my bike tire this morning!",
        lat: 37.7795,
        lng: -122.4185,
        address: "Market St & 5th St Intersection, Downtown Metropolis"
    },
    garbage: {
        name: "Overflowing Dumpster",
        image: "/static/sample_images/garbage_overflow.jpg",
        description: "Overflowing commercial garbage bin blocking pedestrian walkway with foul odor.",
        lat: 37.7718,
        lng: -122.4215,
        address: "14th St & Mission St, Mission District"
    },
    streetlight: {
        name: "Broken Streetlight",
        image: "/static/sample_images/broken_streetlight.jpg",
        description: "Broken streetlight fixture with dangling wires. Total blackout on sidewalk.",
        lat: 37.7891,
        lng: -122.4014,
        address: "The Embarcadero & Folsom St, Waterfront"
    },
    water: {
        name: "Burst Water Main",
        image: "/static/sample_images/water_leak.jpg",
        description: "High pressure water pipe rupture gushing onto street asphalt.",
        lat: 37.7831,
        lng: -122.4089,
        address: "Geary Blvd & Stockton St, Union Square"
    },
    drainage: {
        name: "Blocked Storm Drain",
        image: "/static/sample_images/blocked_drainage.jpg",
        description: "Storm drain choked with trash causing localized rainwater pooling.",
        lat: 37.7682,
        lng: -122.4412,
        address: "Haight St & Ashbury St, Upper Haight"
    },
    tree: {
        name: "Fallen Tree Obstruction",
        image: "/static/sample_images/fallen_tree.jpg",
        description: "Large pine tree branch fell across northbound lane blocking traffic.",
        lat: 37.7699,
        lng: -122.4468,
        address: "Fell St & Stanyan St, Golden Gate Park Entrance"
    }
};

document.addEventListener('DOMContentLoaded', () => {
    initMiniMap();
    initUploadDropzone();
    initPresetButtons();
    initFormHandlers();

    // Default select first preset on load
    selectPreset('pothole');
});

// Initialize Leaflet Mini-Map Picker
function initMiniMap() {
    const mapElement = document.getElementById('report-mini-map');
    if (!mapElement) return;

    miniMap = L.map('report-mini-map', {
        zoomControl: false,
        attributionControl: false
    }).setView([currentCoords.lat, currentCoords.lng], 15);

    L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
        maxZoom: 19
    }).addTo(miniMap);

    const customPinIcon = L.divIcon({
        className: 'custom-div-icon',
        html: `<div class="w-8 h-8 bg-cyan-500 rounded-full flex items-center justify-center text-white border-2 border-white shadow-lg animate-bounce">📍</div>`,
        iconSize: [32, 32],
        iconAnchor: [16, 32]
    });

    marker = L.marker([currentCoords.lat, currentCoords.lng], {
        icon: customPinIcon,
        draggable: true
    }).addTo(miniMap);

    marker.on('dragend', function (e) {
        const position = marker.getLatLng();
        updateCoordinates(position.lat, position.lng);
    });

    miniMap.on('click', function (e) {
        marker.setLatLng(e.latlng);
        updateCoordinates(e.latlng.lat, e.latlng.lng);
    });

    // Locate Me button
    const locateBtn = document.getElementById('locate-me-btn');
    if (locateBtn) {
        locateBtn.addEventListener('click', () => {
            if (navigator.geolocation) {
                navigator.geolocation.getCurrentPosition(
                    (pos) => {
                        updateCoordinates(pos.coords.latitude, pos.coords.longitude);
                        miniMap.setView([pos.coords.latitude, pos.coords.longitude], 16);
                        showToast("Location captured via GPS!", "success");
                    },
                    (err) => {
                        showToast("Could not access GPS. Using map pinpoint.", "warning");
                    }
                );
            }
        });
    }
}

function updateCoordinates(lat, lng) {
    currentCoords.lat = parseFloat(lat.toFixed(6));
    currentCoords.lng = parseFloat(lng.toFixed(6));
    
    const latInput = document.getElementById('input-latitude');
    const lngInput = document.getElementById('input-longitude');
    if (latInput) latInput.value = currentCoords.lat;
    if (lngInput) lngInput.value = currentCoords.lng;

    const coordsDisplay = document.getElementById('coords-display');
    if (coordsDisplay) {
        coordsDisplay.innerText = `${currentCoords.lat}, ${currentCoords.lng}`;
    }

    // Trigger dynamic duplicate check
    checkDuplicateIncident();
}

// Drag and Drop Image Handler
function initUploadDropzone() {
    const dropzone = document.getElementById('image-dropzone');
    const fileInput = document.getElementById('file-upload-input');
    const previewContainer = document.getElementById('image-preview-container');
    const previewImg = document.getElementById('image-preview');

    if (!dropzone || !fileInput) return;

    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.add('border-cyan-500', 'bg-cyan-500/10');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.remove('border-cyan-500', 'bg-cyan-500/10');
        }, false);
    });

    dropzone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });
}

function handleFileSelect(file) {
    if (!file.type.startsWith('image/')) {
        showToast("Please upload a valid image file (JPG, PNG)", "error");
        return;
    }

    selectedFile = file;
    selectedPresetUrl = null;

    const reader = new FileReader();
    reader.onload = (e) => {
        const previewImg = document.getElementById('image-preview');
        const previewContainer = document.getElementById('image-preview-container');
        const uploadPlaceholder = document.getElementById('upload-placeholder');
        
        if (previewImg) previewImg.src = e.target.result;
        if (previewContainer) previewContainer.classList.remove('hidden');
        if (uploadPlaceholder) uploadPlaceholder.classList.add('hidden');

        // Clear active preset buttons styling
        document.querySelectorAll('.preset-btn').forEach(btn => {
            btn.classList.remove('border-cyan-500', 'bg-cyan-500/20');
        });

        // Trigger AI Analysis
        triggerAIAnalysis();
    };
    reader.readAsDataURL(file);
}

// Preset Quick Select Buttons
function initPresetButtons() {
    document.querySelectorAll('.preset-btn').forEach(button => {
        button.addEventListener('click', () => {
            const presetKey = button.getAttribute('data-preset');
            selectPreset(presetKey);
        });
    });
}

function selectPreset(presetKey) {
    const preset = DEMO_PRESETS[presetKey];
    if (!preset) return;

    selectedPresetUrl = preset.image;
    selectedFile = null;

    // Highlight button
    document.querySelectorAll('.preset-btn').forEach(btn => {
        if (btn.getAttribute('data-preset') === presetKey) {
            btn.classList.add('border-cyan-500', 'bg-cyan-500/20', 'text-cyan-300');
        } else {
            btn.classList.remove('border-cyan-500', 'bg-cyan-500/20', 'text-cyan-300');
        }
    });

    // Set preview
    const previewImg = document.getElementById('image-preview');
    const previewContainer = document.getElementById('image-preview-container');
    const uploadPlaceholder = document.getElementById('upload-placeholder');
    
    if (previewImg) previewImg.src = preset.image;
    if (previewContainer) previewContainer.classList.remove('hidden');
    if (uploadPlaceholder) uploadPlaceholder.classList.add('hidden');

    // Fill form fields
    const descInput = document.getElementById('input-description');
    const addrInput = document.getElementById('input-address');
    if (descInput) descInput.value = preset.description;
    if (addrInput) addrInput.value = preset.address;

    // Update map coords
    updateCoordinates(preset.lat, preset.lng);
    if (miniMap && marker) {
        miniMap.setView([preset.lat, preset.lng], 16);
        marker.setLatLng([preset.lat, preset.lng]);
    }

    // Run AI Simulation
    triggerAIAnalysis();
}

// Real-time AI Processing Simulation
async function triggerAIAnalysis() {
    const aiCard = document.getElementById('ai-scanner-card');
    const aiLoading = document.getElementById('ai-scanning-progress');
    const aiResults = document.getElementById('ai-analysis-results');

    if (!aiCard) return;

    aiLoading.classList.remove('hidden');
    aiResults.classList.add('hidden');

    // Prepare payload
    const formData = new FormData();
    if (selectedFile) {
        formData.append('image', selectedFile);
    } else if (selectedPresetUrl) {
        formData.append('image_url', selectedPresetUrl);
    }
    const descInput = document.getElementById('input-description');
    if (descInput && descInput.value) {
        formData.append('description', descInput.value);
    }

    try {
        const response = await fetch('/api/reports/ai-analyze', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error("AI analysis failed");

        const data = await response.json();
        currentAIResult = data;

        // Artificial delay for futuristic radar scan visualization effect
        setTimeout(() => {
            renderAIResults(data);
            aiLoading.classList.add('hidden');
            aiResults.classList.remove('hidden');
            checkDuplicateIncident();
        }, 800);

    } catch (err) {
        console.error("AI Analysis error:", err);
        aiLoading.classList.add('hidden');
    }
}

function renderAIResults(data) {
    document.getElementById('ai-detected-category').innerText = data.detected_category;
    document.getElementById('ai-confidence-badge').innerText = `${data.confidence}% Confidence`;
    
    document.getElementById('ai-validity-meter').style.width = `${data.validity_score}%`;
    document.getElementById('ai-validity-text').innerText = `${data.validity_score}% Valid Evidence`;

    const sevScore = data.severity_score;
    document.getElementById('ai-severity-score').innerText = `${sevScore}/10`;
    document.getElementById('ai-hazard-level').innerText = data.hazard_level;
    
    // Severity meter bar
    const sevMeter = document.getElementById('ai-severity-meter');
    sevMeter.style.width = `${sevScore * 10}%`;
    if (sevScore >= 8) {
        sevMeter.className = "h-full rounded-full bg-rose-500 transition-all duration-500";
    } else if (sevScore >= 6) {
        sevMeter.className = "h-full rounded-full bg-amber-500 transition-all duration-500";
    } else {
        sevMeter.className = "h-full rounded-full bg-emerald-500 transition-all duration-500";
    }

    document.getElementById('ai-department-target').innerText = data.target_department;
    document.getElementById('ai-sla-badge').innerText = `SLA: ${data.recommended_sla}`;

    // Tags
    const tagsContainer = document.getElementById('ai-tags-container');
    tagsContainer.innerHTML = data.tags.map(t => 
        `<span class="px-2 py-0.5 rounded text-xs bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">#${t}</span>`
    ).join(' ');

    // Structured brief
    document.getElementById('ai-brief-text').innerText = data.ai_summary;
}

// Check Duplicate Incident in Real-Time
async function checkDuplicateIncident() {
    const banner = document.getElementById('duplicate-alert-banner');
    if (!banner) return;

    const payload = {
        latitude: currentCoords.lat,
        longitude: currentCoords.lng,
        category: currentAIResult ? currentAIResult.detected_category : null
    };

    try {
        const res = await fetch('/api/reports/check-duplicate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await res.json();

        if (data.is_duplicate && data.matching_incident) {
            const inc = data.matching_incident;
            banner.classList.remove('hidden');
            banner.innerHTML = `
                <div class="flex items-start gap-3">
                    <span class="text-2xl animate-pulse">⚡</span>
                    <div class="flex-1">
                        <div class="flex items-center gap-2">
                            <span class="font-bold text-amber-300">Corroborating Incident Detected!</span>
                            <span class="px-2 py-0.5 rounded text-xs font-semibold bg-amber-500/30 text-amber-200 border border-amber-500/40">${inc.distance_meters}m away</span>
                        </div>
                        <p class="text-xs text-amber-100/90 mt-1">
                            An active ticket (<strong class="text-white">${inc.ticket_number}</strong>) for <em>${inc.category}</em> already exists nearby with <strong>${inc.report_count} citizen report(s)</strong>.
                        </p>
                        <p class="text-xs text-amber-300/80 mt-1 font-medium">
                            Submitting will automatically consolidate your evidence and boost its <strong>CivicScore priority</strong> without creating redundant tickets!
                        </p>
                    </div>
                </div>
            `;
        } else {
            banner.classList.add('hidden');
        }
    } catch (e) {
        console.error("Duplicate check error:", e);
    }
}

// Form Handlers & Submission
function initFormHandlers() {
    const form = document.getElementById('report-form');
    const submitBtn = document.getElementById('submit-report-btn');

    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        if (!selectedFile && !selectedPresetUrl) {
            showToast("Please upload an image or choose a demo preset", "warning");
            return;
        }

        submitBtn.disabled = true;
        submitBtn.innerHTML = `
            <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white inline-block" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
            </svg>
            Processing with AI Engine...
        `;

        const formData = new FormData();
        const citizenName = document.getElementById('input-name').value || 'Anonymous Citizen';
        const citizenEmail = document.getElementById('input-email').value;
        const description = document.getElementById('input-description').value;
        const address = document.getElementById('input-address').value;

        formData.append('citizen_name', citizenName);
        if (citizenEmail) formData.append('citizen_email', citizenEmail);
        formData.append('description', description);
        formData.append('latitude', currentCoords.lat);
        formData.append('longitude', currentCoords.lng);
        formData.append('address', address);

        if (selectedFile) {
            formData.append('image', selectedFile);
        } else if (selectedPresetUrl) {
            formData.append('preset_image_url', selectedPresetUrl);
        }

        try {
            const res = await fetch('/api/reports/submit', {
                method: 'POST',
                body: formData
            });

            if (!res.ok) throw new Error("Submission failed");

            const result = await res.json();
            showSubmissionSuccessModal(result);

        } catch (err) {
            console.error("Submission failed:", err);
            showToast("Error submitting report. Please try again.", "error");
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = `🚀 Submit Verified Civic Report`;
        }
    });
}

function showSubmissionSuccessModal(data) {
    const modal = document.getElementById('success-modal');
    if (!modal) return;

    document.getElementById('modal-ticket-number').innerText = data.ticket_number;
    document.getElementById('modal-incident-title').innerText = data.title;
    document.getElementById('modal-category').innerText = data.category;
    document.getElementById('modal-department').innerText = data.department;
    document.getElementById('modal-civic-score').innerText = `${data.civic_score}`;
    document.getElementById('modal-reports-count').innerText = `${data.total_incident_reports} Citizen Submission(s)`;
    
    const dupeBanner = document.getElementById('modal-duplicate-status');
    if (data.is_duplicate) {
        dupeBanner.innerHTML = `
            <div class="p-3 bg-amber-500/20 border border-amber-500/40 rounded-xl text-amber-300 text-xs">
                ⚡ <strong>Duplicate Consolidated:</strong> Your report successfully merged into existing Ticket <strong>${data.ticket_number}</strong>. Priority CivicScore escalated to <strong>${data.civic_score}</strong>!
            </div>
        `;
    } else {
        dupeBanner.innerHTML = `
            <div class="p-3 bg-emerald-500/20 border border-emerald-500/40 rounded-xl text-emerald-300 text-xs">
                ✨ <strong>New Unique Ticket Created:</strong> Dispatched to <strong>${data.department}</strong>.
            </div>
        `;
    }

    modal.classList.remove('hidden');
}

window.closeSuccessModal = function() {
    const modal = document.getElementById('success-modal');
    if (modal) modal.classList.add('hidden');
};
