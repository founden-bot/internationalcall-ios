#!/usr/bin/env python3
"""The App Store event "Phone Call Translator" (badge Major update): live call translation, announced where people search.

  event_translator.py <folder with translate-card.png and translate-details.png>          makes or updates the event
  event_translator.py <folder> --submit                                                   and sends it to Apple

An event's name can be searched for in the App Store, so it says what people look for while the app's own name waits
(Apple locks names during any review). Art: event-art.mjs. Apple's limits: name 30 characters, short 50, long 120.
"""
import hashlib, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing import asc  # noqa: E402

APP, REF = "6841345946", "Phone Call Translator (major update)"
LINK = "https://internationalcall.co/phone-call-translator?app=ios"
PUBLISH, START, END = "2026-12-26T12:00:00Z", "2026-12-27T00:00:00Z", "2027-01-26T00:00:00Z"

EN = ("Phone Call Translator", "You each hear your own language, live", "Turn on “Translate this call” and talk to any phone abroad. Whoever answers is told first. Nothing is recorded.")
T = {
    "en-US": EN, "en-GB": EN, "en-AU": EN, "en-CA": EN,
    "es-MX": ("Traductor de llamadas", "Cada uno oye su propio idioma, en vivo", "Activa «Traducir esta llamada» y habla con cualquier teléfono. Avisamos a quien contesta y no se graba nada."),
    "es-ES": ("Traductor de llamadas", "Cada uno oye su propio idioma, en directo", "Activa «Traducir esta llamada» y habla con cualquier teléfono. Avisamos a quien contesta y no se graba nada."),
    "pt-BR": ("Tradutor de ligações", "Cada um ouve no próprio idioma, ao vivo", "Ative “Traduzir esta ligação” e fale com qualquer telefone. Quem atende é avisado, e nada é gravado."),
    "pt-PT": ("Tradutor de chamadas", "Cada um ouve a sua língua, em direto", "Ative a tradução e fale com qualquer telefone no estrangeiro. Quem atende é avisado, e nada é gravado."),
    "fr-FR": ("Traducteur d’appels", "Chacun entend sa propre langue, en direct", "Activez « Traduire cet appel » et parlez à tout téléphone. La personne est prévenue, rien n’est enregistré."),
    "fr-CA": ("Traducteur d’appels", "Chacun entend sa propre langue, en direct", "Activez « Traduire cet appel » et parlez à tout téléphone. La personne est prévenue, rien n’est enregistré."),
    "de-DE": ("Telefon-Übersetzer", "Jeder hört live seine eigene Sprache", "„Diesen Anruf übersetzen“ einschalten und losreden. Wer abnimmt, wird informiert. Nichts wird aufgezeichnet."),
    "it": ("Traduttore di chiamate", "Ognuno sente la propria lingua, dal vivo", "Attiva “Traduci questa chiamata” e parla con qualsiasi telefono. Chi risponde viene avvisato, nulla è registrato."),
    "nl-NL": ("Telefoontolk", "Ieder hoort live de eigen taal", "Zet ‘Vertaal dit gesprek’ aan en bel elke telefoon. Wie opneemt hoort het eerst, en er wordt niets opgenomen."),
    "pl": ("Tłumacz rozmów telefonicznych", "Każdy na żywo słyszy swój język", "Włącz „Tłumacz tę rozmowę” i dzwoń na każdy telefon. Rozmówca wie o tłumaczeniu, nic nie jest nagrywane."),
    "ja": ("通話翻訳", "お互いに自分の言語でリアルタイムに聞こえます", "「この通話を通訳する」をオンにして海外の電話と会話。相手には最初にお知らせし、録音はしません。"),
    "ko": ("통화 통역", "서로 자기 언어로 실시간으로 듣습니다", "‘이 통화 통역하기’를 켜고 해외 전화와 대화하세요. 상대방에게 먼저 알리며, 녹음하지 않습니다."),
    "id": ("Penerjemah panggilan telepon", "Masing-masing mendengar bahasanya sendiri", "Nyalakan terjemahan lalu telepon nomor mana pun. Penerima diberi tahu lebih dulu, dan tidak ada yang direkam."),
    "ar-SA": ("مترجم المكالمات", "كل طرف يسمع لغته مباشرة", "شغّل ترجمة المكالمة وتحدث مع أي هاتف في الخارج. نُعلم من يجيب أولًا، ولا يُسجَّل أي شيء."),
    "tr": ("Telefon görüşmesi çevirmeni", "Herkes canlı olarak kendi dilini duyar", "Çeviriyi açın ve yurt dışındaki her telefonla konuşun. Yanıtlayana önce haber verilir, hiçbir şey kaydedilmez."),
    "vi": ("Phiên dịch cuộc gọi", "Mỗi người nghe trực tiếp tiếng của mình", "Bật dịch cuộc gọi rồi nói chuyện với mọi số điện thoại. Người nghe được báo trước, không ghi âm gì cả."),
    "th": ("แปลสายโทรศัพท์", "แต่ละฝ่ายได้ยินภาษาของตัวเองแบบสด", "เปิดการแปลแล้วคุยกับโทรศัพท์เบอร์ใดก็ได้ เราแจ้งผู้รับสายก่อน และไม่มีการบันทึกเสียง"),
    "ms": ("Penterjemah panggilan telefon", "Setiap pihak mendengar bahasanya sendiri", "Hidupkan terjemahan dan bercakap dengan mana-mana telefon. Penerima diberitahu dahulu, tiada apa yang dirakam."),
    "ru": ("Переводчик звонков", "Каждый слышит свой язык в реальном времени", "Включите перевод и говорите с любым телефоном. Собеседника предупредят, ничего не записывается."),
    "uk": ("Перекладач дзвінків", "Кожен чує свою мову наживо", "Увімкніть переклад і розмовляйте з будь-яким телефоном. Співрозмовника попередять, нічого не записується."),
    "ro": ("Traducător de apeluri", "Fiecare aude propria limbă, în direct", "Pornește traducerea și vorbește cu orice telefon. Cine răspunde este anunțat, iar nimic nu se înregistrează."),
    "sv": ("Samtalsöversättare", "Var och en hör sitt eget språk, live", "Slå på översättningen och prata med vilken telefon som helst. Den som svarar får veta det, inget spelas in."),
    "da": ("Opkaldsoversætter", "I hører hver jeres eget sprog, live", "Slå oversættelsen til, og tal med enhver telefon. Den, der svarer, får det at vide, og intet optages."),
    "no": ("Samtaleoversetter", "Hver hører sitt eget språk, direkte", "Slå på oversettelsen og snakk med hvilken som helst telefon. Den som svarer får beskjed, ingenting tas opp."),
    "fi": ("Puhelutulkki", "Kumpikin kuulee omaa kieltään reaaliajassa", "Kytke käännös päälle ja puhu mihin tahansa puhelimeen. Vastaajalle kerrotaan siitä, eikä mitään tallenneta."),
    "cs": ("Překladač hovorů", "Každý živě slyší svůj jazyk", "Zapněte překlad a mluvte s kýmkoli na telefonu. Kdo to zvedne, dozví se to předem. Nic se nenahrává."),
    "sk": ("Prekladač hovorov", "Každý naživo počuje svoj jazyk", "Zapnite preklad a hovorte s kýmkoľvek na telefóne. Kto zdvihne, dozvie sa to vopred. Nič sa nenahráva."),
    "hu": ("Telefonhívás-tolmács", "Mindenki élőben a saját nyelvét hallja", "Kapcsolja be a fordítást, és beszéljen bármely telefonnal. A hívott fél tud róla, és semmit sem rögzítünk."),
    "el": ("Μεταφραστής κλήσεων", "Ο καθένας ακούει ζωντανά τη γλώσσα του", "Ενεργοποιήστε τη μετάφραση και μιλήστε με κάθε τηλέφωνο. Όποιος απαντά ενημερώνεται, τίποτα δεν καταγράφεται."),
    "he": ("מתרגם שיחות טלפון", "כל צד שומע את השפה שלו בזמן אמת", "מפעילים את התרגום ומדברים עם כל טלפון בחו״ל. מי שעונה מקבל הודעה על כך, ושום דבר לא מוקלט."),
    "hr": ("Prevoditelj poziva", "Svatko uživo čuje svoj jezik", "Uključite prijevod i razgovarajte sa svakim telefonom. Tko se javi, dozna za to, a ništa se ne snima."),
    "ca": ("Traductor de trucades", "Cadascú sent la seva llengua, en directe", "Activa la traducció i parla amb qualsevol telèfon. Avisem qui contesta i no es grava res."),
    "sl-SI": ("Prevajalnik klicev", "Vsak v živo sliši svoj jezik", "Vklopite prevod in govorite s katerim koli telefonom. Kdor se oglasi, izve za to, nič pa se ne snema."),
    "hi": ("फ़ोन कॉल अनुवादक", "हर कोई लाइव अपनी भाषा सुनता है", "अनुवाद चालू करें और विदेश के किसी भी फ़ोन से बात करें। उठाने वाले को पहले बताया जाता है, कुछ रिकॉर्ड नहीं होता।"),
    "zh-Hant": ("電話翻譯", "雙方即時聽到自己的語言", "開啟通話翻譯，與國外任何電話交談。接聽者會先得知有翻譯，通話不會錄音。"),
    "zh-Hans": ("电话翻译", "双方实时听到自己的语言", "开启通话翻译，与国外任何电话交谈。接听者会先得知有翻译，通话不会录音。"),
}


