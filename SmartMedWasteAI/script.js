// ==========================================================================
// SmartMedWaste AI — Clinical Frontend Application Script
// Problem Statement ID 26115: Smart Mobile Medical-Waste Collection System
// Strictly implements the 5 Architectural Layers & 10 Workflow Steps
// ==========================================================================

let selectedFile = null;
let latestClassification = null;
let webcamStream = null;
let audioContext = null;

// Clinical Segregation Mapping matching Biomedical Waste Management Rules, 2016 (CPCB Schedule I)
const BIN_CONFIG = {
  "Yellow Bin": {
    binClass: "bin-yellow",
    icon: "Y",
    title: "Yellow Bin (Soiled and Anatomical Waste)",
    guidance: "Non-chlorinated yellow plastic biohazard bag for blood-stained gauze, used dressings, human tissues, and applicable discarded medicines.",
    treatment: "High-temperature dual-chamber Incineration (1050-1200 °C) or Plasma Pyrolysis"
  },
  "Infectious Waste": {
    binClass: "bin-yellow",
    icon: "Y",
    title: "Yellow Bin (Soiled and Anatomical Waste)",
    guidance: "Non-chlorinated yellow plastic biohazard bag for blood-stained gauze, used dressings, human tissues, and applicable discarded medicines.",
    treatment: "High-temperature dual-chamber Incineration (1050-1200 °C) or Plasma Pyrolysis"
  },
  "Yellow - Soiled & Infectious Waste": {
    binClass: "bin-yellow",
    icon: "Y",
    title: "Yellow Bin (Soiled and Anatomical Waste)",
    guidance: "Non-chlorinated yellow plastic biohazard bag for blood-stained gauze, used dressings, human tissues, and applicable discarded medicines.",
    treatment: "High-temperature dual-chamber Incineration (1050-1200 °C) or Plasma Pyrolysis"
  },
  "Yellow - Expired Pharmaceutical Waste": {
    binClass: "bin-yellow",
    icon: "Y",
    title: "Yellow Bin (Applicable Discarded Medicines)",
    guidance: "Segregate expired or discarded medicines, cytotoxic drugs, and blister packs. Never flush in patient sinks.",
    treatment: "High-temperature Incineration (>1200 °C for Cytotoxics) or Encapsulation"
  },
  "Red Bin": {
    binClass: "bin-red",
    icon: "R",
    title: "Red Bin (Contaminated Recyclable Plastics)",
    guidance: "Non-chlorinated red plastic container for urine bags, IV tubing, catheters, contaminated plastic bottles, and plastic syringes without needles.",
    treatment: "Autoclaving / Microwaving / Hydroclaving followed by Shredding & Regranulation"
  },
  "Recyclable Plastic": {
    binClass: "bin-red",
    icon: "R",
    title: "Red Bin (Contaminated Recyclable Plastics)",
    guidance: "Non-chlorinated red plastic container for urine bags, IV tubing, catheters, contaminated plastic bottles, and plastic syringes without needles.",
    treatment: "Autoclaving / Microwaving / Hydroclaving followed by Shredding & Regranulation"
  },
  "Red - Contaminated Recyclable Waste": {
    binClass: "bin-red",
    icon: "R",
    title: "Red Bin (Contaminated Recyclable Plastics)",
    guidance: "Non-chlorinated red plastic container for urine bags, IV tubing, catheters, contaminated plastic bottles, and plastic syringes without needles.",
    treatment: "Autoclaving / Microwaving / Hydroclaving followed by Shredding & Regranulation"
  },
  "White Translucent Container": {
    binClass: "bin-white",
    icon: "S",
    title: "White Translucent Container (Sharps Waste)",
    guidance: "Statutory puncture-proof, leak-proof, tamper-proof translucent container for needles, scalpels, and contaminated metal sharps.",
    treatment: "Autoclaving or Dry Heat Sterilization followed by Needle Mutilation / Metal Recovery"
  },
  "White Container": {
    binClass: "bin-white",
    icon: "S",
    title: "White Translucent Container (Sharps Waste)",
    guidance: "Statutory puncture-proof, leak-proof, tamper-proof translucent container for needles, scalpels, and contaminated metal sharps.",
    treatment: "Autoclaving or Dry Heat Sterilization followed by Needle Mutilation / Metal Recovery"
  },
  "Sharps": {
    binClass: "bin-white",
    icon: "S",
    title: "White Translucent Container (Sharps Waste)",
    guidance: "Statutory puncture-proof, leak-proof, tamper-proof translucent container for needles, scalpels, and contaminated metal sharps.",
    treatment: "Autoclaving or Dry Heat Sterilization followed by Needle Mutilation / Metal Recovery"
  },
  "White (Translucent) - Waste Sharps": {
    binClass: "bin-white",
    icon: "S",
    title: "White Translucent Container (Sharps Waste)",
    guidance: "Statutory puncture-proof, leak-proof, tamper-proof translucent container for needles, scalpels, and contaminated metal sharps.",
    treatment: "Autoclaving or Dry Heat Sterilization followed by Needle Mutilation / Metal Recovery"
  },
  "Blue Container": {
    binClass: "bin-blue",
    icon: "B",
    title: "Blue Container (Glassware and Metallic Implants)",
    guidance: "Puncture-proof and leak-proof box with blue marking for discarded glass test tubes, medicine vials, ampoules, and metallic implants, subject to applicable exceptions.",
    treatment: "Disinfection (1-2% Sodium Hypochlorite) or Autoclaving followed by Glass Recycling"
  },
  "Blue - Glassware & Metallic Implants": {
    binClass: "bin-blue",
    icon: "B",
    title: "Blue Container (Glassware and Metallic Implants)",
    guidance: "Puncture-proof and leak-proof box with blue marking for discarded glass test tubes, medicine vials, ampoules, and metallic implants, subject to applicable exceptions.",
    treatment: "Disinfection (1-2% Sodium Hypochlorite) or Autoclaving followed by Glass Recycling"
  },
  "Black Bin": {
    binClass: "bin-black",
    icon: "G",
    title: "Black Bin (General Municipal Non-Hazardous Trash)",
    guidance: "Clean unsoiled office paper, dry cardboard packaging, food containers, and ordinary hospital refuse.",
    treatment: "Municipal Solid Waste Recycling, Sanitary Landfill, or Composting"
  },
  "General Waste": {
    binClass: "bin-black",
    icon: "G",
    title: "Black Bin (General Municipal Non-Hazardous Trash)",
    guidance: "Clean unsoiled office paper, dry cardboard packaging, food containers, and ordinary hospital refuse.",
    treatment: "Municipal Solid Waste Recycling, Sanitary Landfill, or Composting"
  },
  "Non-Biomedical General Municipal Waste": {
    binClass: "bin-black",
    icon: "G",
    title: "Black Bin (General Municipal Non-Hazardous Trash)",
    guidance: "Clean unsoiled office paper, dry cardboard packaging, food containers, and ordinary hospital refuse.",
    treatment: "Municipal Solid Waste Recycling, Sanitary Landfill, or Composting"
  },
  "Non-Clinical": {
    binClass: "bin-unassigned",
    icon: "E",
    title: "Non-Clinical Object (Domestic / E-Waste)",
    guidance: "Item is not clinical hospital biomedical waste. Send to IT reclamation or domestic collection.",
    treatment: "Electronics Reclamation / Municipal Domestic Protocol"
  },
  "Unassigned": {
    binClass: "bin-unassigned",
    icon: "?",
    title: "Quarantine / Manual Review Required",
    guidance: "Model confidence is insufficient to safely determine statutory biomedical category.",
    treatment: "Manual Review by Hospital Infection Control Committee (HICC)"
  }
};

