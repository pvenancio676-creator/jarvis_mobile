(() => {
  const orbStage = document.getElementById("orbStage");
  const orbCanvas = document.getElementById("jarvisOrb3D");
  const orb3d = orbCanvas && window.JarvisOrb3D ? new window.JarvisOrb3D(orbCanvas) : null;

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
  const btnLiveVoice = document.getElementById("btnLiveVoice");
  const btnUploadPrint = document.getElementById("btnUploadPrint");
  const ocrFileInput = document.getElementById("ocrFileInput");
  const ocrBanner = document.getElementById("ocrBanner");
  const ocrBannerText = document.getElementById("ocrBannerText");
  const btnBuildFromOcr = document.getElementById("btnBuildFromOcr");
  const btnClearOcr = document.getElementById("btnClearOcr");
  const voiceBanner = document.getElementById("voiceBanner");
  const voiceBannerText = document.getElementById("voiceBannerText");
  const btnCloseVoiceBanner = document.getElementById("btnCloseVoiceBanner");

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
  const btnPhotosLogo = document.getElementById("btnPhotosLogo");
  const btnUndoProject = document.getElementById("btnUndoProject");
  const btnDownloadZip = document.getElementById("btnDownloadZip");
  const btnLinkQr = document.getElementById("btnLinkQr");
  const btnDeleteProject = document.getElementById("btnDeleteProject");
  const previewToast = document.getElementById("previewToast");

  // Photos & Logo Modal
  const photosDrawer = document.getElementById("photosDrawer");
  const btnClosePhotos = document.getElementById("btnClosePhotos");
  const photosProjectTitle = document.getElementById("photosProjectTitle");
  const assetFileInput = document.getElementById("assetFileInput");
  const itemPhotosList = document.getElementById("itemPhotosList");
  const itemPhotosCard = document.getElementById("itemPhotosCard");

  // Link & QR Modal
  const linkQrDrawer = document.getElementById("linkQrDrawer");
  const btnCloseLinkQr = document.getElementById("btnCloseLinkQr");
  const lqProjectTitle = document.getElementById("lqProjectTitle");
  const lqHostPrefix = document.getElementById("lqHostPrefix");
  const linkSeoForm = document.getElementById("linkSeoForm");
  const lqCustomLink = document.getElementById("lqCustomLink");
  const lqSeoTitle = document.getElementById("lqSeoTitle");
  const lqSeoDesc = document.getElementById("lqSeoDesc");
  const btnSaveAndPublish = document.getElementById("btnSaveAndPublish");
  const lqUrlDisplay = document.getElementById("lqUrlDisplay");
  const lqQrBox = document.getElementById("lqQrBox");
  const lqQrImg = document.getElementById("lqQrImg");
  const lqQrDownload = document.getElementById("lqQrDownload");
  const btnCopyLiveUrl = document.getElementById("btnCopyLiveUrl");
  const btnTableSignPng = document.getElementById("btnTableSignPng");

  // Memory & CRM Modal
  const memoryDrawer = document.getElementById("memoryDrawer");
  const btnCloseMemory = document.getElementById("btnCloseMemory");
  const memGithubStatus = document.getElementById("memGithubStatus");
  const memOcrStatus = document.getElementById("memOcrStatus");
  const memStatsMsgs = document.getElementById("memStatsMsgs");
  const memProjectsDir = document.getElementById("memProjectsDir");
  const memoryForm = document.getElementById("memoryForm");
  const memKey = document.getElementById("memKey");
  const memValue = document.getElementById("memValue");
  const memFactsList = document.getElementById("memFactsList");
  const memSummaryText = document.getElementById("memSummaryText");

  const crmClosedVal = document.getElementById("crmClosedVal");
  const crmNegVal = document.getElementById("crmNegVal");
  const crmMrrVal = document.getElementById("crmMrrVal");
  const crmForm = document.getElementById("crmForm");
  const crmClientsList = document.getElementById("crmClientsList");

  const SpeechRecCtor = window.SpeechRecognition || window.webkitSpeechRecognition || null;

  let isBusy = false;
  let voiceEnabled = false;
  let liveVoiceMode = false;
  let activeRecognition = null;
  let isRecording = false;
  let micStartWatchdog = null;
  let voiceBannerTimer = null;
  let silentLiveRetries = 0;
  let preferredPtVoice = null;
  let speakSessionId = 0;
  let speakWatchdog = null;

  let projectsCache = [];
  let githubUsername = "";
  let currentLiveUrl = "";
  let pendingUploadTarget = { role: "logo", itemIndex: null };

  function setOrbState(state, statusLabel) {
    orbStage.dataset.state = state;
    if (orb3d) orb3d.setState(state);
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
    return String(text || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function formatWaUrl(raw) {
    const digits = String(raw || "").replace(/\D+/g, "");
    if (!digits) return "";
    const withCountry = digits.length >= 10 && digits.length <= 11 ? `55${digits}` : digits;
    return `https://wa.me/${withCountry}`;
  }

  function showVoiceBanner(msg, mode = "ok", autoHideMs = 0) {
    if (!voiceBanner || !voiceBannerText) return;
    if (voiceBannerTimer) {
      clearTimeout(voiceBannerTimer);
      voiceBannerTimer = null;
    }
    voiceBannerText.textContent = msg;
    voiceBanner.classList.remove("hidden", "error", "warn");
    if (mode === "error" || mode === "warn") {
      voiceBanner.classList.add(mode);
    }
    if (autoHideMs > 0) {
      voiceBannerTimer = setTimeout(() => {
        hideVoiceBanner();
      }, autoHideMs);
    }
  }

  function hideVoiceBanner() {
    if (!voiceBanner) return;
    if (voiceBannerTimer) {
      clearTimeout(voiceBannerTimer);
      voiceBannerTimer = null;
    }
    voiceBanner.classList.add("hidden");
  }

  function renderMarkdown(text) {
    let html = escapeHtml(text);
    html = html.replace(/```([\w-]*)\n([\s\S]*?)```/g, (_, _lang, code) => {
      return `<pre><code>${code.trim()}</code></pre>`;
    });
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
    html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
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

  // ---- Sistema de Fala (TTS PT-BR robusto para Android Chrome) ----

  function refreshPtBrVoice() {
    if (!("speechSynthesis" in window)) return null;
    const voices = window.speechSynthesis.getVoices() || [];
    if (!voices.length) return preferredPtVoice;
    preferredPtVoice =
      voices.find((v) => /^pt[-_]BR$/i.test(v.lang) && /google|luciana|francisca|natural/i.test(v.name)) ||
      voices.find((v) => /^pt[-_]BR$/i.test(v.lang)) ||
      voices.find((v) => /^pt/i.test(v.lang)) ||
      null;
    return preferredPtVoice;
  }

  if ("speechSynthesis" in window) {
    refreshPtBrVoice();
    if ("onvoiceschanged" in window.speechSynthesis) {
      window.speechSynthesis.onvoiceschanged = refreshPtBrVoice;
    }
  }

  function unlockSpeechSynthesis() {
    if (!("speechSynthesis" in window)) return;
    try {
      refreshPtBrVoice();
      if (window.speechSynthesis.paused) {
        window.speechSynthesis.resume();
      }
    } catch {}
  }

  function stopSpeaking() {
    speakSessionId += 1;
    if (speakWatchdog) {
      clearTimeout(speakWatchdog);
      speakWatchdog = null;
    }
    if ("speechSynthesis" in window) {
      try {
        window.speechSynthesis.cancel();
      } catch {}
    }
  }

  function cleanTextForSpeech(text) {
    return String(text || "")
      .replace(/```[\s\S]*?```/g, " Conteúdo pronto na tela. ")
      .replace(/https?:\/\/\S+/g, " link disponível na tela ")
      .replace(/[*`#_~>|]/g, " ")
      .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function splitSpeechChunks(text, maxLen = 190, maxChunks = 4) {
    const sentences = text.match(/[^.!?\n]+[.!?]?/g) || [text];
    const chunks = [];
    let current = "";
    for (const raw of sentences) {
      const piece = raw.trim();
      if (!piece) continue;
      if ((current + " " + piece).trim().length <= maxLen) {
        current = (current + " " + piece).trim();
      } else {
        if (current) chunks.push(current);
        current = piece.slice(0, maxLen);
        if (chunks.length >= maxChunks) break;
      }
    }
    if (current && chunks.length < maxChunks) chunks.push(current);
    return chunks;
  }

  function speakText(text, force = false) {
    const shouldSpeak = force || voiceEnabled || liveVoiceMode;
    if (!shouldSpeak || !("speechSynthesis" in window)) {
      if (liveVoiceMode && !isBusy) setTimeout(() => startListeningSafe(false), 450);
      return;
    }

    const cleaned = cleanTextForSpeech(text);
    if (!cleaned) {
      if (liveVoiceMode && !isBusy) setTimeout(() => startListeningSafe(false), 450);
      return;
    }

    stopSpeaking();
    const mySession = speakSessionId;
    const chunks = splitSpeechChunks(cleaned);
    const voice = refreshPtBrVoice();

    const finishSpeaking = () => {
      if (mySession !== speakSessionId) return;
      if (speakWatchdog) {
        clearTimeout(speakWatchdog);
        speakWatchdog = null;
      }
      if (!isBusy) {
        if (liveVoiceMode) {
          setOrbState("listening", "CONVERSA LIVRE • PODE FALAR...");
          setTimeout(() => startListeningSafe(false), 450);
        } else {
          setOrbState("idle", "SUPER STUDIO v2 • AGUARDANDO COMANDO");
        }
      }
    };

    const speakNext = (idx) => {
      if (mySession !== speakSessionId) return;
      if (idx >= chunks.length) {
        finishSpeaking();
        return;
      }
      try {
        const utter = new SpeechSynthesisUtterance(chunks[idx]);
        utter.lang = (voice && voice.lang) || "pt-BR";
        if (voice) utter.voice = voice;
        utter.rate = 1.04;
        utter.pitch = 1.0;

        utter.onstart = () => {
          if (mySession !== speakSessionId) return;
          setOrbState("speaking", "J.A.R.V.I.S. FALANDO...");
        };
        utter.onend = () => {
          if (mySession !== speakSessionId) return;
          if (speakWatchdog) clearTimeout(speakWatchdog);
          speakNext(idx + 1);
        };
        utter.onerror = () => {
          if (mySession !== speakSessionId) return;
          if (speakWatchdog) clearTimeout(speakWatchdog);
          finishSpeaking();
        };

        if (speakWatchdog) clearTimeout(speakWatchdog);
        // Watchdog caso o Chrome Android não dispare onend em frases longas
        speakWatchdog = setTimeout(() => {
          if (mySession === speakSessionId) {
            try { window.speechSynthesis.cancel(); } catch {}
            finishSpeaking();
          }
        }, Math.max(7000, chunks[idx].length * 95));

        window.speechSynthesis.speak(utter);
      } catch {
        finishSpeaking();
      }
    };

    speakNext(0);
  }

  function showPreviewToast(htmlMsg, isError = false) {
    previewToast.innerHTML = htmlMsg;
    previewToast.classList.toggle("error", isError);
    previewToast.classList.remove("hidden");
  }

  function hidePreviewToast() {
    previewToast.classList.add("hidden");
  }

  function updateOcrBanner(count) {
    if (count > 0) {
      ocrBanner.classList.remove("hidden");
      ocrBannerText.textContent =
        count === 1
          ? "📸 1 print lido na memória (anexe mais ou monte)"
          : `📸 ${count} prints lidos na memória`;
    } else {
      ocrBanner.classList.add("hidden");
    }
  }

  // Compressão automática de foto no navegador (deixa leve p/ 4G e GitHub Pages)
  function compressImageToDataUrl(file, maxSide = 960, quality = 0.82) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onerror = reject;
      reader.onload = () => {
        const img = new Image();
        img.onerror = () => resolve(reader.result);
        img.onload = () => {
          let w = img.width;
          let h = img.height;
          if (w > maxSide || h > maxSide) {
            if (w >= h) {
              h = Math.round((h * maxSide) / w);
              w = maxSide;
            } else {
              w = Math.round((w * maxSide) / h);
              h = maxSide;
            }
          }
          const canvas = document.createElement("canvas");
          canvas.width = w;
          canvas.height = h;
          const ctx = canvas.getContext("2d");
          ctx.drawImage(img, 0, 0, w, h);
          const isPng = file.type === "image/png" && maxSide <= 512;
          resolve(canvas.toDataURL(isPng ? "image/png" : "image/jpeg", quality));
        };
        img.src = reader.result;
      };
      reader.readAsDataURL(file);
    });
  }

  async function checkStatus(forceRefresh = false) {
    try {
      const url = forceRefresh ? "/api/status?refresh=1" : "/api/status";
      const res = await fetch(url);
      const data = await res.json();
      if (data.llm_online) {
        engineDot.className = "status-dot online";
        const ghTag = data.github && data.github.authenticated ? ` • @${data.github.username}` : "";
        engineLabel.textContent = `${data.model_name || "QWEN 3.5 2B"} • ONLINE${ghTag}`;
        if (!isBusy && orbStage.dataset.state === "error") {
          setOrbState("idle", "SUPER STUDIO v2 • AGUARDANDO COMANDO");
        }
      } else {
        engineDot.className = "status-dot";
        engineLabel.textContent = "CARREGANDO MODELO LOCAL...";
      }

      if (data.github) {
        memGithubStatus.textContent = data.github.message;
        if (data.github.username) githubUsername = data.github.username;
      }
      if (data.ocr) memOcrStatus.textContent = data.ocr.message;
      if (data.memory) memStatsMsgs.textContent = String(data.memory.total_messages || 0);
      if (data.projects_dir) memProjectsDir.textContent = data.projects_dir;
      if (typeof data.ocr_buffer_count === "number") updateOcrBanner(data.ocr_buffer_count);
      return Boolean(data.llm_online);
    } catch {
      engineDot.className = "status-dot offline";
      engineLabel.textContent = "SERVIDOR OFFLINE";
      return false;
    }
  }

  async function loadHistory() {
    try {
      const res = await fetch("/api/history");
      const data = await res.json();
      const msgs = data.messages || [];
      if (msgs.length > 0) msgs.forEach((m) => appendMessage(m.role, m.content));
    } catch {}
  }

  async function loadMemoryPanel() {
    try {
      await checkStatus(true);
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

      memSummaryText.textContent =
        data.summary && data.summary.summary
          ? data.summary.summary
          : "O resumo automático é gerado automaticamente ao longo de conversas longas.";
    } catch {}
  }

  async function loadCrmPanel() {
    try {
      const res = await fetch("/api/crm");
      const data = await res.json();
      const sum = data.summary || {};
      const fmtMoney = (v) => "R$ " + Number(v || 0).toFixed(0);
      crmClosedVal.textContent = fmtMoney(sum.closed_total);
      crmNegVal.textContent = fmtMoney(sum.negotiating_total);
      crmMrrVal.textContent = fmtMoney(sum.mrr_total);

      const clients = data.clients || [];
      const statusLabel = {
        lead: "Lead",
        negotiating: "Negociação",
        closed: "Fechado",
        delivered: "Entregue",
      };

      crmClientsList.innerHTML = "";
      if (!clients.length) {
        crmClientsList.innerHTML = '<p class="mem-summary">Nenhum cliente cadastrado ainda. Cadastre acima ou peça pro Jarvis gerar uma proposta!</p>';
        return;
      }

      clients.forEach((c) => {
        const row = document.createElement("div");
        row.className = "crm-client-row";
        const waHref = formatWaUrl(c.whatsapp);
        const waBtn = waHref
          ? `<a class="util-btn" href="${escapeHtml(waHref)}" target="_blank" rel="noopener">📲 WhatsApp</a>`
          : "";
        const linkBtn = c.site_url
          ? `<a class="live-link-btn" href="${escapeHtml(c.site_url)}" target="_blank" rel="noopener">Site ↗</a>`
          : "";
        const recTxt = Number(c.recurring || 0) > 0 ? ` • Mensal: R$ ${Number(c.recurring).toFixed(2)}` : "";
        row.innerHTML = `
          <div class="crm-client-top">
            <div><strong>${escapeHtml(c.name)}</strong> ${c.business ? `<span class="crm-client-meta">• ${escapeHtml(c.business)}</span>` : ""}</div>
            <span class="crm-badge ${escapeHtml(c.status)}">${escapeHtml(statusLabel[c.status] || c.status)}</span>
          </div>
          <div class="crm-client-meta">
            Valor: <strong>R$ ${Number(c.price || 0).toFixed(2)}</strong>${recTxt}
            ${c.renewal_date ? ` • Renovação: ${escapeHtml(c.renewal_date)}` : ""}
            ${c.notes ? ` • ${escapeHtml(c.notes)}` : ""}
          </div>
          <div class="lq-btn-row">
            ${waBtn}
            ${linkBtn}
            <button type="button" class="mem-del-btn" data-del-crm="${c.id}">Apagar</button>
          </div>
        `;
        row.querySelector("[data-del-crm]").addEventListener("click", async () => {
          await fetch(`/api/crm/${c.id}`, { method: "DELETE" });
          loadCrmPanel();
        });
        crmClientsList.appendChild(row);
      });
    } catch {}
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
        btnPhotosLogo.classList.add("hidden");
        btnUndoProject.classList.add("hidden");
        btnLinkQr.classList.add("hidden");
        btnDownloadZip.classList.add("hidden");
        if (btnDeleteProject) btnDeleteProject.classList.add("hidden");
        return;
      }

      projectSelect.style.display = "block";
      btnPublishGitHub.classList.remove("hidden");
      btnPhotosLogo.classList.remove("hidden");
      btnLinkQr.classList.remove("hidden");
      btnDownloadZip.classList.remove("hidden");
      if (btnDeleteProject) btnDeleteProject.classList.remove("hidden");
      projectsCache.forEach((p) => {
        const opt = document.createElement("option");
        opt.value = p.slug;
        opt.textContent = p.name;
        projectSelect.appendChild(opt);
      });

      const targetSlug = autoOpenSlug || projectsCache[0].slug;
      projectSelect.value = targetSlug;
      openProjectPreview(targetSlug, Boolean(autoOpenSlug));
    } catch {}
  }

  function openProjectPreview(slug, openDrawer = true) {
    if (!slug) return;
    hidePreviewToast();
    const proj = projectsCache.find((p) => p.slug === slug);
    previewName.textContent = proj ? proj.name : slug;
    previewEmpty.classList.add("hidden");
    previewFrame.src = `/preview/${encodeURIComponent(slug)}/?t=${Date.now()}`;
    btnDownloadZip.href = `/api/projects/${encodeURIComponent(slug)}/zip`;

    if (proj && proj.pages_url) {
      btnOpenLive.href = proj.pages_url;
      btnOpenLive.classList.remove("hidden");
    } else {
      btnOpenLive.classList.add("hidden");
    }

    if (proj && proj.history_count > 0) {
      btnUndoProject.classList.remove("hidden");
    } else {
      btnUndoProject.classList.add("hidden");
    }

    if (openDrawer) {
      previewDrawer.classList.add("open");
      previewDrawer.setAttribute("aria-hidden", "false");
    }
  }

  function closePreview() {
    previewDrawer.classList.remove("open");
    previewDrawer.setAttribute("aria-hidden", "true");
  }

  async function deleteCurrentProject() {
    const slug = projectSelect.value;
    if (!slug) return;
    const proj = projectsCache.find((p) => p.slug === slug);
    const label = proj ? proj.name : slug;
    if (!confirm(`Apagar o projeto "${label}" do seu celular?\n(Isso não apaga se já estiver publicado no GitHub.)`)) {
      return;
    }
    try {
      const res = await fetch(`/api/projects/${encodeURIComponent(slug)}`, { method: "DELETE" });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error("Não foi possível apagar o projeto");
      previewFrame.src = "about:blank";
      await loadProjects();
      showPreviewToast(`🗑️ Projeto "${escapeHtml(label)}" apagado.`);
    } catch (err) {
      showPreviewToast(`⚠️ ${escapeHtml(err.message)}`, true);
    }
  }

  async function undoCurrentProject() {
    const slug = projectSelect.value;
    if (!slug) return;
    btnUndoProject.disabled = true;
    showPreviewToast("Restaurando versão anterior...");
    try {
      const res = await fetch(`/api/projects/${encodeURIComponent(slug)}/undo`, { method: "POST" });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "Sem versões anteriores");
      await loadProjects(slug);
      showPreviewToast("↶ Versão anterior restaurada!");
    } catch (err) {
      showPreviewToast(`⚠️ ${escapeHtml(err.message)}`, true);
    } finally {
      btnUndoProject.disabled = false;
    }
  }

  function openPhotosModal() {
    const slug = projectSelect.value;
    if (!slug) return;
    const proj = projectsCache.find((p) => p.slug === slug);
    photosProjectTitle.textContent = proj ? proj.name : slug;

    const items = (proj && proj.items_summary) || [];
    if (items.length > 0) {
      itemPhotosCard.classList.remove("hidden");
      itemPhotosList.innerHTML = items.map((it) => `
        <div class="mem-fact-item">
          <div><strong>#${it.index}</strong> ${escapeHtml(it.name)} ${it.image ? '<span class="crm-badge closed">c/ foto</span>' : ""}</div>
          <button type="button" class="util-btn" data-upload-item="${it.index}">📷 Foto</button>
        </div>
      `).join("");
    } else {
      itemPhotosCard.classList.add("hidden");
    }

    photosDrawer.classList.add("open");
    photosDrawer.setAttribute("aria-hidden", "false");
  }

  async function handleAssetFileSelected(file) {
    const slug = projectSelect.value;
    if (!file || !slug) return;
    showPreviewToast("Otimizando e aplicando foto no projeto...");
    try {
      const maxSide = pendingUploadTarget.role === "logo" ? 420 : 960;
      const compressedDataUrl = await compressImageToDataUrl(file, maxSide, 0.82);
      const res = await fetch(`/api/projects/${encodeURIComponent(slug)}/upload`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          image: compressedDataUrl,
          role: pendingUploadTarget.role,
          item_index: pendingUploadTarget.itemIndex,
          filename: file.name,
        }),
      });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "Falha ao salvar imagem");
      photosDrawer.classList.remove("open");
      await loadProjects(slug);
      showPreviewToast("✓ Foto otimizada e aplicada ao vivo!");
    } catch (err) {
      showPreviewToast(`⚠️ ${escapeHtml(err.message)}`, true);
    } finally {
      assetFileInput.value = "";
    }
  }

  async function publishCurrentProject(customRepo = "") {
    const slug = projectSelect.value;
    if (!slug) return null;

    btnPublishGitHub.disabled = true;
    btnPublishGitHub.textContent = "Enviando...";
    showPreviewToast("Enviando para o GitHub e ativando o site na internet...");

    try {
      const res = await fetch(`/api/projects/${encodeURIComponent(slug)}/publish`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(customRepo ? { custom_link: customRepo } : {}),
      });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "Falha ao publicar no GitHub");

      await loadProjects(slug);
      showPreviewToast(
        `Publicado! Link online: <a href="${escapeHtml(data.pages_url)}" target="_blank" rel="noopener">${escapeHtml(data.pages_url)}</a>`
      );
      return data;
    } catch (err) {
      showPreviewToast(`⚠️ ${escapeHtml(err.message)}`, true);
      return null;
    } finally {
      btnPublishGitHub.disabled = false;
      btnPublishGitHub.textContent = "Publicar";
    }
  }

  async function openLinkQrModal() {
    const slug = projectSelect.value;
    if (!slug) return;
    const proj = projectsCache.find((p) => p.slug === slug);
    lqProjectTitle.textContent = proj ? proj.name : slug;
    if (lqHostPrefix) {
      lqHostPrefix.textContent = githubUsername ? `${githubUsername}.github.io/` : "github.io/";
    }
    lqCustomLink.value = (proj && proj.custom_link) || slug;
    lqSeoTitle.value = (proj && proj.seo_title) || (proj ? proj.name : slug);
    lqSeoDesc.value = (proj && proj.seo_description) || "";

    if (proj && proj.pages_url) {
      currentLiveUrl = proj.pages_url;
      lqUrlDisplay.innerHTML = `Link online atual: <a href="${escapeHtml(proj.pages_url)}" target="_blank" rel="noopener" style="color:#7ff8ff">${escapeHtml(proj.pages_url)}</a>`;
      const qrApi = `https://api.qrserver.com/v1/create-qr-code/?size=512x512&margin=16&data=${encodeURIComponent(proj.pages_url)}`;
      lqQrImg.src = qrApi;
      lqQrDownload.href = qrApi;
      lqQrBox.classList.remove("hidden");
    } else {
      currentLiveUrl = "";
      lqUrlDisplay.textContent = "Este projeto ainda está só no seu celular. Toque em 'Publicar e Gerar QR Code' acima para colocar no ar e gerar o QR Code automaticamente!";
      lqQrBox.classList.add("hidden");
    }

    linkQrDrawer.classList.add("open");
    linkQrDrawer.setAttribute("aria-hidden", "false");
  }

  async function saveLinkSettings(andPublish = false) {
    const slug = projectSelect.value;
    if (!slug) return;
    const payload = {
      custom_link: lqCustomLink.value.trim(),
      seo_title: lqSeoTitle.value.trim(),
      seo_description: lqSeoDesc.value.trim(),
    };

    if (andPublish) {
      btnSaveAndPublish.disabled = true;
      btnSaveAndPublish.textContent = "Publicando...";
    }

    try {
      const res = await fetch(`/api/projects/${encodeURIComponent(slug)}/link`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok || !data.ok) {
        alert(data.error || "Erro ao salvar configurações do link");
        return;
      }
      await loadProjects(slug);

      if (andPublish) {
        const pub = await publishCurrentProject(payload.custom_link);
        if (pub && pub.ok) await openLinkQrModal();
      } else {
        await openLinkQrModal();
        showPreviewToast("Rascunho salvo! Quando quiser colocar no ar, toque em Publicar.");
      }
    } finally {
      btnSaveAndPublish.disabled = false;
      btnSaveAndPublish.textContent = "Publicar e Gerar QR Code";
    }
  }

  async function downloadTableSignPng() {
    const slug = projectSelect.value;
    if (!slug || !currentLiveUrl) return;
    const origText = btnTableSignPng ? btnTableSignPng.textContent : "";
    if (btnTableSignPng) {
      btnTableSignPng.disabled = true;
      btnTableSignPng.textContent = "Gerando arte...";
    }
    try {
      let brandName = lqProjectTitle.textContent || slug;
      let tagline = "Aponte a câmera do celular e acesse agora!";
      let bgCol = "#090d16";
      let primaryCol = "#38bdf8";
      let secondaryCol = "#6366f1";
      let textCol = "#f8fafc";
      try {
        const mRes = await fetch(`/api/projects/${encodeURIComponent(slug)}/meta`);
        if (mRes.ok) {
          const mData = await mRes.json();
          const meta = mData.meta || {};
          const theme = meta.theme || {};
          brandName = meta.name || brandName;
          if (meta.tagline) tagline = meta.tagline;
          if (theme.bg_color) bgCol = theme.bg_color;
          if (theme.primary_color) primaryCol = theme.primary_color;
          if (theme.secondary_color) secondaryCol = theme.secondary_color;
          if (theme.mode === "light") textCol = "#0f172a";
        }
      } catch {}

      const canvas = document.createElement("canvas");
      canvas.width = 1080;
      canvas.height = 1520;
      const ctx = canvas.getContext("2d");

      // Fundo com gradiente suave da marca
      ctx.fillStyle = bgCol;
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      const grad = ctx.createRadialGradient(540, 260, 40, 540, 260, 720);
      grad.addColorStop(0, primaryCol + "44");
      grad.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // Moldura elegante
      ctx.strokeStyle = primaryCol;
      ctx.lineWidth = 8;
      ctx.strokeRect(48, 48, canvas.width - 96, canvas.height - 96);

      // Faixa superior
      ctx.fillStyle = primaryCol;
      ctx.fillRect(290, 120, 500, 62);
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 28px system-ui, -apple-system, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("CARDÁPIO & ACESSO DIGITAL", 540, 161);

      // Nome da marca (quebra automática se longo)
      ctx.fillStyle = textCol;
      ctx.font = "900 66px system-ui, -apple-system, sans-serif";
      const words = brandName.split(" ");
      let line1 = "";
      let line2 = "";
      for (const w of words) {
        if ((line1 + " " + w).trim().length <= 18) line1 = (line1 + " " + w).trim();
        else line2 = (line2 + " " + w).trim();
      }
      ctx.fillText(line1 || brandName.slice(0, 22), 540, 290);
      if (line2) ctx.fillText(line2.slice(0, 24), 540, 365);

      // Subtítulo / CTA
      ctx.fillStyle = secondaryCol;
      ctx.font = "700 34px system-ui, -apple-system, sans-serif";
      ctx.fillText("APONTE A CÂMERA DO CELULAR", 540, line2 ? 445 : 395);

      // Caixa branca central para o QR Code
      const qrBoxX = 215;
      const qrBoxY = 490;
      const qrBoxSize = 650;
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(qrBoxX, qrBoxY, qrBoxSize, qrBoxSize);
      ctx.strokeStyle = primaryCol;
      ctx.lineWidth = 10;
      ctx.strokeRect(qrBoxX, qrBoxY, qrBoxSize, qrBoxSize);

      // Carrega a imagem do QR Code com CORS anônimo
      const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=600x600&margin=12&data=${encodeURIComponent(currentLiveUrl)}`;
      await new Promise((resolve, reject) => {
        const img = new Image();
        img.crossOrigin = "anonymous";
        img.onload = () => {
          ctx.drawImage(img, qrBoxX + 25, qrBoxY + 25, qrBoxSize - 50, qrBoxSize - 50);
          resolve();
        };
        img.onerror = () => reject(new Error("Não foi possível carregar o QR Code (verifique a internet)."));
        img.src = qrUrl;
      });

      // Tagline abaixo do QR
      ctx.fillStyle = textCol;
      ctx.font = "600 30px system-ui, -apple-system, sans-serif";
      const cleanTag = tagline.length > 52 ? tagline.slice(0, 50) + "..." : tagline;
      ctx.fillText(cleanTag, 540, 1235);

      // Link curto no rodapé
      ctx.fillStyle = primaryCol;
      ctx.font = "bold 28px monospace";
      const shortUrl = currentLiveUrl.replace(/^https?:\/\//i, "").replace(/\/$/, "");
      ctx.fillText(shortUrl.slice(0, 46), 540, 1320);

      // Linha de instrução final
      ctx.fillStyle = textCol;
      ctx.globalAlpha = 0.65;
      ctx.font = "500 22px system-ui, -apple-system, sans-serif";
      ctx.fillText("Sem baixar aplicativos • Pedido direto no celular", 540, 1410);
      ctx.globalAlpha = 1;

      const dataUrl = canvas.toDataURL("image/png");
      const a = document.createElement("a");
      a.href = dataUrl;
      a.download = `placa-mesa-${slug}.png`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      showPreviewToast("🖨️ Placa de Mesa com QR Code baixada (PNG HD)!");
    } catch (err) {
      showPreviewToast(`⚠️ ${escapeHtml(err.message)}`, true);
    } finally {
      if (btnTableSignPng) {
        btnTableSignPng.disabled = false;
        btnTableSignPng.textContent = origText || "🖨️ Baixar Placa de Mesa (PNG)";
      }
    }
  }

  async function handlePrintUpload(file) {
    if (!file || isBusy) return;
    isBusy = true;
    clearSteps();
    const isPdf = (file.name || "").toLowerCase().endsWith(".pdf") || file.type === "application/pdf";
    setOrbState("working", isPdf ? "LENDO PDF DO CARDÁPIO..." : "LENDO PRINT COM OCR LOCAL...");
    addStep(`Analisando ${file.name}`);

    try {
      const dataUrl = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsDataURL(file);
      });

      const res = await fetch("/api/ocr", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ image: dataUrl, filename: file.name }),
      });
      const data = await res.json();
      if (!res.ok || !data.ok) throw new Error(data.error || "Falha ao ler arquivo");

      updateOcrBanner(data.buffer_count || 1);
      const countItems = (data.hints && data.hints.detected_items_count) || 0;
      const previewText = (data.text || "").slice(0, 700);
      const label = isPdf ? "📄 **PDF lido com sucesso!**" : "📸 **Print lido com sucesso!**";
      appendMessage(
        "assistant",
        `${label} (${data.lines} linhas, ${countItems} preços detectados)\n\n` +
          `\`\`\`\n${previewText || "(texto vazio)"}\n\`\`\`\n` +
          `Anexe mais arquivos se quiser, ou toque em **Montar Cardápio**!`
      );
      setOrbState("idle", "ARQUIVO LIDO • PRONTO PARA MONTAR");
    } catch (err) {
      setOrbState("error", "ERRO NO LEITOR OCR/PDF");
      appendMessage("assistant", `⚠️ Erro ao ler o arquivo: ${err.message}`);
    } finally {
      isBusy = false;
      ocrFileInput.value = "";
    }
  }

  async function sendPrompt(text) {
    const trimmed = text.trim();
    if (!trimmed || isBusy) return;

    if (isRecording) stopListening(false);
    stopSpeaking();
    hideVoiceBanner();

    isBusy = true;
    btnSend.disabled = true;
    promptInput.value = "";
    autoResizeTextarea();
    clearSteps();

    appendMessage("user", trimmed);
    const assistantBubble = appendMessage("assistant", "...");
    let accumulated = "";
    let completedCleanly = false;

    setOrbState("thinking", "CONSULTANDO SUPER MEMÓRIA & SKILLS...");
    addStep("Qwen 3.5 Turbo");

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed }),
      });

      if (!response.ok || !response.body) throw new Error(`HTTP ${response.status}`);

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
            if (accumulated === "") setOrbState("speaking", "J.A.R.V.I.S. RESPONDENDO...");
            accumulated += payload.content;
            assistantBubble.innerHTML = renderMarkdown(accumulated);
            scrollToBottom();
          } else if (payload.type === "replace_text") {
            accumulated = payload.content || "";
            assistantBubble.innerHTML = renderMarkdown(accumulated);
            scrollToBottom();
          } else if (payload.type === "preview_ready") {
            addStep(`Preview pronto: ${payload.name || payload.slug}`);
            await loadProjects(payload.slug);
          } else if (payload.type === "github_published") {
            addStep("Publicado no GitHub Pages!");
            await loadProjects();
          } else if (payload.type === "memory_updated") {
            addStep("Memória / CRM atualizado");
          } else if (payload.type === "error") {
            setOrbState("error", payload.message || "ERRO NO NÚCLEO");
            assistantBubble.innerHTML = renderMarkdown(accumulated || `⚠️ ${payload.message}`);
          } else if (payload.type === "done") {
            completedCleanly = true;
            setOrbState("idle", "TAREFA CONCLUÍDA • AGUARDANDO COMANDO");
            checkStatus();
          }
        }
      }
    } catch (err) {
      setOrbState("error", "FALHA NA COMUNICAÇÃO COM O NÚCLEO");
      assistantBubble.innerHTML = renderMarkdown(
        `⚠️ Não consegui conectar ao servidor do Jarvis (${err.message}). Verifique se o Termux está rodando \`jarvis\`.`
      );
    } finally {
      isBusy = false;
      btnSend.disabled = false;

      if (completedCleanly && accumulated) {
        speakText(accumulated);
      } else if (completedCleanly && liveVoiceMode) {
        setTimeout(() => startListeningSafe(false), 500);
      }

      setTimeout(() => {
        if (
          !isBusy &&
          !liveVoiceMode &&
          orbStage.dataset.state !== "error" &&
          orbStage.dataset.state !== "speaking" &&
          orbStage.dataset.state !== "listening"
        ) {
          clearSteps();
          setOrbState("idle", "SUPER STUDIO v2 • AGUARDANDO COMANDO");
        }
      }, 3200);
    }
  }

  function autoResizeTextarea() {
    promptInput.style.height = "auto";
    promptInput.style.height = Math.min(promptInput.scrollHeight, 120) + "px";
  }

  // ---- Sistema de Escuta (Microfone PT-BR confiável no Chrome Android) ----

  async function requestMicPermissionFallback() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      return false;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      stream.getTracks().forEach((t) => t.stop());
      return true;
    } catch {
      return false;
    }
  }

  function stopListening(resetOrb = true) {
    if (micStartWatchdog) {
      clearTimeout(micStartWatchdog);
      micStartWatchdog = null;
    }
    isRecording = false;
    btnMic.classList.remove("recording");
    if (activeRecognition) {
      const rec = activeRecognition;
      rec._jarvisCancelled = true;
      activeRecognition = null;
      try {
        rec.abort();
      } catch {
        try { rec.stop(); } catch {}
      }
    }
    if (resetOrb && !isBusy) {
      setOrbState("idle", "SUPER STUDIO v2 • AGUARDANDO COMANDO");
    }
  }

  function finishListeningAndSend() {
    if (!activeRecognition) {
      stopListening(true);
      return;
    }
    btnMic.classList.remove("recording");
    showVoiceBanner("🎙️ Finalizando captura...", "ok");
    try {
      activeRecognition.stop();
    } catch {
      stopListening(true);
    }
  }

  function startListeningSafe(fromUserGesture = false) {
    if (isBusy) {
      if (fromUserGesture) {
        showVoiceBanner("Aguarde o Jarvis terminar a resposta atual.", "warn", 3000);
      }
      return;
    }

    if (!SpeechRecCtor) {
      showVoiceBanner(
        "Seu navegador atual não suporta o botão de microfone. Abra http://localhost:8000 no Google Chrome (ou use o microfone do teclado Gboard).",
        "error"
      );
      if (liveVoiceMode) {
        liveVoiceMode = false;
        btnLiveVoice.classList.remove("live-on");
      }
      return;
    }

    if (window.isSecureContext === false) {
      showVoiceBanner(
        "O microfone só funciona no endereço seguro http://localhost:8000. Abra o Jarvis por localhost.",
        "error"
      );
      return;
    }

    if (isRecording) {
      finishListeningAndSend();
      return;
    }

    // Libera foco de áudio no Android antes de abrir o microfone
    stopSpeaking();

    const rec = new SpeechRecCtor();
    rec._jarvisCancelled = false;
    activeRecognition = rec;
    rec.lang = "pt-BR";
    rec.interimResults = true;
    rec.continuous = false;
    rec.maxAlternatives = 1;

    let started = false;
    let capturedFinal = "";
    let capturedInterim = "";
    let hadFatalError = false;
    let handledEnd = false;

    isRecording = true;
    btnMic.classList.add("recording");
    setOrbState("listening", liveVoiceMode ? "CONVERSA LIVRE • OUVINDO..." : "OUVINDO VOCÊ...");
    showVoiceBanner(
      liveVoiceMode ? "🎙️ Conversa Livre ativa — pode falar agora!" : "🎙️ Ouvindo... fale agora e toque de novo para enviar.",
      "ok"
    );

    if (micStartWatchdog) clearTimeout(micStartWatchdog);
    micStartWatchdog = setTimeout(() => {
      if (activeRecognition === rec && !started) {
        hadFatalError = true;
        stopListening(true);
        showVoiceBanner(
          "O serviço de voz do Android não respondeu. Confira se você está no Google Chrome com permissão de Microfone liberada e internet ativa.",
          "error"
        );
      }
    }, 6000);

    rec.onstart = () => {
      if (activeRecognition !== rec || rec._jarvisCancelled) return;
      started = true;
      if (micStartWatchdog) {
        clearTimeout(micStartWatchdog);
        micStartWatchdog = null;
      }
      setOrbState("listening", liveVoiceMode ? "CONVERSA LIVRE • OUVINDO..." : "OUVINDO VOCÊ...");
    };

    rec.onresult = (event) => {
      if (activeRecognition !== rec || rec._jarvisCancelled) return;
      silentLiveRetries = 0;
      let fin = "";
      let inter = "";
      for (let i = 0; i < event.results.length; i++) {
        const res = event.results[i];
        const txt = res && res[0] ? res[0].transcript : "";
        if (res.isFinal) fin += txt + " ";
        else inter += txt;
      }
      capturedFinal = fin.trim();
      capturedInterim = inter.trim();
      const liveText = (capturedFinal + " " + capturedInterim).trim();
      if (liveText) {
        promptInput.value = liveText;
        autoResizeTextarea();
        showVoiceBanner(`🎙️ "${liveText}"`, "ok");
      }
    };

    rec.onerror = async (event) => {
      if (activeRecognition !== rec || rec._jarvisCancelled) return;
      const errCode = (event && event.error) || "unknown";
      if (micStartWatchdog) {
        clearTimeout(micStartWatchdog);
        micStartWatchdog = null;
      }

      if (errCode === "aborted") {
        return;
      }

      if (errCode === "no-speech") {
        silentLiveRetries += 1;
        if (!liveVoiceMode) {
          showVoiceBanner("Não ouvi nenhuma fala. Toque no microfone e fale um pouco mais perto.", "warn", 4500);
        } else if (silentLiveRetries >= 3) {
          hadFatalError = true;
          liveVoiceMode = false;
          btnLiveVoice.classList.remove("live-on");
          showVoiceBanner("Conversa Livre pausada por silêncio. Toque no ícone de ondas no topo para retomar.", "warn", 5000);
        }
        return;
      }

      hadFatalError = true;
      if (errCode === "not-allowed" || errCode === "service-not-allowed") {
        const granted = fromUserGesture ? await requestMicPermissionFallback() : false;
        if (granted) {
          showVoiceBanner(
            "Permissão de microfone liberada! Toque no botão de microfone novamente para falar.",
            "ok",
            6000
          );
        } else {
          showVoiceBanner(
            "Microfone bloqueado no navegador. Toque no ícone ao lado de localhost:8000 → Permissões → Microfone → Permitir (e libere o microfone para o app Google no Android).",
            "error"
          );
        }
        if (liveVoiceMode) {
          liveVoiceMode = false;
          btnLiveVoice.classList.remove("live-on");
        }
      } else if (errCode === "audio-capture") {
        showVoiceBanner("Microfone indisponível ou sendo usado por outro app no momento.", "error", 6000);
      } else if (errCode === "network") {
        showVoiceBanner(
          "O reconhecimento de voz do Chrome precisa de internet (ou idioma PT-BR baixado no app Google).",
          "error",
          7000
        );
      } else {
        showVoiceBanner(`Erro no microfone (${errCode}). Tente novamente ou use o microfone do teclado.`, "error", 6000);
      }
    };

    rec.onend = () => {
      if (handledEnd) return;
      handledEnd = true;
      if (micStartWatchdog) {
        clearTimeout(micStartWatchdog);
        micStartWatchdog = null;
      }
      if (activeRecognition === rec) {
        activeRecognition = null;
      }
      isRecording = false;
      btnMic.classList.remove("recording");

      if (rec._jarvisCancelled) {
        return;
      }

      const spoken = (capturedFinal || capturedInterim).trim();
      if (spoken && !isBusy) {
        silentLiveRetries = 0;
        hideVoiceBanner();
        sendPrompt(spoken);
        return;
      }

      if (!isBusy) {
        if (liveVoiceMode && !hadFatalError && silentLiveRetries < 3) {
          setOrbState("listening", "CONVERSA LIVRE • AGUARDANDO VOZ...");
          setTimeout(() => startListeningSafe(false), 750);
        } else {
          setOrbState("idle", "SUPER STUDIO v2 • AGUARDANDO COMANDO");
          if (!hadFatalError && !spoken) {
            hideVoiceBanner();
          }
        }
      }
    };

    try {
      rec.start();
    } catch (err) {
      hadFatalError = true;
      stopListening(true);
      showVoiceBanner(`Não foi possível iniciar o microfone: ${err.message || err}.`, "error", 6000);
    }
  }

  function initSpeechUiHints() {
    if (!SpeechRecCtor) {
      btnMic.style.opacity = "0.55";
      btnLiveVoice.style.opacity = "0.55";
      btnMic.title = "Abra no Google Chrome para usar o microfone";
    }
  }

  // Event Listeners
  chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    unlockSpeechSynthesis();
    sendPrompt(promptInput.value);
  });
  promptInput.addEventListener("input", autoResizeTextarea);
  promptInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      unlockSpeechSynthesis();
      sendPrompt(promptInput.value);
    }
  });

  document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      unlockSpeechSynthesis();
      sendPrompt(chip.dataset.prompt || chip.textContent);
    });
  });

  if (btnCloseVoiceBanner) {
    btnCloseVoiceBanner.addEventListener("click", () => {
      if (isRecording) stopListening(true);
      hideVoiceBanner();
    });
  }

  btnUploadPrint.addEventListener("click", () => ocrFileInput.click());
  ocrFileInput.addEventListener("change", () => {
    if (ocrFileInput.files && ocrFileInput.files[0]) handlePrintUpload(ocrFileInput.files[0]);
  });
  btnBuildFromOcr.addEventListener("click", () => {
    unlockSpeechSynthesis();
    sendPrompt("Monta um cardápio digital completo e profissional usando todos os itens e preços dos prints que eu enviei.");
  });
  btnClearOcr.addEventListener("click", async () => {
    await fetch("/api/ocr/clear", { method: "POST" }).catch(() => {});
    updateOcrBanner(0);
  });

  btnMic.addEventListener("click", () => {
    unlockSpeechSynthesis();
    if (isRecording) {
      finishListeningAndSend();
    } else {
      startListeningSafe(true);
    }
  });

  btnLiveVoice.addEventListener("click", () => {
    unlockSpeechSynthesis();
    if (!SpeechRecCtor) {
      showVoiceBanner(
        "Modo Conversa Livre requer Google Chrome no Android. Abra http://localhost:8000 no Chrome.",
        "error"
      );
      return;
    }
    liveVoiceMode = !liveVoiceMode;
    silentLiveRetries = 0;
    btnLiveVoice.classList.toggle("live-on", liveVoiceMode);
    if (liveVoiceMode) {
      voiceEnabled = true;
      btnVoiceToggle.classList.add("active");
      setOrbState("listening", "CONVERSA LIVRE ATIVADA • PODE FALAR...");
      startListeningSafe(true);
    } else {
      stopListening(false);
      stopSpeaking();
      hideVoiceBanner();
      setOrbState("idle", "CONVERSA LIVRE DESATIVADA");
    }
  });

  btnVoiceToggle.addEventListener("click", () => {
    unlockSpeechSynthesis();
    voiceEnabled = !voiceEnabled;
    btnVoiceToggle.classList.toggle("active", voiceEnabled);
    if (voiceEnabled) {
      if (!("speechSynthesis" in window)) {
        showVoiceBanner("Seu navegador não suporta síntese de voz (TTS).", "warn", 4500);
      } else {
        showVoiceBanner("🔊 Voz do J.A.R.V.I.S. ativada!", "ok", 2600);
        speakText("Voz do Jarvis ativada.", true);
      }
    } else {
      stopSpeaking();
      showVoiceBanner("🔇 Voz desativada.", "warn", 2000);
    }
  });

  btnReset.addEventListener("click", async () => {
    if (isBusy) return;
    stopListening(false);
    stopSpeaking();
    hideVoiceBanner();
    await fetch("/api/reset", { method: "POST" }).catch(() => {});
    chatFeed.querySelectorAll(".msg").forEach((m) => m.remove());
    if (welcomeCard) welcomeCard.hidden = false;
    orbStage.classList.remove("compact");
    updateOcrBanner(0);
    clearSteps();
    setOrbState("idle", "NOVA CONVERSA • MEMÓRIA & CRM PRESERVADOS");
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
  projectSelect.addEventListener("change", () => openProjectPreview(projectSelect.value, true));
  btnPublishGitHub.addEventListener("click", () => publishCurrentProject());
  btnLinkQr.addEventListener("click", openLinkQrModal);
  btnPhotosLogo.addEventListener("click", openPhotosModal);
  btnUndoProject.addEventListener("click", undoCurrentProject);
  if (btnDeleteProject) btnDeleteProject.addEventListener("click", deleteCurrentProject);

  // Photos modal bindings
  btnClosePhotos.addEventListener("click", () => {
    photosDrawer.classList.remove("open");
    photosDrawer.setAttribute("aria-hidden", "true");
  });
  photosDrawer.addEventListener("click", (e) => {
    const roleBtn = e.target.closest("[data-upload-role]");
    if (roleBtn) {
      pendingUploadTarget = { role: roleBtn.dataset.uploadRole, itemIndex: null };
      assetFileInput.click();
      return;
    }
    const itemBtn = e.target.closest("[data-upload-item]");
    if (itemBtn) {
      pendingUploadTarget = { role: "item", itemIndex: Number(itemBtn.dataset.uploadItem) };
      assetFileInput.click();
    }
  });
  assetFileInput.addEventListener("change", () => {
    if (assetFileInput.files && assetFileInput.files[0]) handleAssetFileSelected(assetFileInput.files[0]);
  });

  // Link & QR bindings
  btnCloseLinkQr.addEventListener("click", () => {
    linkQrDrawer.classList.remove("open");
    linkQrDrawer.setAttribute("aria-hidden", "true");
  });
  linkSeoForm.addEventListener("submit", (e) => { e.preventDefault(); saveLinkSettings(false); });
  btnSaveAndPublish.addEventListener("click", () => saveLinkSettings(true));
  if (btnCopyLiveUrl) {
    btnCopyLiveUrl.addEventListener("click", async () => {
      if (!currentLiveUrl) return;
      try {
        await navigator.clipboard.writeText(currentLiveUrl);
        btnCopyLiveUrl.textContent = "Copiado ✓";
        setTimeout(() => (btnCopyLiveUrl.textContent = "Copiar Link"), 1800);
      } catch {
        prompt("Copie o link do site:", currentLiveUrl);
      }
    });
  }
  if (btnTableSignPng) {
    btnTableSignPng.addEventListener("click", () => downloadTableSignPng());
  }

  // Memory & CRM modal bindings
  btnMemory.addEventListener("click", async () => {
    await Promise.all([loadMemoryPanel(), loadCrmPanel()]);
    memoryDrawer.classList.add("open");
    memoryDrawer.setAttribute("aria-hidden", "false");
  });
  btnCloseMemory.addEventListener("click", () => {
    memoryDrawer.classList.remove("open");
    memoryDrawer.setAttribute("aria-hidden", "true");
  });
  document.querySelectorAll("[data-dtab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.dtab;
      document.querySelectorAll("[data-dtab]").forEach((b) => b.classList.toggle("active", b === btn));
      document.getElementById("tabMemory").classList.toggle("hidden", target !== "tabMemory");
      document.getElementById("tabCrm").classList.toggle("hidden", target !== "tabCrm");
    });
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
  crmForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const recEl = document.getElementById("crmRecurring");
    const payload = {
      name: document.getElementById("crmName").value.trim(),
      business: document.getElementById("crmBusiness").value.trim(),
      whatsapp: document.getElementById("crmWhatsapp").value.trim(),
      price: document.getElementById("crmPrice").value || 0,
      recurring: recEl ? recEl.value || 0 : 0,
      status: document.getElementById("crmStatus").value,
      renewal_date: document.getElementById("crmRenewal").value,
    };
    if (!payload.name) return;
    await fetch("/api/crm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    crmForm.reset();
    loadCrmPanel();
  });

  async function scheduleStatusPoll() {
    if (document.hidden) {
      setTimeout(scheduleStatusPoll, 15000);
      return;
    }
    const online = await checkStatus(false);
    setTimeout(scheduleStatusPoll, online ? 15000 : 3500);
  }

  initSpeechUiHints();
  loadHistory();
  scheduleStatusPoll();
})();
