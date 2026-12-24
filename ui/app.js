(() => {
  const orbStage = document.getElementById("orbStage");
  const engineDot = document.getElementById("engineDot");
  const engineLabel = document.getElementById("engineLabel");
  const activityText = document.getElementById("activityText");
  const activitySteps = document.getElementById("activitySteps");
  const chatFeed = document.getElementById("chatFeed");
  const welcomeCard = document.getElementById("welcomeCard");
  const chatForm = document.getElementById("chatForm");
  const promptInput = document.getElementById("promptInput");
  const btnSend = document.getElementById("btnSend");
  const btnMic = document.getElementById("btnMic");
  const btnVoiceToggle = document.getElementById("btnVoiceToggle");
  const btnReset = document.getElementById("btnReset");
  const btnProjects = document.getElementById("btnProjects");
  const btnMemory = document.getElementById("btnMemory");

  const previewDrawer = document.getElementById("previewDrawer");
  const previewFrame = document.getElementById("previewFrame");
  const previewEmpty = document.getElementById("previewEmpty");
  const previewName = document.getElementById("previewName");
  const projectSelect = document.getElementById("projectSelect");
  const btnReloadPreview = document.getElementById("btnReloadPreview");
  const btnClosePreview = document.getElementById("btnClosePreview");
  const btnPublishGitHub = document.getElementById("btnPublishGitHub");
  const btnOpenLive = document.getElementById("btnOpenLive");
  const previewToast = document.getElementById("previewToast");

  const memoryDrawer = document.getElementById("memoryDrawer");
  const btnCloseMemory = document.getElementById("btnCloseMemory");
  const memGithubStatus = document.getElementById("memGithubStatus");
  const memStatsMsgs = document.getElementById("memStatsMsgs");
  const memProjectsDir = document.getElementById("memProjectsDir");
  const memoryForm = document.getElementById("memoryForm");
  const memKey = document.getElementById("memKey");
  const memValue = document.getElementById("memValue");
  const memFactsList = document.getElementById("memFactsList");
  const memSummaryText = document.getElementById("memSummaryText");

  let isBusy = false;
  let voiceEnabled = false;
  let recognition = null;
  let isRecording = false;
  let projectsCache = [];

  function setOrbState(state, statusLabel) {
    orbStage.dataset.state = state;
    if (statusLabel) {
      activityText.textContent = statusLabel.toUpperCase();
    }
  }

  function clearSteps() {
    activitySteps.innerHTML = "";
  }

  function addStep(text) {
    const badge = document.createElement("span");
    badge.className = "step-badge";
    badge.textContent = text;
    activitySteps.appendChild(badge);
    if (activitySteps.children.length > 3) {
      activitySteps.removeChild(activitySteps.firstChild);
    }
  }

  function escapeHtml(text) {
    return text
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function renderMarkdown(text) {
    let html = escapeHtml(text);
    html = html.replace(/```([\w-]*)\n([\s\S]*?)```/g, (_, _lang, code) => {
      return `<pre><code>${code.trim()}</code></pre>`;
    });
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
    html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    // Links clicáveis (ex: GitHub Pages)
    html = html.replace(
      /(https?:\/\/[^\s<)]+)/g,
      '<a href="$1" target="_blank" rel="noopener">$1</a>'
    );
    return html;
  }

  function appendMessage(role, initialText = "") {
    if (welcomeCard && !welcomeCard.hidden) {
      welcomeCard.hidden = true;
      orbStage.classList.add("compact");
    }

    const wrapper = document.createElement("div");
    wrapper.className = `msg ${role}`;

    const meta = document.createElement("div");
    meta.className = "msg-meta";
    meta.textContent = role === "user" ? "VOCÊ" : "J.A.R.V.I.S.";

    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";
    bubble.innerHTML = renderMarkdown(initialText);

    wrapper.appendChild(meta);
    wrapper.appendChild(bubble);
    chatFeed.appendChild(wrapper);
    scrollToBottom();

    return bubble;
  }

  function scrollToBottom() {
    chatFeed.scrollTop = chatFeed.scrollHeight;
  }

  function speakText(text) {
    if (!voiceEnabled || !("speechSynthesis" in window)) return;
    try {
      window.speechSynthesis.cancel();
      const clean = text
        .replace(/```[\s\S]*?```/g, "código gerado")
        .replace(/https?:\/\/\S+/g, "link disponível na tela")
        .replace(/[*`#_]/g, "");
      const utter = new SpeechSynthesisUtterance(clean);
      utter.lang = "pt-BR";
      utter.rate = 1.05;
      utter.onstart = () => setOrbState("speaking", "J.A.R.V.I.S. FALANDO...");
      utter.onend = () => {
        if (!isBusy) setOrbState("idle", "SISTEMA PRONTO • AGUARDANDO COMANDO");
      };
      window.speechSynthesis.speak(utter);
    } catch {
      // Ignore browser TTS issues
    }
  }

  function showPreviewToast(htmlMsg, isError = false) {
    previewToast.innerHTML = htmlMsg;
    previewToast.classList.toggle("error", isError);
    previewToast.classList.remove("hidden");
  }

  function hidePreviewToast() {
    previewToast.classList.add("hidden");
  }

  async function checkStatus() {
    try {
      const res = await fetch("/api/status");
      const data = await res.json();
      if (data.llm_online) {
        engineDot.className = "status-dot online";
        const ghTag = data.github && data.github.authenticated ? ` • GH @${data.github.username}` : "";
        engineLabel.textContent = `${data.model_name || "QWEN 2.5 3B"} • ONLINE${ghTag}`;
        if (!isBusy && orbStage.dataset.state === "error") {
          setOrbState("idle", "SISTEMA PRONTO • AGUARDANDO COMANDO");
        }
      } else {
        engineDot.className = "status-dot";
        engineLabel.textContent = "CARREGANDO MODELO LOCAL...";
      }

      if (data.github) {
        memGithubStatus.textContent = data.github.message;
      }
      if (data.memory) {
        memStatsMsgs.textContent = String(data.memory.total_messages || 0);
      }
      if (data.projects_dir) {
        memProjectsDir.textContent = data.projects_dir;
      }
    } catch {
      engineDot.className = "status-dot offline";
      engineLabel.textContent = "SERVIDOR OFFLINE";
    }
  }

  async function loadHistory() {
    try {
      const res = await fetch("/api/history");
      const data = await res.json();
      const msgs = data.messages || [];
      if (msgs.length > 0) {
        msgs.forEach((m) => appendMessage(m.role, m.content));
      }
    } catch {
      // Ignore
    }
  }

  async function loadMemoryPanel() {
    try {
      await checkStatus();
      const res = await fetch("/api/memory");
      const data = await res.json();
      const profile = data.profile || [];

      memFactsList.innerHTML = "";
      if (profile.length === 0) {
        memFactsList.innerHTML =
          '<p class="mem-summary">Nenhum fato salvo ainda. Diga no chat "lembra que meu WhatsApp é..." ou adicione acima.</p>';
      } else {
        profile.forEach((item) => {
          const row = document.createElement("div");
          row.className = "mem-fact-item";
          row.innerHTML = `
            <div><strong>${escapeHtml(item.key)}:</strong> ${escapeHtml(item.value)}</div>
            <button class="mem-del-btn" data-key="${escapeHtml(item.key)}">Apagar</button>
          `;
          row.querySelector(".mem-del-btn").addEventListener("click", async () => {
            await fetch(`/api/memory/${encodeURIComponent(item.key)}`, { method: "DELETE" });
            loadMemoryPanel();
          });
          memFactsList.appendChild(row);
        });
      }

      if (data.summary && data.summary.summary) {
        memSummaryText.textContent = data.summary.summary;
      } else {
        memSummaryText.textContent = "O resumo automático é gerado quando a conversa passa de 10 mensagens.";
      }
    } catch {
      // Ignore
    }
  }

  async function loadProjects(autoOpenSlug = null) {
    try {
      const res = await fetch("/api/projects");
      const data = await res.json();
      projectsCache = data.projects || [];

      projectSelect.innerHTML = "";
      if (projectsCache.length === 0) {
        previewEmpty.classList.remove("hidden");
        previewName.textContent = "Nenhum projeto criado";
        projectSelect.style.display = "none";
        btnPublishGitHub.classList.add("hidden");
        btnOpenLive.classList.add("hidden");
        return;
      }

      projectSelect.style.display = "block";
      btnPublishGitHub.classList.remove("hidden");
      projectsCache.forEach((p) => {
        const opt = document.createElement("option");
        opt.value = p.slug;
        opt.textContent = p.name;
        projectSelect.appendChild(opt);
      });

      const targetSlug = autoOpenSlug || projectsCache[0].slug;
      projectSelect.value = targetSlug;
      openProjectPreview(targetSlug, Boolean(autoOpenSlug));
    } catch {
      // Ignore
    }
  }

  function updateLiveLinkForSlug(slug) {
    const proj = projectsCache.find((p) => p.slug === slug);
    if (proj && proj.pages_url) {
      btnOpenLive.href = proj.pages_url;
      btnOpenLive.classList.remove("hidden");
    } else {
      btnOpenLive.classList.add("hidden");
    }
  }

  function openProjectPreview(slug, openDrawer = true) {
    if (!slug) return;
    hidePreviewToast();
    const proj = projectsCache.find((p) => p.slug === slug);
    previewName.textContent = proj ? proj.name : slug;
    previewEmpty.classList.add("hidden");
    previewFrame.src = `/preview/${encodeURIComponent(slug)}/?t=${Date.now()}`;
    updateLiveLinkForSlug(slug);
    if (openDrawer) {
      previewDrawer.classList.add("open");
      previewDrawer.setAttribute("aria-hidden", "false");
    }
  }

  function closePreview() {
    previewDrawer.classList.remove("open");
    previewDrawer.setAttribute("aria-hidden", "true");
  }

  async function publishCurrentProject() {
    const slug = projectSelect.value;
    if (!slug) return;

    btnPublishGitHub.disabled = true;
    btnPublishGitHub.textContent = "Enviando...";
    showPreviewToast("Enviando para o GitHub e ativando GitHub Pages...");

    try {
      const res = await fetch(`/api/projects/${encodeURIComponent(slug)}/publish`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      const data = await res.json();
      if (!res.ok || !data.ok) {
        throw new Error(data.error || "Falha ao publicar no GitHub");
      }

      await loadProjects(slug);
      showPreviewToast(
        `Publicado! Link online: <a href="${escapeHtml(data.pages_url)}" target="_blank" rel="noopener">${escapeHtml(data.pages_url)}</a>`
      );
    } catch (err) {
      showPreviewToast(`⚠️ ${escapeHtml(err.message)}`, true);
    } finally {
      btnPublishGitHub.disabled = false;
      btnPublishGitHub.textContent = "Publicar";
    }
  }

  async function sendPrompt(text) {
    const trimmed = text.trim();
    if (!trimmed || isBusy) return;

    isBusy = true;
    btnSend.disabled = true;
    promptInput.value = "";
    autoResizeTextarea();
    clearSteps();

    appendMessage("user", trimmed);
    const assistantBubble = appendMessage("assistant", "...");
    let accumulated = "";

    setOrbState("thinking", "CONSULTANDO SUPER MEMÓRIA...");
    addStep("Memória SQLite");

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed }),
      });

      if (!response.ok || !response.body) {
        throw new Error(`HTTP ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const events = buffer.split("\n\n");
        buffer = events.pop() || "";

        for (const rawEvent of events) {
          const line = rawEvent.split("\n").find((l) => l.startsWith("data: "));
          if (!line) continue;

          const payload = JSON.parse(line.slice(6));

          if (payload.type === "status") {
            setOrbState(payload.state || "working", payload.message);
            if (payload.step) addStep(payload.step);
          } else if (payload.type === "token") {
            if (accumulated === "") {
              setOrbState("speaking", "J.A.R.V.I.S. RESPONDENDO...");
            }
            accumulated += payload.content;
            assistantBubble.innerHTML = renderMarkdown(accumulated);
            scrollToBottom();
          } else if (payload.type === "preview_ready") {
            addStep(`Preview pronto: ${payload.name || payload.slug}`);
            await loadProjects(payload.slug);
          } else if (payload.type === "github_published") {
            addStep("Publicado no GitHub Pages!");
            await loadProjects();
          } else if (payload.type === "memory_updated") {
            addStep("Super Memória atualizada");
          } else if (payload.type === "error") {
            setOrbState("error", payload.message || "ERRO NO NÚCLEO");
            assistantBubble.innerHTML = renderMarkdown(
              accumulated || `⚠️ ${payload.message}`
            );
          } else if (payload.type === "done") {
            setOrbState("idle", "TAREFA CONCLUÍDA • AGUARDANDO COMANDO");
            if (accumulated) speakText(accumulated);
          }
        }
      }
    } catch (err) {
      setOrbState("error", "FALHA NA COMUNICAÇÃO COM O NÚCLEO");
      assistantBubble.innerHTML = renderMarkdown(
        `⚠️ Não consegui conectar ao servidor do Jarvis (${err.message}). Verifique se o Termux está rodando o comando \`jarvis\`.`
      );
    } finally {
      isBusy = false;
      btnSend.disabled = false;
      setTimeout(() => {
        if (!isBusy) {
          clearSteps();
          if (orbStage.dataset.state !== "error") {
            setOrbState("idle", "SISTEMA PRONTO • AGUARDANDO COMANDO");
          }
        }
      }, 3200);
    }
  }

  function autoResizeTextarea() {
    promptInput.style.height = "auto";
    promptInput.style.height = Math.min(promptInput.scrollHeight, 120) + "px";
  }

  function initSpeechRecognition() {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      btnMic.style.opacity = "0.45";
      btnMic.title = "Reconhecimento de voz não suportado neste navegador";
      return;
    }

    recognition = new SpeechRec();
    recognition.lang = "pt-BR";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      isRecording = true;
      btnMic.classList.add("recording");
      setOrbState("listening", "OUVINDO VOCÊ...");
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      promptInput.value = transcript;
      autoResizeTextarea();
      sendPrompt(transcript);
    };

    recognition.onerror = () => {
      isRecording = false;
      btnMic.classList.remove("recording");
      setOrbState("idle", "SISTEMA PRONTO • AGUARDANDO COMANDO");
    };

    recognition.onend = () => {
      isRecording = false;
      btnMic.classList.remove("recording");
      if (!isBusy) setOrbState("idle", "SISTEMA PRONTO • AGUARDANDO COMANDO");
    };
  }

  chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    sendPrompt(promptInput.value);
  });

  promptInput.addEventListener("input", autoResizeTextarea);

  promptInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendPrompt(promptInput.value);
    }
  });

  document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      sendPrompt(chip.dataset.prompt || chip.textContent);
    });
  });

  btnMic.addEventListener("click", () => {
    if (!recognition) {
      alert("Use o Google Chrome no Android para ativar o microfone.");
      return;
    }
    if (isRecording) recognition.stop();
    else recognition.start();
  });

  btnVoiceToggle.addEventListener("click", () => {
    voiceEnabled = !voiceEnabled;
    btnVoiceToggle.classList.toggle("active", voiceEnabled);
    if (!voiceEnabled && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
  });

  btnReset.addEventListener("click", async () => {
    if (isBusy) return;
    await fetch("/api/reset", { method: "POST" }).catch(() => {});
    chatFeed.querySelectorAll(".msg").forEach((m) => m.remove());
    if (welcomeCard) welcomeCard.hidden = false;
    orbStage.classList.remove("compact");
    clearSteps();
    setOrbState("idle", "NOVA CONVERSA • SUPER MEMÓRIA PRESERVADA");
  });

  btnProjects.addEventListener("click", async () => {
    await loadProjects();
    previewDrawer.classList.add("open");
    previewDrawer.setAttribute("aria-hidden", "false");
  });

  btnClosePreview.addEventListener("click", closePreview);

  btnReloadPreview.addEventListener("click", () => {
    if (projectSelect.value) openProjectPreview(projectSelect.value, true);
  });

  projectSelect.addEventListener("change", () => {
    openProjectPreview(projectSelect.value, true);
  });

  btnPublishGitHub.addEventListener("click", publishCurrentProject);

  btnMemory.addEventListener("click", async () => {
    await loadMemoryPanel();
    memoryDrawer.classList.add("open");
    memoryDrawer.setAttribute("aria-hidden", "false");
  });

  btnCloseMemory.addEventListener("click", () => {
    memoryDrawer.classList.remove("open");
    memoryDrawer.setAttribute("aria-hidden", "true");
  });

  memoryForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const key = memKey.value.trim();
    const value = memValue.value.trim();
    if (!key || !value) return;
    await fetch("/api/memory", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ key, value }),
    });
    memKey.value = "";
    memValue.value = "";
    loadMemoryPanel();
  });

  initSpeechRecognition();
  loadHistory();
  checkStatus();
  setInterval(checkStatus, 6000);
})();