// ==========================================================================
// DOM Elements
// ==========================================================================
const navTabs = document.querySelectorAll(".nav-tab");
const tabPanes = document.querySelectorAll(".tab-pane");

// Scanner & Operator App Elements
const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("fileInput");
const dropzonePrompt = document.getElementById("dropzonePrompt");
const previewWrap = document.getElementById("previewWrap");
const previewImg = document.getElementById("previewImg");
const clearImgBtn = document.getElementById("clearImgBtn");
const classifyBtn = document.getElementById("classifyBtn");
const cameraBtn = document.getElementById("cameraBtn");
const resultCard = document.getElementById("resultCard");

// Quality Check Elements
const qualityResolution = document.getElementById("qualityResolution");
const qualityLighting = document.getElementById("qualityLighting");
const qualitySharpness = document.getElementById("qualitySharpness");

// Classification Result Elements
const resultCategory = document.getElementById("resultCategory");
const detectedFeatures = document.getElementById("detectedFeatures");
const resultConfidence = document.getElementById("resultConfidence");
const humanReviewAlert = document.getElementById("humanReviewAlert");

// Bin Recommendation Elements
const binBanner = document.getElementById("binBanner");
const binIcon = document.getElementById("binIcon");
const binTitle = document.getElementById("binTitle");
const binGuidance = document.getElementById("binGuidance");
const treatmentMethod = document.getElementById("treatmentMethod");

// Verification & Form Elements
const confirmStreamSelect = document.getElementById("confirmStreamSelect");
const wardSelect = document.getElementById("wardSelect");
const weightInput = document.getElementById("weightInput");
const operatorInput = document.getElementById("operatorInput");
const saveRecordBtn = document.getElementById("saveRecordBtn");

// Hospital Dashboard Analytics Elements
const categoryBarsWrap = document.getElementById("categoryBarsWrap");
const departmentBarsWrap = document.getElementById("departmentBarsWrap");
const alertsList = document.getElementById("alertsList");

// Collection Board Elements
const collectionsGrid = document.getElementById("collectionsGrid");
const refreshCollectionsBtn = document.getElementById("refreshCollectionsBtn");

// Digital Registry & Audit Elements
const recordSearchInput = document.getElementById("recordSearchInput");
const filterCategorySelect = document.getElementById("filterCategorySelect");
const refreshRecordsBtn = document.getElementById("refreshRecordsBtn");
const clearFiltersBtn = document.getElementById("clearFiltersBtn");
const recordsTableBody = document.getElementById("recordsTableBody");
const auditTableBody = document.getElementById("auditTableBody");
const exportCsvBtn = document.getElementById("exportCsvBtn");

// KPI Header Elements
const kpiTotalKg = document.getElementById("kpiTotalKg");
const kpiTotalCount = document.getElementById("kpiTotalCount");
const kpiAvgConf = document.getElementById("kpiAvgConf");
const kpiPendingCount = document.getElementById("kpiPendingCount");
const kpiAlertCount = document.getElementById("kpiAlertCount");

// AMR Robot Telemetry Elements
const robotId = document.getElementById("robotId");
const robotModel = document.getElementById("robotModel");
const robotNavBadge = document.getElementById("robotNavBadge");
const robotBattery = document.getElementById("robotBattery");
const robotCompartment = document.getElementById("robotCompartment");
const robotZone = document.getElementById("robotZone");
const robotTask = document.getElementById("robotTask");
const robotWardSelect = document.getElementById("robotWardSelect");
const dispatchRobotBtn = document.getElementById("dispatchRobotBtn");

// Camera Modal Elements
const cameraModal = document.getElementById("cameraModal");
const webcamVideo = document.getElementById("webcamVideo");
const webcamCanvas = document.getElementById("webcamCanvas");
const capturePhotoBtn = document.getElementById("capturePhotoBtn");
const closeCameraBtn = document.getElementById("closeCameraBtn");
const cancelCameraBtn = document.getElementById("cancelCameraBtn");
const toast = document.getElementById("toast");

// ==========================================================================
// Initialization
// ==========================================================================
document.addEventListener("DOMContentLoaded", () => {
  setupTabNavigation();
  setupEventListeners();
  loadInitialData();

  // Periodic polling for hospital console live updates
  setInterval(() => {
    fetchStats();
  }, 10000);
});

function loadInitialData() {
  fetchStats();
  fetchRecords();
  fetchCollections();
  fetchAlerts();
  fetchAuditLogs();
  fetchRobotStatus();
}

// ==========================================================================
// 1. Tab Navigation Logic
// ==========================================================================
function setupTabNavigation() {
  navTabs.forEach((tabBtn) => {
    tabBtn.addEventListener("click", () => {
      const targetTabId = tabBtn.getAttribute("data-tab");

      navTabs.forEach((btn) => btn.classList.remove("active"));
      tabBtn.classList.add("active");

      tabPanes.forEach((pane) => {
        pane.classList.remove("active");
        pane.classList.add("hidden");
      });

      const activePane = document.getElementById(targetTabId);
      if (activePane) {
        activePane.classList.add("active");
        activePane.classList.remove("hidden");
      }

      // Refresh tab-specific data when activated
      if (targetTabId === "tab-dashboard") {
        fetchStats();
        fetchAlerts();
      } else if (targetTabId === "tab-collections") {
        fetchCollections();
      } else if (targetTabId === "tab-registry") {
        fetchRecords();
        fetchAuditLogs();
      } else if (targetTabId === "tab-robot") {
        fetchRobotStatus();
      }
    });
  });
}

// ==========================================================================
// 2. Event Listeners Setup
// ==========================================================================
function setupEventListeners() {
  // Dropzone file selection
  dropzone.addEventListener("click", (e) => {
    if (e.target === fileInput) return; // Native input click handles it
    if (e.target.closest("#clearImgBtn") || e.target.closest("#previewWrap")) return;
    fileInput.click();
  });
  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      handleSelectedFile(e.target.files[0]);
    }
  });

  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleSelectedFile(e.dataTransfer.files[0]);
    }
  });

  clearImgBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    resetScanner();
  });

  // Sample Benchmark Buttons
  document.querySelectorAll("[data-sample]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const filename = btn.getAttribute("data-sample");
      showToast(`Loading test sample: ${btn.textContent.trim()}`);
      try {
        const resp = await fetch(`/sample_images/${filename}`);
        if (!resp.ok) throw new Error("Could not load sample");
        const blob = await resp.blob();
        const file = new File([blob], filename, { type: "image/jpeg" });
        handleSelectedFile(file);
      } catch (err) {
        showToast("Error loading sample benchmark image.", true);
      }
    });
  });

  // Classification button
  classifyBtn.addEventListener("click", performClassification);

  // Setup Hospital Dustbin Selector Cards
  setupHospitalDustbinSelector();

  // Manual change of confirmed stream updates bin banner recommendation and dustbin cards
  confirmStreamSelect.addEventListener("change", (e) => {
    selectHospitalDustbin(e.target.value, true);
  });

  // Save record to digital database
  saveRecordBtn.addEventListener("click", saveDisposalRecord);

  // Refresh Collections
  if (refreshCollectionsBtn) {
    refreshCollectionsBtn.addEventListener("click", () => {
      fetchCollections();
      showToast("Collections board updated.");
    });
  }

  // Registry Search & Filters
  if (recordSearchInput) {
    recordSearchInput.addEventListener("input", debounce(fetchRecords, 300));
  }
  if (filterCategorySelect) {
    filterCategorySelect.addEventListener("change", fetchRecords);
  }
  if (refreshRecordsBtn) {
    refreshRecordsBtn.addEventListener("click", async () => {
      const origHtml = refreshRecordsBtn.innerHTML;
      refreshRecordsBtn.disabled = true;
      refreshRecordsBtn.innerHTML = `<span class="spinner-dark"></span> Refreshing...`;

      try {
        await Promise.all([
          fetchStats(),
          fetchRecords(),
          fetchAuditLogs(),
          fetchCollections(),
          fetchAlerts()
        ]);
        playAudioBeep(650, 0.05);
        showToast("Records & registry refreshed.");
      } catch (err) {
        console.error("Refresh error:", err);
        showToast("Error refreshing records.", true);
      } finally {
        refreshRecordsBtn.disabled = false;
        refreshRecordsBtn.innerHTML = origHtml;
      }
    });
  }

  if (clearFiltersBtn) {
    clearFiltersBtn.addEventListener("click", async () => {
      if (recordSearchInput) recordSearchInput.value = "";
      if (filterCategorySelect) filterCategorySelect.value = "";
      await fetchRecords();
      showToast("Filters cleared. Showing all records.");
    });
  }

  // Export CSV
  if (exportCsvBtn) {
    exportCsvBtn.addEventListener("click", () => {
      window.location.href = "/api/export-csv";
    });
  }

  // AMR Robot Dispatch
  if (dispatchRobotBtn) {
    dispatchRobotBtn.addEventListener("click", handleDispatchRobot);
  }

  // Camera Handling
  cameraBtn.addEventListener("click", openWebcam);
  closeCameraBtn.addEventListener("click", closeWebcam);
  cancelCameraBtn.addEventListener("click", closeWebcam);
  capturePhotoBtn.addEventListener("click", captureWebcamPhoto);
}

