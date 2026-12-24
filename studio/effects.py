#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Motor de Backgrounds, Animações & Micro-Sons
Inspirado em HorizonX, MotionSites, Transitions.dev, VUI e Cobra (Web Audio API).
100% HTML/CSS/JS puro e leve para celular e desktop.
"""

from typing import Dict, Tuple

AVAILABLE_BACKGROUNDS = (
    "aurora",
    "mesh",
    "grid_neon",
    "particles",
    "waves",
    "dots",
    "spotlight",
    "grain",
    "liquid_glass",
    "clean",
)

AVAILABLE_ANIMATIONS = ("suave", "dinamica", "luxo", "impacto")


def render_background_layer(theme: Dict) -> Tuple[str, str, str]:
    """Retorna (html, css, js) do background animado escolhido."""
    fx = str(theme.get("background_fx") or "aurora").lower()
    if fx not in AVAILABLE_BACKGROUNDS:
        fx = "aurora"

    bg_html = '<div class="studio-bg-layer" aria-hidden="true">'
    bg_js = ""

    base_css = """
.studio-bg-layer {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
}
"""

    if fx == "aurora":
        bg_html += '<div class="bg-aurora-a"></div><div class="bg-aurora-b"></div>'
        bg_css = base_css + """
.bg-aurora-a, .bg-aurora-b {
  position: absolute;
  width: 75vw;
  height: 75vw;
  max-width: 780px;
  max-height: 780px;
  border-radius: 50%;
  filter: blur(88px);
  opacity: 0.28;
  will-change: transform;
}
.bg-aurora-a {
  top: -22%;
  left: -14%;
  background: radial-gradient(circle, rgba(var(--primary-rgb), 0.9), transparent 68%);
  animation: auroraFloatA 16s ease-in-out infinite alternate;
}
.bg-aurora-b {
  bottom: -24%;
  right: -16%;
  background: radial-gradient(circle, rgba(var(--secondary-rgb), 0.85), transparent 68%);
  animation: auroraFloatB 19s ease-in-out infinite alternate;
}
@keyframes auroraFloatA {
  0% { transform: translate(0, 0) scale(1); }
  100% { transform: translate(12%, 10%) scale(1.14); }
}
@keyframes auroraFloatB {
  0% { transform: translate(0, 0) scale(1.06); }
  100% { transform: translate(-12%, -10%) scale(0.95); }
}
"""
    elif fx == "mesh":
        bg_html += '<div class="bg-mesh"></div>'
        bg_css = base_css + """
.bg-mesh {
  position: absolute;
  inset: -15%;
  background:
    radial-gradient(at 18% 20%, rgba(var(--primary-rgb), 0.24) 0px, transparent 52%),
    radial-gradient(at 84% 12%, rgba(var(--secondary-rgb), 0.22) 0px, transparent 50%),
    radial-gradient(at 52% 88%, rgba(var(--primary-rgb), 0.16) 0px, transparent 55%);
  animation: meshDrift 18s ease-in-out infinite alternate;
}
@keyframes meshDrift {
  0% { transform: translate3d(0, 0, 0) scale(1); }
  100% { transform: translate3d(-2%, 2%, 0) scale(1.06); }
}
"""
    elif fx == "grid_neon":
        bg_html += '<div class="bg-grid-neon"></div><div class="bg-grid-glow"></div>'
        bg_css = base_css + """
.bg-grid-neon {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(var(--primary-rgb), 0.085) 1px, transparent 1px),
    linear-gradient(90deg, rgba(var(--primary-rgb), 0.085) 1px, transparent 1px);
  background-size: 40px 40px;
  mask-image: radial-gradient(ellipse at 50% 20%, #000 35%, transparent 82%);
}
.bg-grid-glow {
  position: absolute;
  top: -120px;
  left: 50%;
  transform: translateX(-50%);
  width: min(900px, 110vw);
  height: 460px;
  background: radial-gradient(ellipse, rgba(var(--primary-rgb), 0.24), rgba(var(--secondary-rgb), 0.1) 50%, transparent 72%);
  filter: blur(40px);
}
"""
    elif fx == "particles":
        bg_html += '<canvas id="studioParticlesCanvas" class="bg-particles-canvas"></canvas>'
        bg_css = base_css + """
