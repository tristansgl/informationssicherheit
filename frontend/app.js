/* Password Security Analyzer - Client Logic */

const API_BASE = "/api";

// DOM Elements
const passwordInput = document.getElementById("password-input");
const toggleVisibility = document.getElementById("toggle-visibility");
const eyeIcon = document.getElementById("eye-icon");
const resultArea = document.getElementById("result-area");
const scoreBar = document.getElementById("score-bar");
const scoreValue = document.getElementById("score-value");
const scoreLabel = document.getElementById("score-label");
const penaltyDetails = document.getElementById("penalty-details");
const penaltyList = document.getElementById("penalty-list");
const suggestionsDiv = document.getElementById("suggestions");
const suggestionList = document.getElementById("suggestion-list");
const themeToggle = document.getElementById("theme-toggle");
const themeIcon = document.getElementById("theme-icon");
const fileInput = document.getElementById("file-input");
const dropZone = document.getElementById("drop-zone");
const browseBtn = document.getElementById("browse-btn");
const fileName = document.getElementById("file-name");
const bulkLoading = document.getElementById("bulk-loading");
const bulkResults = document.getElementById("bulk-results");
const resultsBody = document.getElementById("results-body");
const exportCsvBtn = document.getElementById("export-csv");
const toggleBulkPasswords = document.getElementById("toggle-bulk-passwords");

// State
let debounceTimer = null;
let bulkData = null;
let bulkPasswordsVisible = false;

// --- Dark Mode ---
function initTheme() {
    const saved = localStorage.getItem("theme");
    if (saved === "dark" || (!saved && window.matchMedia("(prefers-color-scheme: dark)").matches)) {
        document.body.classList.add("dark");
        themeIcon.textContent = "\u2600";
    }
}

themeToggle.addEventListener("click", () => {
    document.body.classList.toggle("dark");
    const isDark = document.body.classList.contains("dark");
    localStorage.setItem("theme", isDark ? "dark" : "light");
    themeIcon.textContent = isDark ? "\u2600" : "\u263E";
});

initTheme();

// --- Password Visibility Toggle ---
toggleVisibility.addEventListener("click", () => {
    const isPassword = passwordInput.type === "password";
    passwordInput.type = isPassword ? "text" : "password";
    eyeIcon.textContent = isPassword ? "\uD83D\uDE48" : "\uD83D\uDC41";
});

// --- Single Password Analysis ---
function getScoreColor(score) {
    if (score <= 39) return "var(--weak)";
    if (score <= 69) return "var(--medium)";
    return "var(--strong)";
}

function getLabelClass(label) {
    return `label-${label}`;
}

function updateSingleResult(data) {
    resultArea.classList.remove("hidden");

    // Score bar
    scoreBar.style.width = `${data.score}%`;
    scoreBar.style.backgroundColor = getScoreColor(data.score);

    // Score value and label
    scoreValue.textContent = data.score;
    scoreValue.style.color = getScoreColor(data.score);
    scoreLabel.textContent = data.label;
    scoreLabel.className = `score-label ${getLabelClass(data.label)}`;

    // Breakdown
    document.getElementById("bd-length").textContent = `+${data.breakdown.length}`;
    document.getElementById("bd-diversity").textContent = `+${data.breakdown.diversity}`;
    document.getElementById("bd-entropy").textContent = `+${data.breakdown.entropy}`;
    document.getElementById("bd-uniqueness").textContent = `+${data.breakdown.uniqueness}`;

    const totalPenalty = data.breakdown.penalties.common_password
        + data.breakdown.penalties.patterns
        + data.breakdown.penalties.dictionary_like;
    document.getElementById("bd-penalties").textContent = totalPenalty === 0 ? "0" : totalPenalty;

    // Penalty details
    if (data.breakdown.penalties.details.length > 0) {
        penaltyDetails.classList.remove("hidden");
        penaltyList.innerHTML = data.breakdown.penalties.details
            .map(d => `<li>${escapeHtml(d)}</li>`)
            .join("");
    } else {
        penaltyDetails.classList.add("hidden");
    }

    // Suggestions
    if (data.suggestions.length > 0) {
        suggestionsDiv.classList.remove("hidden");
        suggestionList.innerHTML = data.suggestions
            .map(s => `<li>${escapeHtml(s)}</li>`)
            .join("");
    } else {
        suggestionsDiv.classList.add("hidden");
    }
}