// ==========================================================================
// 3. AI Scanner & Operator App (Layers 1 & 2)
// ==========================================================================
function handleSelectedFile(file) {
  selectedFile = file;
  if (fileInput) fileInput.style.pointerEvents = "none";
  const reader = new FileReader();
  reader.onload = (e) => {
    previewImg.src = e.target.result;
    dropzonePrompt.classList.add("hidden");
    previewWrap.classList.remove("hidden");
    classifyBtn.disabled = false;
    resultCard.classList.add("hidden");
  };
  reader.readAsDataURL(file);
}

function resetScanner() {
  selectedFile = null;
  latestClassification = null;
  if (fileInput) {
    fileInput.value = "";
    fileInput.style.pointerEvents = "auto";
  }
  previewImg.src = "";
  const resultThumb = document.getElementById("resultPreviewThumb");
  if (resultThumb) {
    resultThumb.src = "";
    resultThumb.style.display = "none";
  }
  previewWrap.classList.add("hidden");
  dropzonePrompt.classList.remove("hidden");
  classifyBtn.disabled = true;
  resultCard.classList.add("hidden");
  if (weightInput) weightInput.value = "";
  if (operatorInput) operatorInput.value = "";
  if (wardSelect) wardSelect.value = "";
}

async function performClassification() {
  if (!selectedFile) return;

  classifyBtn.disabled = true;
  classifyBtn.innerHTML = `
    <span class="spinner"></span> Running Zero-Shot Vision Classifier...
  `;
  playAudioBeep(650, 0.08);

  const formData = new FormData();
  formData.append("file", selectedFile);

  try {
    const res = await fetch("/api/classify", {
      method: "POST",
      body: formData
    });

    if (!res.ok) throw new Error("Classification request failed");
    const data = await res.json();
    latestClassification = data;

    try {
      displayClassificationResult(data);
    } catch (renderErr) {
      console.error("Error in displayClassificationResult:", renderErr);
    }

    try {
      playAudioSuccess();
    } catch (audioErr) {
      console.warn("Audio playback not allowed:", audioErr);
    }

    const confDisplay = typeof data.confidence === "number" ? data.confidence.toFixed(1) : (data.confidence || "0.0");
    showToast(`Identified: ${data.object_detected || data.category} (${confDisplay}%)`);
  } catch (err) {
    console.error("Classification error:", err);
    showToast("Error during image classification.", true);
  } finally {
    classifyBtn.disabled = false;
    classifyBtn.innerHTML = `
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
        <circle cx="12" cy="12" r="10"/><path d="m10 15 5-3-5-3v6z"/>
      </svg>
      Classify Waste Item
    `;
  }
}

function displayClassificationResult(data) {
  // 1. Step 2: Preprocessing & Image Quality Check
  if (data.quality_check) {
    renderQualityBadge(qualityResolution, "Resolution", data.quality_check.resolution);
    renderQualityBadge(qualityLighting, "Lighting", data.quality_check.lighting);
    renderQualityBadge(qualitySharpness, "Sharpness", data.quality_check.sharpness);
  }

  // 2. Step 3: Object Identification & Genuine Confidence
  const resultThumb = document.getElementById("resultPreviewThumb");
  if (resultThumb && previewImg && previewImg.src) {
    resultThumb.src = previewImg.src;
    resultThumb.style.display = "block";
  }

  const objName = data.object_detected || data.category || data.predicted_category || "Unidentified Item";
  resultCategory.textContent = objName;
  detectedFeatures.textContent = data.visual_features || data.detected_visual_features || "Grounded visual contour & texture";
  const confNum = typeof data.confidence === "number" ? data.confidence.toFixed(1) : (data.confidence || "0.0");
  const confVal = typeof data.confidence === "number" ? data.confidence : parseFloat(data.confidence || 0);
  resultConfidence.textContent = `${confNum}%`;

  // 3. Step 4: Check if AI confidence >= 65% (Auto-assigned) vs < 65% (Human Decision Required)
  const reviewTitle = document.getElementById("reviewAlertTitle");
  const reviewMsg = document.getElementById("reviewAlertMsg");
  const ambiguityCard = document.getElementById("ambiguityPromptCard");
  const autoSection = document.getElementById("autonomousRoutingSection");
  const manualSection = document.getElementById("manualDecisionSection");

  const binName = data.recommended_bin || data.disposal_stream || "Yellow Bin";

  if (confVal >= 65.0) {
    // 65% and above: AI DIRECTLY SORTS TO DUSTBIN!
    // No manual popups or manual classification forms appear!
    humanReviewAlert.classList.add("hidden");
    resultConfidence.style.color = "#15803d";
    if (ambiguityCard) ambiguityCard.classList.add("hidden");

    if (autoSection) autoSection.classList.remove("hidden");
    if (manualSection) manualSection.classList.add("hidden");

    renderAutonomousRouting(data, confVal, binName);
    autoLogAutonomousRecord(data, confVal, binName);
  } else {
    // Under 65%: Human Decision Required!
    // Pop up manual decision section & 5 dustbin selection cards
    humanReviewAlert.classList.remove("hidden");
    resultConfidence.style.color = "#dc2626";
    if (reviewTitle) reviewTitle.textContent = "Human Decision Required:";
    if (reviewMsg) {
      reviewMsg.textContent = `Low AI confidence (${confVal.toFixed(1)}% < 65%). Hospital staff must select the dustbin stream below.`;
    }
    renderAmbiguityQuestions(data);

    if (autoSection) autoSection.classList.add("hidden");
    if (manualSection) manualSection.classList.remove("hidden");
  }

  // 5. Step 5: Segregation & Disposal Recommendation
  updateRecommendationBanner(binName, data.category, data.treatment_method, data.disposal_precautions);

  // 6. Map confirmed stream dropdown & activate dustbin card with autonomous routing
  selectHospitalDustbin(binName, false, confVal);

  // Reveal result card
  resultCard.classList.remove("hidden");
}

