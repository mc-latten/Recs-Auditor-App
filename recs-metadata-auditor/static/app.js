let latestResult = null;
let filteredIssues = [];
let activeSeverity = "";
let activeRules = new Set();
let activeProfile = "general_en";

const form = document.getElementById("audit-form");
const fileInput = document.getElementById("csv-file");
const dropzone = document.getElementById("dropzone");
const dropzoneTitle = document.getElementById("dropzone-title");
const dropzoneSubtitle = document.getElementById("dropzone-subtitle");
const fileInfo = document.getElementById("file-info");
const fileName = document.getElementById("file-name");
const fileMeta = document.getElementById("file-meta");
const clearFileButton = document.getElementById("clear-file-button");
const statusMessage = document.getElementById("status-message");
const auditButton = document.getElementById("audit-button");
const summarySection = document.getElementById("summary-section");
const filtersSection = document.getElementById("filters-section");
const resultsSection = document.getElementById("results-section");
const resultsBody = document.getElementById("results-body");
const ruleChips = document.getElementById("rule-chips");
const severityChips = document.getElementById("severity-chips");
const searchFilter = document.getElementById("search-filter");
const downloadCsvButton = document.getElementById("download-csv-button");
const downloadXlsxButton = document.getElementById("download-xlsx-button");
const profileTabs = document.getElementById("profile-tabs");
const rulesTableBody = document.getElementById("rules-table-body");
const profileLabel = document.getElementById("active-profile-label");
const exportNote = document.getElementById("export-note");

const PROFILE_RULES = {
  general_en: [
    ["Scope", "Row language must be English.", "error"],
    ["Meta title", "Meta title is present.", "error"],
    ["Meta title", "Meta title is 50-60 characters (warning if over 60).", "warning"],
    ["Meta title", "Meta title has no trademark symbols (®, ™, ©).", "error"],
    ["Meta description", "Meta description is present.", "error"],
    ["Meta description", "Meta description is 155-160 characters (warning if over 160).", "warning"],
    ["Meta description", "Meta description does not exactly match the title.", "error"],
    ["Meta description", "Meta description does not substantially repeat the title.", "warning"],
    ["Product tags", "At least one product tag is present.", "error"],
    ["Product tags", "No more than 2 product tags.", "error"],
    ["Product tags", "Primary product tag selected when product tags exist.", "warning"],
    ["Topic tags", "At least one topic tag is present.", "error"],
    ["Topic tags", "No more than 1-2 topic tags.", "error"],
    ["Topic tags", "Primary topic tag selected when topic tags exist.", "warning"],
  ],
  general_all_langs: [
    ["Scope", "All languages and content types are audited in one pass.", "info"],
    ["Meta title", "Meta title is present.", "error"],
    ["Meta title", "Meta title is 50-60 characters (warning if over 60).", "warning"],
    ["Meta title", "Meta title has no trademark symbols (®, ™, ©).", "error"],
    ["Meta description", "Meta description is present.", "error"],
    ["Meta description", "Meta description is 155-160 characters (warning if over 160).", "warning"],
    ["Meta description", "Meta description does not exactly match the title.", "error"],
    ["Meta description", "Meta description does not substantially repeat the title.", "warning"],
    ["Meta description", "Message is translated to match the row language.", "error"],
    ["Product tags", "At least one product tag is present.", "error"],
    ["Product tags", "No more than 2 product tags.", "error"],
    ["Product tags", "Primary product tag selected when product tags exist.", "warning"],
    ["Topic tags", "At least one topic tag is present.", "error"],
    ["Topic tags", "No more than 1-2 topic tags.", "error"],
    ["Topic tags", "Primary topic tag selected when topic tags exist.", "warning"],
  ],
  product_pages_all_langs: [
    ["Scope", "All languages; topic taxonomy is not checked for product pages.", "info"],
    ["Meta title", "Meta title is present.", "error"],
    ["Meta title", "Meta title is 50-60 characters (warning if over 60).", "warning"],
    ["Meta title", "Meta title has no trademark symbols (®, ™, ©).", "error"],
    ["Meta description", "Meta description is present.", "error"],
    ["Meta description", "Meta description is 155-160 characters (warning if over 160).", "warning"],
    ["Meta description", "Meta description does not exactly match the title.", "error"],
    ["Meta description", "Meta description is not nearly identical to the title (similarity ≥ 0.80).", "warning"],
    ["Meta description", "Message is translated to match the row language.", "error"],
    ["Product tags", "At least one product tag is present.", "error"],
    ["Product tags", "No more than 2 product tags.", "error"],
    ["Product tags", "Primary product tag selected when product tags exist.", "warning"],
    ["Product line", "taxonomy-product-line is present.", "error"],
  ],
  cert_all_langs: [
    ["Content type", "Rows must be certifications.", "error"],
    ["Name", "Certification title is present.", "error"],
    ["Message", "Message is present.", "error"],
    ["Message", "Message does not exactly match the title.", "error"],
    ["Message", "Message is 155-160 characters (warning if over 160).", "warning"],
    ["Message", "Message is translated to match the row language.", "error"],
    ["Title language", "ZH, FR, JA: certification titles should be translated.", "error"],
    ["Title language (JA)", "Japanese titles follow the Red Hat 認定… dash pattern where required.", "error"],
  ],
};

