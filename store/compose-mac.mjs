// Mac App Store screenshots (2880x1800): the real window as the test run saved it at twice its points
// (Mac/SelfTest.swift: <shot>-frame.png the window and its toolbar, <shot>-page.png the page, <shot>.txt where it sits),
// under a caption in the brand's colours.
//   node compose-mac.mjs <folder with the test run's files> <out folder> [shot,shot]     (captions: mac-captions.txt, "locale|shot|headline|line";
//   each locale gets its own folder; a language without one shows the English set)
import { readFileSync, mkdirSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { homedir } from "node:os";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)(homedir() + "/.founden-tools/node_modules/playwright");
const [from, to, only] = process.argv.slice(2);
mkdirSync(to, { recursive: true });
const png = (name) => `data:image/png;base64,${readFileSync(join(from, name)).toString("base64")}`;
const captions = readFileSync(join(dirname(fileURLToPath(import.meta.url)), "mac-captions.txt"), "utf8").trim().split("\n").map((l) => l.split("|"));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
page.setDefaultTimeout(120_000);
const made = {};
for (const [locale, shot, headline, line] of captions) {
  made[locale] = (made[locale] ?? 0) + 1;
  if (only && !only.split(",").includes(shot)) continue;
  if (!existsSync(join(from, `${shot}.txt`))) { console.log("no", shot); continue; }
  const [w, h, x, y, pw, ph] = readFileSync(join(from, `${shot}.txt`), "utf8").trim().split(/\s+/).map(Number);
  // The window beside its words, as large as the canvas lets it be.
  const k = Math.min(1, 830 / h);
  await page.setContent(`<!doctype html><style>
    html,body{margin:0;width:1440px;height:900px;overflow:hidden}
    body{background:linear-gradient(135deg,#2563EB 0%,#1E40AF 100%);font-family:-apple-system,"SF Pro Display","Helvetica Neue",Arial,sans-serif;color:#fff}
    .cap{position:absolute;left:72px;top:0;width:${1440 - 72 - 48 - w * k - 56}px;height:900px;display:flex;flex-direction:column;justify-content:center}
    h1{font-size:54px;line-height:1.08;margin:0;font-weight:700;letter-spacing:-.6px}
    p{font-size:25px;line-height:1.4;margin:22px 0 0;opacity:.92}
    .win{position:absolute;right:56px;top:${(900 - h * k) / 2}px;width:${w}px;height:${h}px;transform:scale(${k});transform-origin:top right;border-radius:14px;overflow:hidden;background:#F5F7FA;box-shadow:0 30px 80px rgba(0,0,0,.38)}
    .win img{position:absolute;display:block}
  </style><div class="cap"><h1>${headline}</h1><p>${line}</p></div>
  <div class="win"><img src="${png(`${shot}-frame.png`)}" style="left:0;top:0;width:${w}px;height:${h}px">
  <img src="${png(`${shot}-page.png`)}" style="left:${x}px;top:${h - y - ph}px;width:${pw}px;height:${ph}px"></div>`, { waitUntil: "load" });
  mkdirSync(join(to, locale), { recursive: true });
  await page.screenshot({ path: join(to, locale, `${made[locale]}-${shot}.png`) });
  console.log("composed", locale, shot);
}
await browser.close();
