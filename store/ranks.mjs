// node ranks.mjs [apple|play] : where our app stands in both stores' own search for the phrase people type for
// "international calls", per country. Writes .attachments/store-ranks/<date>-<store>.json and prints the change since the
// earliest file there (the baseline of 22 Dec 2026, before the reworded listings of search_words.py and play-words.mjs).
// Rank 0 = not in the results. Apple's search API answers about 20 a minute (shared pace), so both together take ~2 minutes.
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { pacedFetch } from "../../apps/app/src/runtime/host-pace.mjs";
const DIR = new URL("../../.attachments/store-ranks/", import.meta.url);
const APPLE = ["us:international calls", "us:international call", "us:call abroad", "us:internationalcall", "us:llamadas internacionales", "gb:international calls", "ca:international calls", "au:international calls", "in:international calls", "ng:international calls", "za:international calls", "ph:international calls", "ae:international calls", "es:llamadas internacionales", "mx:llamadas internacionales", "co:llamadas internacionales", "br:ligação internacional", "pt:chamadas internacionais", "fr:appels internationaux", "de:auslandsgespräche", "it:chiamate internazionali", "nl:internationaal bellen", "nl:bellen naar buitenland", "pl:połączenia międzynarodowe", "tr:yurtdışı arama", "id:panggilan internasional", "sa:مكالمات دولية", "ru:международные звонки", "jp:国際電話", "kr:국제전화", "tw:國際電話", "vn:gọi quốc tế", "se:utlandssamtal", "ro:apeluri internaționale"];
const PLAY = ["US:en:international calls", "US:en:call abroad", "US:en:internationalcall", "GB:en:international calls", "CA:en:international calls", "AU:en:international calls", "IN:en:international call", "NG:en:international calls", "ZA:en:international calls", "KE:en:international calls", "PH:en:call abroad", "ES:es:llamadas internacionales", "MX:es-419:llamadas internacionales", "BR:pt-BR:ligação internacional", "BR:pt-BR:chamadas internacionais", "PT:pt-PT:chamadas internacionais", "FR:fr:appel international", "DE:de:auslandsgespräche", "IT:it:chiamate internazionali", "NL:nl:internationaal bellen", "PL:pl:połączenia międzynarodowe", "TR:tr:yurtdışı arama", "ID:id:panggilan internasional", "SA:ar:مكالمات دولية", "RU:ru:международные звонки", "UA:uk:міжнародні дзвінки", "JP:ja:国際電話", "KR:ko:국제전화", "TW:zh-TW:國際電話", "VN:vi:gọi quốc tế", "TH:th:โทรต่างประเทศ", "SE:sv:utlandssamtal", "RO:ro:apeluri internaționale", "HU:hu:nemzetközi hívás"];
// "Call translator" (23 Dec 2026): in none of these in either store before the names said Translator (Play sent 23 Dec,
// App Store with 1.0.3), so the earliest file holds no figure for them and any place is new.
APPLE.push("us:call translator", "us:phone call translator", "gb:call translator", "mx:traductor de llamadas", "es:traductor de llamadas", "br:tradutor de ligações", "de:anruf übersetzer", "fr:traducteur appel", "it:traduttore chiamate", "nl:telefoongesprek vertalen", "ru:переводчик звонков", "id:penerjemah telepon", "sa:ترجمة المكالمات", "jp:電話翻訳");
PLAY.push("US:en:call translator", "GB:en:phone call translator", "MX:es:traductor de llamadas", "BR:pt:tradutor de ligações", "DE:de:telefon übersetzer", "FR:fr:traducteur appel", "IT:it:traduttore chiamate", "ID:id:penerjemah telepon", "SA:ar:ترجمة المكالمات");
const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36";
async function apple(q) {
  const [country, term] = q.split(":");
  const r = await pacedFetch(`https://itunes.apple.com/search?term=${encodeURIComponent(term)}&country=${country}&entity=software&limit=200`, {}, { waitSeconds: 60 });
  if (r.blocked || !r.ok) return null;
  const list = JSON.parse(r.text).results;
  return [list.findIndex((x) => x.trackId === 6841345946) + 1, list.length];
}
async function play(q) {
  const [gl, hl, term] = q.split(":");
  const r = await fetch(`https://play.google.com/store/search?${new URLSearchParams({ q: term, c: "apps", gl, hl })}`, { headers: { "User-Agent": UA } });
  if (!r.ok) return null;
  const ids = [...new Set([...(await r.text()).matchAll(/\/store\/apps\/details\?id=([\w.]+)/g)].map((m) => m[1]))];
  return [ids.indexOf("co.internationalcall.app") + 1, ids.length];
}
async function run(store, queries, ask, lanes) {
  const out = {}, queue = [...queries];
  await Promise.all(Array.from({ length: lanes }, async () => { for (let q; (q = queue.shift()); ) out[q] = await ask(q).catch(() => null); }));
  const file = `${new Date().toISOString().slice(0, 10)}-${store}.json`;
  const base = readdirSync(DIR).filter((f) => f.endsWith(`-${store}.json`)).sort()[0];
  const was = base && base !== file ? JSON.parse(readFileSync(new URL(base, DIR), "utf8")) : {};
  writeFileSync(new URL(file, DIR), JSON.stringify(out, null, 1));
  for (const q of queries) console.log(store, q, out[q] ? `#${out[q][0]} of ${out[q][1]}` : "not read", was[q] ? `(was #${was[q][0]} of ${was[q][1]})` : "");
  const read = queries.filter((q) => out[q]);
  console.log(store, "found in", read.filter((q) => out[q][0]).length, "of", read.length, "| top 20 in", read.filter((q) => out[q][0] && out[q][0] <= 20).length);
}
const only = process.argv[2];
await Promise.all([only !== "play" && run("apple", APPLE, apple, 1), only !== "apple" && run("play", PLAY, play, 4)]);
