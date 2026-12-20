#!/usr/bin/env python3
"""The iPhone app's calling-credit packs as App Store in-app purchases (consumables), through the App Store Connect API.

  iap.py <app-apple-id>                       # create or update the four packs: names, prices, countries
  iap.py <app-apple-id> --screenshot <png>    # also give each pack App Review's screenshot of the credit screen

The product ids and the credit each buys are the server's (apps/app/src/lib/calling/apple-iap.server.ts,
APPLE_CREDIT_PACKS): keep the two in step. Prices are set for Apple's 30% commission, so what Apple pays covers the
credit, which already carries the site's one margin (Apple then sets each storefront's price from the US one, taxes
and exchange included).
"""
import hashlib, json, os, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing import asc  # noqa: E402

PACKS = [
    # product id, credit (USD), US price, App Store name (<= 30), description (<= 45), promo png basename
    # No prices or currency symbols in display names, descriptions, or promo images (Apple Guideline 2.3.2).
    ("co.internationalcall.credit_5", 5, "7.99", "Starter Calling Credit", "Pay-as-you-go credit for calls abroad", "credit_5.png"),
    ("co.internationalcall.credit_10", 10, "14.99", "Standard Calling Credit", "Extra calling credit that never expires", "credit_10.png"),
    ("co.internationalcall.credit_20", 20, "29.99", "Plus Calling Credit", "More calling credit for regular calls abroad", "credit_20.png"),
    ("co.internationalcall.credit_50", 50, "74.99", "Max Calling Credit", "Our largest calling credit pack, no expiry", "credit_50.png"),
]
# The pack's name and description on Apple's purchase sheet and promoted App Store card (<= 30 and <= 45 characters).
OTHER_LANGUAGES = {
    "co.internationalcall.credit_5": {
        "es-MX": ("Saldo Inicial para Llamar", "Saldo prepago para llamadas al extranjero"),
        "es-ES": ("Saldo Inicial para Llamar", "Saldo prepago para llamadas al extranjero"),
        "pt-BR": ("Crédito Inicial para Ligar", "Crédito pré-pago para ligações internacionais"),
        "fr-FR": ("Crédit d'appel Starter", "Crédit prépayé pour appeler à l'étranger"),
    },
    "co.internationalcall.credit_10": {
        "es-MX": ("Saldo Estándar para Llamar", "Más saldo para llamar que nunca vence"),
        "es-ES": ("Saldo Estándar para Llamar", "Más saldo para llamar que nunca caduca"),
        "pt-BR": ("Crédito Padrão para Ligar", "Mais crédito para ligar que nunca expira"),
        "fr-FR": ("Crédit d'appel Standard", "Plus de crédit d'appel sans expiration"),
    },
    "co.internationalcall.credit_20": {
        "es-MX": ("Saldo Plus para Llamar", "Saldo amplio para llamar desde el extranjero"),
        "es-ES": ("Saldo Plus para Llamar", "Saldo amplio para llamar desde el extranjero"),
        "pt-BR": ("Crédito Plus para Ligar", "Crédito extra para chamadas do exterior"),
        "fr-FR": ("Crédit d'appel Plus", "Crédit étendu pour vos appels à l'étranger"),
    },
    "co.internationalcall.credit_50": {
        "es-MX": ("Saldo Máximo para Llamar", "Nuestro paquete más grande, sin vencimiento"),
        "es-ES": ("Saldo Máximo para Llamar", "Nuestro paquete más grande, sin caducidad"),
        "pt-BR": ("Crédito Máximo para Ligar", "Nosso maior pacote de crédito, sem validade"),
        "fr-FR": ("Crédit d'appel Max", "Notre plus grand pack, sans date d’expiration"),
    },
}
# The same four tiers on the store page and on Apple's confirmation sheet.
# Each value is in PACKS order. Currency and price are supplied by StoreKit.
PACK_LABELS = {
    "tr": (
        ("Başlangıç Arama Kredisi", "Yurt dışını aramak için ön ödemeli kredi"),
        ("Standart Arama Kredisi", "Süresi dolmayan ek arama kredisi"),
        ("Plus Arama Kredisi", "Sık arayanlar için daha fazla kredi"),
        ("Max Arama Kredisi", "En büyük arama kredisi paketimiz"),
    ),
    "nl-NL": (
        ("Beltegoed Start", "Prepaid beltegoed voor het buitenland"),
        ("Beltegoed Standaard", "Extra beltegoed dat niet verloopt"),
        ("Beltegoed Plus", "Meer tegoed voor wie vaak belt"),
        ("Beltegoed Max", "Ons grootste beltegoed, onbeperkt geldig"),
    ),
    "da": (
        ("Taletid Start", "Forudbetalt taletid til udlandet"),
        ("Taletid Standard", "Ekstra taletid uden udløbsdato"),
        ("Taletid Plus", "Mere taletid til dig, der ringer ofte"),
        ("Taletid Max", "Vores største taletidspakke uden udløbsdato"),
    ),
    "sv": (
        ("Samtalssaldo Start", "Förbetalt saldo för utlandssamtal"),
        ("Samtalssaldo Standard", "Extra saldo utan utgångsdatum"),
        ("Samtalssaldo Plus", "Mer saldo för dig som ringer ofta"),
        ("Samtalssaldo Max", "Vårt största paket utan utgångsdatum"),
    ),
    "id": (
        ("Pulsa Telepon Pemula", "Pulsa prabayar untuk menelepon ke luar negeri"),
        ("Pulsa Telepon Standar", "Pulsa tambahan tanpa tanggal kedaluwarsa"),
        ("Pulsa Telepon Plus", "Lebih banyak pulsa untuk panggilan rutin"),
        ("Pulsa Telepon Max", "Paket pulsa terbesar tanpa kedaluwarsa"),
    ),
    "ar-SA": (
        ("رصيد مكالمات البداية", "رصيد مسبق الدفع للمكالمات الدولية"),
        ("رصيد المكالمات العادي", "رصيد إضافي بلا تاريخ انتهاء"),
        ("رصيد مكالمات بلس", "رصيد أكبر لمن يتصلون بانتظام"),
        ("رصيد مكالمات ماكس", "أكبر باقة رصيد لدينا بلا تاريخ انتهاء"),
    ),
    "hi": (
        ("स्टार्टर कॉल क्रेडिट", "विदेश में कॉल के लिए प्रीपेड क्रेडिट"),
        ("स्टैंडर्ड कॉल क्रेडिट", "अतिरिक्त क्रेडिट जो कभी समाप्त नहीं होता"),
        ("प्लस कॉल क्रेडिट", "नियमित कॉल के लिए ज़्यादा क्रेडिट"),
        ("मैक्स कॉल क्रेडिट", "हमारा सबसे बड़ा कॉल क्रेडिट पैक"),
    ),
    "de-DE": (
        ("Start-Guthaben", "Prepaid-Guthaben für Anrufe ins Ausland"),
        ("Standard-Guthaben", "Zusätzliches Guthaben, das nicht verfällt"),
        ("Plus-Guthaben", "Mehr Guthaben für regelmäßige Anrufe"),
        ("Max-Guthaben", "Unser größtes Guthabenpaket ohne Ablaufdatum"),
    ),
    "ms": (
        ("Kredit Panggilan Asas", "Kredit prabayar untuk panggilan antarabangsa"),
        ("Kredit Panggilan Standard", "Kredit tambahan tanpa tarikh luput"),
        ("Kredit Panggilan Plus", "Lebih kredit untuk panggilan kerap"),
        ("Kredit Panggilan Max", "Pek kredit terbesar tanpa tarikh luput"),
    ),
    "vi": (
        ("Tín dụng gọi điện Khởi đầu", "Trả trước để gọi điện quốc tế"),
        ("Tín dụng gọi điện Tiêu chuẩn", "Thêm tín dụng gọi điện không hết hạn"),
        ("Tín dụng gọi điện Plus", "Thêm tín dụng cho người thường xuyên gọi"),
        ("Tín dụng gọi điện Max", "Gói tín dụng lớn nhất, không hết hạn"),
    ),
}
for language, translations in PACK_LABELS.items():
    if len(translations) != len(PACKS) or len({name for name, _ in translations}) != len(PACKS):
        raise ValueError(f"{language}: each credit pack needs its own name")
    for pack, label in zip(PACKS, translations):
        OTHER_LANGUAGES[pack[0]][language] = label


