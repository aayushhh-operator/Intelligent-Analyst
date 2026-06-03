const form = document.getElementById("analysisForm");
const queryInput = document.getElementById("queryInput");
const submitBtn = document.getElementById("submitBtn");
const summaryText = document.getElementById("summaryText");
const recommendationsList = document.getElementById("recommendationsList");
const jsonOutput = document.getElementById("jsonOutput");
const timingText = document.getElementById("timingText");
const healthBadge = document.getElementById("healthBadge");

async function checkHealth() {
  try {
    const response = await fetch("/health");
    if (!response.ok) throw new Error("Health check failed");
    const data = await response.json();
    if (!data.groq_configured) {
      healthBadge.textContent = "API up — set GROQ_API_KEY";
      return;
    }
    healthBadge.textContent = "API Healthy";
    healthBadge.classList.add("ok");
  } catch {
    healthBadge.textContent = "API Unreachable";
  }
}

function renderRecommendations(items) {
  recommendationsList.innerHTML = "";
  for (const item of items) {
    const li = document.createElement("li");
    li.textContent = item;
    recommendationsList.appendChild(li);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const query = queryInput.value.trim();
  if (!query) return;

  submitBtn.disabled = true;
  submitBtn.textContent = "Running...";
  timingText.textContent = "";

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Analysis failed");
    }

    summaryText.textContent = data.report?.summary || "No summary generated.";
    renderRecommendations(data.report?.recommendations || []);
    jsonOutput.textContent = JSON.stringify(data, null, 2);
    timingText.textContent = `Completed in ${data.duration_ms} ms`;
  } catch (error) {
    summaryText.textContent = "Analysis request failed.";
    recommendationsList.innerHTML = "";
    jsonOutput.textContent = String(error);
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Run Analysis";
  }
});

checkHealth();
