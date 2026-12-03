const form = document.getElementById("scan-form");
const input = document.getElementById("url-input");
const button = document.getElementById("scan-button");
const loading = document.getElementById("loading");
const errorBox = document.getElementById("error");
const result = document.getElementById("result");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  result.classList.remove("show");
  errorBox.classList.remove("show");
  errorBox.textContent = "";
  loading.classList.add("show");
  button.disabled = true;

  try {
    const response = await fetch("/api/scan", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({url: input.value})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Unable to scan this URL.");

    document.getElementById("verdict").textContent = data.verdict;
    document.getElementById("scanned-url").textContent = data.url;
    document.getElementById("score").textContent = data.score;
    document.getElementById("risk-level").textContent = data.risk.toUpperCase() + " RISK";
    document.getElementById("risk-fill").style.width = data.score + "%";
    document.getElementById("risk-fill").style.background = data.color === "danger" ? "#ff647c" : data.color === "warning" ? "#ffc766" : "#36d6a0";
    document.getElementById("score-ring").style.borderColor = data.color === "danger" ? "#ff647c" : data.color === "warning" ? "#ffc766" : "#36d6a0";
    document.getElementById("reasons").replaceChildren(...data.reasons.map(reason => {
      const li = document.createElement("li");
      li.textContent = reason;
      return li;
    }));
    document.getElementById("advice").textContent = data.advice;
    document.getElementById("checked").textContent = "Checked on " + data.checked_at;
    result.classList.add("show");
    result.scrollIntoView({behavior:"smooth", block:"nearest"});
  } catch (err) {
    errorBox.textContent = err.message;
    errorBox.classList.add("show");
  } finally {
    loading.classList.remove("show");
    button.disabled = false;
  }
});
