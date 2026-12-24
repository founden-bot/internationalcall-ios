// Wordless artwork for the App Store In-App Events of Lunar New Year 2027, Ramadan / Eid al-Fitr 2027 and the live call
// translator (event_translator.py).
// Apple lays the event's name and short description over the image, so the art carries no type, no app icon and no
// prices: a calling card with the handset (the app's own mark of a call home) under the festival's sky, lanterns for
// Lunar New Year, a crescent and lanterns for Eid. The brand blues of site-config.ts carry it; gold is the festive
// light. Keep the handset and motifs in the upper two thirds, clear of Apple's lower overlay.
//
// Run: node ios/store/event-art.mjs <out-dir>  -> lunar-card.png (1920x1080), lunar-details.png (1080x1920),
//      eid-card.png, eid-details.png, translate-card.png, translate-details.png.
import { homedir } from "node:os";
import { createRequire } from "node:module";
import { join } from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require(homedir() + "/.founden-tools/node_modules/playwright");
const blue = "#2563EB", navy = "#1E40AF", night = "#0B1B4D", gold = "#FFC057", paleGold = "#FFE7A6";

const handset = (ink) => `<path d="M4.6 2.4 Q5.8 1.7 6.7 2.9 L9.5 7.3 Q10.1 8.3 9.3 9.1 L7.8 10.7 Q9.5 14.3 13.3 16.2 L14.9 14.7 Q15.7 13.9 16.7 14.5 L21.1 17.3 Q22.3 18.2 21.6 19.4 L20.1 21.4 Q19.3 22.4 17.4 22 C9.8 20.5 3.5 14.2 2 6.6 Q1.6 4.7 2.6 3.9Z" fill="${ink}"/>
  <path d="M13.5 3 A9.4 9.4 0 0 1 21 10.5 M13 7.8 A4.4 4.4 0 0 1 16.2 11" fill="none" stroke="${ink}" stroke-width="2.35" stroke-linecap="round"/>`;

/** A round paper lantern hanging from a string at (x, top), body centred at y. */
function lantern(x, top, y, r, glow = gold) {
  return `<g>
    <line x1="${x}" y1="${top}" x2="${x}" y2="${y - r * 0.95}" stroke="${paleGold}" stroke-opacity=".7" stroke-width="${Math.max(2, r * 0.05)}"/>
    <circle cx="${x}" cy="${y}" r="${r * 1.9}" fill="${glow}" opacity=".16" filter="url(#blur)"/>
    <rect x="${x - r * 0.32}" y="${y - r * 1.08}" width="${r * 0.64}" height="${r * 0.2}" rx="${r * 0.06}" fill="${navy}"/>
    <ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r * 0.9}" fill="url(#lantern)"/>
    <path d="M${x} ${y - r * 0.9} Q${x - r * 0.55} ${y} ${x} ${y + r * 0.9} M${x} ${y - r * 0.9} Q${x + r * 0.55} ${y} ${x} ${y + r * 0.9}" fill="none" stroke="${night}" stroke-opacity=".22" stroke-width="${r * 0.05}"/>
    <rect x="${x - r * 0.32}" y="${y + r * 0.86}" width="${r * 0.64}" height="${r * 0.18}" rx="${r * 0.06}" fill="${navy}"/>
    <line x1="${x}" y1="${y + r * 1.04}" x2="${x}" y2="${y + r * 1.5}" stroke="${gold}" stroke-width="${r * 0.08}" stroke-linecap="round"/>
  </g>`;
}

