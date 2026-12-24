#!/usr/bin/env python3
"""The Mac App Store page of InternationalCall, in every App Store language (the Mac version of the same app: its name,
subtitle, categories and packs are the iPhone app's, so only the version's own page is written here).

  mac_listing.py <mac-app-store-version-id> [<review-detail source version id>]
  python3 -c "import mac_listing as m; m.check()"     checks the texts only, touches no API

Each language's description is the iPhone page's (listing.py, locales.py, locales_more.py) with what differs on a Mac
changed: the device's name, a click for a tap, and its last line, which on the iPhone is the Contacts picker and here
is phone links opening in the dialer (Mac/Info.plist). Keywords are search_words.py's. English is written whole below.
The review contact and demo account are copied from the iPhone version given second, so neither is ever kept here.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing import US_FIRST, SITE, asc  # noqa: E402
import listing, locales, locales_more  # noqa: E402,E401
from search_words import WORDS  # noqa: E402

PROMO = "Call home for Christmas and New Year from your Mac. See the rate, then ring their usual phone. Calls can’t be made from inside the US."

DESCRIPTION = """Call any phone in the world from your Mac. Type a number, see the price per minute, and ring a regular landline or mobile in more than 200 countries. The person or office you call picks up their usual phone and needs no app.

Calls can’t be made from inside the United States. Calling US numbers from any other country works.

Made for people who live, study, work or travel abroad:

- Reach your bank or airline back home, and use the keypad to follow its phone menu.
- Dial US and Canadian toll-free numbers (800, 888, 877) from abroad, at the rate shown before you call.
- Call parents and grandparents on their usual phone.
- Look up the overseas numbers of banks, government offices and airlines in the directory.

Made for the Mac:

- Open phone links from websites and emails straight in the dialer.
- Select a number in any app and choose Services > Call with InternationalCall.
- Wait on hold at your desk. Your Mac stays awake while the call is on.

Choose a prepaid pack in the app. You see the calling credit in US dollars and the price the App Store will charge before you buy. You pay only for connected calls, including calls answered by voicemail or an automated menu. Credit never expires, and there is no monthly subscription or connection fee.

No SIM card or phone number of your own is required. Your balance and call history are linked to your InternationalCall.co account, so the iPhone app shows the same credit.

InternationalCall cannot call emergency numbers (911, 112, 999). Always keep a regular phone for emergencies."""

REVIEW_NOTES = US_FIRST + """1. What the app does: InternationalCall places phone calls from the Mac to ordinary phones and landlines in more than 200 countries (banks, government offices, US toll-free numbers, family). The call's audio goes over the internet (WebRTC) to our telephony provider, which connects it to the phone network. It is the Mac version of our iPhone app (same Apple ID and in-app purchases). Each tab (Call, Prices, Account) shows a page of our own website, internationalcall.co, in a web view; the native parts are in-app purchase of calling credit (StoreKit 2), phone links from other apps opening in the dialer, the Services menu item "Call with InternationalCall", the menus and their shortcuts, the share menu, keeping the Mac awake during a call, and a question before a live call is ended by quitting.

2. Signing in: Account tab > Sign in with the demo account above. A new account can also be made in the app with any email address (Call tab: enter a number, click Call, then create the account); no email confirmation is needed.