EDITABLE = ("PREPARE_FOR_SUBMISSION", "READY_TO_SUBMIT", "DEVELOPER_ACTION_NEEDED", "REJECTED", "DEVELOPER_REJECTED")
REVIEW_NOTE = ("Consumable calling credit. Signed in (demo account in the app's review notes), tap Call on a number the "
               "balance does not cover, or Add credit in the Account tab: the credit screen lists the four packs. Buying "
               "one adds its credit to the account at once, shown as the balance, and calls spend it per minute.")


def existing(app_id: str) -> dict:
    out = {}
    path = f"/v1/apps/{app_id}/inAppPurchasesV2?limit=200"
    for p in asc("GET", path).get("data", []):
        out[p["attributes"]["productId"]] = p
    return out


def territories() -> list:
    return [t["id"] for t in asc("GET", "/v1/territories?limit=200")["data"]]


def ensure(app_id: str, pid: str, credit: int, price: str, name: str, desc: str, promo_file: str, have: dict, terr: list) -> str:
    assert len(name) <= 30 and len(desc) <= 45, (pid, name, desc)
    if pid in have:
        iap_id = have[pid]["id"]
        if have[pid]["attributes"].get("name") != name:
            asc("PATCH", f"/v2/inAppPurchases/{iap_id}", {"data": {"type": "inAppPurchases", "id": iap_id,
                "attributes": {"name": name}}})
    else:
        iap_id = asc("POST", "/v2/inAppPurchases", {"data": {"type": "inAppPurchases", "attributes": {
            "name": name, "productId": pid, "inAppPurchaseType": "CONSUMABLE", "reviewNote": REVIEW_NOTE,
            "familySharable": False}, "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}})["data"]["id"]
        print("created", pid, iap_id)
    sync_labels(ensure_draft_version(iap_id), pid)
    # The US price; Apple derives every other storefront's.
    points = asc("GET", f"/v2/inAppPurchases/{iap_id}/pricePoints?filter[territory]=USA&limit=800")["data"]
    point = next(p for p in points if p["attributes"]["customerPrice"] == price)
    asc("POST", "/v1/inAppPurchasePriceSchedules", {"data": {"type": "inAppPurchasePriceSchedules", "relationships": {
        "inAppPurchase": {"data": {"type": "inAppPurchases", "id": iap_id}},
        "baseTerritory": {"data": {"type": "territories", "id": "USA"}},
        "manualPrices": {"data": [{"type": "inAppPurchasePrices", "id": "${p0}"}]}}},
        "included": [{"type": "inAppPurchasePrices", "id": "${p0}", "attributes": {"startDate": None},
                      "relationships": {"inAppPurchasePricePoint": {"data": {"type": "inAppPurchasePricePoints", "id": point["id"]}}}}]})
    asc("POST", "/v1/inAppPurchaseAvailabilities", {"data": {"type": "inAppPurchaseAvailabilities",
        "attributes": {"availableInNewTerritories": True}, "relationships": {
            "inAppPurchase": {"data": {"type": "inAppPurchases", "id": iap_id}},
            "availableTerritories": {"data": [{"type": "territories", "id": t} for t in terr if t != "CHN"]}}}})
    print(pid, "->", f"{name} (${credit} credit at ${price}, proceeds {point['attributes'].get('proceeds')})")
    return iap_id


def ensure_draft_version(iap_id: str) -> str:
    versions = asc("GET", f"/v2/inAppPurchases/{iap_id}/versions")["data"]
    draft = next(
        (v for v in versions if v["attributes"].get("state") in EDITABLE),
        None,
    )
    if draft:
        return draft["id"]
    return asc("POST", "/v1/inAppPurchaseVersions", {
        "data": {
            "type": "inAppPurchaseVersions",
            "relationships": {"inAppPurchase": {"data": {"type": "inAppPurchases", "id": iap_id}}},
        }
    })["data"]["id"]


def sync_labels(vid: str, pid: str) -> int:
    """Edit a specific draft only. Store artwork and metadata do not change live pricing or availability."""
    version = asc("GET", f"/v1/inAppPurchaseVersions/{vid}?include=localizations&limit[localizations]=50")
    if version["data"]["attributes"]["state"] not in EDITABLE:
        raise ValueError("This purchase version is locked for review or already approved")
    labels = {row["attributes"]["locale"]: row for row in version.get("included", [])
              if row["type"] == "inAppPurchaseLocalizations"}
    if len(labels) != version["data"]["relationships"]["localizations"]["meta"]["paging"]["total"]:
        raise ValueError("Incomplete localization read")
    pack = next(pack for pack in PACKS if pack[0] == pid)
    desired = {"en-US": (pack[3], pack[4]), **OTHER_LANGUAGES[pid]}
    for locale, (name, desc) in desired.items():
        if not (0 < len(name) <= 30 and 0 < len(desc) <= 45):
            raise ValueError(f"Check the name and description lengths for {locale} on {pid}")
    changed = 0
    for locale, (name, desc) in desired.items():
        attrs = {"name": name, "description": desc}
        row = labels.get(locale)
        if row:
            if all(row["attributes"][key] == value for key, value in attrs.items()):
                continue
            asc("PATCH", f"/v2/inAppPurchaseLocalizations/{row['id']}", {"data": {
                "type": row["type"], "id": row["id"], "attributes": attrs}})
        else:
            asc("POST", "/v2/inAppPurchaseLocalizations", {"data": {"type": "inAppPurchaseLocalizations",
                "attributes": {"locale": locale, **attrs},
                "relationships": {"version": {"data": {"type": "inAppPurchaseVersions", "id": vid}}}}})
        changed += 1
    return changed


def promo_image(iap_id: str, png: str, version_id: str | None = None) -> str:
    vid = version_id or ensure_draft_version(iap_id)
    data = open(png, "rb").read()
    det = asc("GET", f"/v1/inAppPurchaseVersions/{vid}?include=image,images")
    if det["data"]["attributes"]["state"] not in EDITABLE:
        raise ValueError("Only replace artwork on an editable purchase draft")
    for img in [x for x in det.get("included", []) if x["type"] == "inAppPurchaseImages"]:
        asc("DELETE", f"/v2/inAppPurchaseImages/{img['id']}")
    created = asc("POST", "/v2/inAppPurchaseImages", {"data": {"type": "inAppPurchaseImages",
        "attributes": {"fileName": os.path.basename(png), "fileSize": len(data)},
        "relationships": {"version": {"data": {"type": "inAppPurchaseVersions", "id": vid}}}}})["data"]
    for op in created["attributes"]["uploadOperations"]:
        req = urllib.request.Request(op["url"], data=data[op["offset"]:op["offset"] + op["length"]], method=op["method"],
                                     headers={h["name"]: h["value"] for h in op.get("requestHeaders") or []})
        urllib.request.urlopen(req, timeout=120).read()
    patched = asc("PATCH", f"/v2/inAppPurchaseImages/{created['id']}", {"data": {
        "type": "inAppPurchaseImages", "id": created["id"],
        "attributes": {"uploaded": True}}})["data"]
    print("promo image", os.path.basename(png), "for", iap_id, "->", patched["attributes"].get("assetDeliveryState"))
    return created["id"]


def review_screenshot(iap_id: str, png: str) -> None:
    data = open(png, "rb").read()
    current = asc("GET", f"/v2/inAppPurchases/{iap_id}/appStoreReviewScreenshot", ok_codes=(404,))
    if current.get("data"):
        asc("DELETE", f"/v1/inAppPurchaseAppStoreReviewScreenshots/{current['data']['id']}")
    shot = asc("POST", "/v1/inAppPurchaseAppStoreReviewScreenshots", {"data": {"type": "inAppPurchaseAppStoreReviewScreenshots",
        "attributes": {"fileName": os.path.basename(png), "fileSize": len(data)},
        "relationships": {"inAppPurchaseV2": {"data": {"type": "inAppPurchases", "id": iap_id}}}}})["data"]
    for op in shot["attributes"]["uploadOperations"]:
        req = urllib.request.Request(op["url"], data=data[op["offset"]:op["offset"] + op["length"]], method=op["method"],
                                     headers={h["name"]: h["value"] for h in op.get("requestHeaders") or []})
        urllib.request.urlopen(req, timeout=120).read()
    asc("PATCH", f"/v1/inAppPurchaseAppStoreReviewScreenshots/{shot['id']}", {"data": {
        "type": "inAppPurchaseAppStoreReviewScreenshots", "id": shot["id"],
        "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
    print("review screenshot for", iap_id)


if __name__ == "__main__":
    app = sys.argv[1]
    have = existing(app)
    terr = territories()
    ids = [ensure(app, *pack, have, terr) for pack in PACKS]
    if "--promo-dir" in sys.argv:
        pdir = sys.argv[sys.argv.index("--promo-dir") + 1]
        for iap_id, pack in zip(ids, PACKS):
            promo_image(iap_id, os.path.join(pdir, pack[5]))
    if "--screenshot" in sys.argv:
        png = sys.argv[sys.argv.index("--screenshot") + 1]
        for i in ids:
            review_screenshot(i, png)