function renderAmbiguityQuestions(data) {
  const ambiguityCard = document.getElementById("ambiguityPromptCard");
  const wrap = document.getElementById("ambiguityQuestionsWrap");
  if (!ambiguityCard || !wrap) return;

  if (data.requires_confirmation && data.ambiguity_questions && data.ambiguity_questions.length > 0) {
    ambiguityCard.classList.remove("hidden");
    wrap.innerHTML = "";

    data.ambiguity_questions.forEach(q => {
      const qHeading = document.createElement("div");
      qHeading.style.fontWeight = "600";
      qHeading.style.marginBottom = "6px";
      qHeading.style.fontSize = "0.82rem";
      qHeading.textContent = q.question;
      wrap.appendChild(qHeading);

      q.options.forEach(opt => {
        const btn = document.createElement("button");
        btn.type = "button";
        const binKey = (opt.mapped_bin || opt.value || "").toLowerCase();

        let binTheme = "dustbin-opt-black";
        let iconSymbol = "⚫";
        let badgeBg = "var(--bin-black-bg)";
        let badgeBorder = "var(--bin-black-border)";
        let badgeColor = "var(--bin-black-text)";

        if (binKey.includes("yellow")) {
          binTheme = "dustbin-opt-yellow";
          iconSymbol = "🟡";
          badgeBg = "var(--bin-yellow-bg)";
          badgeBorder = "var(--bin-yellow-border)";
          badgeColor = "var(--bin-yellow-text)";
        } else if (binKey.includes("red")) {
          binTheme = "dustbin-opt-red";
          iconSymbol = "🔴";
          badgeBg = "var(--bin-red-bg)";
          badgeBorder = "var(--bin-red-border)";
          badgeColor = "var(--bin-red-text)";
        } else if (binKey.includes("white")) {
          binTheme = "dustbin-opt-white";
          iconSymbol = "⚪";
          badgeBg = "var(--bin-white-bg)";
          badgeBorder = "var(--bin-white-border)";
          badgeColor = "var(--bin-white-text)";
        } else if (binKey.includes("blue")) {
          binTheme = "dustbin-opt-blue";
          iconSymbol = "🔵";
          badgeBg = "var(--bin-blue-bg)";
          badgeBorder = "var(--bin-blue-border)";
          badgeColor = "var(--bin-blue-text)";
        }

        const isRec = opt.is_recommended ? `<span class="dustbin-rec-badge">✓ AI Suggestion</span>` : "";

        btn.className = `ambiguity-dustbin-btn ${binTheme} ${opt.is_recommended ? "is-recommended-bin" : ""}`;
        btn.innerHTML = `
          <div class="dustbin-btn-left">
            <span class="dustbin-icon">${iconSymbol}</span>
            <div class="dustbin-text-wrap">
              <div class="dustbin-label-row">
                <strong class="dustbin-title">${escapeHtml(opt.label)}</strong>
                ${isRec}
              </div>
              ${opt.subtext ? `<div class="dustbin-subtext">${escapeHtml(opt.subtext)}</div>` : ""}
            </div>
          </div>
          <span class="dustbin-badge" style="background:${badgeBg}; border:1px solid ${badgeBorder}; color:${badgeColor};">${escapeHtml(opt.mapped_bin || "Select")}</span>
        `;
        btn.addEventListener("click", async () => {
          await resolveAmbiguityChoice(data, q.id, opt);
        });
        wrap.appendChild(btn);
      });
    });
  } else {
    ambiguityCard.classList.add("hidden");
  }
}

