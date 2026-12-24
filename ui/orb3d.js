/**
 * J.A.R.V.I.S. Mobile - Orbe 3D Holográfico Neural (Canvas 2D c/ Projeção 3D)
 * Leve para bateria de celular, 60fps suaves, animações delicadas e orgânicas.
 */
(() => {
  const PALETTES = {
    idle: {
      c1: [0, 229, 255],
      c2: [56, 130, 246],
      speed: 0.36,
      wobble: 0.045,
      pulse: 0.03,
      ringSpeed: 0.32,
      links: 0.08,
    },
    listening: {
      c1: [16, 220, 165],
      c2: [0, 210, 255],
      speed: 0.72,
      wobble: 0.11,
      pulse: 0.09,
      ringSpeed: 0.65,
      links: 0.14,
    },
    thinking: {
      c1: [96, 230, 255],
      c2: [148, 92, 255],
      speed: 0.95,
      wobble: 0.095,
      pulse: 0.06,
      ringSpeed: 0.9,
      links: 0.24,
    },
    working: {
      c1: [0, 245, 255],
      c2: [124, 58, 237],
      speed: 1.35,
      wobble: 0.13,
      pulse: 0.08,
      ringSpeed: 1.4,
      links: 0.28,
    },
    speaking: {
      c1: [56, 240, 255],
      c2: [0, 150, 255],
      speed: 0.85,
      wobble: 0.15,
      pulse: 0.11,
      ringSpeed: 0.75,
      links: 0.16,
    },
    error: {
      c1: [248, 113, 113],
      c2: [220, 38, 38],
      speed: 0.45,
      wobble: 0.06,
      pulse: 0.05,
      ringSpeed: 0.35,
      links: 0.06,
    },
  };

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  class JarvisOrb3D {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.state = "idle";
      this.time = 0;
      this.lastTs = 0;
      this.rotY = 0;
      this.rotX = 0.28;

      this.cur = {
        c1: [...PALETTES.idle.c1],
        c2: [...PALETTES.idle.c2],
        speed: PALETTES.idle.speed,
        wobble: PALETTES.idle.wobble,
        pulse: PALETTES.idle.pulse,
        ringSpeed: PALETTES.idle.ringSpeed,
        links: PALETTES.idle.links,
      };

      // Esfera Fibonacci 3D com 180 partículas delicadas
      this.points = [];
      const N = 180;
      const golden = Math.PI * (3 - Math.sqrt(5));
      for (let i = 0; i < N; i++) {
        const y = 1 - (i / (N - 1)) * 2;
        const r = Math.sqrt(Math.max(0, 1 - y * y));
        const theta = golden * i;
        this.points.push({
          x: Math.cos(theta) * r,
          y,
          z: Math.sin(theta) * r,
          phase: i * 0.37,
          size: 0.9 + (i % 5) * 0.26,
        });
      }

      this.rings = [
        { radius: 1.24, tiltX: 1.05, tiltZ: 0.25, dir: 1, dash: true },
        { radius: 1.38, tiltX: -0.78, tiltZ: 0.62, dir: -0.75, dash: false },
        { radius: 1.50, tiltX: 0.35, tiltZ: -0.95, dir: 0.5, dash: true },
      ];

      this.resize();
      window.addEventListener("resize", () => this.resize());
      if (typeof ResizeObserver !== "undefined") {
        new ResizeObserver(() => this.resize()).observe(canvas.parentElement || canvas);
      }

      this._loop = this._loop.bind(this);
      requestAnimationFrame(this._loop);
    }

    setState(newState) {
      this.state = PALETTES[newState] ? newState : "idle";
    }

    resize() {
      const parent = this.canvas.parentElement;
      const size = Math.max(96, Math.min(parent ? parent.clientWidth : 170, 220));
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      this.size = size;
      this.canvas.width = Math.round(size * dpr);
      this.canvas.height = Math.round(size * dpr);
      this.canvas.style.width = `${size}px`;
      this.canvas.style.height = `${size}px`;
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    _project(x, y, z, cx, cy, baseR) {
      const fov = 3.2;
      const scale = fov / (fov - z * 0.85);
      return {
        sx: cx + x * baseR * scale,
        sy: cy + y * baseR * scale,
        scale,
        z,
      };
    }

    _rotate3D(x, y, z, rx, ry) {
      // Rotate Y
      const cosY = Math.cos(ry), sinY = Math.sin(ry);
      const x1 = x * cosY - z * sinY;
      const z1 = x * sinY + z * cosY;
      // Rotate X
      const cosX = Math.cos(rx), sinX = Math.sin(rx);
      const y2 = y * cosX - z1 * sinX;
      const z2 = y * sinX + z1 * cosX;
      return [x1, y2, z2];
    }

    _drawRing(ring, cx, cy, baseR, c1, c2) {
      const ctx = this.ctx;
      const steps = 72;
      const spin = this.time * ring.dir * this.cur.ringSpeed;
      const cosT = Math.cos(ring.tiltX), sinT = Math.sin(ring.tiltX);
      const cosZ = Math.cos(ring.tiltZ + spin * 0.25), sinZ = Math.sin(ring.tiltZ + spin * 0.25);

      ctx.beginPath();
      let dotPos = null;
      for (let i = 0; i <= steps; i++) {
        const a = (i / steps) * Math.PI * 2 + spin;
        let x = Math.cos(a) * ring.radius;
        let y = Math.sin(a) * ring.radius;
        let z = 0;

        // Tilt X
        const y1 = y * cosT - z * sinT;
        const z1 = y * sinT + z * cosT;
        // Tilt Z
        const x2 = x * cosZ - y1 * sinZ;
        const y2 = x * sinZ + y1 * cosZ;

        const p = this._project(x2, y2, z1 * 0.65, cx, cy, baseR);
        if (i === 0) ctx.moveTo(p.sx, p.sy);
        else ctx.lineTo(p.sx, p.sy);
        if (i === 0) dotPos = p;
      }

      ctx.strokeStyle = `rgba(${c1[0]}, ${c1[1]}, ${c1[2]}, ${ring.dash ? 0.22 : 0.30})`;
      ctx.lineWidth = ring.dash ? 0.9 : 1.15;
      if (ring.dash) ctx.setLineDash([4, 6]);
      else ctx.setLineDash([]);
      ctx.stroke();
      ctx.setLineDash([]);

      // Nó orbital delicado
      if (dotPos) {
        ctx.beginPath();
        ctx.arc(dotPos.sx, dotPos.sy, 2.3 * dotPos.scale, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${c2[0]}, ${c2[1]}, ${c2[2]}, 0.95)`;
        ctx.shadowColor = `rgba(${c1[0]}, ${c1[1]}, ${c1[2]}, 0.9)`;
        ctx.shadowBlur = 8;
        ctx.fill();
        ctx.shadowBlur = 0;
      }
    }

    _loop(ts) {
      requestAnimationFrame(this._loop);
      if (document.hidden) {
        this.lastTs = ts;
        return;
      }

      const dt = Math.min(0.05, this.lastTs ? (ts - this.lastTs) / 1000 : 0.016);
      this.lastTs = ts;
      this.time += dt;

      // Interpolação suave para o estado alvo
      const target = PALETTES[this.state] || PALETTES.idle;
      const k = Math.min(1, dt * 4.2);
      for (let i = 0; i < 3; i++) {
        this.cur.c1[i] = lerp(this.cur.c1[i], target.c1[i], k);
        this.cur.c2[i] = lerp(this.cur.c2[i], target.c2[i], k);
      }
      this.cur.speed = lerp(this.cur.speed, target.speed, k);
      this.cur.wobble = lerp(this.cur.wobble, target.wobble, k);
      this.cur.pulse = lerp(this.cur.pulse, target.pulse, k);
      this.cur.ringSpeed = lerp(this.cur.ringSpeed, target.ringSpeed, k);
      this.cur.links = lerp(this.cur.links, target.links, k);

      this.rotY += dt * this.cur.speed;
      this.rotX = 0.25 + Math.sin(this.time * 0.55) * 0.16;

      const ctx = this.ctx;
      const S = this.size;
      const cx = S / 2;
      const cy = S / 2;
      const breath = 1 + Math.sin(this.time * 2.4) * this.cur.pulse;
      const baseR = S * 0.275 * breath;

      const c1 = this.cur.c1.map(Math.round);
      const c2 = this.cur.c2.map(Math.round);

      ctx.clearRect(0, 0, S, S);

      // 1. Halo volumétrico externo suave
      const outerGlow = ctx.createRadialGradient(cx, cy, baseR * 0.15, cx, cy, S * 0.5);
      outerGlow.addColorStop(0, `rgba(${c1[0]}, ${c1[1]}, ${c1[2]}, 0.34)`);
      outerGlow.addColorStop(0.55, `rgba(${c2[0]}, ${c2[1]}, ${c2[2]}, 0.12)`);
      outerGlow.addColorStop(1, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = outerGlow;
      ctx.beginPath();
      ctx.arc(cx, cy, S * 0.5, 0, Math.PI * 2);
      ctx.fill();

      // 2. Anéis orbitais 3D
      for (const ring of this.rings) {
        this._drawRing(ring, cx, cy, baseR, c1, c2);
      }

      // 3. Núcleo holográfico translúcido
      const coreGrad = ctx.createRadialGradient(
        cx - baseR * 0.24,
        cy - baseR * 0.24,
        baseR * 0.06,
        cx,
        cy,
        baseR * 0.96
      );
      coreGrad.addColorStop(0, "rgba(255, 255, 255, 0.72)");
      coreGrad.addColorStop(0.28, `rgba(${c1[0]}, ${c1[1]}, ${c1[2]}, 0.42)`);
      coreGrad.addColorStop(0.72, `rgba(${c2[0]}, ${c2[1]}, ${c2[2]}, 0.18)`);
      coreGrad.addColorStop(1, `rgba(${c2[0]}, ${c2[1]}, ${c2[2]}, 0.02)`);
      ctx.fillStyle = coreGrad;
      ctx.beginPath();
      ctx.arc(cx, cy, baseR * 0.96, 0, Math.PI * 2);
      ctx.fill();

      // 4. Projetar partículas da esfera 3D com deformação orgânica suave
      const projected = [];
      for (let i = 0; i < this.points.length; i++) {
        const pt = this.points[i];
        const wave =
          1 +
          Math.sin(this.time * 3.1 + pt.phase + pt.y * 3.0) * this.cur.wobble +
          Math.cos(this.time * 2.1 + pt.x * 2.8) * (this.cur.wobble * 0.5);
        const [rx, ry, rz] = this._rotate3D(pt.x * wave, pt.y * wave, pt.z * wave, this.rotX, this.rotY);
        const p = this._project(rx, ry, rz, cx, cy, baseR);
        p.size = pt.size;
        p.mix = (pt.y + 1) * 0.5;
        projected.push(p);
      }

      // Ordena do fundo para a frente (painter's algorithm)
      projected.sort((a, b) => a.z - b.z);

      // 5. Conexões neurais delicadas entre partículas frontais (intensifica ao pensar/trabalhar)
      if (this.cur.links > 0.04) {
        ctx.lineWidth = 0.65;
        const front = projected.filter((p) => p.z > 0.05);
        const maxDist = baseR * 0.44;
        for (let i = 0; i < front.length; i += 2) {
          const a = front[i];
          for (let j = i + 1; j < Math.min(front.length, i + 14); j++) {
            const b = front[j];
            const d = Math.hypot(a.sx - b.sx, a.sy - b.sy);
            if (d < maxDist) {
              const alpha = (1 - d / maxDist) * this.cur.links;
              ctx.strokeStyle = `rgba(${c1[0]}, ${c1[1]}, ${c1[2]}, ${alpha.toFixed(3)})`;
              ctx.beginPath();
              ctx.moveTo(a.sx, a.sy);
              ctx.lineTo(b.sx, b.sy);
              ctx.stroke();
            }
          }
        }
      }

      // 6. Desenha partículas luminosas
      for (let i = 0; i < projected.length; i++) {
        const p = projected[i];
        const depthAlpha = Math.max(0.14, Math.min(0.98, (p.z + 1.25) / 2.2));
        const r = Math.round(lerp(c1[0], c2[0], p.mix));
        const g = Math.round(lerp(c1[1], c2[1], p.mix));
        const b = Math.round(lerp(c1[2], c2[2], p.mix));
        const rad = Math.max(0.75, p.size * p.scale * (S / 170));

        ctx.beginPath();
        ctx.arc(p.sx, p.sy, rad, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${r}, ${g}, ${b}, ${depthAlpha.toFixed(2)})`;
        ctx.fill();
      }

      // 7. Onda delicada de pulso quando ouvindo/falando
      if (this.state === "listening" || this.state === "speaking" || this.state === "working") {
        const waveT = (this.time * 0.9) % 1;
        const waveR = baseR * (0.95 + waveT * 0.72);
        ctx.beginPath();
        ctx.arc(cx, cy, waveR, 0, Math.PI * 2);
        ctx.strokeStyle = `rgba(${c1[0]}, ${c1[1]}, ${c1[2]}, ${((1 - waveT) * 0.42).toFixed(3)})`;
        ctx.lineWidth = 1.2;
        ctx.stroke();
      }
    }
  }

  window.JarvisOrb3D = JarvisOrb3D;
})();
