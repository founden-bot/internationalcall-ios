// The store pictures: one readable claim each, over the app's own screen drawn at the size a shop window needs.
//
//   node compose.mjs iphone <out-folder> [locale ...]   1290x2796 PNG, one folder per App Store language
//   node compose.mjs ipad   <out-folder> [locale ...]   2064x2752 PNG, the 13-inch iPad's size
//   node compose.mjs play   <out-folder> [locale ...]   1080x1920 PNG
//   node compose.mjs tablet <out-folder> [locale ...]   1620x2880 PNG, for Google Play's 7 and 10 inch tablets
//
// Words of the pictures: captions.json. Words inside the app: app-words.json, copied from the app's own copy files, so a
// language the app does not speak shows the English app, which is what its people get. The screens follow
// components/Dialer.tsx, TranslateCall.tsx and HoldWait.tsx; the numbers are ones kept for fiction (US 555-01xx, UK 020
// 7946 0xxx, France 01 99 00) except the IRS line, which is public; the prices are the live ones of 23 Dec 2026.
import { chromium } from "/Users/yuma/.founden-tools/node_modules/playwright/index.mjs";
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const og = join(here, "../../../apps/app/assets/og");
const [store, out, ...only] = process.argv.slice(2);
const CAPS = JSON.parse(readFileSync(join(here, "captions.json"), "utf8"));
const APP = JSON.parse(readFileSync(join(here, "app-words.json"), "utf8"));
const font = (f) => `url(data:font/ttf;base64,${readFileSync(join(og, "fonts", f)).toString("base64")})`;
const flag = (iso) => `data:image/svg+xml;base64,${readFileSync(join(og, "flags", `${iso}.svg`)).toString("base64")}`;
const mark = `data:image/svg+xml;base64,${readFileSync(join(here, "../../../apps/app/public/brand/icon.svg")).toString("base64")}`;
const PLAY = store === "play", TAB = store === "tablet", PAD = TAB || store === "ipad"; // both are the same drawing, the Android one narrower and without tabs
const W = PAD ? 2064 : 1290, H = TAB ? 3669.33 : PAD ? 2752 : PLAY ? 2293.34 : 2796;

const NUM = { US: "+1 212 555 0142", GB: "+44 20 7946 0142", FR: "+33 1 99 00 14 20" };
const RATE = { US: 0.0295, GB: 0.0324, FR: 0.0372 };
const OTHER = { US: ["Hello, do you have a room for tonight?", "Yes. For how many people?"], FR: ["Bonjour, avez-vous une chambre pour ce soir ?", "Oui. Pour combien de personnes ?"] };