async function analyzeSingle(password) {
    if (!password) {
        resultArea.classList.add("hidden");
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/analyze`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ password }),
        });

        if (!response.ok) {
            console.error("Analysis failed:", response.status);
            return;
        }

        const data = await response.json();
        updateSingleResult(data);
    } catch (err) {
        console.error("Analysis error:", err);
    }
}

passwordInput.addEventListener("input", () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
        analyzeSingle(passwordInput.value);
    }, 250);
});

// --- Bulk Analysis ---
function maskPassword(pw) {
    if (pw.length <= 2) return "*".repeat(pw.length);
    return pw[0] + "*".repeat(pw.length - 2) + pw[pw.length - 1];
}

function renderBulkResults(data) {
    bulkData = data;

    // Summary
    document.getElementById("sum-total").textContent = data.summary.total;
    document.getElementById("sum-weak").textContent = data.summary.weak;
    document.getElementById("sum-medium").textContent = data.summary.medium;
    document.getElementById("sum-strong").textContent = data.summary.strong;
    document.getElementById("sum-avg").textContent = data.summary.average_score;

    renderBulkTable(data.results);
    bulkResults.classList.remove("hidden");
}

function renderBulkTable(results) {
    resultsBody.innerHTML = results.map((r, i) => {
        const display = bulkPasswordsVisible ? escapeHtml(r.password) : escapeHtml(maskPassword(r.password));
        const color = getScoreColor(r.score);
        return `<tr>
            <td>${i + 1}</td>
            <td class="pw-cell">${display}</td>
            <td style="color:${color};font-weight:600">${r.score}</td>
            <td><span class="label-badge ${getLabelClass(r.label)}">${r.label}</span></td>
            <td>${escapeHtml(r.suggestions[0] || "")}</td>
        </tr>`;
    }).join("");
}

async function analyzeBulk(file) {
    bulkLoading.classList.remove("hidden");
    bulkResults.classList.add("hidden");

    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch(`${API_BASE}/analyze-bulk`, {
            method: "POST",
            body: formData,
        });

        bulkLoading.classList.add("hidden");

        if (!response.ok) {
            const err = await response.json();
            alert(`Error: ${err.detail || "Upload failed"}`);
            return;
        }

        const data = await response.json();
        renderBulkResults(data);
    } catch (err) {
        bulkLoading.classList.add("hidden");
        alert("Upload failed. Please try again.");
        console.error(err);
    }
}

// File input handlers
browseBtn.addEventListener("click", (e) => {
    e.preventDefault();
    fileInput.click();
});

dropZone.addEventListener("click", (e) => {
    if (e.target !== browseBtn) {
        fileInput.click();
    }
});

fileInput.addEventListener("change", () => {
    const file = fileInput.files[0];
    if (file) {
        fileName.textContent = file.name;
        fileName.classList.remove("hidden");
        analyzeBulk(file);
    }
});

// Drag and drop
dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.add("dragover");
});

dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("dragover");
});

dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("dragover");
    const file = e.dataTransfer.files[0];
    if (file && file.name.endsWith(".txt")) {
        fileName.textContent = file.name;
        fileName.classList.remove("hidden");
        analyzeBulk(file);
    } else {
        alert("Please upload a .txt file");
    }
});

// Toggle bulk password visibility
toggleBulkPasswords.addEventListener("click", () => {
    bulkPasswordsVisible = !bulkPasswordsVisible;
    toggleBulkPasswords.textContent = bulkPasswordsVisible ? "Hide Passwords" : "Show Passwords";
    if (bulkData) {
        renderBulkTable(bulkData.results);
    }
});

// --- CSV Export ---
exportCsvBtn.addEventListener("click", () => {
    if (!bulkData) return;

    const header = "Index,Password,Score,Strength,Suggestion";
    const rows = bulkData.results.map((r, i) => {
        const pw = csvEscape(r.password);
        const suggestion = csvEscape(r.suggestions[0] || "");
        return `${i + 1},${pw},${r.score},${r.label},${suggestion}`;
    });

    const csv = [header, ...rows].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "password_analysis.csv";
    a.click();
    URL.revokeObjectURL(url);
});

// --- Sorting ---
let sortDirection = "asc";
document.querySelector("th.sortable").addEventListener("click", () => {
    if (!bulkData) return;
    sortDirection = sortDirection === "asc" ? "desc" : "asc";
    const sorted = [...bulkData.results].sort((a, b) =>
        sortDirection === "asc" ? a.score - b.score : b.score - a.score
    );
    renderBulkTable(sorted);
});

// --- Utility ---
function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}

function csvEscape(str) {
    if (str.includes(",") || str.includes('"') || str.includes("\n")) {
        return `"${str.replace(/"/g, '""')}"`;
    }
    return str;
}
