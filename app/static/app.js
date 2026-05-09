const form = document.querySelector("#email-form");
const submitButton = document.querySelector("#submit-button");
const result = document.querySelector("#result");
const apiKeyInput = document.querySelector("#apiKey");
const apiKeyHelp = document.querySelector("#api-key-help");
const baseUrlInput = document.querySelector("#baseUrl");

loadConfig();

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setResult(null);
  submitButton.disabled = true;
  submitButton.textContent = "Sending...";

  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  try {
    const response = await fetch("/api/send-test-email", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const body = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(formatApiError(body));
    }

    setResult({
      type: "success",
      title: body.message || "Email queued successfully.",
      body: JSON.stringify(body.result, null, 2),
    });
  } catch (error) {
    setResult({
      type: "error",
      title: "Could not send email",
      body: error instanceof Error ? error.message : "Unknown error.",
    });
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Send test email";
  }
});

async function loadConfig() {
  const response = await fetch("/api/config");
  const config = await response.json();

  if (config.defaultBaseUrl) {
    baseUrlInput.value = config.defaultBaseUrl;
  }

  if (config.hasEnvApiKey) {
    apiKeyInput.placeholder = "Using PARCELWING_API_KEY from .env";
    apiKeyHelp.textContent = "Leave blank to use PARCELWING_API_KEY from your server environment.";
  }
}

function setResult(message) {
  if (!message) {
    result.hidden = true;
    result.className = "result";
    result.textContent = "";
    return;
  }

  result.hidden = false;
  result.className = `result ${message.type}`;
  result.innerHTML = `
    <strong>${escapeHtml(message.title)}</strong>
    <pre>${escapeHtml(message.body)}</pre>
  `;
}

function formatApiError(body) {
  const detail = body?.detail;

  if (typeof detail === "string") return detail;
  if (detail?.message) return detail.message;
  if (body?.error) return body.error;

  return JSON.stringify(body, null, 2);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
