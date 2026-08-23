/**
 * CivicLens - Global Main Utility Script
 */

// Toast Notifications System
window.showToast = function(message, type = 'info', duration = 4500) {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = 'toast text-sm font-medium';

    let icon = 'ℹ️';
    let bgStyle = 'bg-slate-900/90 text-white border border-slate-700/80';

    if (type === 'success') {
        icon = '✅';
        bgStyle = 'bg-emerald-950/90 text-emerald-100 border border-emerald-500/50';
    } else if (type === 'error') {
        icon = '❌';
        bgStyle = 'bg-rose-950/90 text-rose-100 border border-rose-500/50';
    } else if (type === 'warning') {
        icon = '⚡';
        bgStyle = 'bg-amber-950/90 text-amber-100 border border-amber-500/50';
    }

    toast.className = `toast ${bgStyle}`;
    toast.innerHTML = `
        <span class="text-lg">${icon}</span>
        <div class="flex-1">${message}</div>
        <button onclick="this.parentElement.remove()" class="text-slate-400 hover:text-white text-xs ml-2">✕</button>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(10px) scale(0.9)';
        setTimeout(() => toast.remove(), 300);
    }, duration);
};

// Format Category Badge
window.getCategoryBadge = function(category) {
    const cat = (category || '').toLowerCase();
    if (cat.includes('pothole') || cat.includes('road')) {
        return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-rose-500/15 text-rose-400 border border-rose-500/30">🛣️ Road Hazard</span>';
    } else if (cat.includes('garbage') || cat.includes('sanitation')) {
        return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-400 border border-amber-500/30">🗑️ Sanitation</span>';
    } else if (cat.includes('streetlight') || cat.includes('electrical')) {
        return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-yellow-500/15 text-yellow-400 border border-yellow-500/30">💡 Streetlight</span>';
    } else if (cat.includes('water') || cat.includes('leak')) {
        return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-cyan-500/15 text-cyan-400 border border-cyan-500/30">💧 Water Leak</span>';
    } else if (cat.includes('drain') || cat.includes('flood')) {
        return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-teal-500/15 text-teal-400 border border-teal-500/30">🌊 Drainage Risk</span>';
    } else {
        return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-purple-500/15 text-purple-400 border border-purple-500/30">⚠️ Public Safety</span>';
    }
};

// Format Status Badge
window.getStatusBadge = function(status) {
    switch (status) {
        case 'Reported':
            return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-700/60 text-slate-300 border border-slate-600/50">⚪ Reported</span>';
        case 'Verified':
            return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-500/20 text-blue-300 border border-blue-500/40">🔍 Verified</span>';
        case 'Assigned':
            return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/40">👷 Assigned</span>';
        case 'In Progress':
            return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-purple-500/20 text-purple-300 border border-purple-500/40 animate-pulse">🔧 In Progress</span>';
        case 'Resolved':
            return '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">✅ Resolved</span>';
        default:
            return `<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-800 text-slate-300">${status}</span>`;
    }
};

// Format CivicScore Badge with Color Intensity
window.getCivicScoreBadge = function(score) {
    const val = parseFloat(score) || 0;
    if (val >= 80) {
        return `<span class="px-2.5 py-1 rounded-lg text-xs font-extrabold bg-red-950/80 text-rose-400 border border-rose-500/50 shadow-sm shadow-rose-900/40">🔥 ${val.toFixed(1)} PRIORITY</span>`;
    } else if (val >= 60) {
        return `<span class="px-2.5 py-1 rounded-lg text-xs font-bold bg-amber-950/80 text-amber-400 border border-amber-500/50">⚡ ${val.toFixed(1)} HIGH</span>`;
    } else if (val >= 40) {
        return `<span class="px-2.5 py-1 rounded-lg text-xs font-bold bg-blue-950/80 text-cyan-400 border border-cyan-500/50">🔹 ${val.toFixed(1)} MED</span>`;
    } else {
        return `<span class="px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-800 text-slate-400 border border-slate-700">🟢 ${val.toFixed(1)} LOW</span>`;
    }
};

// Relative Time Formatter
window.timeAgo = function(dateString) {
    if (!dateString) return 'recently';
    const date = new Date(dateString);
    const now = new Date();
    const diffSeconds = Math.round((now - date) / 1000);
    
    if (diffSeconds < 60) return 'just now';
    const diffMinutes = Math.round(diffSeconds / 60);
    if (diffMinutes < 60) return `${diffMinutes}m ago`;
    const diffHours = Math.round(diffMinutes / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    const diffDays = Math.round(diffHours / 24);
    if (diffDays < 30) return `${diffDays}d ago`;
    return date.toLocaleDateString();
};

// Initialize mobile menu toggle
document.addEventListener('DOMContentLoaded', () => {
    const mobileBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');
    if (mobileBtn && mobileMenu) {
        mobileBtn.addEventListener('click', () => {
            mobileMenu.classList.toggle('hidden');
        });
    }
});
