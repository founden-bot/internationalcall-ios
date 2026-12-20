// Original, language-neutral calling cards for the four consumable packs.
// App Store Connect adds the title and price. Keep the artwork free of type,
// the app icon and monetary amounts, including at the smallest display size.
// Run with no arguments to render the full set, or pass <tier> <level> <out.png>.
import { homedir } from "node:os";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require(homedir() + "/.founden-tools/node_modules/playwright");
const blue = "#2563EB", indigo = "#1E40AF"; // site-config.ts brand colors
const packs = [
  { tier: "Starter", file: "credit_5.png", sky: "#F4FAFF", base: "#94CAFF", face: [blue, indigo], ink: "#FFFFFF" },
  { tier: "Standard", file: "credit_10.png", sky: "#6BD5FF", base: blue, face: ["#FFFFFF", "#DEEEFF"], ink: indigo },
  { tier: "Plus", file: "credit_20.png", sky: blue, base: "#152D87", face: ["#97F8FF", "#40CEFA"], ink: "#112C81" },
  { tier: "Max", file: "credit_50.png", sky: indigo, base: "#071542", face: ["#FFF4C0", "#FFC057"], ink: "#122565" },
];

function artwork({ sky, base, face, ink }, level) {
  // A fan of one, two, three or four phone cards. The handset sits clear of
  // Apple's lower-left overlay. Large shapes carry the tier without words.
  const cards = Array.from({ length: level }, (_, index) => {
    const back = level - 1 - index;
    const fill = ["url(#face)", "#4598FF", "#91DAFF", "#FFFFFF"][back];
    const y = (level - 1) * 29 - back * 62;
    const rotation = -12 + 12 * back;
    return `<g transform="translate(0 ${y}) rotate(${rotation} 512 512)">
      <rect x="144" y="249" width="736" height="526" rx="96" fill="#061750" fill-opacity=".26" filter="url(#shadow)"/>
      <rect x="144" y="234" width="736" height="526" rx="96" fill="${fill}" stroke="#FFFFFF" stroke-opacity=".4" stroke-width="5"/>
      ${back ? "" : `<path d="M147 473 V330 Q147 237 240 237 H784 Q864 237 875 316 Q585 263 147 473Z" fill="#FFF" opacity=".12"/>
      <g transform="translate(314 301) scale(16.5)" fill="${ink}">
        <path d="M4.6 2.4 Q5.8 1.7 6.7 2.9 L9.5 7.3 Q10.1 8.3 9.3 9.1 L7.8 10.7 Q9.5 14.3 13.3 16.2 L14.9 14.7 Q15.7 13.9 16.7 14.5 L21.1 17.3 Q22.3 18.2 21.6 19.4 L20.1 21.4 Q19.3 22.4 17.4 22 C9.8 20.5 3.5 14.2 2 6.6 Q1.6 4.7 2.6 3.9Z"/>
        <path d="M13.5 3 A9.4 9.4 0 0 1 21 10.5 M13 7.8 A4.4 4.4 0 0 1 16.2 11" fill="none" stroke="${ink}" stroke-width="2.35" stroke-linecap="round"/>
      </g>`}
    </g>`;
  }).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
    <defs>
      <linearGradient id="sky" x2=".45" y2="1"><stop stop-color="${sky}"/><stop offset="1" stop-color="${base}"/></linearGradient>
      <linearGradient id="face" x2=".6" y2="1"><stop stop-color="${face[0]}"/><stop offset="1" stop-color="${face[1]}"/></linearGradient>
      <filter id="shadow" x="-25%" y="-35%" width="150%" height="170%"><feGaussianBlur stdDeviation="20"/></filter>
    </defs>
    <rect width="1024" height="1024" fill="url(#sky)"/>
    ${cards}
  </svg>`;
}

const [tier, level, target] = process.argv.slice(2);
if (process.argv.length > 2 && (!target || packs[Number(level) - 1]?.tier !== tier)) {
  throw new Error("Specify a matching tier and level plus output file, or omit all arguments.");
}
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1024, height: 1024 } });
  for (const [index, pack] of packs.entries()) {
    if (tier && tier !== pack.tier) continue;
    const out = target || fileURLToPath(new URL("promo/" + pack.file, import.meta.url));
    await page.setContent(`<!doctype html><body style="margin:0">${artwork(pack, index + 1)}</body>`);
    await page.screenshot({ path: out, type: "png" });
  }
} finally {
  await browser.close();
}
