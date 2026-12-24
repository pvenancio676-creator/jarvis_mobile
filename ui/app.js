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

  let isBusy = false;
  let voiceEnabled = false;
  let liveVoiceMode = false;
  let recognition = null;
  let isRecording = false;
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

  function startListeningSafe() {
    if (!recognition || isRecording || isBusy) return;
    try {
      recognition.start();
    } catch {}
  }

  function speakText(text) {
    const shouldSpeak = voiceEnabled || liveVoiceMode;
    if (!shouldSpeak || !("speechSynthesis" in window)) {
      if (liveVoiceMode && !isBusy) setTimeout(startListeningSafe, 450);
      return;
    }
    try {
      window.speechSynthesis.cancel();
      const clean = text
        .replace(/```[\s\S]*?```/g, "mensagem pronta na tela")
        .replace(/https?:\/\/\S+/g, "link disponível na tela")
        .replace(/[*`#_]/g, "");
      const utter = new SpeechSynthesisUtterance(clean.slice(0, 600));
      utter.lang = "pt-BR";
      utter.rate = 1.05;
      utter.onstart = () => setOrbState("speaking", "J.A.R.V.I.S. FALANDO...");
      utter.onend = () => {
        if (!isBusy) {
          if (liveVoiceMode) {
            setOrbState("listening", "CONVERSA LIVRE • PODE FALAR...");
            setTimeout(startListeningSafe, 450);
          } else {
            setOrbState("idle", "SUPER STUDIO v2 • AGUARDANDO COMANDO");
          }
        }
      };
      window.speechSynthesis.speak(utter);
    } catch {}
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

  async function checkStatus() {
    try {
      const res = await fetch("/api/status");
      const data = await res.json();
      if (data.llm_online) {
        engineDot.className = "status-dot online";
        const ghTag = data.github && data.github.authenticated ? ` • @${data.github.username}` : "";
        engineLabel.textContent = `${data.model_name || "QWEN 3 8B"} • ONLINE${ghTag}`;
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
      if (msgs.length > 0) msgs.forEach((m) => appendMessage(m.role, m.content));
    } catch {}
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

      memSummaryText.textContent =
        data.summary && data.summary.summary
          ? data.summary.summary
          : "O resumo automático é gerado quando a conversa passa de 10 mensagens.";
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
        const waBtn = c.whatsapp
          ? `<a class="util-btn" href="https://wa.me/${escapeHtml(c.whatsapp)}" target="_blank" rel="noopener">📲 WhatsApp</a>`
          : "";
        const linkBtn = c.site_url
          ? `<a class="live-link-btn" href="${escapeHtml(c.site_url)}" target="_blank" rel="noopener">Site ↗</a>`
          : "";
        row.innerHTML = `
          <div class="crm-client-top">
            <div><strong>${escapeHtml(c.name)}</strong> ${c.business ? `<span class="crm-client-meta">• ${escapeHtml(c.business)}</span>` : ""}</div>
            <span class="crm-badge ${escapeHtml(c.status)}">${escapeHtml(statusLabel[c.status] || c.status)}</span>
          </div>
          <div class="crm-client-meta">
            Valor: <strong>R$ ${Number(c.price || 0).toFixed(2)}</strong>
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
        return;
      }

      projectSelect.style.display = "block";
      btnPublishGitHub.classList.remove("hidden");
      btnPhotosLogo.classList.remove("hidden");
      btnLinkQr.classList.remove("hidden");
      btnDownloadZip.classList.remove("hidden");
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

  async function handlePrintUpload(file) {
    if (!file || isBusy) return;
    isBusy = true;
    clearSteps();
    setOrbState("working", "LENDO PRINT COM OCR LOCAL...");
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
      if (!res.ok || !data.ok) throw new Error(data.error || "Falha ao ler imagem");

      updateOcrBanner(data.buffer_count || 1);
      const countItems = (data.hints && data.hints.detected_items_count) || 0;
      const previewText = (data.text || "").slice(0, 700);
      appendMessage(
        "assistant",
        `📸 **Print lido com sucesso!** (${data.lines} linhas, ${countItems} preços detectados)\n\n` +
          `\`\`\`\n${previewText || "(texto vazio)"}\n\`\`\`\n` +
          `Anexe mais prints se quiser, ou toque em **Montar Cardápio**!`
      );
      setOrbState("idle", "PRINT LIDO • PRONTO PARA MONTAR");
    } catch (err) {
      setOrbState("error", "ERRO NO LEITOR OCR");
      appendMessage("assistant", `⚠️ Erro ao ler o print: ${err.message}`);
    } finally {
      isBusy = false;
      ocrFileInput.value = "";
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

    setOrbState("thinking", "CONSULTANDO SUPER MEMÓRIA & SKILLS...");
    addStep("Qwen3 + Multi-Skill");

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
            setOrbState("idle", "TAREFA CONCLUÍDA • AGUARDANDO COMANDO");
            if (accumulated) speakText(accumulated);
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
      setTimeout(() => {
        if (!isBusy && !liveVoiceMode) {
          clearSteps();
          if (orbStage.dataset.state !== "error") {
            setOrbState("idle", "SUPER STUDIO v2 • AGUARDANDO COMANDO");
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
      btnLiveVoice.style.opacity = "0.45";
      return;
    }

    recognition = new SpeechRec();
    recognition.lang = "pt-BR";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      isRecording = true;
      btnMic.classList.add("recording");
      setOrbState("listening", liveVoiceMode ? "CONVERSA LIVRE • OUVINDO..." : "OUVINDO VOCÊ...");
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
      if (!isBusy) {
        if (liveVoiceMode) {
          setTimeout(startListeningSafe, 900);
        } else {
          setOrbState("idle", "SUPER STUDIO v2 • AGUARDANDO COMANDO");
        }
      }
    };

    recognition.onend = () => {
      isRecording = false;
      btnMic.classList.remove("recording");
      if (!isBusy && !liveVoiceMode) {
        setOrbState("idle", "SUPER STUDIO v2 • AGUARDANDO COMANDO");
      }
    };
  }

  // Event Listeners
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
    chip.addEventListener("click", () => sendPrompt(chip.dataset.prompt || chip.textContent));
  });

  btnUploadPrint.addEventListener("click", () => ocrFileInput.click());
  ocrFileInput.addEventListener("change", () => {
    if (ocrFileInput.files && ocrFileInput.files[0]) handlePrintUpload(ocrFileInput.files[0]);
  });
  btnBuildFromOcr.addEventListener("click", () => {
    sendPrompt("Monta um cardápio digital completo e profissional usando todos os itens e preços dos prints que eu enviei.");
  });
  btnClearOcr.addEventListener("click", async () => {
    await fetch("/api/ocr/clear", { method: "POST" }).catch(() => {});
    updateOcrBanner(0);
  });

  btnMic.addEventListener("click", () => {
    if (!recognition) { alert("Use o Google Chrome no Android para ativar o microfone."); return; }
    if (isRecording) recognition.stop();
    else startListeningSafe();
  });

  btnLiveVoice.addEventListener("click", () => {
    if (!recognition) { alert("Use o Google Chrome no Android para o Modo Conversa Livre."); return; }
    liveVoiceMode = !liveVoiceMode;
    btnLiveVoice.classList.toggle("live-on", liveVoiceMode);
    if (liveVoiceMode) {
      voiceEnabled = true;
      btnVoiceToggle.classList.add("active");
      setOrbState("listening", "CONVERSA LIVRE ATIVADA • PODE FALAR...");
      startListeningSafe();
    } else {
      if (isRecording) recognition.stop();
      if ("speechSynthesis" in window) window.speechSynthesis.cancel();
      setOrbState("idle", "CONVERSA LIVRE DESATIVADA");
    }
  });

  btnVoiceToggle.addEventListener("click", () => {
    voiceEnabled = !voiceEnabled;
    btnVoiceToggle.classList.toggle("active", voiceEnabled);
    if (!voiceEnabled && "speechSynthesis" in window) window.speechSynthesis.cancel();
  });

  btnReset.addEventListener("click", async () => {
    if (isBusy) return;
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
    const payload = {
      name: document.getElementById("crmName").value.trim(),
      business: document.getElementById("crmBusiness").value.trim(),
      whatsapp: document.getElementById("crmWhatsapp").value.trim(),
      price: document.getElementById("crmPrice").value || 0,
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

  initSpeechRecognition();
  loadHistory();
  checkStatus();
  setInterval(checkStatus, 6000);
})();