// lucide icons, as the app draws them
const I = {
  mic: '<path d="M12 19v3"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><rect x="9" y="2" width="6" height="13" rx="3"/>',
  off: '<path d="M10.1 13.9a14 14 0 0 0 3.732 2.668 1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2 18 18 0 0 1-12.728-5.272"/><path d="M22 2 2 22"/><path d="M4.76 13.582A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 .244.473"/>',
  grid: '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/><path d="M9 3v18"/><path d="M15 3v18"/>',
  lang: '<path d="m5 8 6 6"/><path d="m4 14 6-6 2-3"/><path d="M2 5h12"/><path d="M7 2h1"/><path d="m22 22-5-10-5 10"/><path d="M14 18h6"/>',
  bell: '<path d="M10.268 21a2 2 0 0 0 3.464 0"/><path d="M22 8c0-2.3-.8-4.3-2-6"/><path d="M3.262 15.326A1 1 0 0 0 4 17h16a1 1 0 0 0 .74-1.673C19.41 13.956 18 12.499 18 8A6 6 0 0 0 6 8c0 4.499-1.411 5.956-2.738 7.326"/><path d="M4 2C2.8 3.7 2 5.7 2 8"/>',
  phone: '<path d="M13.832 16.568a1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 6.392 6.384"/>',
  find: '<path d="m21 21-4.34-4.34"/><circle cx="11" cy="11" r="8"/>',
  menu: '<path d="M4 5h16"/><path d="M4 12h16"/><path d="M4 19h16"/>',
  down: '<path d="m6 9 6 6 6-6"/>',
  del: '<path d="M10 5a2 2 0 0 0-1.344.519l-6.328 5.74a1 1 0 0 0 0 1.481l6.328 5.741A2 2 0 0 0 10 19h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2z"/><path d="m12 9 6 6"/><path d="m18 9-6 6"/>',
};
const ic = (n, s, c = "currentColor") => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${I[n]}</svg>`;
const bars = `<svg width="16" height="13" viewBox="0 0 16 13" fill="#059669"><rect x="0" y="8" width="3" height="5" rx="1"/><rect x="4.5" y="5" width="3" height="8" rx="1"/><rect x="9" y="2" width="3" height="11" rx="1"/></svg>`;

const css = `
@font-face{font-family:PJS;font-weight:500;src:${font("plus-jakarta-sans-500.ttf")}}
@font-face{font-family:PJS;font-weight:700;src:${font("plus-jakarta-sans-700.ttf")}}
*{box-sizing:border-box;margin:0;padding:0}
html,body{overflow:hidden;background:#1E40AF}
.shot{position:relative;width:${W}px;height:${H}px;overflow:hidden;color:#fff;zoom:${PLAY ? 1080 / W : TAB ? 1620 / W : 1};
  background:radial-gradient(120% 60% at 50% 46%,#4F8BFF 0%,#2563EB 45%,#1D4ED8 100%);
  font-family:PJS,"Helvetica Neue","Hiragino Sans","Apple SD Gothic Neo","PingFang SC","PingFang TC","Kohinoor Devanagari","Thonburi","Geeza Pro","Arial Hebrew",sans-serif}
.cap{position:absolute;left:70px;right:70px;top:${PLAY ? 84 : 120}px;height:${PLAY ? 610 : 730}px;display:flex;flex-direction:column;justify-content:center;text-align:center}
h1{font-weight:700;letter-spacing:-.025em;line-height:1.04;text-wrap:balance}
.nospace h1,.tall h1{letter-spacing:0;line-height:1.16}
.tall h1{line-height:1.3}
.cap p{font-weight:500;font-size:60px;line-height:1.22;margin-top:34px;text-wrap:balance;color:#E4EDFF}
.phone{position:absolute;left:50%;transform:translateX(-50%);top:${PLAY ? 730 : 890}px;width:1080px;height:2300px;border-radius:150px;background:#0A1020;padding:24px;box-shadow:0 50px 130px rgba(8,20,60,.45)}
.scr{position:relative;width:1032px;height:2252px;border-radius:128px;overflow:hidden;background:#F5F7FA}
.ui{zoom:${1032 / 330};width:330px;color:#020817;font-weight:500;direction:ltr}
.bar{height:46px;display:flex;justify-content:space-between;align-items:center;padding:6px 26px 0;font-weight:700;font-size:14px}
.isl{position:absolute;left:50%;top:26px;transform:translateX(-50%);background:#0A1020;${PLAY ? "width:46px;height:46px;border-radius:50%;top:44px" : "width:300px;height:86px;border-radius:50px"}}
.top{height:48px;display:flex;align-items:center;gap:9px;padding:0 16px;border-bottom:1px solid #E2E8F0;font-weight:700;font-size:15.5px}
.top img{width:27px}.top svg{margin-left:auto}
.card{margin:14px 12px 0;background:#fff;border:1px solid #E2E8F0;border-radius:24px;box-shadow:0 8px 24px rgba(15,23,42,.05);padding:20px 14px 40px;text-align:center}
.who{display:flex;justify-content:center;align-items:center;gap:8px;font-size:16px;color:#475569}
.who img{height:15px;border-radius:2px}
.no{font-weight:700;font-size:28px;letter-spacing:.01em;margin-top:6px;white-space:nowrap}
.tm{font-weight:700;font-size:62px;line-height:1.1;color:#2563EB;margin-top:10px;font-variant-numeric:tabular-nums}
.sp{font-size:15px;color:#64748B;margin-top:6px}.sp b{color:#020817}
.hd{display:flex;justify-content:center;align-items:center;gap:6px;font-size:14px;color:#64748B;margin-top:8px}
.of{display:inline-flex;align-items:center;gap:9px;border:1px solid #CBD5E1;border-radius:99px;min-height:46px;padding:6px 20px;font-size:16px;margin-top:22px}
.flags{display:flex;justify-content:center;gap:24px;margin-top:44px}.flags span{width:112px;height:112px;border-radius:50%;border:5px solid #fff;background-size:cover;background-position:center;box-shadow:0 10px 24px rgba(8,20,60,.3)}
.btns{display:flex;justify-content:center;align-items:flex-end;gap:4px;margin-top:28px}
.btns div{width:94px;font-size:12px;color:#64748B;display:flex;flex-direction:column;align-items:center;gap:7px;line-height:1.15}
.rb{width:62px;height:62px;border-radius:50%;border:1px solid #E2E8F0;display:flex;align-items:center;justify-content:center;background:#fff;color:#020817}
.rb.e{width:74px;height:74px;background:#F43F5E;color:#fff;border:0;box-shadow:0 8px 18px rgba(244,63,94,.35)}
.box{border:1.5px solid rgba(37,99,235,.4);border-radius:20px;padding:14px 11px 16px;margin-top:14px;background:#fff}
.ttl{display:inline-flex;align-items:center;gap:8px;font-weight:700;font-size:18px}
.b{max-width:90%;border-radius:18px;padding:10px 13px 11px;margin-top:10px;text-align:left;background:#F1F5F9;width:fit-content}
.b.me{margin-left:auto;background:#E3ECFD}
.b small{display:block;font-size:12px;color:#64748B}
.b big{display:block;font-size:19px;line-height:1.25;font-weight:700}
.b i{display:block;font-style:normal;font-size:14px;line-height:1.3;color:#475569;margin-top:4px}
.ring{background:#F2F6FE;padding:22px 14px 14px}
.ring h2{font-size:25px;line-height:1.15;margin-top:8px}.ring p{font-size:15.5px;line-height:1.35;color:#475569;margin-top:7px;text-wrap:balance}
.go{display:flex;align-items:center;justify-content:center;gap:9px;background:#2563EB;color:#fff;font-weight:700;font-size:20px;border-radius:99px;height:58px;margin-top:16px}
.gh{font-size:15px;font-weight:700;margin-top:13px}
.lab{text-align:left;font-weight:700;font-size:15px}
.fr{display:flex;gap:7px;margin-top:8px}.fr>div{height:46px;border-radius:99px;display:flex;align-items:center;gap:8px;padding:0 14px;font-size:18px}
.fr .q{flex:1;border:1px solid #CBD5E1;font-weight:700}.fr .f{background:#2563EB;color:#fff;font-weight:700;font-size:15px;padding:0 13px;gap:6px}
.nu{display:flex;height:58px;border:1.5px solid #CBD5E1;border-radius:99px;margin-top:12px;background:#F8FAFC;align-items:center}
.nu .cc{display:flex;align-items:center;gap:6px;padding:0 10px 0 15px;border-right:1px solid #CBD5E1;height:100%;font-size:16px;color:#334155}
.nu .cc img{height:15px;border-radius:2px}.nu .n{flex:1;font-weight:700;font-size:22px;white-space:nowrap}
.pr{display:flex;justify-content:center;align-items:center;gap:7px;font-size:16px;color:#475569;margin-top:10px}.pr img{height:14px;border-radius:2px}.pr b{color:#020817}
.pr.big{flex-direction:column;gap:2px;margin-top:14px;font-size:17px}.pr.big b{font-size:48px;line-height:1.15;color:#2563EB}.pr.big span{display:flex;gap:7px;align-items:center}
.keys{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin-top:14px}
.keys div{height:54px;border:1px solid #E2E8F0;background:#F5F7FA;border-radius:22px;display:flex;align-items:center;justify-content:center;font-size:23px;font-weight:700}
${PAD ? `
/* An iPad held upright, at an 11-inch iPad's proportions: the tabs on top, the call in the middle of the screen. */
.cap{left:110px;right:110px;top:110px;height:640px}
.phone{top:830px;width:1720px;height:2500px;border-radius:112px;padding:44px}
.scr{width:1632px;height:2412px;border-radius:70px}
.ui{zoom:${1632 / 600};width:600px}
.isl{display:none}
.bar{height:25px;padding:0 18px;font-size:9.5px}.bar svg{width:19px;height:auto}
.top{height:44px;font-size:14px}.top img{width:25px}
.card{width:352px;margin:18px auto 0}
.flags{gap:34px}.flags span{width:132px;height:132px}
.tabs{display:flex;justify-content:center;height:36px;align-items:center}
.tabs div{display:flex;gap:4px;background:#fff;border-radius:99px;padding:3px;font-size:11.5px;box-shadow:0 1px 6px rgba(15,23,42,.12)}
.tabs span{padding:6px 14px;border-radius:99px}.tabs .on{background:#E3ECFD;color:#2563EB;font-weight:700}` : ""}
${TAB ? `
.cap{top:150px;height:960px}.cap p{margin-top:44px}
.phone{top:1240px;height:3000px}.scr{height:2912px}
.ui{zoom:${1632 / 470};width:470px}
.flags{margin-top:64px}.flags span{width:150px;height:150px}` : ""}
`;

// The app's three tabs, from its own Localizable.strings: an iPad shows them on top (as our simulator pictures of 24 Dec 2026).
const TABS = Object.fromEntries(Object.entries({ en: "en", es: "es", pt: "pt", tl: "fil", de: "de", fr: "fr", it: "it", ja: "ja", ko: "ko", nl: "nl", pl: "pl" }).map(([ui, dir]) => {
  const words = Object.fromEntries([...readFileSync(join(here, `../../InternationalCall/${dir}.lproj/Localizable.strings`), "utf8").matchAll(/"([^"]+)"\s*=\s*"([^"]+)";/g)].map((m) => [m[1], m[2]]));
  return [ui, ["Call", "Prices", "Account"].map((k) => words[k] ?? k)];
}));

const country = (iso, l) => new Intl.DisplayNames([l], { type: "region" }).of(iso);
const money = (n) => `$${n.toFixed(2)}`; // as lib/calling/pricing.ts writes every amount, in any language
const call = (w, to, l) => `<div class="who"><img src="${flag(to)}">${country(to, l)}</div><div class="no">${NUM[to]}</div>`;
const buttons = (w) => `<div class="btns"><div><span class="rb">${ic("mic", 27)}</span>${w.d.mute}</div><div><span class="rb e">${ic("off", 32)}</span>${w.d.end}</div><div><span class="rb">${ic("grid", 26)}</span>${w.d.keypad}</div></div>`;
const keys = [1, 2, 3, 4, 5, 6, 7, 8, 9, "+", 0, ic("del", 22)].map((k) => `<div>${k}</div>`).join("");

function screens(c) {
  const ui = c.ui ?? "en", w = APP[ui], l = w.d.intl, to = c.to ?? "US", over = c.over ?? "US";
  const price = (iso) => `${money(RATE[iso])}/min`;
  const them = OTHER[over];
  return [
    `<div class="card">${call(w, to, l)}<div class="tm">4:12</div><div class="sp"><b>${money(5 * RATE[to])}</b> ${w.d.spent}</div><div class="hd">${bars}${w.d.hdVoice}</div><div class="of">${ic("lang", 18, "#2563EB")}${w.t.offer}</div>${buttons(w)}</div>`,
    `<div class="card" style="padding:16px 10px 40px">${call(w, over, l)}<div class="box"><span class="ttl">${ic("lang", 21, "#2563EB")}${w.t.live}</span>
      <div class="b me"><small>${w.t.you}</small><big dir="auto">${c.say[0]}</big><i>${them[0]}</i></div>
      <div class="b"><small>${w.t.them}</small><big dir="auto">${c.say[1]}</big><i>${them[1]}</i></div></div>${buttons(w)}</div>`,
    `<div class="card" style="padding-top:18px"><div class="lab">${w.d.finder.label}</div><div class="fr"><div class="q">${ic("find", 18, "#64748B")}IRS</div><div class="f">${ic("find", 16)}${w.d.finder.search}</div></div>
      <div class="nu"><div class="cc"><img src="${flag("US")}">+1 ${ic("down", 14)}</div><div class="n">800 829 1040</div></div>
      <div class="pr"><img src="${flag("US")}">${country("US", l)} · <b>${price("US")}</b></div><div class="go">${ic("phone", 23)}${w.d.call}</div><div class="keys">${keys}</div></div>`,
    `<div class="card" style="padding:16px 10px 40px">${call(w, "US", l).replace(NUM.US, "+1 800 829 1040")}<div class="box ring">${ic("bell", 58, "#2563EB")}<h2>${w.h.answered}</h2><p>${w.h.answeredBody}</p><div class="go">${ic("phone", 23)}${w.h.pickUp}</div><div class="gh">${w.h.stillHolding}</div></div>${buttons(w)}</div>`,
    `<div class="card" style="padding-top:18px"><div class="nu"><div class="cc"><img src="${flag(to)}">${NUM[to].split(" ")[0]} ${ic("down", 14)}</div><div class="n">${NUM[to].split(" ").slice(1).join(" ")}</div></div>
      <div class="pr big"><span><img src="${flag(to)}">${country(to, l)}</span><b>${price(to)}</b></div><div class="go">${ic("phone", 23)}${w.d.call}</div><div class="keys">${keys}</div></div>`,
  ];
}
const FLAGS = `<div class="flags">${["US", "MX", "BR", "GB", "DE", "IN", "PH", "JP"].map((f) => `<span style="background-image:url(${flag(f)})"></span>`).join("")}</div>`;
// "1-800" stays whole and reads left to right in every script; French keeps its question mark on the line of its word.
const words = (t) => t.replace(/ ([?!:;])/g, "\u00a0$1").replace(/1-800[-\p{L}]*/gu, (n) => `<bdi dir="ltr" style="white-space:nowrap">${n}</bdi>`).replace(/(из|з)-за/g, (n) => `<span style="white-space:nowrap">${n}</span>`).split("|").join("<br>");
const NAMES = ["1-call", "2-translate", "3-toll-free", "4-hold", "5-price"];

const browser = await chromium.launch();
const jobs = Object.entries(CAPS).filter(([k]) => !only.length || only.includes(k)).flatMap(([k, c]) => screens(c).map((s, i) => ({ k, c, s, i })));
const page = async () => browser.newPage({ viewport: PLAY ? { width: 1080, height: 1920 } : TAB ? { width: 1620, height: 2880 } : { width: W, height: H } });
const report = [];
await Promise.all([0, 1, 2, 3].map(async () => {
  const p = await page();
  for (let job; (job = jobs.shift()); ) {
    const { k, c, s, i } = job;
    const [h, sub] = (i === 3 && (TAB ? c.tab4 : PAD && c.pad4)) || c.f[i];
    const rtl = /^(ar|he)/.test(k), cls = /^(ja|ko|zh)/.test(k) ? "nospace" : /^(th|hi)/.test(k) ? "tall" : "";
    await p.setContent(`<!doctype html><html lang="${k}"><head><meta charset="utf-8"><style>${css}</style></head><body><div class="shot ${cls}"><div class="cap" dir="${rtl ? "rtl" : "ltr"}"><h1>${words(i === 3 ? h.replace(/([?؟;]) /, "$1|") : h)}</h1><p>${words(sub)}</p>${i === 0 ? FLAGS : ""}</div>
      <div class="phone"><div class="scr"><div class="ui"><div class="bar"><span>9:41</span><span><svg width="24" height="12" viewBox="0 0 24 12"><rect x=".5" y=".5" width="20" height="11" rx="3" fill="none" stroke="#020817"/><rect x="2" y="2" width="17" height="8" rx="1.6" fill="#020817"/><rect x="21.5" y="4" width="1.6" height="4" rx=".8" fill="#020817"/></svg></span></div>
      ${PAD && !TAB ? `<div class="tabs"><div>${TABS[c.ui ?? "en"].map((t, n) => `<span class="${n ? "" : "on"}">${t}</span>`).join("")}</div></div>` : ""}<div class="top"><img src="${mark}">InternationalCall.co${ic("menu", 21)}</div>${s}</div><div class="isl"></div></div></div></div></body></html>`, { waitUntil: "load" });
    await p.evaluate(() => document.fonts.ready);
    // The biggest letters that keep the claim within three lines, every word whole.
    const size = await p.evaluate((wide) => {
      const h1 = document.querySelector("h1"), cap = document.querySelector(".cap"), sub = document.querySelector(".cap p");
      for (let px = document.documentElement.lang === "ar-SA" ? 80 : wide ? 84 : 62; px >= 50; px -= 2) { // the second line on one line where it can be
        sub.style.fontSize = `${px}px`;
        if (sub.offsetHeight < px * 1.8) break;
        if (px === 50) sub.style.fontSize = "60px";
      }
      for (let px = wide ? 250 : 200; px > 90; px -= 4) {
        h1.style.fontSize = `${px}px`;
        const lh = parseFloat(getComputedStyle(h1).lineHeight), lines = Math.round(h1.offsetHeight / lh);
        if (lines <= 3 && h1.scrollWidth <= h1.clientWidth && h1.offsetHeight + sub.offsetHeight + 34 + (cap.querySelector(".flags") ? (wide ? 214 : 156) : 0) <= cap.clientHeight) return px;
      }
      return 0;
    }, TAB);
    const wide = await p.evaluate(() => [...document.querySelectorAll(".no,.nu .n,.go,.ttl,.b big,.ring h2,.fr>div,.btns div")].filter((e) => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== "inline-flex").map((e) => e.className || e.tagName));
    if (!size || wide.length) report.push(`${k} ${NAMES[i]}: letters ${size} too wide ${wide}`);
    mkdirSync(join(out, k), { recursive: true });
    writeFileSync(join(out, k, `${NAMES[i]}.png`), await p.screenshot({ type: "png" }));
    if (process.env.SIZES) console.log(k, NAMES[i], size);
  }
}));
await browser.close();
console.log(report.length ? report.join("\n") : "every picture fits");
