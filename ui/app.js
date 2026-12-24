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

  const previewDrawer = document.getElementById("previewDrawer");
  const previewFrame = document.getElementById("previewFrame");
  const previewEmpty = document.getElementById("previewEmpty");
  const previewName = document.getElementById("previewName");
  const projectSelect = document.getElementById("projectSelect");
  const btnReloadPreview = document.getElementById("btnReloadPreview");
  const btnClosePreview = document.getElementById("btnClosePreview");

  let isBusy = false;
  let voiceEnabled = false;
  let recognition = null;
  let isRecording = false;
  let currentPreviewUrl = "";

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
    // Code blocks
    html = html.replace(/```([\w-]*)\n([\s\S]*?)```/g, (_, _lang, code) => {
      return `<pre><code>${code.trim()}</code></pre>`;
    });
    // Inline code
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
    // Bold
    html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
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
      const clean = text.replace(/```[\s\S]*?```/g, "código gerado").replace(/[*`#_]/g, "");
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

  async function checkStatus() {
    try {
      const res = await fetch("/api/status");
      const data = await res.json();
      if (data.llm_online) {
        engineDot.className = "status-dot online";
        engineLabel.textContent = `${data.model_name || "QWEN 2.5 3B"} • ONLINE`;
        if (!isBusy && orbStage.dataset.state === "error") {
          setOrbState("idle", "SISTEMA PRONTO • AGUARDANDO COMANDO");
        }
      } else {
        engineDot.className = "status-dot";
        engineLabel.textContent = "CARREGANDO MODELO LOCAL...";
      }
    } catch {
      engineDot.className = "status-dot offline";
      engineLabel.textContent = "SERVIDOR OFFLINE";
    }
  }

  async function loadProjects(autoOpenSlug = null) {
    try {
      const res = await fetch("/api/projects");
      const data = await res.json();
      const projects = data.projects || [];

      projectSelect.innerHTML = "";
      if (projects.length === 0) {
        previewEmpty.classList.remove("hidden");
        previewName.textContent = "Nenhum projeto criado";
        projectSelect.style.display = "none";
        return;
      }

      projectSelect.style.display = "block";
      projects.forEach((p) => {
        const opt = document.createElement("option");
        opt.value = p.slug;
        opt.textContent = p.name;
        projectSelect.appendChild(opt);
      });

      const targetSlug = autoOpenSlug || projects[0].slug;
      projectSelect.value = targetSlug;
      openProjectPreview(targetSlug, Boolean(autoOpenSlug));
    } catch {
      // Ignore if offline
    }
  }

  function openProjectPreview(slug, openDrawer = true) {
    if (!slug) return;
    currentPreviewUrl = `/preview/${encodeURIComponent(slug)}/?t=${Date.now()}`;
    previewName.textContent = slug;
    previewEmpty.classList.add("hidden");
    previewFrame.src = currentPreviewUrl;
    if (openDrawer) {
      previewDrawer.classList.add("open");
      previewDrawer.setAttribute("aria-hidden", "false");
    }
  }

  function closePreview() {
    previewDrawer.classList.remove("open");
    previewDrawer.setAttribute("aria-hidden", "true");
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

    setOrbState("thinking", "PROCESSANDO SOLICITAÇÃO...");
    addStep("Conectando ao núcleo Qwen");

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
          const line = rawEvent
            .split("\n")
            .find((l) => l.startsWith("data: "));
          if (!line) continue;

          const payload = JSON.parse(line.slice(6));

          if (payload.type === "status") {
            setOrbState(payload.state || "working", payload.message);
            if (payload.step) addStep(payload.step);
          } else if (payload.type === "token") {
            if (accumulated === "") {
              setOrbState("speaking", "GERANDO RESPOSTA...");
            }
            accumulated += payload.content;
            assistantBubble.innerHTML = renderMarkdown(accumulated);
            scrollToBottom();
          } else if (payload.type === "preview_ready") {
            addStep(`Abrindo preview: ${payload.slug}`);
            await loadProjects(payload.slug);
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

  // Voice Input (Web Speech API - works on Chrome Android)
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
      if (!isBusy) {
        setOrbState("idle", "SISTEMA PRONTO • AGUARDANDO COMANDO");
      }
    };
  }

  // Event listeners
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
    if (isRecording) {
      recognition.stop();
    } else {
      recognition.start();
    }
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
    setOrbState("idle", "MEMÓRIA REINICIADA • AGUARDANDO COMANDO");
  });

  btnProjects.addEventListener("click", async () => {
    await loadProjects();
    previewDrawer.classList.add("open");
    previewDrawer.setAttribute("aria-hidden", "false");
  });

  btnClosePreview.addEventListener("click", closePreview);

  btnReloadPreview.addEventListener("click", () => {
    if (projectSelect.value) {
      openProjectPreview(projectSelect.value, true);
    }
  });

  projectSelect.addEventListener("change", () => {
    openProjectPreview(projectSelect.value, true);
  });

  initSpeechRecognition();
  checkStatus();
  setInterval(checkStatus, 5000);
})();