3. In-app purchase (four consumable credit packs: $5, $10, $20 and $50 of calling credit): signed in, click the balance button at the top of the Account tab, or click Call on a number the balance does not cover. The credit screen lists the packs with their App Store prices; buying one adds its credit to the account at once (our server checks Apple's signed transaction before crediting it). In the app, credit is sold only through in-app purchase; no other way to pay is shown or linked.

4. A test call (the demo account holds credit for it): on the Call tab enter +1 303 499 7111 (the US National Institute of Standards and Technology's time announcement, which answers every call) and click Call. macOS asks once for the microphone. The price per minute shows before it rings, and only answered time is charged.

5. Phone links: the app declares the tel: scheme, so a person can choose it for phone links. Nothing is called until the person presses Call in the app.

6. Deleting the account: Account tab > Settings > Delete account (two steps); it erases the sign-in and the account.

7. App Sandbox: outgoing connections (our website and the calls), audio input (the caller's voice), user-selected files (a calendar reminder the person chooses to save).

8. External services: our own website and API (internationalcall.co); Twilio, which connects the calls to the phone network; Apple's App Store for purchases. No advertising, no tracking, no third-party analytics.

9. Regions: calls cannot be made from inside the US (see the first lines). Everywhere else the app works the same. A few destination countries cannot be called, which the app says when such a number is typed. Not offered in China mainland."""

# Per language: what the iPhone page says -> what the Mac page says, and the Mac's own line in place of the Contacts one.
CHANGES = {
    "ar-SA": ({"من هاتف iPhone": "من جهاز Mac", "بلمسة واحدة": "بنقرة واحدة"}, "افتح روابط الهاتف من مواقع الويب ورسائل البريد مباشرة في لوحة الاتصال"),
    "bn-BD": ({"iPhone": "Mac", "এক ট্যাপে": "এক ক্লিকে"}, "ওয়েবসাইট ও ইমেইলের ফোন লিংক সরাসরি ডায়ালারে খুলুন"),
    "ca": ({"iPhone": "Mac", "amb un toc": "amb un clic"}, "Obre els enllaços de telèfon de webs i correus directament al marcador"),
    "zh-Hans": ({"iPhone": "Mac", "轻点一下": "点按一下"}, "网页和邮件中的电话链接可直接在拨号盘中打开"),
    "zh-Hant": ({"iPhone": "Mac", "輕點一下": "按一下"}, "網頁和郵件中的電話連結可直接在撥號盤中開啟"),
    "hr": ({"iPhonea": "Maca", "jednim dodirom": "jednim klikom"}, "Otvorite telefonske poveznice s web-stranica i iz e-pošte izravno u biraču"),
    "cs": ({"iPhonu": "Macu", "jedním klepnutím": "jedním kliknutím"}, "Otevírejte telefonní odkazy z webů a e-mailů přímo v číselníku"),
    "da": ({"iPhone": "Mac", "ét tryk": "ét klik"}, "Åbn telefonlinks fra hjemmesider og mails direkte i opkaldsfeltet"),
    "nl-NL": ({"iPhone": "Mac", "één tik": "één klik"}, "Open telefoonlinks van websites en uit e-mails direct in het kiesscherm"),
    "en-AU": ({"iPhone": "Mac", "one tap": "one click"}, "Open phone links from websites and emails straight in the dialler"),
    "en-CA": ({"iPhone": "Mac", "one tap": "one click"}, "Open phone links from websites and emails straight in the dialler"),
    "en-GB": ({"iPhone": "Mac", "one tap": "one click"}, "Open phone links from websites and emails straight in the dialler"),
    "fi": ({"iPhonellasi": "Macillasi", "napautuksella": "napsautuksella"}, "Avaa verkkosivujen ja sähköpostien puhelinlinkit suoraan numeronäppäimistöön"),
    "fr-CA": ({"iPhone": "Mac", "d'un toucher": "d'un clic"}, "Ouvrez les liens téléphoniques des sites et des courriels directement dans le clavier d'appel"),
    "de-DE": ({"iPhone": "Mac", "mit einem Tippen": "mit einem Klick"}, "Öffnen Sie Telefonlinks von Websites und aus E-Mails direkt im Wählfeld"),
    "el": ({"iPhone": "Mac", "ένα πάτημα": "ένα κλικ"}, "Ανοίξτε τηλεφωνικούς συνδέσμους από ιστοσελίδες και email απευθείας στο πληκτρολόγιο κλήσης"),
    "gu-IN": ({"iPhone": "Mac", "એક ટૅપમાં": "એક ક્લિકમાં"}, "વેબસાઇટ અને ઈમેલની ફોન લિંક સીધી ડાયલરમાં ખોલો"),
    "he": ({"iPhone": "Mac", "בנגיעה אחת": "בלחיצה אחת"}, "פותחים קישורי טלפון מאתרים ומהודעות דוא\"ל ישירות בחייגן"),
    "hi": ({"iPhone": "Mac", "एक टैप": "एक क्लिक"}, "वेबसाइट और ईमेल के फ़ोन लिंक सीधे डायलर में खोलें"),
    "hu": ({"az iPhone-odról": "a Mac gépedről", "koppintással": "kattintással"}, "Nyisd meg a weboldalak és e-mailek telefonos linkjeit közvetlenül a tárcsázóban"),
    "id": ({"iPhone": "Mac", "satu ketukan": "satu klik"}, "Buka tautan telepon dari situs web dan email langsung di papan panggil"),
    "it": ({"dal tuo iPhone": "dal tuo Mac", "con un tocco": "con un clic"}, "Apri i link telefonici di siti ed email direttamente nel tastierino"),
    "ja": ({"iPhone": "Mac", "ワンタップ": "ワンクリック"}, "ウェブサイトやメールの電話番号リンクをダイヤル画面で直接開く"),
    "kn-IN": ({"iPhone": "Mac", "ಟ್ಯಾಪ್": "ಕ್ಲಿಕ್"}, "ವೆಬ್‌ಸೈಟ್ ಮತ್ತು ಇಮೇಲ್‌ಗಳ ಫೋನ್ ಲಿಂಕ್‌ಗಳನ್ನು ನೇರವಾಗಿ ಡಯಲರ್‌ನಲ್ಲಿ ತೆರೆಯಿರಿ"),
    "ko": ({"iPhone": "Mac", "한 번 탭으로": "한 번 클릭으로"}, "웹사이트와 이메일의 전화번호 링크를 다이얼 화면에서 바로 여세요"),
    "ms": ({"iPhone": "Mac", "satu ketikan": "satu klik"}, "Buka pautan telefon daripada laman web dan e-mel terus dalam pendail"),
    "ml-IN": ({"iPhone": "Mac", "ടാപ്പിൽ": "ക്ലിക്കിൽ"}, "വെബ്‌സൈറ്റുകളിലെയും ഇമെയിലുകളിലെയും ഫോൺ ലിങ്കുകൾ നേരിട്ട് ഡയലറിൽ തുറക്കാം"),
    "mr-IN": ({"iPhone": "Mac", "टॅपमध्ये": "क्लिकमध्ये"}, "वेबसाइट आणि ईमेलमधील फोन लिंक थेट डायलरमध्ये उघडा"),
    "no": ({"iPhonen din": "Mac-en din", "ett trykk": "ett klikk"}, "Åpne telefonlenker fra nettsider og e-post direkte i nummertastaturet"),
    "or-IN": ({"iPhone": "Mac", "ଟାପରେ": "କ୍ଲିକରେ"}, "ୱେବସାଇଟ ଓ ଇମେଲର ଫୋନ ଲିଙ୍କ ସିଧା ଡାଏଲରରେ ଖୋଲନ୍ତୁ"),
    "pl": ({"iPhone'a": "Maca", "jednym dotknięciem": "jednym kliknięciem"}, "Otwieraj linki telefoniczne ze stron i e-maili prosto w klawiaturze numerycznej"),
    "pt-PT": ({"iPhone": "Mac", "com um toque": "com um clique"}, "Abra ligações telefónicas de sites e emails diretamente no marcador"),
    "pa-IN": ({"iPhone": "Mac", "ਇੱਕ ਟੈਪ": "ਇੱਕ ਕਲਿੱਕ"}, "ਵੈੱਬਸਾਈਟਾਂ ਅਤੇ ਈਮੇਲਾਂ ਦੇ ਫ਼ੋਨ ਲਿੰਕ ਸਿੱਧੇ ਡਾਇਲਰ ਵਿੱਚ ਖੋਲ੍ਹੋ"),
    "ro": ({"iPhone": "Mac", "o singură atingere": "un singur clic"}, "Deschide linkurile telefonice de pe site-uri și din emailuri direct în tastatura de apelare"),
    "ru": ({"iPhone": "Mac", "одним касанием": "одним щелчком"}, "Открывайте телефонные ссылки с сайтов и из писем прямо в наборе номера"),
    "sk": ({"iPhonu": "Macu", "ťuknutím": "kliknutím"}, "Otvárajte telefónne odkazy z webov a e-mailov priamo v číselníku"),
    "sl-SI": ({"iPhona": "Maca", "z enim dotikom": "z enim klikom"}, "Odprite telefonske povezave s spletnih strani in iz e-pošte neposredno v številčnici"),
    "sv": ({"iPhone": "Mac", "ett tryck": "ett klick"}, "Öppna telefonlänkar från webbplatser och mejl direkt i knappsatsen"),
    "ta-IN": ({"iPhone": "Mac", "ஒரே தட்டலில்": "ஒரே கிளிக்கில்"}, "இணையதளங்கள் மற்றும் மின்னஞ்சல்களில் உள்ள ஃபோன் இணைப்புகளை நேரடியாக டயலரில் திறக்கவும்"),
    "te-IN": ({"iPhone": "Mac", "ట్యాప్": "క్లిక్"}, "వెబ్‌సైట్‌లు, ఈమెయిల్‌లలోని ఫోన్ లింక్‌లను నేరుగా డయలర్‌లో తెరవండి"),
    "th": ({"iPhone": "Mac", "แตะเดียว": "คลิกเดียว"}, "เปิดลิงก์เบอร์โทรจากเว็บไซต์และอีเมลในหน้าโทรออกได้ทันที"),
    "tr": ({"iPhone'unuzdan": "Mac'inizden", "tek dokunuşla": "tek tıkla"}, "Web sitelerindeki ve e-postalardaki telefon bağlantılarını doğrudan tuş takımında açın"),
    "uk": ({"iPhone": "Mac", "одним дотиком": "одним кліком"}, "Відкривайте телефонні посилання із сайтів і листів просто в наборі номера"),
    "ur-PK": ({"iPhone": "Mac", "ایک ٹیپ": "ایک کلک"}, "ویب سائٹس اور ای میلز کے فون لنکس براہ راست ڈائلر میں کھولیں"),
    "vi": ({"iPhone": "Mac", "một chạm": "một cú nhấp"}, "Mở liên kết điện thoại từ trang web và email ngay trong màn hình quay số"),
    "es-MX": ({"iPhone": "Mac"}, "Abre los enlaces de teléfono de sitios web y correos directamente en el marcador"),
    "es-ES": ({"iPhone": "Mac"}, "Abre los enlaces de teléfono de webs y correos directamente en el marcador"),
    "pt-BR": ({"iPhone": "Mac"}, "Abra links de telefone de sites e e-mails direto no discador"),
    "fr-FR": ({"iPhone": "Mac"}, "Ouvrez les liens téléphoniques des sites et des e-mails directement dans le clavier d’appel"),
}


def texts() -> dict:
    """Every language's Mac page: description and keywords (and English's promotional text)."""
    pages = {**{c: t["description"] for c, t in locales_more.LOCALES.items()}, **{c: t["description"] for c, t in locales.LOCALES.items()}}
    out = {"en-US": {"description": DESCRIPTION, "keywords": WORDS["en-US"]["keywords"], "promotionalText": PROMO}}
    for code, page in pages.items():
        changes, line = CHANGES[code]
        for old, new in changes.items():
            assert old in page, f"{code}: the iPhone page no longer says '{old}'"
            page = page.replace(old, new)
        lines = page.split("\n")
        last = max(i for i, l in enumerate(lines) if l.startswith("- "))
        lines[last] = "- " + line
        out[code] = {"description": "\n".join(lines), "keywords": WORDS[code]["keywords"] if code in WORDS else locales_more.LOCALES[code]["keywords"]}
    return out


def check() -> dict:
    pages = texts()
    assert set(pages) == set(locales_more.APP_STORE_LOCALES), set(locales_more.APP_STORE_LOCALES) ^ set(pages)
    for code, t in pages.items():
        assert len(t["description"]) <= 4000 and len(t["keywords"]) <= 100 and len(t.get("promotionalText", "")) <= 170, code
        assert chr(0x2014) not in t["description"] and "Mac" in t["description"], code
        assert "iphon" not in t["description"].lower() or code == "en-US", f"{code} still names the iPhone"
    assert len(REVIEW_NOTES) <= 4000, len(REVIEW_NOTES)
    print(len(pages), "languages checked")
    return pages


def main(version_id: str, review_from: str | None) -> None:
    pages = check()
    version = asc("GET", f"/v1/appStoreVersions/{version_id}")["data"]["attributes"]
    assert version["platform"] == "MAC_OS", version["platform"]
    there = {l["attributes"]["locale"]: l["id"] for l in asc("GET", f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations?limit=200")["data"]}
    section = {"es-MX": "/es", "es-ES": "/es", "pt-BR": "/pt", "pt-PT": "/pt"}  # the site's homes in other languages

    def write(code: str) -> None:
        t = pages[code]
        attributes = {**t, "supportUrl": f"{SITE}/support", "marketingUrl": f"{SITE}{section.get(code, '/')}?utm_source=app-store&utm_medium=mac-listing"}
        if code in there:
            asc("PATCH", f"/v1/appStoreVersionLocalizations/{there[code]}", {"data": {"type": "appStoreVersionLocalizations", "id": there[code], "attributes": attributes}})
        else:
            asc("POST", "/v1/appStoreVersionLocalizations", {"data": {"type": "appStoreVersionLocalizations", "attributes": {"locale": code, **attributes},
                "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version_id}}}}})

    refused = []
    for code in pages:
        for attempt in (1, 2, 3):  # the store's door answers some writes of a long run with a 500 that the next try passes
            try:
                write(code)
                break
            except SystemExit as error:
                if attempt == 3:
                    refused.append(f"{code}: {error}")
                time.sleep(2 * attempt)
    print("pages written:", len(pages) - len(refused))
    if refused:
        raise SystemExit("refused:\n" + "\n".join(refused))
    if review_from:
        old = asc("GET", f"/v1/appStoreVersions/{review_from}/appStoreReviewDetail")["data"]["attributes"]
        review = {k: old[k] for k in ("contactFirstName", "contactLastName", "contactEmail", "demoAccountName", "demoAccountPassword", "demoAccountRequired")}
        review |= {"contactPhone": "<secret>founder_phone</secret>", "notes": REVIEW_NOTES}
        mine = asc("GET", f"/v1/appStoreVersions/{version_id}/appStoreReviewDetail", ok_codes=(404,)).get("data")
        if mine:
            asc("PATCH", f"/v1/appStoreReviewDetails/{mine['id']}", {"data": {"type": "appStoreReviewDetails", "id": mine["id"], "attributes": review}})
        else:
            asc("POST", "/v1/appStoreReviewDetails", {"data": {"type": "appStoreReviewDetails", "attributes": review,
                "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version_id}}}}})
        print("review contact, demo account and notes written")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