/** A hanging Ramadan lantern (fanous): a faceted body with a domed cap. */
function fanous(x, top, y, s) {
  return `<g>
    <line x1="${x}" y1="${top}" x2="${x}" y2="${y - s * 1.25}" stroke="${paleGold}" stroke-opacity=".7" stroke-width="${Math.max(2, s * 0.05)}"/>
    <circle cx="${x}" cy="${y}" r="${s * 1.9}" fill="${gold}" opacity=".16" filter="url(#blur)"/>
    <path d="M${x - s * 0.42} ${y - s * 0.78} Q${x} ${y - s * 1.45} ${x + s * 0.42} ${y - s * 0.78}Z" fill="${gold}"/>
    <path d="M${x - s * 0.55} ${y - s * 0.78} H${x + s * 0.55} L${x + s * 0.7} ${y + s * 0.45} L${x} ${y + s * 0.95} L${x - s * 0.7} ${y + s * 0.45}Z" fill="url(#lantern)"/>
    <path d="M${x} ${y - s * 0.78} V${y + s * 0.95} M${x - s * 0.62} ${y - s * 0.1} H${x + s * 0.62}" stroke="${night}" stroke-opacity=".22" stroke-width="${s * 0.05}"/>
  </g>`;
}

function stars(w, h, n, seed) {
  let v = seed;
  const rnd = () => ((v = (v * 9301 + 49297) % 233280) / 233280);
  return Array.from({ length: n }, () => {
    const x = rnd() * w, y = rnd() * h * 0.62, r = 1.2 + rnd() * 2.6;
    return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(1)}" fill="#FFFFFF" opacity="${(0.35 + rnd() * 0.5).toFixed(2)}"/>`;
  }).join("");
}

/** The calling card with the handset, centred at (cx, cy), card width cw. */
function callCard(cx, cy, cw) {
  const ch = cw * 0.66, x = cx - cw / 2, y = cy - ch / 2, k = cw / 736;
  return `<g>
    <rect x="${x}" y="${y + 18 * k}" width="${cw}" height="${ch}" rx="${96 * k}" fill="#020A2A" fill-opacity=".35" filter="url(#shadow)"/>
    <rect x="${x}" y="${y}" width="${cw}" height="${ch}" rx="${96 * k}" fill="url(#face)" stroke="#FFFFFF" stroke-opacity=".45" stroke-width="${5 * k}"/>
    <path d="M${x + 3 * k} ${y + 239 * k} V${y + 96 * k} Q${x + 3 * k} ${y + 3 * k} ${x + 96 * k} ${y + 3 * k} H${x + cw - 96 * k} Q${x + cw - 16 * k} ${y + 3 * k} ${x + cw - 5 * k} ${y + 82 * k} Q${x + 441 * k} ${y + 29 * k} ${x + 3 * k} ${y + 239 * k}Z" fill="#FFF" opacity=".14"/>
    <g transform="translate(${cx - 198 * k} ${cy - 198 * k}) scale(${16.5 * k})">${handset("#FFFFFF")}</g>
  </g>`;
}

function defs() {
  return `<defs>
    <linearGradient id="sky" x1="0" y1="0" x2=".35" y2="1"><stop stop-color="${night}"/><stop offset=".55" stop-color="${navy}"/><stop offset="1" stop-color="${blue}"/></linearGradient>
    <linearGradient id="face" x2=".6" y2="1"><stop stop-color="${blue}"/><stop offset="1" stop-color="${navy}"/></linearGradient>
    <radialGradient id="lantern" cx=".4" cy=".35" r=".75"><stop stop-color="${paleGold}"/><stop offset=".6" stop-color="${gold}"/><stop offset="1" stop-color="#E89A2C"/></radialGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
    <filter id="shadow" x="-25%" y="-35%" width="150%" height="170%"><feGaussianBlur stdDeviation="22"/></filter>
  </defs>`;
}

