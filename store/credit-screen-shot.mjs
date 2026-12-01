// App Review's screenshot of the in-app credit screen: the live site in iPhone-app mode (the app's bridge stood in
// for by the App Store's own product list and prices), signed in as the review account.
import { chromium } from "/Users/yuma/.founden-tools/node_modules/playwright/index.mjs";
const [email, password, out, path = "/app?app=ios&credit=add"] = process.argv.slice(2);
const b = await chromium.launch();
const ctx = await b.newContext({
  viewport: { width: 430, height: 932 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true,
  userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Safari/604.1 InternationalCalliOS/1.0.0",
});
await ctx.addInitScript(() => {
  const products = [
    { id: "co.internationalcall.credit_5", title: "$5 calling credit", displayPrice: "$7.99", price: "7.99", currency: "USD" },
    { id: "co.internationalcall.credit_10", title: "$10 calling credit", displayPrice: "$14.99", price: "14.99", currency: "USD" },
    { id: "co.internationalcall.credit_20", title: "$20 calling credit", displayPrice: "$29.99", price: "29.99", currency: "USD" },
    { id: "co.internationalcall.credit_50", title: "$50 calling credit", displayPrice: "$74.99", price: "74.99", currency: "USD" },
  ];
  window.__icIosApp = Object.freeze({ version: "1.0.0", features: ["store", "contacts", "share", "review"] });
  window.webkit = { messageHandlers: { icapp: { postMessage: async (m) =>
    m.action === "products" ? products.filter((p) => m.ids.includes(p.id)) : m.action === "unfinished" ? [] : null } } };
});
const p = await ctx.newPage();
await p.goto("https://internationalcall.co/login?app=ios", { waitUntil: "networkidle" });
await p.waitForTimeout(2500);
await p.locator("input[type=email]").click();
await p.keyboard.type(email, { delay: 20 });
await p.locator("input[type=password]").click();
await p.keyboard.type(password, { delay: 20 });
await p.click("button[type=submit]");
await p.waitForURL(/\/app/, { timeout: 30000 }).catch(() => {});
await p.waitForTimeout(3000);
if (p.url().includes("/login")) {
  // A fresh browser opens /login on "Sign up"; the first press found the account and switched to "Sign in".
  await p.locator("input[type=password]").fill("");
  await p.locator("input[type=password]").click();
  await p.keyboard.type(password, { delay: 20 });
  await p.click("button[type=submit]");
  await p.waitForURL(/\/app/, { timeout: 30000 }).catch(() => {});
  await p.waitForTimeout(3000);
}
console.log("after sign-in:", p.url(), (await p.locator("body").innerText()).slice(0, 300).replace(/\n+/g, " | "));
await p.goto(`https://internationalcall.co${path}`, { waitUntil: "networkidle" });
await p.waitForTimeout(5000);
await p.screenshot({ path: out });
console.log("saved", out, await p.title());
await b.close();
