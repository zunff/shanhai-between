import * as THREE from 'three';
import { canvasTexture, makeCanvas, mulberry32, roundedRect } from './utils';

const FONT = '"Microsoft YaHei", "Noto Sans SC", "PingFang SC", sans-serif';
const SERIF = '"KaiTi", "STKaiti", "FangSong", "SimSun", serif';

export function createAsphaltTexture() {
  return canvasTexture(512, 512, (ctx) => {
    const rnd = mulberry32(4217);
    ctx.fillStyle = '#34373c';
    ctx.fillRect(0, 0, 512, 512);
    // subtle tonal patches
    for (let i = 0; i < 26; i++) {
      const g = ctx.createRadialGradient(rnd() * 512, rnd() * 512, 4, rnd() * 512, rnd() * 512, 90 + rnd() * 110);
      const a = 0.05 + rnd() * 0.06;
      g.addColorStop(0, rnd() > 0.5 ? `rgba(70,74,82,${a})` : `rgba(22,24,28,${a})`);
      g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 512, 512);
    }
    // aggregate speckles
    for (let i = 0; i < 12000; i++) {
      const v = Math.floor(36 + rnd() * 62);
      ctx.fillStyle = `rgba(${v},${v + 2},${v + 5},${0.18 + rnd() * 0.28})`;
      const s = rnd() > 0.93 ? 2.4 : 1 + rnd() * 1.2;
      ctx.fillRect(rnd() * 512, rnd() * 512, s, s);
    }
    // darker wheel tracks in both lanes (u across road, 0..1)
    const tracks = [0.235, 0.375, 0.625, 0.765];
    for (const u of tracks) {
      const cx = u * 512;
      const g = ctx.createLinearGradient(cx - 38, 0, cx + 38, 0);
      g.addColorStop(0, 'rgba(12,14,18,0)');
      g.addColorStop(0.35, 'rgba(12,14,18,0.30)');
      g.addColorStop(0.5, 'rgba(10,12,16,0.38)');
      g.addColorStop(0.65, 'rgba(12,14,18,0.30)');
      g.addColorStop(1, 'rgba(12,14,18,0)');
      ctx.fillStyle = g;
      ctx.fillRect(cx - 40, 0, 80, 512);
    }
    // faint sealed cracks
    ctx.strokeStyle = 'rgba(14,15,18,0.35)';
    for (let c = 0; c < 5; c++) {
      ctx.lineWidth = 1.5 + rnd() * 1.5;
      ctx.beginPath();
      let x = rnd() * 512, y = rnd() * 512;
      ctx.moveTo(x, y);
      for (let k = 0; k < 7; k++) {
        x += (rnd() - 0.5) * 46;
        y += 18 + rnd() * 46;
        ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
  }, { wrap: true, repeat: [1, 1] });
}

/** stone block wall texture; used for bridges and quay walls */
export function createStoneTexture(palette: string[] = ['#8a8a80', '#9a9488', '#77786f', '#a5a091', '#6f726b'], mossy = false) {
  return canvasTexture(512, 512, (ctx) => {
    const rnd = mulberry32(mossy ? 9321 : 1837);
    ctx.fillStyle = '#35352f';
    ctx.fillRect(0, 0, 512, 512);
    const rows = 8;
    const rh = 512 / rows;
    for (let r = 0; r < rows; r++) {
      const y = r * rh;
      let x = -rnd() * 70;
      while (x < 512) {
        const w = 52 + rnd() * 62;
        const col = palette[Math.floor(rnd() * palette.length)];
        ctx.fillStyle = col;
        roundedRect(ctx, x + 2, y + 2, w - 4, rh - 4, 4);
        ctx.fill();
        // light upper edge, dark lower edge
        const g = ctx.createLinearGradient(0, y, 0, y + rh);
        g.addColorStop(0, 'rgba(255,255,255,0.14)');
        g.addColorStop(0.25, 'rgba(255,255,255,0.02)');
        g.addColorStop(0.75, 'rgba(0,0,0,0.05)');
        g.addColorStop(1, 'rgba(0,0,0,0.34)');
        ctx.fillStyle = g;
        ctx.fillRect(x + 2, y + 2, w - 4, rh - 4);
        // speckles and staining
        for (let i = 0; i < 36; i++) {
          const v = rnd() > 0.5 ? 255 : 0;
          ctx.fillStyle = `rgba(${v},${v},${v},${0.03 + rnd() * 0.07})`;
          ctx.fillRect(x + 3 + rnd() * (w - 6), y + 3 + rnd() * (rh - 6), 1 + rnd() * 3, 1 + rnd() * 2);
        }
        if (rnd() > 0.78) {
          ctx.strokeStyle = 'rgba(20,22,20,0.25)';
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(x + w * 0.3, y + 5);
          ctx.lineTo(x + w * 0.5, y + rh * 0.5);
          ctx.lineTo(x + w * 0.4, y + rh - 6);
          ctx.stroke();
        }
        x += w;
      }
    }
    if (mossy) {
      for (let i = 0; i < 46; i++) {
        const g = ctx.createRadialGradient(rnd() * 512, rnd() * 512, 1, rnd() * 512, rnd() * 512, 14 + rnd() * 38);
        g.addColorStop(0, `rgba(54,84,42,${0.10 + rnd() * 0.22})`);
        g.addColorStop(1, 'rgba(54,84,42,0)');
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, 512, 512);
      }
      // damp band at bottom
      const damp = ctx.createLinearGradient(0, 380, 0, 512);
      damp.addColorStop(0, 'rgba(28,45,30,0)');
      damp.addColorStop(1, 'rgba(24,40,28,0.48)');
      ctx.fillStyle = damp;
      ctx.fillRect(0, 380, 512, 132);
    }
  }, { wrap: true });
}