const PROFILE_LABELS = {
  general_en: "General EN (Primary requirements)",
  general_all_langs: "General (All languages)",
  product_pages_all_langs: "Product pages (All languages)",
  cert_all_langs: "Certifications (All languages)",
};

function setStatus(message) {
  statusMessage.textContent = message;
}

function formatFileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function updateFileDisplay(file) {
  if (!file) {
    dropzone.classList.remove("has-file");
    fileInfo.classList.add("hidden");
    dropzoneTitle.textContent = "Drop a CSV here or click to browse";
    dropzoneSubtitle.classList.remove("hidden");
    fileName.textContent = "";
    fileMeta.textContent = "";
    auditButton.disabled = true;
    return;
  }
  dropzone.classList.add("has-file");
  fileInfo.classList.remove("hidden");
  dropzoneTitle.textContent = "File ready to audit";
  dropzoneSubtitle.classList.add("hidden");
  fileName.textContent = file.name;
  fileMeta.textContent = `${formatFileSize(file.size)} · CSV`;
  auditButton.disabled = false;
  setStatus(`Loaded ${file.name}. Click Run audit to begin.`);
}

function setSelectedFile(file) {
  if (!file) {
    fileInput.value = "";
    updateFileDisplay(null);
    return;
  }
  const isCsv = file.name.toLowerCase().endsWith(".csv") || file.type === "text/csv";
  if (!isCsv) {
    setStatus("Please choose a CSV file.");
    return;
  }
  const transfer = new DataTransfer();
  transfer.items.add(file);
  fileInput.files = transfer.files;
  updateFileDisplay(file);
}

function clearSelectedFile() {
  latestResult = null;
  summarySection.classList.add("hidden");
  filtersSection.classList.add("hidden");
  resultsSection.classList.add("hidden");
  setSelectedFile(null);
  setStatus("File removed. Choose a CSV to run another audit.");
}

function renderRulesTable(profileId) {
  rulesTableBody.innerHTML = "";
  for (const [area, rule, severity] of PROFILE_RULES[profileId] || []) {
    const row = document.createElement("tr");
    const severityHtml =
      severity === "info"
        ? "Info only"
        : `<span class="badge ${severity}">${severity}</span>`;
    row.innerHTML = `<td>${area}</td><td>${rule}</td><td>${severityHtml}</td>`;
    rulesTableBody.appendChild(row);
  }
  if (profileLabel) {
    profileLabel.textContent = PROFILE_LABELS[profileId] || profileId;
  }
}

function setActiveProfile(profileId) {
  activeProfile = profileId;
  profileTabs.querySelectorAll(".profile-tab").forEach((tab) => {
    tab.classList.toggle("active", tab.dataset.profile === profileId);
  });
  renderRulesTable(profileId);
  latestResult = null;
  summarySection.classList.add("hidden");
  filtersSection.classList.add("hidden");
  resultsSection.classList.add("hidden");
  setStatus(`Selected ${PROFILE_LABELS[profileId]}. Upload a CSV and run the audit.`);
}

function renderSummary(summary, totalIssues) {
  document.getElementById("summary-rows").textContent = summary.total_rows;
  document.getElementById("summary-flagged").textContent = summary.rows_with_issues;
  document.getElementById("summary-issues").textContent = totalIssues;
  document.getElementById("summary-errors").textContent = summary.severity_counts.error || 0;
  document.getElementById("summary-warnings").textContent = summary.severity_counts.warning || 0;
}

function renderRuleChips(ruleStyles) {
  ruleChips.innerHTML = "";
  const allChip = document.createElement("button");
  allChip.type = "button";
  allChip.className = "chip active";
  allChip.dataset.rule = "";
  allChip.textContent = "All issue types";
  allChip.addEventListener("click", () => {
    activeRules.clear();
    updateChipStates();
    applyFilters();
  });
  ruleChips.appendChild(allChip);

  for (const style of ruleStyles) {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "chip";
    chip.dataset.rule = style.rule;
    chip.style.background = style.color;
    chip.style.borderColor = style.color;
    chip.textContent = `${style.label} (${style.count})`;
    chip.addEventListener("click", () => {
      if (activeRules.has(style.rule)) {
        activeRules.delete(style.rule);
      } else {
        activeRules.add(style.rule);
      }
      updateChipStates();
      applyFilters();
    });
    ruleChips.appendChild(chip);
  }
}

function updateChipStates() {
  const allActive = activeRules.size === 0;
  ruleChips.querySelectorAll(".chip").forEach((chip) => {
    const rule = chip.dataset.rule || "";
    chip.classList.toggle("active", rule === "" ? allActive : activeRules.has(rule));
  });
  severityChips.querySelectorAll(".chip").forEach((chip) => {
    chip.classList.toggle("active", chip.dataset.severity === activeSeverity);
  });
}