function lunar(w, h) {
  const wide = w > h;
  const r = wide ? 70 : 78;
  const hangs = wide
    ? [[220, 0, 300, r], [420, 0, 210, r * 0.8], [1500, 0, 230, r * 0.85], [1710, 0, 330, r]]
    : [[170, 0, 330, r], [360, 0, 230, r * 0.75], [720, 0, 250, r * 0.8], [910, 0, 360, r]];
  const card = wide ? callCard(w / 2, h * 0.44, 640) : callCard(w / 2, h * 0.4, 700);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${defs()}
    <rect width="${w}" height="${h}" fill="url(#sky)"/>
    ${stars(w, h, wide ? 70 : 60, 7)}
    ${hangs.map(([x, t, y, rr]) => lantern(x, t, y, rr)).join("")}
    ${card}
  </svg>`;
}

function eid(w, h) {
  const wide = w > h;
  const moon = wide ? { x: 1540, y: 250, r: 120 } : { x: 790, y: 300, r: 130 };
  const hangs = wide ? [[300, 0, 300, 70], [470, 0, 210, 52]] : [[200, 0, 330, 74], [380, 0, 230, 54]];
  const card = wide ? callCard(w / 2, h * 0.47, 620) : callCard(w / 2, h * 0.47, 700);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${defs()}
    <rect width="${w}" height="${h}" fill="url(#sky)"/>
    ${stars(w, h, wide ? 80 : 70, 11)}
    <circle cx="${moon.x}" cy="${moon.y}" r="${moon.r * 1.8}" fill="${gold}" opacity=".14" filter="url(#blur)"/>
    <mask id="crescent"><rect width="${w}" height="${h}" fill="#000"/><circle cx="${moon.x}" cy="${moon.y}" r="${moon.r}" fill="#fff"/><circle cx="${moon.x + moon.r * 0.45}" cy="${moon.y - moon.r * 0.18}" r="${moon.r * 0.86}" fill="#000"/></mask>
    <rect width="${w}" height="${h}" fill="${paleGold}" mask="url(#crescent)"/>
    ${hangs.map(([x, t, y, s]) => fanous(x, t, y, s)).join("")}
    ${card}
  </svg>`;
}

/** Live call translation: the calling card, and what each side says turning into the other's script. */
function translate(w, h) {
  const wide = w > h, cw = wide ? 560 : 640, cx = w / 2, cy = wide ? h * 0.46 : h * 0.42;
  const bubble = (x, y, bw, bh, fill, ink, glyph, tail) => `<g>
    <path d="${tail === "left" ? `M${x + 60} ${y + bh - 8} L${x + 30} ${y + bh + 66} L${x + 150} ${y + bh - 8}Z` : `M${x + bw - 60} ${y + bh - 8} L${x + bw - 30} ${y + bh + 66} L${x + bw - 150} ${y + bh - 8}Z`}" fill="${fill}"/>
    <rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="74" fill="${fill}"/>
    <text x="${x + bw / 2}" y="${y + bh / 2}" dominant-baseline="central" text-anchor="middle" font-family="Helvetica Neue,Hiragino Sans,Geeza Pro,sans-serif" font-weight="700" font-size="${bh * 0.62}" fill="${ink}">${glyph}</text></g>`;
  const bw = wide ? 330 : 340, bh = wide ? 250 : 260;
  const left = wide ? [150, 190] : [90, 210], right = wide ? [w - 150 - bw, 330] : [w - 90 - bw, 1080];
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${defs()}
    <rect width="${w}" height="${h}" fill="url(#sky)"/>
    <radialGradient id="glow"><stop stop-color="#7FAAFF" stop-opacity=".55"/><stop offset="1" stop-color="#5B93FF" stop-opacity="0"/></radialGradient><circle cx="${cx}" cy="${cy}" r="${cw * 1.35}" fill="url(#glow)"/>
    ${callCard(cx, cy, cw)}
    ${bubble(...left, bw, bh, "#FFFFFF", navy, "A", "left")}
    ${bubble(...right, bw, bh, gold, night, "文", "right")}
  </svg>`;
}

const out = process.argv[2];
if (!out) throw new Error("Pass the output directory.");
const jobs = [
  ["lunar-card.png", 1920, 1080, lunar],
  ["lunar-details.png", 1080, 1920, lunar],
  ["eid-card.png", 1920, 1080, eid],
  ["eid-details.png", 1080, 1920, eid],
  ["translate-card.png", 1920, 1080, translate],
  ["translate-details.png", 1080, 1920, translate],
];
const browser = await chromium.launch();
try {
  for (const [file, w, h, art] of jobs) {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    await page.setContent(`<!doctype html><body style="margin:0">${art(w, h)}</body>`);
    await page.screenshot({ path: join(out, file), type: "png" });
    await page.close();
  }
} finally {
  await browser.close();
}