async function resolveAmbiguityChoice(data, questionId, selectedOption) {
  try {
    const payload = {
      object_class: data.object_class || "unknown"
    };

    if (questionId === "material") {
      payload.material = selectedOption.value; // 'glass' or 'plastic'
    } else if (questionId === "has_metal_sharp") {
      payload.has_metal_sharp = (selectedOption.value === "yes");
    } else if (questionId === "manual_stream" || questionId === "single_stream" || questionId === "manual_confirm") {
      payload.manual_stream = selectedOption.mapped_bin || selectedOption.value;
    }

    const res = await fetch("/api/resolve-ambiguity", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    if (!res.ok) throw new Error("Ambiguity resolution failed");
    const updated = await res.json();

    // Merge into latestClassification
    latestClassification = { ...latestClassification, ...updated };

    // Update banner & UI
    updateRecommendationBanner(
      updated.recommended_bin,
      updated.category,
      updated.treatment_method,
      updated.disposal_precautions
    );

    selectHospitalDustbin(updated.recommended_bin, true);

    // Hide ambiguity prompt
    const ambiguityCard = document.getElementById("ambiguityPromptCard");
    if (ambiguityCard) ambiguityCard.classList.add("hidden");

    // Clear alert
    humanReviewAlert.classList.add("hidden");
    resultConfidence.style.color = "#15803d";

    showToast(`Updated to ${updated.recommended_bin} (${updated.category})`);
  } catch (err) {
    console.error(err);
    showToast("Error resolving ambiguity option.", true);
  }
}

// ==========================================================================
// Hospital Dustbins Interactive Quick-Selector (CPCB Guidelines)
// ==========================================================================
function setupHospitalDustbinSelector() {
  const cards = document.querySelectorAll(".hospital-dustbin-card");
  cards.forEach(card => {
    card.addEventListener("click", () => {
      const bin = card.getAttribute("data-bin");
      selectHospitalDustbin(bin, true);
    });
  });

  const toggleOverrideBtn = document.getElementById("toggleManualOverrideBtn");
  if (toggleOverrideBtn) {
    toggleOverrideBtn.addEventListener("click", () => {
      const manualSection = document.getElementById("manualDecisionSection");
      if (manualSection) {
        manualSection.classList.toggle("hidden");
        manualSection.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  }

  const autoNextBtn = document.getElementById("autoSortNextBtn");
  if (autoNextBtn) {
    autoNextBtn.addEventListener("click", () => {
      resetScanner();
    });
  }
}

function renderAutonomousRouting(data, confVal, binName) {
  const canonicalBin = formatContainerDisplay(binName);

  const autoItemName = document.getElementById("autoItemName");
  const autoItemFeature = document.getElementById("autoItemFeature");
  const autoTargetBinVisual = document.getElementById("autoTargetBinVisual");
  const autoTargetBinBadge = document.getElementById("autoTargetBinBadge");
  const autoTargetBinLabel = document.getElementById("autoTargetBinLabel");
  const autoTargetBinAction = document.getElementById("autoTargetBinAction");

  if (autoItemName) {
    autoItemName.textContent = data.object_detected || data.category || "Medical Waste Item";
  }
  if (autoItemFeature) {
    autoItemFeature.textContent = data.visual_features || data.detected_visual_features || "Grounded clinical contour & texture";
  }

  // Clone dustbin illustration and details from the matching card
  const matchedCard = document.querySelector(`.hospital-dustbin-card[data-bin="${canonicalBin}"]`);
  if (matchedCard) {
    const svgEl = matchedCard.querySelector(".dustbin-svg");
    if (svgEl && autoTargetBinVisual) {
      autoTargetBinVisual.innerHTML = svgEl.outerHTML;
    }
    const badgeEl = matchedCard.querySelector(".dustbin-badge-cpcb");
    if (badgeEl && autoTargetBinBadge) {
      const cleanClass = badgeEl.className.replace('dustbin-badge-cpcb', '').trim();
      autoTargetBinBadge.className = `target-bin-badge ${cleanClass}`;
      autoTargetBinBadge.textContent = badgeEl.textContent;
    }
    const nameEl = matchedCard.querySelector(".dustbin-card-name");
    if (nameEl && autoTargetBinLabel) {
      autoTargetBinLabel.textContent = nameEl.textContent;
    }
  } else {
    if (autoTargetBinBadge) autoTargetBinBadge.textContent = canonicalBin;
    if (autoTargetBinLabel) autoTargetBinLabel.textContent = "Disposal Stream";
  }

  if (autoTargetBinAction) {
    autoTargetBinAction.textContent = `✓ Lid Opened & Waste Deposited into ${canonicalBin}`;
  }
}

let lastAutoLoggedSignature = null;

async function autoLogAutonomousRecord(data, confVal, binName) {
  const predCat = data.category || data.predicted_category || "General Waste";
  const confirmedCategory = formatContainerDisplay(binName);
  const dept = (wardSelect && wardSelect.value) ? wardSelect.value : "Emergency Ward";
  const weight = (weightInput && weightInput.value && parseFloat(weightInput.value) > 0) ? parseFloat(weightInput.value) : 1.0;
  const operator = "SmartMedWaste AI (Autonomous)";
  const imgUrl = (latestClassification && latestClassification.image_url) ? latestClassification.image_url : "";

  // Signature to prevent duplicate auto-logs on duplicate events
  const sig = `${predCat}_${confirmedCategory}_${confVal.toFixed(1)}_${imgUrl}`;
  if (lastAutoLoggedSignature === sig) {
    return;
  }
  lastAutoLoggedSignature = sig;

  const autoLoggedText = document.getElementById("autoLoggedText");
  if (autoLoggedText) {
    autoLoggedText.innerHTML = `<span class="spinner-dark" style="width:14px;height:14px;"></span> Routing waste directly to <strong>${escapeHtml(confirmedCategory)}</strong> and logging...`;
  }

  const payload = {
    category: predCat,
    predicted_category: predCat,
    confirmed_category: confirmedCategory,
    department: dept,
    quantity: weight,
    confidence: confVal,
    operator: operator,
    image_url: imgUrl
  };

  try {
    const res = await fetch("/api/records", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    if (res.ok) {
      const resData = await res.json();
      if (autoLoggedText) {
        autoLoggedText.innerHTML = `✓ Waste directly routed to <strong>${escapeHtml(confirmedCategory)}</strong>. Logged in Digital Registry as <strong>${escapeHtml(resData.id || "MW-Auto")}</strong> (Auto-Sorted by AI).`;
      }
      playAudioBeep(780, 0.08);
      showToast(`AI Autonomous: Directly routed to ${confirmedCategory} (${resData.id || "MW"})`);
      fetchRecords();
      fetchStats();
      fetchCollections();
    } else {
      if (autoLoggedText) {
        autoLoggedText.innerHTML = `⚠️ Direct routing active. Click below to inspect registry.`;
      }
    }
  } catch (err) {
    console.error("Auto-log request failed:", err);
    if (autoLoggedText) {
      autoLoggedText.innerHTML = `✓ Direct routing active for <strong>${escapeHtml(confirmedCategory)}</strong>.`;
    }
  }
}

function formatContainerDisplay(catName) {
  if (!catName) return "Unassigned";
  const cat = catName.toLowerCase();
  if (cat.includes("yellow") || cat.includes("infectious") || cat.includes("soiled") || cat.includes("anatomical")) {
    return "Yellow Bin";
  }
  if (cat.includes("red") || cat.includes("plastic") || cat.includes("recyclable")) {
    return "Red Bin";
  }
  if (cat.includes("white") || cat.includes("sharp") || cat.includes("needle")) {
    return "White Translucent Container";
  }
  if (cat.includes("blue") || cat.includes("glass") || cat.includes("vial") || cat.includes("implant")) {
    return "Blue Container";
  }
  if (cat.includes("black") || cat.includes("general") || cat.includes("trash")) {
    return "Black Bin";
  }
  return catName;
}

function selectHospitalDustbin(binName, isStaffAction = false, confidenceVal = null) {
  if (!binName) return;

  let canonicalBin = "Yellow Bin";
  const val = (binName || "").toLowerCase();
  if (val.includes("yellow") || val.includes("soiled") || val.includes("anatomical") || val.includes("infectious")) {
    canonicalBin = "Yellow Bin";
  } else if (val.includes("red") || val.includes("plastic") || val.includes("recyclable")) {
    canonicalBin = "Red Bin";
  } else if (val.includes("white") || val.includes("sharp") || val.includes("needle") || val.includes("scalpel")) {
    canonicalBin = "White Translucent Container";
  } else if (val.includes("blue") || val.includes("glass") || val.includes("vial") || val.includes("ampoule") || val.includes("implant")) {
    canonicalBin = "Blue Container";
  } else if (val.includes("black") || val.includes("general") || val.includes("trash") || val.includes("municipal") || val.includes("non-biomedical") || val.includes("paper") || val.includes("cardboard")) {
    canonicalBin = "Black Bin";
  } else if (val.includes("non-clinical")) {
    canonicalBin = "Non-Clinical";
  }

  // 1. Highlight the chosen dustbin card
  const cards = document.querySelectorAll(".hospital-dustbin-card");
  cards.forEach(card => {
    const cardBin = card.getAttribute("data-bin");
    if (cardBin === canonicalBin) {
      card.classList.add("active");
    } else {
      card.classList.remove("active");
    }
  });

  // 2. Sync the dropdown selection
  if (confirmStreamSelect) {
    confirmStreamSelect.value = canonicalBin;
  }

  // 3. Update the statutory recommendation banner
  updateRecommendationBanner(canonicalBin);

  // 4. Update the staff classification status feedback
  const statusEl = document.getElementById("staffClassificationStatus");
  const msgEl = document.getElementById("staffClassificationMsg");
  const hintEl = document.querySelector(".dustbin-classifier-hint");
  const saveBtn = document.getElementById("saveRecordBtn");
  const displayLabel = formatContainerDisplay(canonicalBin);

  if (msgEl) {
    if (isStaffAction) {
      msgEl.innerHTML = `✓ <strong>Staff Selected Stream:</strong> <strong>${escapeHtml(displayLabel)}</strong>`;
      if (statusEl) {
        statusEl.style.backgroundColor = "#f0fdf4";
        statusEl.style.borderColor = "#86efac";
        statusEl.style.color = "#15803d";
      }
      if (hintEl) {
        hintEl.innerHTML = `<span style="color: #15803d; font-weight: 600;">✓ Verified by Staff: ${escapeHtml(displayLabel)}</span>`;
      }
      if (saveBtn) {
        saveBtn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg> Log Verified Waste Record (Staff Confirmed)`;
      }
      playAudioBeep(680, 0.05);
      showToast(`Hospital Staff classified as: ${displayLabel}`);

      // Clear alert and unblock
      if (humanReviewAlert) humanReviewAlert.classList.add("hidden");
      if (resultConfidence) resultConfidence.style.color = "#15803d";
    } else if (confidenceVal !== null && confidenceVal >= 65.0) {
      // High AI Confidence (>= 65%): AI Auto-Assigns by itself!
      msgEl.innerHTML = `🤖 <strong>AI Auto-Assigned:</strong> <strong>${escapeHtml(displayLabel)}</strong> (Confidence: ${confidenceVal.toFixed(1)}% ≥ 65%). No manual decision needed.`;
      if (statusEl) {
        statusEl.style.backgroundColor = "#ecfdf5";
        statusEl.style.borderColor = "#10b981";
        statusEl.style.color = "#065f46";
      }
      if (hintEl) {
        hintEl.innerHTML = `<span style="color: #059669; font-weight: 600;">✓ High AI Confidence (≥ 65%): Dustbin automatically assigned by AI.</span>`;
      }
      if (saveBtn) {
        saveBtn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg> ✓ Confirm &amp; Log AI Assignment (${escapeHtml(canonicalBin)})`;
      }
    } else if (confidenceVal !== null && confidenceVal < 65.0) {
      // Low AI Confidence (< 65%): Asks for human decision!
      msgEl.innerHTML = `⚠️ <strong>Human Decision Required:</strong> AI confidence is low (${confidenceVal.toFixed(1)}% &lt; 65%). Hospital staff must select the correct dustbin:`;
      if (statusEl) {
        statusEl.style.backgroundColor = "#fffbeb";
        statusEl.style.borderColor = "#f59e0b";
        statusEl.style.color = "#92400e";
      }
      if (hintEl) {
        hintEl.innerHTML = `<span style="color: #d97706; font-weight: 600;">⚠️ Low AI Confidence (&lt; 65%): Please tap the correct dustbin to decide.</span>`;
      }
      if (saveBtn) {
        saveBtn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg> Log Verified Waste Record (Staff Confirmed)`;
      }
    } else {
      msgEl.innerHTML = `Status: AI suggested <strong>${escapeHtml(displayLabel)}</strong>.`;
      if (statusEl) {
        statusEl.style.backgroundColor = "#fafbfc";
        statusEl.style.borderColor = "#e2e8f0";
        statusEl.style.color = "#475569";
      }
    }
  }
}

function mapConfirmedStream(binName) {
  selectHospitalDustbin(binName, false);
}

function renderQualityBadge(element, label, value) {
  element.textContent = `${label}: ${value}`;
  if (value.toLowerCase().includes("pass") || value.toLowerCase().includes("normal") || value.toLowerCase().includes("clear")) {
    element.style.backgroundColor = "#dcfce7";
    element.style.color = "#15803d";
  } else {
    element.style.backgroundColor = "#fee2e2";
    element.style.color = "#b91c1c";
  }
}

function updateRecommendationBanner(binColor, customTitle, customTreatment, precautions) {
  const config = BIN_CONFIG[binColor] || BIN_CONFIG["Unassigned"];

  binBanner.className = `bin-banner ${config.binClass}`;
  binIcon.textContent = config.icon;
  binTitle.textContent = `${config.title} — ${customTitle || binColor}`;
  binGuidance.textContent = config.guidance;
  treatmentMethod.textContent = `Treatment: ${customTreatment || config.treatment}`;

  // Render Precautions
  const precautionsList = document.getElementById("precautionsList");
  if (precautionsList) {
    precautionsList.innerHTML = "";
    const list = precautions && precautions.length > 0 ? precautions : [
      "Follow Hospital Infection Control Committee (HICC) guidelines.",
      "Ensure proper color-coded containerization before dispatch."
    ];
    list.forEach(p => {
      const li = document.createElement("li");
      li.textContent = p;
      precautionsList.appendChild(li);
    });
  }
}

// ==========================================================================
// 4. Digital Registry & Human Verification Save (Layers 3 & 4)
// ==========================================================================
async function saveDisposalRecord() {
  const confirmedCategory = confirmStreamSelect.value;
  const ward = wardSelect.value;
  const weightVal = weightInput.value ? weightInput.value.trim() : "";
  const weight = parseFloat(weightVal);
  const operator = operatorInput.value ? operatorInput.value.trim() : "";

  if (!ward) {
    showToast("Please select a Hospital Department / Ward.", true);
    wardSelect.focus();
    return;
  }

  if (!weightVal || isNaN(weight) || weight <= 0) {
    showToast("Please enter a valid Quantity in kg (e.g. 1.5).", true);
    weightInput.focus();
    return;
  }

  if (!operator) {
    showToast("Please enter the Operator Name / ID.", true);
    operatorInput.focus();
    return;
  }

  const predCat = (latestClassification && (latestClassification.category || latestClassification.predicted_category)) || confirmedCategory || "General Waste";
  const confVal = (latestClassification && typeof latestClassification.confidence === "number") ? latestClassification.confidence : 95.0;
  const imgUrl = (latestClassification && latestClassification.image_url) ? latestClassification.image_url : "";

  const payload = {
    category: predCat,
    predicted_category: predCat,
    confirmed_category: confirmedCategory,
    department: ward,
    quantity: weight,
    confidence: confVal,
    operator: operator,
    image_url: imgUrl
  };

  saveRecordBtn.disabled = true;
  saveRecordBtn.textContent = "Committing to Relational Database...";

  try {
    const res = await fetch("/api/records", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    if (!res.ok) throw new Error("Could not commit record");
    const data = await res.json();

    playAudioSuccess();
    showToast(`Committed! Waste ID: ${data.id}. Collection task auto-generated.`);

    // Reset scanner workflow
    resetScanner();

    // Refresh application state
    fetchStats();
    fetchRecords();
    fetchCollections();
    fetchAlerts();
    fetchAuditLogs();
  } catch (err) {
    console.error(err);
    showToast("Error saving record to database.", true);
  } finally {
    saveRecordBtn.disabled = false;
    saveRecordBtn.innerHTML = `
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
        <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/>
      </svg>
      Confirm &amp; Commit to Digital Registry
    `;
  }
}

// ==========================================================================
// 5. Hospital Analytics & KPIs (Layer 5)
// ==========================================================================
async function fetchStats() {
  try {
    const res = await fetch(`/api/stats?_t=${Date.now()}`, { cache: "no-store" });
    if (!res.ok) return;
    const data = await res.json();

    if (kpiTotalKg) kpiTotalKg.innerHTML = `${data.total_weight_kg.toFixed(1)} <span class="kpi-unit">kg</span>`;
    if (kpiTotalCount) kpiTotalCount.textContent = data.total_records;
    if (kpiAvgConf) kpiAvgConf.innerHTML = `${data.avg_confidence.toFixed(1)}<span class="kpi-unit">%</span>`;
    if (kpiPendingCount) kpiPendingCount.textContent = data.pending_collections;
    if (kpiAlertCount) kpiAlertCount.textContent = data.active_alerts;

    renderAnalyticsBars(data);
  } catch (err) {
    console.error("Failed to load statistics:", err);
  }
}

function renderAnalyticsBars(data) {
  // Category Breakdown Bars
  if (categoryBarsWrap && data.category_distribution) {
    const totalWeight = data.total_weight_kg > 0 ? data.total_weight_kg : 1;
    categoryBarsWrap.innerHTML = data.category_distribution.map((cat) => {
      const pct = Math.min(100, Math.round((cat.kg / totalWeight) * 100));
      const color = getCategoryColor(cat.name);
      return `
        <div class="analytics-bar-item">
          <div class="analytics-bar-label">
            <span>${cat.name} (${cat.count} items)</span>
            <span><strong>${cat.kg} kg</strong> (${pct}%)</span>
          </div>
          <div class="analytics-bar-track">
            <div class="analytics-bar-fill" style="width: ${pct}%; background-color: ${color};"></div>
          </div>
        </div>
      `;
    }).join("");
  }

  // Department Breakdown Bars
  if (departmentBarsWrap && data.department_distribution) {
    const totalWeight = data.total_weight_kg > 0 ? data.total_weight_kg : 1;
    departmentBarsWrap.innerHTML = data.department_distribution.map((dept) => {
      const pct = Math.min(100, Math.round((dept.kg / totalWeight) * 100));
      return `
        <div class="analytics-bar-item">
          <div class="analytics-bar-label">
            <span>${dept.department}</span>
            <span><strong>${dept.kg} kg</strong> (${pct}%)</span>
          </div>
          <div class="analytics-bar-track">
            <div class="analytics-bar-fill" style="width: ${pct}%; background-color: #0284c7;"></div>
          </div>
        </div>
      `;
    }).join("");
  }
}

function getCategoryColor(category) {
  const cat = (category || "").toLowerCase();
  if (cat.includes("yellow") || cat.includes("infectious") || cat.includes("soiled") || cat.includes("anatomical")) return "#ca8a04";
  if (cat.includes("red") || cat.includes("plastic") || cat.includes("recyclable")) return "#dc2626";
  if (cat.includes("white") || cat.includes("sharp") || cat.includes("needle")) return "#64748b";
  if (cat.includes("blue") || cat.includes("glass") || cat.includes("implant")) return "#2563eb";
  if (cat.includes("pharma")) return "#ea580c";
  if (cat.includes("black") || cat.includes("general") || cat.includes("trash")) return "#475569";
  return "#0284c7";
}

// ==========================================================================
// 6. Hospital Alerts & Operational Notifications (Layer 5)
// ==========================================================================
async function fetchAlerts() {
  try {
    const res = await fetch(`/api/alerts?_t=${Date.now()}`, { cache: "no-store" });
    if (!res.ok) return;
    const alerts = await res.json();

    if (!alertsList) return;
    if (alerts.length === 0) {
      alertsList.innerHTML = `<div style="color: #64748b; font-size: 0.82rem; padding: 12px 0;">No active hospital alerts. Systems operating within nominal parameters.</div>`;
      return;
    }

    alertsList.innerHTML = alerts.map((a) => {
      const isResolved = a.status === "Resolved";
      const alertClass = isResolved ? "alert-resolved" : (a.severity === "Critical" ? "alert-critical" : (a.severity === "High" ? "alert-warning" : "alert-info"));
      return `
        <div class="alert-item ${alertClass}">
          <div class="alert-content">
            <strong>${escapeHtml(a.title)}</strong>
            <p>${escapeHtml(a.description)}</p>
            <div class="alert-meta">Location: ${escapeHtml(a.location)} · Severity: ${escapeHtml(a.severity)} · Status: ${escapeHtml(a.status)} · ${a.created_at || "Recent"}</div>
          </div>
          ${!isResolved ? `<button class="alert-btn-resolve" onclick="resolveAlert(${a.id})">Acknowledge</button>` : `<span style="font-size:0.75rem; color:#15803d; font-weight:600;">✓ Resolved</span>`}
        </div>
      `;
    }).join("");
  } catch (err) {
    console.error("Failed to load alerts:", err);
  }
}

async function resolveAlert(alertId) {
  try {
    const res = await fetch(`/api/alerts/${alertId}/resolve`, { method: "POST" });
    if (!res.ok) throw new Error("Could not resolve alert");
    showToast(`Alert #${alertId} acknowledged and resolved.`);
    fetchAlerts();
    fetchStats();
    fetchAuditLogs();
  } catch (err) {
    showToast("Error updating alert status.", true);
  }
}

// ==========================================================================
// 7. Collection Tracking Board (Layer 4 & 5)
// ==========================================================================
async function fetchCollections() {
  try {
    const res = await fetch(`/api/collections?_t=${Date.now()}`, { cache: "no-store" });
    if (!res.ok) return;
    const collections = await res.json();

    if (!collectionsGrid) return;
    if (collections.length === 0) {
      collectionsGrid.innerHTML = `<div style="color: #64748b; font-size: 0.85rem; padding: 24px; text-align: center; grid-column: 1/-1;">No collection tasks currently logged.</div>`;
      return;
    }

    collectionsGrid.innerHTML = collections.map((col) => {
      const isUrgent = col.priority === "Urgent";
      const cardClass = isUrgent ? "col-card col-card-urgent" : "col-card";
      const badgeClass = isUrgent ? "badge-urgent" : "badge-normal";

      let actionButtons = "";
      if (col.status === "Pending") {
        actionButtons = `
          <button class="col-btn" onclick="updateCollectionStatus(${col.id}, 'In Transit')">
            Dispatch AMR / In Transit
          </button>
        `;
      } else if (col.status === "In Transit") {
        actionButtons = `
          <button class="col-btn" style="background-color: #15803d;" onclick="updateCollectionStatus(${col.id}, 'Collected')">
            Mark Collected
          </button>
        `;
      } else {
        actionButtons = `
          <span style="font-size: 0.78rem; font-weight: 700; color: #15803d; text-align: center; width: 100%; padding: 6px;">
            ✓ Completed (${col.completion_time || "Done"})
          </span>
        `;
      }

      return `
        <div class="${cardClass}">
          <div>
            <div class="col-header">
              <span class="col-id">COL-${col.id} · Ref: ${col.record_id}</span>
              <span class="${badgeClass}">${col.priority} Priority</span>
            </div>
            <div class="col-ward">${escapeHtml(col.department)}</div>
          </div>

          <div class="col-details">
            <div>
              <span>Waste Stream:</span>
              <strong>${escapeHtml(col.category)}</strong>
            </div>
            <div>
              <span>Weight:</span>
              <strong>${col.quantity} kg</strong>
            </div>
            <div>
              <span>Deadline:</span>
              <strong>${escapeHtml(col.deadline)}</strong>
            </div>
            <div>
              <span>Assigned Carrier:</span>
              <strong>${escapeHtml(col.operator || "AMR-UNIT-01")}</strong>
            </div>
          </div>

          <div class="col-actions">
            ${actionButtons}
          </div>
        </div>
      `;
    }).join("");
  } catch (err) {
    console.error("Failed to fetch collections:", err);
  }
}

async function updateCollectionStatus(colId, newStatus) {
  try {
    playAudioBeep(520, 0.08);
    const res = await fetch(`/api/collections/${colId}/status`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: newStatus, operator: "AMR-UNIT-01 (Operator)" })
    });

    if (!res.ok) throw new Error("Could not update collection status");
    showToast(`Task COL-${colId} status transitioned to ${newStatus}.`);

    fetchCollections();
    fetchStats();
    fetchRecords();
    fetchAuditLogs();
  } catch (err) {
    console.error(err);
    showToast("Error updating collection status.", true);
  }
}

// ==========================================================================
// 8. Digital Waste Registry & Audit Logs (Layer 4)
// ==========================================================================
async function fetchRecords() {
  try {
    const search = recordSearchInput ? recordSearchInput.value.trim() : "";
    const category = filterCategorySelect ? filterCategorySelect.value : "";

    let url = `/api/records?_t=${Date.now()}&`;
    if (search) url += `search=${encodeURIComponent(search)}&`;
    if (category) url += `category=${encodeURIComponent(category)}&`;

    const res = await fetch(url, { cache: "no-store" });
    if (!res.ok) return;
    const records = await res.json();

    if (!recordsTableBody) return;
    recordsTableBody.style.transition = "opacity 0.15s ease";
    recordsTableBody.style.opacity = "0.5";
    setTimeout(() => { if (recordsTableBody) recordsTableBody.style.opacity = "1"; }, 150);

    if (records.length === 0) {
      recordsTableBody.innerHTML = `<tr><td colspan="9" class="table-empty">No matching biomedical waste records found.</td></tr>`;
      return;
    }

    recordsTableBody.innerHTML = records.map((rec) => {
      let statusBadge = `<span class="badge-verified">Verified</span>`;
      if (rec.status === "Requires Review" || rec.human_review_required === 1) {
        statusBadge = `<span class="badge-review">Review Flag</span>`;
      } else if (rec.status === "Collected") {
        statusBadge = `<span class="badge-collected">Collected</span>`;
      }

      const displayCategory = formatContainerDisplay(rec.confirmed_category);

      return `
        <tr>
          <td><strong>${rec.id}</strong></td>
          <td>${rec.date} ${rec.time}</td>
          <td>${escapeHtml(rec.department)}</td>
          <td>
            <span style="display:inline-block; width:8px; height:8px; border-radius:50%; background-color:${getCategoryColor(displayCategory)}; margin-right:5px;"></span>
            ${escapeHtml(displayCategory)}
          </td>
          <td><strong>${rec.quantity} kg</strong></td>
          <td>${rec.confidence ? rec.confidence.toFixed(1) + "%" : "—"}</td>
          <td>${escapeHtml(rec.operator)}</td>
          <td>${statusBadge}</td>
          <td>
            <button class="btn-danger-sm" onclick="deleteRecord('${rec.id}')">Delete</button>
          </td>
        </tr>
      `;
    }).join("");
  } catch (err) {
    console.error("Failed to load records:", err);
  }
}

async function deleteRecord(recordId) {
  if (!confirm(`Are you sure you want to remove ${recordId} from the digital registry? This will be recorded in the audit log.`)) {
    return;
  }

  try {
    const res = await fetch(`/api/records/${recordId}`, { method: "DELETE" });
    if (!res.ok) throw new Error("Could not delete record");
    showToast(`Record ${recordId} deleted.`);
    fetchRecords();
    fetchStats();
    fetchCollections();
    fetchAuditLogs();
  } catch (err) {
    showToast("Error deleting record.", true);
  }
}

async function fetchAuditLogs() {
  try {
    const res = await fetch(`/api/audit-logs?_t=${Date.now()}`, { cache: "no-store" });
    if (!res.ok) return;
    const logs = await res.json();

    if (!auditTableBody) return;
    if (logs.length === 0) {
      auditTableBody.innerHTML = `<tr><td colspan="6" class="table-empty">No audit events recorded yet.</td></tr>`;
      return;
    }

    auditTableBody.innerHTML = logs.map((log) => `
      <tr>
        <td style="white-space:nowrap;">${log.timestamp}</td>
        <td>${escapeHtml(log.user_name)}</td>
        <td><code>${escapeHtml(log.action)}</code></td>
        <td>${escapeHtml(log.target_id || "—")}</td>
        <td>${escapeHtml(log.changes_made)}</td>
        <td>${escapeHtml(log.result)}</td>
      </tr>
    `).join("");
  } catch (err) {
    console.error("Failed to load audit trail:", err);
  }
}

// ==========================================================================
// 9. Autonomous Mobile Robot (AMR) Integration (Section 7)
// ==========================================================================
async function fetchRobotStatus() {
  try {
    const res = await fetch("/api/robot-status");
    if (!res.ok) return;
    const data = await res.json();

    if (robotId) robotId.textContent = data.robot_id;
    if (robotModel) robotModel.textContent = data.model;
    if (robotNavBadge) robotNavBadge.textContent = data.navigation_state;
    if (robotBattery) robotBattery.textContent = `${data.battery_pct}%`;
    if (robotCompartment) robotCompartment.textContent = `${data.compartment_fill_pct}% Full`;
    if (robotZone) robotZone.textContent = data.current_zone;
    if (robotTask) robotTask.textContent = data.assigned_task;
  } catch (err) {
    console.error("Failed to load AMR robot status:", err);
  }
}

async function handleDispatchRobot() {
  const destinationWard = robotWardSelect.value;
  const taskId = "TASK-" + Math.floor(1000 + Math.random() * 9000);

  dispatchRobotBtn.disabled = true;
  dispatchRobotBtn.textContent = "Dispatching AMR Unit...";
  playAudioBeep(880, 0.1);

  try {
    const res = await fetch("/api/robot-dispatch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ department: destinationWard, task_id: taskId })
    });

    if (!res.ok) throw new Error("Dispatch command failed");
    const data = await res.json();

    playAudioSuccess();
    showToast(`AMR Unit autonomous dispatch confirmed to ${destinationWard}!`);

    fetchRobotStatus();
    fetchAuditLogs();
  } catch (err) {
    console.error(err);
    showToast("Error transmitting dispatch command to AMR unit.", true);
  } finally {
    dispatchRobotBtn.disabled = false;
    dispatchRobotBtn.textContent = "Dispatch AMR Unit";
  }
}

// ==========================================================================
// 10. Live Camera Scanner Workflow
// ==========================================================================
async function openWebcam() {
  try {
    cameraModal.classList.remove("hidden");
    webcamStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "environment" }
    });
    webcamVideo.srcObject = webcamStream;
  } catch (err) {
    console.error(err);
    cameraModal.classList.add("hidden");
    showToast("Could not access camera device. Check browser permissions.", true);
  }
}

