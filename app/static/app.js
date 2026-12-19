const form = document.querySelector("#finding-form");
const output = document.querySelector("#output");
const warnings = document.querySelector("#warnings");
const mode = document.querySelector("#mode");
const copyBtn = document.querySelector("#copy");
const downloadBtn = document.querySelector("#download");
const voiceExamples = document.querySelector("#voice-examples");
const voiceStatus = document.querySelector("#voice-status");
const voicePreview = document.querySelector("#voice-preview");
let lastReport = "";

function values() {
  return Object.fromEntries(new FormData(form).entries());
}

async function loadVoiceProfile() {
  const response = await fetch("/api/voice-profile");
  const data = await response.json();
  voiceStatus.textContent = data.configured ? "PROFILE ACTIVE" : "NOT TRAINED";
  voicePreview.textContent = data.profile || "No saved writing profile loaded.";
}

document.querySelector("#learn-voice").addEventListener("click", async () => {
  const examples = voiceExamples.value.split(/^---\s*$/m).map((x) => x.trim()).filter(Boolean);
  if (!examples.length) {
    voicePreview.textContent = "Paste at least one report example first.";
    return;
  }
  const button = document.querySelector("#learn-voice");
  button.disabled = true;
  button.textContent = "Learning style…";
  try {
    const response = await fetch("/api/voice-profile", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({examples})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Could not learn style.");
    voiceStatus.textContent = "PROFILE ACTIVE";
    voicePreview.textContent = data.profile;
  } catch (error) {
    voicePreview.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "Learn my writing style ↗";
  }
});

document.querySelector("#clear-voice").addEventListener("click", async () => {
  const response = await fetch("/api/voice-profile", {method: "DELETE"});
  if (response.ok) {
    voiceStatus.textContent = "NOT TRAINED";
    voicePreview.textContent = "Saved writing profile deleted.";
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = document.querySelector("#generate");
  button.disabled = true;
  button.textContent = "Writing report…";
  mode.textContent = "WORKING";
  warnings.hidden = true;
  try {
    const response = await fetch("/api/report", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(values())
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Could not generate report.");
    lastReport = data.report;
    output.textContent = lastReport;
    output.classList.remove("output-placeholder");
    mode.textContent = data.mode === "ai" ? (data.voice_profile ? "AI + YOUR VOICE" : "AI-ASSISTED") : "LOCAL DRAFT";
    warnings.replaceChildren();
    if (data.warnings.length) {
      const heading = document.createElement("strong");
      heading.textContent = "Before submission";
      warnings.append(heading);
      const list = document.createElement("ul");
      data.warnings.forEach((warning) => {
        const item = document.createElement("li");
        item.textContent = warning;
        list.append(item);
      });
      warnings.append(list);
      warnings.hidden = false;
    }
    copyBtn.disabled = false;
    downloadBtn.disabled = false;
  } catch (error) {
    mode.textContent = "ERROR";
    output.textContent = error.message;
  } finally {
    button.disabled = false;
    button.innerHTML = 'Generate report <span>↗</span>';
  }
});

copyBtn.addEventListener("click", async () => {
  if (!lastReport) return;
  await navigator.clipboard.writeText(lastReport);
  copyBtn.textContent = "Copied";
  setTimeout(() => copyBtn.textContent = "Copy Markdown", 1300);
});

downloadBtn.addEventListener("click", () => {
  if (!lastReport) return;
  const blob = new Blob([lastReport], {type: "text/markdown"});
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "security-report.md";
  link.click();
  URL.revokeObjectURL(url);
});

form.addEventListener("reset", () => {
  lastReport = "";
  output.textContent = "Your report will appear here.";
  output.classList.add("output-placeholder");
  warnings.hidden = true;
  mode.textContent = "WAITING";
  copyBtn.disabled = true;
  downloadBtn.disabled = true;
});

loadVoiceProfile().catch(() => { voicePreview.textContent = "Could not load saved profile."; });
