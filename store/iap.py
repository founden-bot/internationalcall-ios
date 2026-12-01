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
    # product id, credit (USD), US price, App Store name (<= 30), description (<= 45)
    ("co.internationalcall.credit_5", 5, "7.99", "$5 calling credit", "Adds $5 of calling credit to your account"),
    ("co.internationalcall.credit_10", 10, "14.99", "$10 calling credit", "Adds $10 of calling credit to your account"),
    ("co.internationalcall.credit_20", 20, "29.99", "$20 calling credit", "Adds $20 of calling credit to your account"),
    ("co.internationalcall.credit_50", 50, "74.99", "$50 calling credit", "Adds $50 of calling credit to your account"),
]
# The pack's name and description on Apple's purchase sheet in the buyer's language (<= 30 and <= 45 characters).
OTHER_LANGUAGES = {
    "es-MX": ("${n} de saldo para llamar", "Agrega ${n} de saldo para llamar a tu cuenta"),
    "es-ES": ("${n} de saldo para llamar", "Añade ${n} de saldo para llamar a tu cuenta"),
    "pt-BR": ("${n} de crédito para ligar", "Adiciona ${n} de crédito à sua conta"),
    "fr-FR": ("${n} de crédit d'appel", "Ajoute ${n} de crédit d'appel à votre compte"),
}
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


def ensure(app_id: str, pid: str, credit: int, price: str, name: str, desc: str, have: dict, terr: list) -> str:
    if pid in have:
        iap_id = have[pid]["id"]
    else:
        iap_id = asc("POST", "/v2/inAppPurchases", {"data": {"type": "inAppPurchases", "attributes": {
            "name": name, "productId": pid, "inAppPurchaseType": "CONSUMABLE", "reviewNote": REVIEW_NOTE,
            "familySharable": False}, "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}})["data"]["id"]
        print("created", pid, iap_id)
    locs = asc("GET", f"/v2/inAppPurchases/{iap_id}/inAppPurchaseLocalizations").get("data", [])
    en = next((l for l in locs if l["attributes"]["locale"] == "en-US"), None)
    if en:
        asc("PATCH", f"/v1/inAppPurchaseLocalizations/{en['id']}", {"data": {"type": "inAppPurchaseLocalizations",
            "id": en["id"], "attributes": {"name": name, "description": desc}}})
    else:
        asc("POST", "/v1/inAppPurchaseLocalizations", {"data": {"type": "inAppPurchaseLocalizations",
            "attributes": {"locale": "en-US", "name": name, "description": desc},
            "relationships": {"inAppPurchaseV2": {"data": {"type": "inAppPurchases", "id": iap_id}}}}})
    for locale, (lname, ldesc) in OTHER_LANGUAGES.items():
        lname, ldesc = lname.replace("${n}", f"${credit}"), ldesc.replace("${n}", f"${credit}")
        assert len(lname) <= 30 and len(ldesc) <= 45, (locale, lname, ldesc)
        mine = next((l for l in locs if l["attributes"]["locale"] == locale), None)
        if mine:
            asc("PATCH", f"/v1/inAppPurchaseLocalizations/{mine['id']}", {"data": {"type": "inAppPurchaseLocalizations",
                "id": mine["id"], "attributes": {"name": lname, "description": ldesc}}})
        else:
            asc("POST", "/v1/inAppPurchaseLocalizations", {"data": {"type": "inAppPurchaseLocalizations",
                "attributes": {"locale": locale, "name": lname, "description": ldesc},
                "relationships": {"inAppPurchaseV2": {"data": {"type": "inAppPurchases", "id": iap_id}}}}})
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
    print(pid, "->", f"${credit} credit at ${price}, proceeds {point['attributes'].get('proceeds')}")
    return iap_id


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
    if "--screenshot" in sys.argv:
        png = sys.argv[sys.argv.index("--screenshot") + 1]
        for i in ids:
            review_screenshot(i, png)