function closeWebcam() {
  if (webcamStream) {
    webcamStream.getTracks().forEach((track) => track.stop());
    webcamStream = null;
  }
  cameraModal.classList.add("hidden");
}

function captureWebcamPhoto() {
  if (!webcamVideo || !webcamStream) return;

  const width = webcamVideo.videoWidth || 640;
  const height = webcamVideo.videoHeight || 480;

  webcamCanvas.width = width;
  webcamCanvas.height = height;
  const ctx = webcamCanvas.getContext("2d");
  ctx.drawImage(webcamVideo, 0, 0, width, height);

  webcamCanvas.toBlob((blob) => {
    const file = new File([blob], `capture_${Date.now()}.jpg`, { type: "image/jpeg" });
    closeWebcam();
    handleSelectedFile(file);
    showToast("Photo captured from live camera.");
  }, "image/jpeg", 0.92);
}

// ==========================================================================
// 11. Audio Feedback Synthesizer
// ==========================================================================
function getAudioContext() {
  if (!audioContext) {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (AudioCtx) audioContext = new AudioCtx();
  }
  if (audioContext && audioContext.state === "suspended") {
    audioContext.resume();
  }
  return audioContext;
}

function playAudioBeep(freq = 600, duration = 0.08) {
  try {
    const ctx = getAudioContext();
    if (!ctx) return;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();

    osc.type = "sine";
    osc.frequency.setValueAtTime(freq, ctx.currentTime);

    gain.gain.setValueAtTime(0.08, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + duration);

    osc.connect(gain);
    gain.connect(ctx.destination);

    osc.start();
    osc.stop(ctx.currentTime + duration);
  } catch (e) {
    // Audio context may be restricted before user gesture
  }
}

function playAudioSuccess() {
  try {
    playAudioBeep(523.25, 0.06); // C5
    setTimeout(() => playAudioBeep(659.25, 0.08), 70); // E5
    setTimeout(() => playAudioBeep(783.99, 0.12), 150); // G5
  } catch (e) {}
}

// ==========================================================================
// 12. UI Toast Notifications & Utilities
// ==========================================================================
let toastTimer = null;
function showToast(message, isError = false) {
  if (!toast) return;
  toast.textContent = message;
  toast.style.backgroundColor = isError ? "#dc2626" : "#0f172a";
  toast.classList.remove("hidden");

  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.classList.add("hidden");
  }, 3200);
}

function debounce(func, wait) {
  let timeout;
  return function (...args) {
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(this, args), wait);
  };
}

function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
