(() => {
  "use strict";

  const identities = {
    "a-manager": { tenant: "Company A", role: "Procurement manager" },
    "a-clerk": { tenant: "Company A", role: "Procurement clerk" },
    "b-clerk": { tenant: "Company B", role: "Procurement clerk" },
    "a-no-access": { tenant: "Company A", role: "Finance" },
  };

  const form = document.querySelector("#query-form");
  const input = document.querySelector("#question");
  const identitySelect = document.querySelector("#identity");
  const askButton = document.querySelector("#ask-button");
  const resultState = document.querySelector("#result-state");
  const resultLabel = document.querySelector("#result-label");
  const resultMeta = document.querySelector("#result-meta");
  const answerBody = document.querySelector("#answer-body");
  const citationList = document.querySelector("#citation-list");
  const sourceAvailability = document.querySelector("#source-availability");
  const sourceContent = document.querySelector("#source-content");
  const sourceAccessText = document.querySelector("#source-access-text");
  const apiHealth = document.querySelector("#api-health");
  const responseState = document.querySelector("#response-state");
  const responseDetail = document.querySelector("#response-detail");
  const dialog = document.querySelector("#citation-dialog");
  const dialogTitle = document.querySelector("#dialog-title");
  const dialogMeta = document.querySelector("#dialog-meta");
  const dialogContent = document.querySelector("#dialog-content");
  const toast = document.querySelector("#toast");
  const quotaStatus = document.querySelector("#demo-quota");
  let quotaTimer;
  let quotaEmpty = false;
  let searching = false;
  let quotaRevision = 0;
  let currentRequest = 0;
  let toastTimer;

  function setIdentityContext() {
    const identity = identities[identitySelect.value];
    document.querySelector("#access-context").replaceChildren(
      document.createTextNode(`${identity.tenant} `),
      Object.assign(document.createElement("i"), { textContent: "/" }),
      document.createTextNode(` ${identity.role}`),
    );
    resetResult("READY TO SEARCH");
    responseState.innerHTML = '<span class="metric-dot idle"></span>Idle';
    responseDetail.textContent = "Ready for a contract question";
  }

  function clearCitations() {
    citationList.replaceChildren();
    const empty = document.createElement("span");
    empty.className = "no-citations";
    empty.textContent = "Sources appear with your answer";
    citationList.append(empty);
    sourceAvailability.className = "source-availability";
    sourceAvailability.innerHTML = "<span></span> AWAITING QUERY";
    sourceContent.replaceChildren();
    const placeholder = document.createElement("div");
    placeholder.className = "source-placeholder";
    placeholder.innerHTML = '<div class="document-illustration" aria-hidden="true"><svg viewBox="0 0 64 72" fill="none"><path d="M13 5h25l15 15v45H13z"/><path d="M38 5v16h15M22 33h22M22 42h22M22 51h14"/><path class="document-fold" d="M38 5v16h15"/></svg><span></span></div><h2 id="source-heading">Select a citation</h2><p>Open a cited source to inspect its contract text. Access is checked again each time.</p>';
    sourceContent.append(placeholder);
    sourceAccessText.textContent = "Source access is rechecked on open";
  }

  function resetResult(label) {
    resultState.className = "result-state";
    resultLabel.textContent = label;
    resultMeta.textContent = "SYNTHETIC FIXTURES · ROLE-FILTERED";
    answerBody.setAttribute("aria-busy", "false");
    answerBody.replaceChildren();
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.innerHTML = '<span class="empty-icon" aria-hidden="true"><svg viewBox="0 0 32 32" fill="none"><circle cx="14" cy="14" r="8.5"/><path d="m20.5 20.5 6 6M10.5 14h7M14 10.5v7"/></svg></span><h2 id="answer-heading">Your answer will appear here.</h2><p>Ask a question to search contracts available to the selected demo identity.</p>';
    answerBody.append(empty);
    clearCitations();
  }

  function showToast(message, isError = false) {
    window.clearTimeout(toastTimer);
    toast.textContent = message;
    toast.className = `toast is-visible${isError ? " is-error" : ""}`;
    toastTimer = window.setTimeout(() => { toast.className = "toast"; }, 3600);
  }

  function updateQuota(remaining, resetIn) {
    if (!Number.isInteger(remaining) || remaining < 0 || !Number.isInteger(resetIn) || resetIn < 1) return;
    quotaRevision++;
    quotaEmpty = remaining === 0;
    renderSearchButton();
    window.clearTimeout(quotaTimer);
    const resetTime = new Date(Date.now() + resetIn * 1000).toLocaleTimeString([], {
      hour: "numeric", minute: "2-digit",
    });
    quotaStatus.textContent = remaining === 10
      ? "10 searches available per network address in each 15-minute window."
      : `${remaining} searches remaining. Resets around ${resetTime}.`;
    if (remaining < 10) quotaTimer = window.setTimeout(refreshQuota, resetIn * 1000);
  }

  async function refreshQuota() {
    const revision = quotaRevision;
    try {
      const response = await fetch("/demo/quota", { cache: "no-store" });
      if (!response.ok) throw new Error("Quota unavailable");
      const quota = await response.json();
      if (revision === quotaRevision) updateQuota(quota.remaining, quota.reset_in);
    } catch {
      if (revision !== quotaRevision) return;
      if (quotaEmpty) {
        quotaStatus.textContent = "Search limit reached. Checking for a reset…";
        quotaTimer = window.setTimeout(refreshQuota, 5000);
        return;
      }
      quotaStatus.textContent = "The search limit will be checked when you submit.";
    }
  }

  function renderSearchButton() {
    askButton.disabled = searching || quotaEmpty;
    askButton.classList.toggle("is-searching", searching);
    askButton.classList.toggle("is-quota-exhausted", quotaEmpty && !searching);
    askButton.querySelector("span").textContent = searching
      ? "Searching…"
      : quotaEmpty ? "Search limit reached" : "Ask contracts";
  }

  function setLoading(isLoading) {
    searching = isLoading;
    renderSearchButton();
    answerBody.setAttribute("aria-busy", String(isLoading));
    if (!isLoading) return;
    resultState.className = isLoading ? "result-state is-loading" : "result-state";
    resultLabel.textContent = isLoading ? "SEARCHING ACCESSIBLE CONTRACTS" : "READY TO SEARCH";
    answerBody.setAttribute("aria-busy", String(isLoading));
    responseState.innerHTML = isLoading
      ? '<span class="metric-dot checking"></span>Searching'
      : '<span class="metric-dot idle"></span>Idle';
    responseDetail.textContent = isLoading ? "Filtering by current tenant and role" : "Ready for a contract question";
  }

  function renderAnswer(payload, elapsed) {
    resultState.className = "result-state";
    resultLabel.textContent = payload.citations.length ? "RESULT READY" : "NO MATCHING PASSAGE";
    resultMeta.textContent = `${elapsed.toFixed(2)}s · ACCESS-FILTERED`;
    answerBody.replaceChildren();
    const content = document.createElement("div");
    content.className = "answer-content";
    const eyebrow = document.createElement("p");
    eyebrow.className = "answer-eyebrow";
    eyebrow.textContent = "Answer · Extractive search";
    const heading = document.createElement("h2");
    heading.id = "answer-heading";
    heading.textContent = payload.citations.length ? "Relevant contract terms found." : "No matching passage was found.";
    const text = document.createElement("p");
    text.textContent = payload.answer;
    content.append(eyebrow, heading, text);
    answerBody.append(content);

    citationList.replaceChildren();
    if (!payload.citations.length) {
      const empty = document.createElement("span");
      empty.className = "no-citations";
      empty.textContent = "No source documents returned";
      citationList.append(empty);
      sourceAvailability.className = "source-availability";
      sourceAvailability.innerHTML = "<span></span> NO CITATIONS";
    } else {
      for (const citation of payload.citations) {
        const button = document.createElement("button");
        button.className = "citation-button";
        button.type = "button";
        button.dataset.documentId = citation.document_id;
        button.setAttribute("aria-label", `Open source document ${citation.document_id}`);
        button.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.5h5l3 3v8H4zM9 2.5v3h3M6.5 8.5h3M6.5 10.5h3"/></svg>';
        button.append(document.createTextNode(citation.document_id));
        button.addEventListener("click", () => openCitation(citation.document_id, button));
        citationList.append(button);
      }
      sourceAvailability.className = "source-availability is-ready";
      sourceAvailability.innerHTML = `<span></span> ${payload.citations.length} SOURCE${payload.citations.length === 1 ? "" : "S"} AVAILABLE`;
    }
    responseState.innerHTML = '<span class="metric-dot"></span>Complete';
    responseDetail.textContent = `${payload.citations.length} authorized source${payload.citations.length === 1 ? "" : "s"} returned`;
  }

  function renderError(message) {
    resultState.className = "result-state is-error";
    resultLabel.textContent = "REQUEST FAILED";
    resultMeta.textContent = "CHECK API CONNECTION";
    answerBody.replaceChildren();
    const content = document.createElement("div");
    content.className = "answer-content answer-error";
    const heading = document.createElement("h2");
    heading.id = "answer-heading";
    heading.textContent = "We couldn’t complete that search.";
    const text = document.createElement("p");
    text.textContent = message;
    content.append(heading, text);
    answerBody.append(content);
    responseState.innerHTML = '<span class="metric-dot offline"></span>Error';
    responseDetail.textContent = "The query could not be completed";
    sourceAvailability.className = "source-availability is-error";
    sourceAvailability.innerHTML = "<span></span> SOURCE UNAVAILABLE";
  }

  async function checkHealth() {
    try {
      const response = await fetch("/healthz", { headers: { Accept: "application/json" } });
      if (!response.ok) throw new Error("API unavailable");
      const health = await response.json();
      if (health.status !== "ok" || health.demo_only !== true) throw new Error("Unexpected health response");
      apiHealth.innerHTML = '<span class="metric-dot"></span>Operational';
    } catch {
      apiHealth.innerHTML = '<span class="metric-dot offline"></span>Unavailable';
    }
  }

  async function submitQuery(event) {
    event.preventDefault();
    if (searching || quotaEmpty) return;
    const question = input.value.trim();
    if (!question) {
      input.focus();
      showToast("Enter a question about the available contract fixtures.", true);
      return;
    }

    const requestId = ++currentRequest;
    setLoading(true);
    clearCitations();
    const started = performance.now();
    try {
      const response = await fetch("/query", {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({ user_id: identitySelect.value, question, limit: 3 }),
      });
      const remaining = response.headers.get("X-Demo-Queries-Remaining");
      const resetIn = response.headers.get("X-Demo-Reset-In");
      if (remaining !== null && resetIn !== null) updateQuota(Number(remaining), Number(resetIn));
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(payload.detail || `Request failed (${response.status})`);
      if (requestId !== currentRequest) return;
      if (payload.demo_only !== true || !Array.isArray(payload.citations) || typeof payload.answer !== "string") {
        throw new Error("The API returned an unexpected response.");
      }
      renderAnswer(payload, (performance.now() - started) / 1000);
    } catch (error) {
      if (requestId !== currentRequest) return;
      renderError(error instanceof Error ? error.message : "Please check the API connection and try again.");
    } finally {
      if (requestId === currentRequest) setLoading(false);
    }
  }

  async function fetchCitation(documentId, userId) {
    const params = new URLSearchParams({ user_id: userId });
    const response = await fetch(`/citations/${encodeURIComponent(documentId)}?${params}`, { headers: { Accept: "application/json" } });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      if (response.status === 404) throw new Error("This document is not available to the selected identity. Access may have changed since the search.");
      throw new Error(payload.detail || `Could not open source (${response.status})`);
    }
    if (payload.demo_only !== true || payload.document_id !== documentId || typeof payload.content !== "string") {
      throw new Error("The source API returned an unexpected response.");
    }
    return payload;
  }

  async function openExampleCitation(button) {
    const { demoDocument, perspective } = button.dataset;
    button.disabled = true;
    try {
      const payload = await fetchCitation(demoDocument, perspective);
      dialogTitle.textContent = `${demoDocument} · Contract source`;
      dialogMeta.textContent = `${identities[perspective].role} · SAMPLE CONTRACT`;
      dialogContent.textContent = payload.content;
      if (!dialog.open) dialog.showModal();
    } catch (error) {
      showToast(error instanceof Error ? error.message : "The source document is unavailable.", true);
    } finally {
      button.disabled = false;
    }
  }

  async function openCitation(documentId, sourceButton) {
    sourceButton.disabled = true;
    sourceButton.setAttribute("aria-current", "true");
    sourceAvailability.className = "source-availability is-ready";
    sourceAvailability.innerHTML = "<span></span> CHECKING ACCESS";
    sourceAccessText.textContent = "Rechecking current document permissions…";
    try {
      const payload = await fetchCitation(documentId, identitySelect.value);
      renderSource(documentId, payload.content);
      dialogTitle.textContent = `${documentId} · Contract source`;
      dialogMeta.textContent = `${identities[identitySelect.value].tenant.toUpperCase()} · ACCESS RECHECKED · DEMO ONLY`;
      dialogContent.textContent = payload.content;
      if (!dialog.open) dialog.showModal();
      sourceAvailability.className = "source-availability is-ready";
      sourceAvailability.innerHTML = "<span></span> ACCESS VERIFIED";
      sourceAccessText.textContent = `Access verified for ${identitySelect.value}`;
    } catch (error) {
      sourceAvailability.className = "source-availability is-error";
      sourceAvailability.innerHTML = "<span></span> ACCESS UNAVAILABLE";
      sourceAccessText.textContent = "The source could not be opened for this identity";
      showToast(error instanceof Error ? error.message : "The source document is unavailable.", true);
    } finally {
      sourceButton.disabled = false;
      sourceButton.removeAttribute("aria-current");
    }
  }

  function renderSource(documentId, markdown) {
    sourceContent.replaceChildren();
    const article = document.createElement("article");
    article.className = "source-document";
    const head = document.createElement("div");
    head.className = "source-document-head";
    const id = document.createElement("span");
    id.textContent = documentId;
    const tenant = document.createElement("span");
    tenant.textContent = identities[identitySelect.value].tenant.toUpperCase();
    head.append(id, tenant);
    article.append(head);
    for (const line of markdown.split(/\r?\n/)) {
      const trimmed = line.trim();
      if (!trimmed) continue;
      if (trimmed.startsWith("#")) {
        const heading = document.createElement("h3");
        heading.textContent = trimmed.replace(/^#+\s*/, "");
        article.append(heading);
      } else {
        const paragraph = document.createElement("p");
        paragraph.textContent = trimmed;
        article.append(paragraph);
      }
    }
    sourceContent.append(article);
  }

  document.querySelectorAll("[data-demo-document]").forEach((button) => {
    button.addEventListener("click", () => openExampleCitation(button));
  });

  form.addEventListener("submit", submitQuery);
  identitySelect.addEventListener("change", setIdentityContext);
  document.querySelector("#dialog-close").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (event) => { if (event.target === dialog) dialog.close(); });
  checkHealth();
  refreshQuota();
})();
