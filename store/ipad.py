#!/usr/bin/env python3
"""The iPad on the App Store page, in every language (24 Dec 2026: the app is made for iPad since 1.0.6).

  ipad.py <version id>            prints what each App Store language would get
  ipad.py <version id> --write    writes it, and the reviewers' note with its iPad point

Two things a language: the description's "from your iPhone" becomes "from your iPhone or iPad", in place, whatever else the
live text holds; and "What's New" ends with one line saying the app is made for iPad. A text that has them is left alone.
The pictures: node cards/compose.mjs ipad <folder>, then put-shots.py <version id> <folder> ipad.
"""
import os, sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing import asc  # noqa: E402
from tapped_number import notes_for  # noqa: E402

# language: (what the description says, the same with the iPad, the line under "What's New")
WORDS = {
    "en": ("your iPhone", "your iPhone or iPad", "Now also made for iPad."),
    "es": ("tu iPhone", "tu iPhone o iPad", "Ahora también hecha para iPad."),
    "pt-BR": ("do seu iPhone", "do seu iPhone ou iPad", "Agora também feito para iPad."),
    "pt-PT": ("do seu iPhone", "do seu iPhone ou iPad", "Agora também feita para iPad."),
    "fr": ("votre iPhone", "votre iPhone ou iPad", "Maintenant aussi conçue pour l’iPad."),
    "de": ("Ihrem iPhone", "Ihrem iPhone oder iPad", "Jetzt auch für das iPad gemacht."),
    "it": ("dal tuo iPhone", "dal tuo iPhone o iPad", "Ora anche per iPad."),
    "nl": ("je iPhone", "je iPhone of iPad", "Nu ook gemaakt voor iPad."),
    "pl": ("swojego iPhone'a", "swojego iPhone'a lub iPada", "Teraz także na iPada."),
    "ja": ("iPhoneから", "iPhoneやiPadから", "iPadにも対応しました。"),
    "ko": ("iPhone에서", "iPhone이나 iPad에서", "이제 iPad도 지원합니다."),
    "ar": ("من هاتف iPhone", "من iPhone أو iPad", "الآن أيضًا لجهاز iPad."),
    "ca": ("del teu iPhone", "del teu iPhone o iPad", "Ara també feta per a iPad."),
    "zh-Hans": ("用 iPhone ", "用 iPhone 或 iPad ", "现在也支持 iPad。"),
    "zh-Hant": ("用 iPhone ", "用 iPhone 或 iPad ", "現在也支援 iPad。"),
    "hr": ("sa svog iPhonea", "sa svog iPhonea ili iPada", "Sada i za iPad."),
    "cs": ("ze svého iPhonu", "ze svého iPhonu nebo iPadu", "Nyní také pro iPad."),
    "da": ("din iPhone", "din iPhone eller iPad", "Nu også lavet til iPad."),
    "fi": ("iPhonellasi", "iPhonellasi tai iPadillasi", "Nyt myös iPadille."),
    "el": ("από το iPhone σας", "από το iPhone ή το iPad σας", "Τώρα και για iPad."),
    "he": ("מה-iPhone", "מה-iPhone או מה-iPad", "עכשיו גם ל-iPad."),
    "hi": ("अपने iPhone से", "अपने iPhone या iPad से", "अब iPad के लिए भी।"),
    "hu": ("az iPhone-odról", "az iPhone-odról vagy iPadedről", "Mostantól iPadre is."),
    "id": ("iPhone Anda", "iPhone atau iPad Anda", "Sekarang juga untuk iPad."),
    "ms": ("iPhone anda", "iPhone atau iPad anda", "Kini juga untuk iPad."),
    "no": ("iPhonen din", "iPhonen eller iPaden din", "Nå også laget for iPad."),
    "ro": ("de pe iPhone", "de pe iPhone sau iPad", "Acum și pentru iPad."),
    "ru": ("своего iPhone", "своего iPhone или iPad", "Теперь и для iPad."),
    "sk": ("svojho iPhonu", "svojho iPhonu alebo iPadu", "Teraz aj pre iPad."),
    "sl": ("svojega iPhona", "svojega iPhona ali iPada", "Zdaj tudi za iPad."),
    "sv": ("din iPhone", "din iPhone eller iPad", "Nu även gjord för iPad."),
    "th": ("iPhone ของคุณ", "iPhone หรือ iPad ของคุณ", "ตอนนี้ใช้บน iPad ได้เต็มรูปแบบ"),
    "tr": ("iPhone'unuzdan", "iPhone veya iPad'inizden", "Artık iPad için de."),
    "uk": ("свого iPhone", "свого iPhone або iPad", "Тепер і для iPad."),
    "vi": ("iPhone của bạn", "iPhone hoặc iPad của bạn", "Nay có cả cho iPad."),
    "ur": ("iPhone", "iPhone/iPad", "اب iPad کے لیے بھی۔"),
    **{code: ("iPhone", "iPhone/iPad", "Now also made for iPad.") for code in ("bn", "gu", "kn", "ml", "mr", "or", "pa", "ta", "te")},
}
REVIEW = """

11. New in 1.0.6: made for iPad. It is the same app, and an iPad needs no SIM card."""


def change(loc: dict) -> tuple:
    a = loc["attributes"]
    code = a["locale"] if a["locale"] in WORDS else a["locale"].split("-")[0]
    had, has, news = WORDS[code]
    new, text, said = {}, a.get("description") or "", a.get("whatsNew") or ""
    if has not in text:
        if text.count(had) != 1:
            sys.exit(f"{a['locale']}: {had!r} stands {text.count(had)} times in the description")
        new["description"] = text.replace(had, has)
        if len(new["description"]) > 4000:
            sys.exit(f"{a['locale']}: the description grows past 4,000 letters")
    if news not in said:
        new["whatsNew"] = f"{said}\n\n{news}".strip()
    return loc["id"], a["locale"], new


if __name__ == "__main__":
    version = sys.argv[1]
    locs = asc("GET", f"/v1/appStoreVersions/{version}/appStoreVersionLocalizations?limit=200")["data"]
    changes = [change(loc) for loc in locs]
    if "--write" not in sys.argv:
        for _, locale, new in changes:
            print(locale, *new.items(), sep=" | ") if locale == "en-US" else print(locale, list(new), new.get("whatsNew", "")[-60:].replace("\n", " "))
        sys.exit()

    if len(notes_for() + REVIEW) > 4000:
        sys.exit(f"the reviewers' note would be {len(notes_for() + REVIEW)} letters, Apple takes 4000: shorten it first")

    def put(job):
        ident, locale, new = job
        if new:
            asc("PATCH", f"/v1/appStoreVersionLocalizations/{ident}", {"data": {"type": "appStoreVersionLocalizations", "id": ident, "attributes": new}})
        return f"{locale} {list(new)}"
    with ThreadPoolExecutor(5) as pool:
        print(*pool.map(put, changes), sep="\n")
    review = asc("GET", f"/v1/appStoreVersions/{version}/appStoreReviewDetail")["data"]
    asc("PATCH", f"/v1/appStoreReviewDetails/{review['id']}", {"data": {"type": "appStoreReviewDetails", "id": review["id"],
        "attributes": {"notes": notes_for() + REVIEW}}})
    print("reviewers' note:", len(notes_for() + REVIEW), "letters")