.bg-particles-canvas {
  width: 100%;
  height: 100%;
  opacity: 0.72;
}
"""
        bg_js = """
(function initStudioParticles() {
  const canvas = document.getElementById("studioParticlesCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const styles = getComputedStyle(document.documentElement);
  const rgb = (styles.getPropertyValue("--primary-rgb") || "0, 229, 255").trim();
  let w = 0, h = 0, pts = [];
  function resize() {
    w = canvas.width = window.innerWidth;
    h = canvas.height = window.innerHeight;
    const count = Math.min(54, Math.max(24, Math.floor(w / 24)));
    pts = Array.from({ length: count }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.42,
      vy: (Math.random() - 0.5) * 0.42,
      r: Math.random() * 2 + 1
    }));
  }
  resize();
  window.addEventListener("resize", resize);
  function draw() {
    requestAnimationFrame(draw);
    if (document.hidden) return;
    ctx.clearRect(0, 0, w, h);
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i];
      p.x = (p.x + p.vx + w) % w;
      p.y = (p.y + p.vy + h) % h;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(${rgb}, 0.55)`;
      ctx.fill();
      for (let j = i + 1; j < pts.length; j++) {
        const q = pts[j];
        const dx = p.x - q.x, dy = p.y - q.y;
        const dist = Math.hypot(dx, dy);
        if (dist < 115) {
          ctx.beginPath();
          ctx.moveTo(p.x, p.y);
          ctx.lineTo(q.x, q.y);
          ctx.strokeStyle = `rgba(${rgb}, ${(1 - dist / 115) * 0.16})`;
          ctx.lineWidth = 1;
          ctx.stroke();
        }
      }
    }
  }
  if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) draw();
})();
"""
    elif fx == "waves":
        bg_html += """
<svg class="bg-waves-svg" viewBox="0 0 1440 360" preserveAspectRatio="none">
  <path class="wave-1" d="M0,128L60,149.3C120,171,240,213,360,218.7C480,224,600,192,720,170.7C840,149,960,139,1080,154.7C1200,171,1320,213,1380,234.7L1440,256L1440,0L0,0Z"></path>
  <path class="wave-2" d="M0,64L80,96C160,128,320,192,480,186.7C640,181,800,107,960,96C1120,85,1280,139,1360,165.3L1440,192L1440,0L0,0Z"></path>
</svg>"""
        bg_css = base_css + """
.bg-waves-svg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: clamp(220px, 38vh, 420px);
}
.bg-waves-svg .wave-1 { fill: rgba(var(--primary-rgb), 0.11); }
.bg-waves-svg .wave-2 { fill: rgba(var(--secondary-rgb), 0.08); }
"""
    elif fx == "dots":
        bg_html += '<div class="bg-dots"></div>'
        bg_css = base_css + """
.bg-dots {
  position: absolute;
  inset: 0;
  background-image: radial-gradient(rgba(var(--primary-rgb), 0.22) 1.2px, transparent 1.2px);
  background-size: 24px 24px;
  mask-image: radial-gradient(ellipse at 50% 10%, #000 28%, transparent 78%);
}
"""
    elif fx == "spotlight":
        bg_html += '<div class="bg-spot-top"></div><div class="bg-spot-side"></div>'
        bg_css = base_css + """
.bg-spot-top {
  position: absolute;
  top: -180px;
  left: 50%;
  transform: translateX(-50%);
  width: min(980px, 130vw);
  height: 520px;
  background: radial-gradient(ellipse, rgba(var(--primary-rgb), 0.25), transparent 68%);
  filter: blur(28px);
}
.bg-spot-side {
  position: absolute;
  bottom: -160px;
  right: -120px;
  width: 460px;
  height: 460px;
  background: radial-gradient(circle, rgba(var(--secondary-rgb), 0.16), transparent 68%);
  filter: blur(36px);
}
"""
    elif fx == "grain":
        bg_html += '<div class="bg-grain-glow"></div><div class="bg-grain-noise"></div>'
        bg_css = base_css + """
.bg-grain-glow {
  position: absolute;
  top: -150px;
  left: 50%;
  transform: translateX(-50%);
  width: min(860px, 120vw);
  height: 440px;
  background: radial-gradient(ellipse, rgba(var(--primary-rgb), 0.18), transparent 70%);
}
.bg-grain-noise {
  position: absolute;
  inset: 0;
  opacity: 0.045;
  background-image: repeating-radial-gradient(circle at 0 0, transparent 0, rgba(255,255,255,0.6) 1px, transparent 2px);
  background-size: 5px 5px;
}
"""
    elif fx == "liquid_glass":
        bg_html += '<div class="bg-orb-lg a"></div><div class="bg-orb-lg b"></div><div class="bg-orb-lg c"></div>'
        bg_css = base_css + """
.bg-orb-lg {
  position: absolute;
  border-radius: 50%;
  filter: blur(76px);
  opacity: 0.34;
  animation: liquidDrift 15s ease-in-out infinite alternate;
}
.bg-orb-lg.a { width: 420px; height: 420px; top: -100px; left: -80px; background: rgba(var(--primary-rgb), 0.85); }
.bg-orb-lg.b { width: 380px; height: 380px; top: 30%; right: -100px; background: rgba(var(--secondary-rgb), 0.78); animation-delay: -4s; }
.bg-orb-lg.c { width: 340px; height: 340px; bottom: -100px; left: 25%; background: rgba(var(--primary-rgb), 0.55); animation-delay: -8s; }
@keyframes liquidDrift {
  0% { transform: translate(0, 0) scale(1); }
  100% { transform: translate(28px, -24px) scale(1.12); }
}
"""
    else:  # clean
        bg_html += '<div class="bg-clean-subtle"></div>'
        bg_css = base_css + """
.bg-clean-subtle {
  position: absolute;
  top: 0;
  inset-inline: 0;
  height: 420px;
  background: linear-gradient(180deg, rgba(var(--primary-rgb), 0.06), transparent);
}
"""

    bg_html += "</div>"
    return bg_html, bg_css, bg_js


def render_motion_and_sound(theme: Dict) -> Tuple[str, str]:
    """Retorna (css, js) do motor de animações (scroll reveal, stagger, tilt 3D, contadores) e micro-sons Cobra."""
    anim = str(theme.get("animation") or "suave").lower()
    if anim not in AVAILABLE_ANIMATIONS:
        anim = "suave"

    duration_map = {
        "suave": ("0.65s", "22px", "cubic-bezier(0.22, 1, 0.36, 1)"),
        "dinamica": ("0.45s", "30px", "cubic-bezier(0.16, 1, 0.3, 1)"),
        "luxo": ("0.90s", "16px", "cubic-bezier(0.25, 0.8, 0.25, 1)"),
        "impacto": ("0.55s", "38px", "cubic-bezier(0.34, 1.56, 0.64, 1)"),
    }
    dur, dist, ease = duration_map[anim]
    sound_enabled = "true" if theme.get("sound_fx") else "false"

    css = f"""
/* Motion Engine ({anim}) */
[data-reveal] {{
  opacity: 0;
  transform: translateY({dist});
  transition: opacity {dur} {ease}, transform {dur} {ease};
  transition-delay: var(--delay, 0ms);
}}
[data-reveal="left"] {{ transform: translateX(-{dist}); }}
[data-reveal="right"] {{ transform: translateX({dist}); }}
[data-reveal="zoom"] {{ transform: scale(0.94); }}
[data-reveal].revealed {{
  opacity: 1;
  transform: none;
}}

@media (prefers-reduced-motion: reduce) {{
  [data-reveal] {{ opacity: 1 !important; transform: none !important; transition: none !important; }}
}}
"""

    js = f"""
(function initStudioMotionAndSound() {{
  // 1. Scroll Reveal with Stagger (garante visibilidade até em cards altos no celular)
  const revealEls = document.querySelectorAll("[data-reveal]");
  const revealVisibleNow = () => {{
    const vh = window.innerHeight || 800;
    revealEls.forEach((el) => {{
      if (el.classList.contains("revealed")) return;
      const r = el.getBoundingClientRect();
      if (r.top < vh + 60 && r.bottom > -40) el.classList.add("revealed");
    }});
  }};
  if ("IntersectionObserver" in window) {{
    const io = new IntersectionObserver((entries) => {{
      entries.forEach((entry) => {{
        if (entry.isIntersecting) {{
          entry.target.classList.add("revealed");
          io.unobserve(entry.target);
        }}
      }});
    }}, {{ threshold: 0.01, rootMargin: "0px 0px 60px 0px" }});
    revealEls.forEach((el) => io.observe(el));
    revealVisibleNow();
    setTimeout(revealVisibleNow, 700);
  }} else {{
    revealEls.forEach((el) => el.classList.add("revealed"));
  }}

  // 2. Spotlight & Subtle 3D Tilt on Desktop Cards
  const supportsHover = window.matchMedia("(hover: hover)").matches;
  if (supportsHover) {{
    document.querySelectorAll(".s-card").forEach((card) => {{
      card.addEventListener("mousemove", (e) => {{
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        card.style.setProperty("--mx", x + "px");
        card.style.setProperty("--my", y + "px");
        if (card.hasAttribute("data-tilt")) {{
          const rx = ((y / rect.height) - 0.5) * -5;
          const ry = ((x / rect.width) - 0.5) * 5;
          card.style.transform = `perspective(700px) rotateX(${{rx}}deg) rotateY(${{ry}}deg) translateY(-3px)`;
        }}
      }});
      card.addEventListener("mouseleave", () => {{
        if (card.hasAttribute("data-tilt")) card.style.transform = "";
      }});
    }});
  }}

  // 3. Animated Counters
  const counters = document.querySelectorAll("[data-count-to]");
  if (counters.length && "IntersectionObserver" in window) {{
    const cio = new IntersectionObserver((entries) => {{
      entries.forEach((entry) => {{
        if (!entry.isIntersecting) return;
        const el = entry.target;
        const target = parseFloat(el.dataset.countTo || "0");
        const prefix = el.dataset.prefix || "";
        const suffix = el.dataset.suffix || "";
        const decimals = (String(target).split(".")[1] || "").length;
        const start = performance.now();
        const duration = 1100;
        function tick(now) {{
          const p = Math.min(1, (now - start) / duration);
          const eased = 1 - Math.pow(1 - p, 3);
          const val = (target * eased).toFixed(decimals);
          el.textContent = prefix + val + suffix;
          if (p < 1) requestAnimationFrame(tick);
        }}
        requestAnimationFrame(tick);
        cio.unobserve(el);
      }});
    }}, {{ threshold: 0.2 }});
    counters.forEach((c) => cio.observe(c));
  }}

  // 4. Toast helper
  window.studioToast = function(msg) {{
    let el = document.getElementById("studioToast");
    if (!el) {{
      el = document.createElement("div");
      el.id = "studioToast";
      el.className = "studio-toast";
      document.body.appendChild(el);
    }}
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.remove("show"), 2600);
  }};

  // 5. Cobra-inspired Subtle UI Micro-Sounds (Web Audio API, zero MP3)
  let soundOn = {sound_enabled};
  let audioCtx = null;
  window.studioSound = function(kind) {{
    if (!soundOn) return;
    try {{
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      if (!audioCtx) audioCtx = new Ctx();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      const now = audioCtx.currentTime;
      if (kind === "add") {{
        osc.type = "sine";
        osc.frequency.setValueAtTime(520, now);
        osc.frequency.exponentialRampToValueAtTime(840, now + 0.08);
        gain.gain.setValueAtTime(0.05, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.1);
        osc.start(now);
        osc.stop(now + 0.11);
      }} else if (kind === "success") {{
        osc.type = "triangle";
        osc.frequency.setValueAtTime(620, now);
        osc.frequency.setValueAtTime(880, now + 0.07);
        gain.gain.setValueAtTime(0.055, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.18);
        osc.start(now);
        osc.stop(now + 0.19);
      }} else {{
        osc.type = "sine";
        osc.frequency.setValueAtTime(420, now);
        gain.gain.setValueAtTime(0.03, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.05);
        osc.start(now);
        osc.stop(now + 0.06);
      }}
    }} catch (e) {{}}
  }};

  if (soundOn) {{
    document.addEventListener("click", (e) => {{
      if (e.target.closest("button, .btn, a.nav-link")) window.studioSound("tap");
    }});
  }}
}})();
"""
    return css, js
