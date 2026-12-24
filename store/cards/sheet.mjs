// A look at a set as the search results show it. node sheet.mjs <folder-with-locales> <out.jpg> <width-of-one> [locale ...]
import { chromium } from "/Users/yuma/.founden-tools/node_modules/playwright/index.mjs";
import { readdirSync, readFileSync } from "node:fs";
const [dir, out, w, ...only] = process.argv.slice(2);
const locs = only.length ? only : readdirSync(dir).sort();
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 5 * (+w + 8) + 70, height: 800 }, deviceScaleFactor: +w < 200 ? 2 : 1 });
await p.setContent(`<body style="margin:8px;font:12px sans-serif;background:#fff">${locs.map((l) => `<div style="display:flex;gap:8px;margin-bottom:10px"><span style="width:50px">${l}</span>${readdirSync(`${dir}/${l}`).sort().map((f) => `<img src="data:image/png;base64,${readFileSync(`${dir}/${l}/${f}`).toString("base64")}" style="width:${w}px;border-radius:9px">`).join("")}</div>`).join("")}</body>`, { waitUntil: "load" });
await p.screenshot({ path: out, type: "jpeg", quality: 82, fullPage: true });
await b.close();
