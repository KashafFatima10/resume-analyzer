// ==========================================================
// script.js — talks to the FastAPI backend (/upload, /analyze)
// and switches between the 3 screens (upload -> loading -> report)
// ==========================================================

const dropzone   = document.getElementById("dropzone");
const fileInput  = document.getElementById("file-input");
const uploadBtn  = document.getElementById("upload-btn");
const statusLine = document.getElementById("upload-status");
const dzTitle    = document.getElementById("dropzone-title");
const dzSub      = document.getElementById("dropzone-sub");

const screenUpload  = document.getElementById("screen-upload");
const screenLoading = document.getElementById("screen-loading");
const screenReport  = document.getElementById("screen-report");
const loadingLabel  = document.getElementById("loading-label");

const restartBtn = document.getElementById("restart-btn");

let selectedFile = null;

// ---------- file selection ----------
fileInput.addEventListener("change", () => {
  if (fileInput.files.length) {
    selectedFile = fileInput.files[0];
    dzTitle.textContent = selectedFile.name;
    dzSub.textContent = "click \u201cScan resume\u201d to continue";
    uploadBtn.disabled = false;
    statusLine.textContent = "";
  }
});

// drag & drop
["dragenter", "dragover"].forEach(evt =>
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.add("drag-over");
  })
);
["dragleave", "drop"].forEach(evt =>
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.remove("drag-over");
  })
);
dropzone.addEventListener("drop", (e) => {
  const file = e.dataTransfer.files[0];
  if (file && file.type === "application/pdf") {
    fileInput.files = e.dataTransfer.files;
    selectedFile = file;
    dzTitle.textContent = file.name;
    dzSub.textContent = "click \u201cScan resume\u201d to continue";
    uploadBtn.disabled = false;
    statusLine.textContent = "";
  } else {
    statusLine.textContent = "Please drop a PDF file.";
  }
});

// ---------- screen switching ----------
function showScreen(el) {
  [screenUpload, screenLoading, screenReport].forEach(s => s.classList.remove("active"));
  el.classList.add("active");
}

// ---------- main flow ----------
uploadBtn.addEventListener("click", async () => {
  if (!selectedFile) return;

  showScreen(screenLoading);
  loadingLabel.textContent = "Extracting text from your resume\u2026";

  try {
    const formData = new FormData();
    formData.append("file", selectedFile);

    const uploadRes = await fetch("/upload", { method: "POST", body: formData });
    const uploadData = await uploadRes.json();

    if (!uploadRes.ok) {
      throw new Error(uploadData.detail || "Upload failed.");
    }

    loadingLabel.textContent = "Analyzing with AI\u2026 (score, gaps, roadmap)";

    const analyzeRes = await fetch(`/analyze/${uploadData.resume_id}`, { method: "POST" });
    const report = await analyzeRes.json();

    if (!analyzeRes.ok) {
      throw new Error(report.detail || "Analysis failed.");
    }

    renderReport(report);
    showScreen(screenReport);

  } catch (err) {
    showScreen(screenUpload);
    statusLine.textContent = err.message;
  }
});

// ---------- render report ----------
function fillList(id, items, empty = "Nothing detected here.") {
  const el = document.getElementById(id);
  el.innerHTML = "";
  if (!items || items.length === 0) {
    const li = document.createElement("li");
    li.textContent = empty;
    el.appendChild(li);
    return;
  }
  items.forEach(text => {
    const li = document.createElement("li");
    li.textContent = text;
    el.appendChild(li);
  });
}

function renderReport(report) {
  document.getElementById("r-role").textContent = report.detected_role || "Unclear";
  document.getElementById("r-score").textContent = report.resume_score ?? 0;
  document.getElementById("r-ats").textContent = report.ats_friendly
    ? "ATS friendly"
    : "Needs ATS fixes";

  fillList("r-strong", report.strong_skills, "No strong skills detected.");
  fillList("r-missing", report.missing_skills, "No obvious gaps found.");
  fillList("r-strengths", report.strengths, "No strengths listed.");
  fillList("r-weaknesses", report.weaknesses, "No weaknesses listed.");
  fillList("r-suggestions", report.suggestions, "No suggestions.");
  fillList("r-questions", report.interview_questions, "No questions generated.");

  const track = document.getElementById("r-roadmap");
  track.innerHTML = "";
  (report.career_roadmap || []).forEach((step, i) => {
    const stepEl = document.createElement("span");
    stepEl.className = "roadmap-step";
    stepEl.innerHTML = `<span class="step-num">${String(i + 1).padStart(2, "0")}</span>${step}`;
    track.appendChild(stepEl);

    if (i < report.career_roadmap.length - 1) {
      const arrow = document.createElement("span");
      arrow.className = "roadmap-arrow";
      arrow.textContent = "\u2192";
      track.appendChild(arrow);
    }
  });
}

// ---------- restart ----------
restartBtn.addEventListener("click", () => {
  selectedFile = null;
  fileInput.value = "";
  dzTitle.textContent = "Choose a resume PDF";
  dzSub.textContent = "or drag it here \u2014 max one file";
  uploadBtn.disabled = true;
  statusLine.textContent = "";
  showScreen(screenUpload);
});
