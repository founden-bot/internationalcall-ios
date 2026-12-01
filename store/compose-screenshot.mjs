// App Store screenshots with a headline: each real Simulator screenshot (1290x2796 or 1320x2868) scaled into a
// 1290x2796 canvas under a caption in the brand's colours. Usage: node compose.mjs <in.png> <out.png> "<headline>" "<line>"
import { chromium } from "/Users/yuma/.founden-tools/node_modules/playwright/index.mjs";
import { readFileSync } from "node:fs";
const [input, out, headline, line] = process.argv.slice(2);
const img = readFileSync(input).toString("base64");
const html = `<!doctype html><html><head><style>
  html,body{margin:0;width:1290px;height:2796px;overflow:hidden}
  body{background:linear-gradient(180deg,#2563EB 0%,#1E40AF 100%);font-family:-apple-system,"SF Pro Display","Helvetica Neue",Helvetica,Arial,sans-serif;color:#fff}
  .cap{position:absolute;top:150px;left:90px;right:90px;text-align:center}
  h1{font-size:104px;line-height:1.06;margin:0;font-weight:800;letter-spacing:-1.5px}
  p{font-size:52px;line-height:1.3;margin:36px 0 0;opacity:.9;font-weight:500}
  .phone{position:absolute;left:145px;top:640px;width:1000px;border-radius:86px;overflow:hidden;
    box-shadow:0 40px 120px rgba(0,0,0,.35);border:14px solid #0B1220;background:#0B1220}
  .phone img{display:block;width:100%}
</style></head><body>
  <div class="cap"><h1>${headline}</h1><p>${line}</p></div>
  <div class="phone"><img src="data:image/png;base64,${img}"></div>
</body></html>`;
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1290, height: 2796 } });
await p.setContent(html, { waitUntil: "load" });
await p.screenshot({ path: out, type: "png" });
await b.close();
console.log("composed", out);