def check() -> None:
    bad = [(k, [len(x) for x in v]) for k, v in T.items() if any(len(x) > n for x, n in zip(v, (30, 50, 120)))]
    if bad:
        raise SystemExit(f"too long: {bad}")


def event() -> str:
    had = next((e for e in asc("GET", f"/v1/apps/{APP}/appEvents?limit=50")["data"] if e["attributes"]["referenceName"] == REF), None)
    if had:
        return had["id"]
    # The same countries as our January event: everywhere the app is sold.
    lands = asc("GET", "/v1/appEvents/6849482946")["data"]["attributes"]["territorySchedules"][0]["territories"]
    return asc("POST", "/v1/appEvents", {"data": {"type": "appEvents", "attributes": {
        "referenceName": REF, "badge": "MAJOR_UPDATE", "deepLink": LINK, "purchaseRequirement": "IN_APP_PURCHASE", "primaryLocale": "en-US",
        "priority": "HIGH", "purpose": "APPROPRIATE_FOR_ALL_USERS",
        "territorySchedules": [{"territories": lands, "publishStart": PUBLISH, "eventStart": START, "eventEnd": END}]},
        "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})["data"]["id"]


def language(eid: str, had: dict, locale: str, folder: str) -> str:
    name, short, long = T[locale]
    words = {"name": name, "shortDescription": short, "longDescription": long}
    if locale in had:
        lid = had[locale]
        asc("PATCH", f"/v1/appEventLocalizations/{lid}", {"data": {"type": "appEventLocalizations", "id": lid, "attributes": words}})
    else:
        lid = asc("POST", "/v1/appEventLocalizations", {"data": {"type": "appEventLocalizations", "attributes": {"locale": locale, **words},
                  "relationships": {"appEvent": {"data": {"type": "appEvents", "id": eid}}}}})["data"]["id"]
    held = {s["attributes"]["appEventAssetType"] for s in asc("GET", f"/v1/appEventLocalizations/{lid}/appEventScreenshots")["data"]}
    for file, kind in (("translate-card.png", "EVENT_CARD"), ("translate-details.png", "EVENT_DETAILS_PAGE")):
        if kind in held:
            continue
        data = open(os.path.join(folder, file), "rb").read()
        shot = asc("POST", "/v1/appEventScreenshots", {"data": {"type": "appEventScreenshots",
                   "attributes": {"fileName": file, "fileSize": len(data), "appEventAssetType": kind},
                   "relationships": {"appEventLocalization": {"data": {"type": "appEventLocalizations", "id": lid}}}}})["data"]
        for op in shot["attributes"]["uploadOperations"]:
            urllib.request.urlopen(urllib.request.Request(op["url"], data=data[op["offset"]:op["offset"] + op["length"]], method=op["method"],
                                   headers={h["name"]: h["value"] for h in op.get("requestHeaders") or []}), timeout=120).read()
        asc("PATCH", f"/v1/appEventScreenshots/{shot['id']}", {"data": {"type": "appEventScreenshots", "id": shot["id"], "attributes": {"uploaded": True}}})
    return locale


if __name__ == "__main__":
    check()
    eid = event()
    had = {l["attributes"]["locale"]: l["id"] for l in asc("GET", f"/v1/appEvents/{eid}/localizations?limit=60")["data"]}
    with ThreadPoolExecutor(6) as pool:
        print("event", eid, len(list(pool.map(lambda l: language(eid, had, l, sys.argv[1]), T))), "languages")
    if "--submit" in sys.argv:
        # Apple holds at most two iPhone submissions in review at once, and one submission carries many events. A send it
        # refuses for that limit leaves its draft behind with the event in it, so an open draft is used before a new one.
        drafts = asc("GET", f"/v1/reviewSubmissions?filter[app]={APP}&filter[platform]=IOS&filter[state]=READY_FOR_REVIEW")["data"]
        sid = drafts[0]["id"] if drafts else asc("POST", "/v1/reviewSubmissions", {"data": {"type": "reviewSubmissions", "attributes": {"platform": "IOS"},
                  "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})["data"]["id"]
        asc("POST", "/v1/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems", "relationships": {
            "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": sid}}, "appEvent": {"data": {"type": "appEvents", "id": eid}}}}},
            ok_codes=(409,))
        print("sent", sid, asc("PATCH", f"/v1/reviewSubmissions/{sid}", {"data": {"type": "reviewSubmissions", "id": sid, "attributes": {"submitted": True}}})["data"]["attributes"]["state"])