export function createCobbleTexture() {
  return canvasTexture(512, 512, (ctx) => {
    const rnd = mulberry32(5551);
    ctx.fillStyle = '#4b4b45';
    ctx.fillRect(0, 0, 512, 512);
    const rows = 16;
    const cols = 11;
    const rh = 512 / rows;
    const cw = 512 / cols;
    for (let r = 0; r < rows; r++) {
      for (let c = -1; c < cols + 1; c++) {
        const x = c * cw + (r % 2 ? cw / 2 : 0);
        const v = 128 + Math.floor((rnd() - 0.5) * 44);
        const warm = Math.floor((rnd() - 0.5) * 20);
        ctx.fillStyle = `rgb(${v + warm},${v + warm - 4},${v - 10})`;
        roundedRect(ctx, x + 2, r * rh + 2, cw - 4, rh - 4, 5);
        ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,0.11)';
        ctx.fillRect(x + 5, r * rh + 3, cw - 12, 2);
        ctx.fillStyle = 'rgba(0,0,0,0.18)';
        ctx.fillRect(x + 4, (r + 1) * rh - 5, cw - 9, 2);
      }
    }
  }, { wrap: true });
}

export function createWoodTexture() {
  return canvasTexture(512, 512, (ctx) => {
    const rnd = mulberry32(8412);
    ctx.fillStyle = '#5e3d25';
    ctx.fillRect(0, 0, 512, 512);
    const planks = 7;
    const ph = 512 / planks;
    for (let p = 0; p < planks; p++) {
      const y = p * ph;
      const base = 74 + Math.floor(rnd() * 26);
      ctx.fillStyle = `rgb(${base + 34},${base - 6},${base - 38})`;
      ctx.fillRect(0, y + 2, 512, ph - 4);
      for (let i = 0; i < 42; i++) {
        const gy = y + 4 + rnd() * (ph - 8);
        ctx.strokeStyle = rnd() > 0.5 ? `rgba(40,22,10,${0.10 + rnd() * 0.22})` : `rgba(220,170,110,${0.05 + rnd() * 0.10})`;
        ctx.lineWidth = 0.6 + rnd() * 1.4;
        ctx.beginPath();
        ctx.moveTo(0, gy);
        ctx.bezierCurveTo(170, gy + (rnd() - 0.5) * 8, 330, gy + (rnd() - 0.5) * 8, 512, gy + (rnd() - 0.5) * 5);
        ctx.stroke();
      }
      // plank seams + nails
      ctx.fillStyle = 'rgba(15,8,4,0.6)';
      ctx.fillRect(0, y, 512, 3);
      ctx.fillRect(0, y + ph - 2, 512, 2);
      for (const nx of [38, 474]) {
        for (const ny of [y + 12, y + ph - 12]) {
          ctx.fillStyle = 'rgba(20,16,12,0.75)';
          ctx.beginPath();
          ctx.arc(nx + rnd() * 6, ny, 2.4, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      // butt joints
      const jx = 90 + rnd() * 330;
      ctx.fillStyle = 'rgba(15,8,4,0.55)';
      ctx.fillRect(jx, y + 2, 2.5, ph - 4);
    }
  }, { wrap: true });
}

export function createCorrugatedTexture(color = '#27465c', dark = false) {
  return canvasTexture(256, 256, (ctx) => {
    const rnd = mulberry32(dark ? 332 : 221);
    ctx.fillStyle = color;
    ctx.fillRect(0, 0, 256, 256);
    for (let x = 0; x < 256; x += 16) {
      const g = ctx.createLinearGradient(x, 0, x + 16, 0);
      g.addColorStop(0, 'rgba(0,0,0,0.26)');
      g.addColorStop(0.35, 'rgba(255,255,255,0.16)');
      g.addColorStop(0.6, 'rgba(255,255,255,0.02)');
      g.addColorStop(1, 'rgba(0,0,0,0.22)');
      ctx.fillStyle = g;
      ctx.fillRect(x, 0, 16, 256);
    }
    // weathering streaks
    for (let i = 0; i < 30; i++) {
      ctx.fillStyle = `rgba(${rnd() > 0.5 ? '10,14,16' : '235,220,190'},${0.02 + rnd() * 0.05})`;
      ctx.fillRect(rnd() * 256, rnd() * 256, 3 + rnd() * 9, 30 + rnd() * 120);
    }
  }, { wrap: true });
}

export function createWhiteWallTexture() {
  return canvasTexture(256, 256, (ctx) => {
    const rnd = mulberry32(1881);
    ctx.fillStyle = '#f0ebe0';
    ctx.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 44; i++) {
      const x = rnd() * 256, y = rnd() * 256, r = 12 + rnd() * 40;
      const g = ctx.createRadialGradient(x, y, 1, x, y, r);
      const c = rnd() > 0.5 ? '120,120,105' : '255,250,238';
      g.addColorStop(0, `rgba(${c},${0.04 + rnd() * 0.07})`);
      g.addColorStop(1, `rgba(${c},0)`);
      ctx.fillStyle = g;
      ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
    // damp stains toward the bottom
    const g = ctx.createLinearGradient(0, 160, 0, 256);
    g.addColorStop(0, 'rgba(92,96,84,0)');
    g.addColorStop(1, 'rgba(92,96,84,0.22)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 160, 256, 96);
  }, { wrap: true });
}

export function createGlowTexture(inner = 'rgba(255,255,255,1)', mid = 'rgba(255,255,255,0.32)', size = 128) {
  return canvasTexture(size, size, (ctx) => {
    const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    g.addColorStop(0, inner);
    g.addColorStop(0.35, mid);
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, size, size);
  });
}

export function createFoamTexture() {
  return canvasTexture(256, 256, (ctx) => {
    const rnd = mulberry32(9941);
    ctx.clearRect(0, 0, 256, 256);
    for (let i = 0; i < 140; i++) {
      const a = rnd() * Math.PI * 2;
      const rr = rnd() * 95;
      const x = 128 + Math.cos(a) * rr, y = 128 + Math.sin(a) * rr;
      const r = 4 + rnd() * 20;
      const g = ctx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, `rgba(255,255,255,${0.12 + rnd() * 0.3})`);
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g;
      ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
  });
}

export function createFlagTexture(text = '漕', bg = '#b8322a', fg = '#f5e7c8') {
  return canvasTexture(256, 256, (ctx) => {
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 256, 256);
    ctx.strokeStyle = fg;
    ctx.lineWidth = 6;
    ctx.strokeRect(14, 14, 228, 228);
    ctx.fillStyle = fg;
    ctx.font = `700 150px ${SERIF}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, 128, 130);
  });
}

export function createLiveryTexture() {
  return canvasTexture(2048, 400, (ctx) => {
    // warm white body
    const bg = ctx.createLinearGradient(0, 0, 0, 400);
    bg.addColorStop(0, '#f4f0e7');
    bg.addColorStop(1, '#e6e0d3');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 2048, 400);
    // base stripe & orange accent
    ctx.fillStyle = '#16405f';
    ctx.fillRect(0, 300, 2048, 100);
    ctx.fillStyle = '#e8682a';
    ctx.fillRect(0, 284, 2048, 16);
    // orange chevron mark
    ctx.save();
    ctx.translate(120, 130);
    ctx.fillStyle = '#e8682a';
    ctx.beginPath();
    ctx.moveTo(0, 70);
    ctx.lineTo(76, -74);
    ctx.lineTo(150, 70);
    ctx.lineTo(100, 70);
    ctx.lineTo(76, 18);
    ctx.lineTo(50, 70);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#16405f';
    ctx.beginPath();
    ctx.moveTo(100, 76);
    ctx.lineTo(172, -62);
    ctx.lineTo(240, 76);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
    // brand
    ctx.fillStyle = '#13344e';
    ctx.font = `900 164px "Arial Black", ${FONT}`;
    ctx.textBaseline = 'alphabetic';
    ctx.fillText('SHANHAI', 400, 188);
    ctx.fillStyle = '#e8682a';
    ctx.font = `900 112px ${FONT}`;
    ctx.fillText('山海物流', 1370, 170);
    ctx.fillStyle = '#44586a';
    ctx.font = `600 38px ${FONT}`;
    ctx.fillText('准 时 抵 达   ·   O N   T I M E', 408, 250);
    // stripe text
    ctx.fillStyle = '#f2eadc';
    ctx.font = `700 40px ${FONT}`;
    ctx.fillText('海港冷链干线  ·  COLD CHAIN  ·  云岭专线', 70, 358);
    ctx.textAlign = 'right';
    ctx.fillStyle = '#f2b48a';
    ctx.font = `700 34px ${FONT}`;
    ctx.fillText('SH-0427  ·  12.4 t  ·  −18°C', 1980, 357);
  });
}

function drawTracked(ctx: CanvasRenderingContext2D, text: string, x: number, y: number, spacing: number) {
  let cx = x;
  for (const ch of text) {
    ctx.fillText(ch, cx, y);
    cx += ctx.measureText(ch).width + spacing;
  }
}

export function createWarehouseSign(title: string, sub: string, footnote = '') {
  return canvasTexture(1280, 300, (ctx) => {
    const bg = ctx.createLinearGradient(0, 0, 1280, 0);
    bg.addColorStop(0, '#0e2c42');
    bg.addColorStop(1, '#143d58');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1280, 300);
    ctx.fillStyle = '#e8682a';
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(26, 0);
    ctx.lineTo(46, 300);
    ctx.lineTo(0, 300);
    ctx.closePath();
    ctx.fill();
    // chevron
    ctx.strokeStyle = '#e8682a';
    ctx.lineWidth = 16;
    ctx.lineJoin = 'miter';
    ctx.beginPath();
    ctx.moveTo(92, 210);
    ctx.lineTo(152, 88);
    ctx.lineTo(212, 210);
    ctx.stroke();
    ctx.fillStyle = '#f7f3ea';
    ctx.font = `900 128px ${FONT}`;
    ctx.textBaseline = 'middle';
    ctx.fillText(title, 262, 132);
    ctx.fillStyle = '#9cc5db';
    ctx.font = `600 39px ${FONT}`;
    drawTracked(ctx, sub, 268, 228, 3.2);
    if (footnote) {
      ctx.textAlign = 'right';
      ctx.fillStyle = '#f3b28c';
      ctx.font = `700 42px ${FONT}`;
      ctx.fillText(footnote, 1232, 248);
    }
  }, { anisotropy: 16 });
}

export function createBillboardTexture() {
  return canvasTexture(1024, 512, (ctx) => {
    const bg = ctx.createLinearGradient(0, 0, 0, 512);
    bg.addColorStop(0, '#0c2136');
    bg.addColorStop(1, '#143d58');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1024, 512);
    // sun disc
    ctx.fillStyle = '#e8682a';
    ctx.beginPath();
    ctx.arc(820, 170, 110, 0, Math.PI * 2);
    ctx.fill();
    // mountains
    ctx.fillStyle = '#205b75';
    ctx.beginPath();
    ctx.moveTo(600, 360);
    ctx.lineTo(730, 220);
    ctx.lineTo(805, 300);
    ctx.lineTo(880, 190);
    ctx.lineTo(1024, 360);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#2e7d92';
    ctx.beginPath();
    ctx.moveTo(700, 375);
    ctx.lineTo(850, 270);
    ctx.lineTo(910, 320);
    ctx.lineTo(970, 255);
    ctx.lineTo(1024, 375);
    ctx.closePath();
    ctx.fill();
    // waves
    ctx.strokeStyle = '#e6f1f4';
    ctx.lineWidth = 7;
    for (let i = 0; i < 3; i++) {
      ctx.beginPath();
      for (let x = 600; x <= 1024; x += 6) {
        const y = 408 + i * 26 + Math.sin((x + i * 30) * 0.038) * 10;
        if (x === 600) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    ctx.fillStyle = '#f3eadc';
    ctx.font = `900 118px ${FONT}`;
    ctx.textBaseline = 'alphabetic';
    ctx.fillText('山海速运', 66, 196);
    ctx.fillStyle = '#e8682a';
    ctx.fillRect(70, 234, 92, 10);
    ctx.fillStyle = '#f7f3ea';
    ctx.font = `700 62px ${FONT}`;
    ctx.fillText('每一公里，都算数。', 68, 340);
    ctx.fillStyle = '#a9c9d8';
    ctx.font = `600 31px ${FONT}`;
    drawTracked(ctx, 'SHANHAI EXPRESS  ·  ON TIME, EVERY MILE', 70, 420, 2.4);
    ctx.fillStyle = '#e8682a';
    ctx.fillRect(0, 478, 1024, 34);
  });
}

export function createSpeedSign(number = '80') {
  return canvasTexture(256, 256, (ctx) => {
    ctx.clearRect(0, 0, 256, 256);
    ctx.fillStyle = '#f7f5ee';
    ctx.beginPath();
    ctx.arc(128, 128, 122, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#c7342b';
    ctx.lineWidth = 24;
    ctx.beginPath();
    ctx.arc(128, 128, 106, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = '#17191d';
    ctx.font = '900 118px "Arial Black", Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(number, 128, 137);
  });
}

export function createDirectionSign(lines: { text: string; size: number; align?: 'left' | 'center' }[], opts: { w?: number; h?: number; bg?: string; fg?: string; border?: string; arrow?: string } = {}) {
  const w = opts.w ?? 640, h = opts.h ?? 360;
  return canvasTexture(w, h, (ctx) => {
    ctx.fillStyle = opts.bg ?? '#0d6a4a';
    roundedRect(ctx, 0, 0, w, h, 26);
    ctx.fill();
    ctx.strokeStyle = opts.border ?? '#f2f3ec';
    ctx.lineWidth = 10;
    roundedRect(ctx, 14, 14, w - 28, h - 28, 18);
    ctx.stroke();
    ctx.fillStyle = opts.fg ?? '#f7f7ee';
    ctx.textBaseline = 'middle';
    let y = 46;
    for (const l of lines) {
      ctx.font = `${l.size >= 80 ? 900 : 700} ${l.size}px ${FONT}`;
      ctx.textAlign = l.align ?? 'left';
      ctx.fillText(l.text, l.align === 'center' ? w / 2 : 46, y + l.size * 0.58);
      y += l.size + 22;
    }
    if (opts.arrow) {
      ctx.font = `900 170px Arial, sans-serif`;
      ctx.textAlign = 'right';
      ctx.fillText(opts.arrow, w - 48, h / 2 + 12);
    }
  }, { anisotropy: 16 });
}

export function createPlateTexture(text: string, sub = '', bg = '#f2c230', fg = '#15171a') {
  return canvasTexture(512, 160, (ctx) => {
    ctx.fillStyle = bg;
    roundedRect(ctx, 0, 0, 512, 160, 16);
    ctx.fill();
    ctx.strokeStyle = fg;
    ctx.lineWidth = 8;
    roundedRect(ctx, 9, 9, 494, 142, 10);
    ctx.stroke();
    ctx.fillStyle = fg;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = `900 ${sub ? 74 : 92}px ${FONT}`;
    ctx.fillText(text, 256, sub ? 66 : 84);
    if (sub) {
      ctx.font = `700 34px ${FONT}`;
      ctx.fillText(sub, 256, 124);
    }
  });
}

export function createDecalTextTexture(text: string, color = '#16405f', bg = 'transparent') {
  return canvasTexture(512, 128, (ctx) => {
    if (bg !== 'transparent') {
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, 512, 128);
    } else ctx.clearRect(0, 0, 512, 128);
    ctx.fillStyle = color;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = `900 76px ${FONT}`;
    ctx.fillText(text, 256, 66);
  });
}

/** screenshot-safe compass strip canvas helper lives in HUD, this file only world textures. */
export function makeBannerTexture(text: string, bg = '#a62c26', fg = '#f7e6c2') {
  return canvasTexture(256, 128, (ctx) => {
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 256, 128);
    ctx.strokeStyle = fg;
    ctx.lineWidth = 5;
    ctx.strokeRect(8, 8, 240, 112);
    ctx.fillStyle = fg;
    ctx.font = `700 66px ${SERIF}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, 128, 68);
  });
}

export { FONT, SERIF, makeCanvas, canvasTexture };