function applyFilters() {
  if (!latestResult) return;
  const search = searchFilter.value.trim().toLowerCase();
  filteredIssues = latestResult.issues.filter((issue) => {
    if (activeSeverity && issue.severity !== activeSeverity) return false;
    if (activeRules.size > 0 && !activeRules.has(issue.rule)) return false;
    if (search) {
      const haystack = `${issue.row_id} ${issue.message} ${issue.value} ${issue.field}`.toLowerCase();
      if (!haystack.includes(search)) return false;
    }
    return true;
  });
  renderIssues(filteredIssues);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function renderIssues(issues) {
  resultsBody.innerHTML = "";
  if (!issues.length) {
    const row = document.createElement("tr");
    row.innerHTML = '<td colspan="7">No issues match the current filters.</td>';
    resultsBody.appendChild(row);
    return;
  }
  const styleByRule = Object.fromEntries(
    (latestResult.rule_styles || []).map((style) => [style.rule, style])
  );
  for (const issue of issues) {
    const style = styleByRule[issue.rule] || { color: "#ffeaea", label: issue.rule };
    const row = document.createElement("tr");
    row.innerHTML = `
      <td><span class="badge ${issue.severity}">${issue.severity}</span></td>
      <td><span class="rule-chip" style="background:${style.color}; border-color:${style.color}">${escapeHtml(style.label || issue.rule)}</span></td>
      <td>${escapeHtml(issue.row_id)}</td>
      <td>${escapeHtml(issue.language || "")}</td>
      <td><code>${escapeHtml(issue.field)}</code></td>
      <td class="flagged-value">${escapeHtml(issue.value || "")}</td>
      <td>${escapeHtml(issue.message)}</td>
    `;
    resultsBody.appendChild(row);
  }
}

async function downloadFile(endpoint, filenameHint) {
  const response = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      annotated_csv: latestResult.annotated_csv,
      annotated_rows: latestResult.annotated_rows,
      issues: latestResult.issues,
      profile: latestResult.profile || activeProfile,
    }),
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.error || "Download failed.");
  }
  const blob = await response.blob();
  const disposition = response.headers.get("Content-Disposition") || "";
  const match = disposition.match(/filename=\"?([^\";]+)\"?/i);
  const filename = match ? match[1] : filenameHint;
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const file = fileInput.files[0];
  if (!file) {
    setStatus("Choose a CSV file before running the audit.");
    return;
  }
  auditButton.disabled = true;
  setStatus(`Auditing ${file.name} (${PROFILE_LABELS[activeProfile]})...`);
  try {
    const body = new FormData();
    body.append("file", file);
    body.append("profile", activeProfile);
    const response = await fetch("/api/audit", { method: "POST", body });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Audit failed.");
    latestResult = payload;
    activeSeverity = "";
    activeRules.clear();
    renderRuleChips(payload.rule_styles || []);
    renderSummary(payload.summary, payload.issues.length);
    searchFilter.value = "";
    updateChipStates();
    applyFilters();
    summarySection.classList.remove("hidden");
    filtersSection.classList.remove("hidden");
    resultsSection.classList.remove("hidden");
    setStatus(
      `${payload.profile_label}: found ${payload.issues.length} issues across ${payload.summary.rows_with_issues} rows.`
    );
  } catch (error) {
    setStatus(error.message);
  } finally {
    auditButton.disabled = !fileInput.files[0];
  }
});

fileInput.addEventListener("change", () => setSelectedFile(fileInput.files[0] || null));
clearFileButton.addEventListener("click", clearSelectedFile);
dropzone.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropzone.classList.add("is-dragover");
});
dropzone.addEventListener("dragleave", () => dropzone.classList.remove("is-dragover"));
dropzone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropzone.classList.remove("is-dragover");
  const file = event.dataTransfer?.files?.[0];
  if (file) setSelectedFile(file);
});

downloadCsvButton.addEventListener("click", async () => {
  if (!latestResult?.annotated_csv) {
    setStatus("Run an audit before downloading.");
    return;
  }
  try {
    await downloadFile("/api/download/csv", "recs-metadata-audit.csv");
  } catch (error) {
    setStatus(error.message);
  }
});

downloadXlsxButton.addEventListener("click", async () => {
  if (!latestResult?.annotated_rows?.length) {
    setStatus("Run an audit before downloading.");
    return;
  }
  try {
    await downloadFile("/api/download/xlsx", "recs-metadata-audit.xlsx");
  } catch (error) {
    setStatus(error.message);
  }
});

severityChips.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    activeSeverity = chip.dataset.severity || "";
    updateChipStates();
    applyFilters();
  });
});

searchFilter.addEventListener("input", applyFilters);

profileTabs.querySelectorAll(".profile-tab").forEach((tab) => {
  tab.addEventListener("click", () => setActiveProfile(tab.dataset.profile));
});

renderRulesTable(activeProfile);
