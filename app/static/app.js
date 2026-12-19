const form = document.querySelector("#finding-form");
const output = document.querySelector("#output");
const warnings = document.querySelector("#warnings");
const mode = document.querySelector("#mode");
const copyBtn = document.querySelector("#copy");
const downloadBtn = document.querySelector("#download");
let lastReport = "";

function values() {
  return Object.fromEntries(new FormData(form).entries());
}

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
    mode.textContent = data.mode === "ai" ? "AI-ASSISTED" : "LOCAL DRAFT";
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
  output.textContent = "Your report will appear here.\n\nTip: specific observations produce stronger reports. Missing information will be flagged rather than guessed.";
  output.classList.add("output-placeholder");
  warnings.hidden = true;
  mode.textContent = "WAITING";
  copyBtn.disabled = true;
  downloadBtn.disabled = true;
});
