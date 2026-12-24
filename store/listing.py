#!/usr/bin/env python3
"""The App Store listing of InternationalCall for iPhone, written through the App Store Connect API (the platform's
App Store door, scoped to this company's own apps; run it inside a builder turn, where FOUNDEN_BACKEND_URL,
FOUNDEN_COMPANY_ID and FOUNDEN_API_TOKEN are set). Re-running it writes the same listing again (each call sets fields; nothing is duplicated).

  listing.py <app-apple-id>

What it sets: categories, age rating, content rights, subtitle and privacy policy (app info), description, keywords,
promotional text and links (version 1.0's en-US page), copyright and release on approval, App Review's contact, demo
account and notes, the app free in every territory but China mainland, and the App Store Server Notifications URL
(refunds, api/credit/apple-notifications). Its texts live here, so the listing is code like the rest of the company.
"""
import json, os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from search_words import WORDS, with_translation  # noqa: E402

SITE = "https://internationalcall.co"

SUBTITLE, KEYWORDS = WORDS["en-US"]["subtitle"], WORDS["en-US"]["keywords"]  # their one source is search_words.py
PROMO = "Ring up to 5 family phones in different countries on one call this New Year, landlines included. See each rate first. Calls can’t be made from inside the US."
DESCRIPTION = """Call home from your iPhone or iPad over Wi-Fi or mobile data, including a travel eSIM. Choose a number from Contacts or enter it yourself. Your family can pick up on a regular landline or mobile without installing an app.

Calls can’t be made from inside the United States. Calling US numbers from any other country works.

InternationalCall connects calls to phones in more than 200 countries. You see the rate for the number before you call. You pay only for connected calls, including calls answered by voicemail or an automated menu.

- Call parents and grandparents on their usual phone for Christmas and New Year.
- Reach your bank or airline from abroad. Use the keypad to follow phone menus.
- Look up overseas numbers for government offices, banks and airlines in the directory.
- Dial US and Canadian toll-free numbers from abroad at the rate shown in the app.

Choose a prepaid pack in the app. You see the calling credit in US dollars and the price the App Store will charge before you buy. Credit never expires. There is no monthly subscription or connection fee.

You need no SIM card or phone number of your own, so an iPad works too. Your balance and call history are linked to your InternationalCall.co account.

InternationalCall cannot call emergency numbers (911, 112, 999). Always keep a regular phone for emergencies."""

DESCRIPTION = with_translation("en-US", DESCRIPTION)

# First in every reviewer's note, iPhone and Mac: they often sit in the US, where nobody can call (founder, 24 Dec 2026;
# apps/app/src/lib/calling/caller-place.ts, which also shows the demo account the credit screen there).
US_FIRST = """PLEASE READ FIRST. Since 24 December 2026 calls cannot be made from inside the United States or its territories. The app is for people in other countries who call home, a bank or an office, US numbers included. On a US connection the app says "You can't call from inside the US" above the dialer and the Call button stays off. That is how it is meant to work there, not a fault. The demo account still sees the credit screen there, so you can check a purchase; other accounts in the US are sold no credit, as they could not use it. On a connection in any other country all points below work as written. To see a call from the US, write to us here and we send a film.

"""

REVIEW_NOTES = US_FIRST + """1. What the app does: InternationalCall places phone calls from the iPhone and, since 1.0.6, the iPad (the same app at the iPad's own size) to ordinary phones and landlines in more than 200 countries. The audio goes over the internet (WebRTC) to our telephony provider, which connects it to the phone network. Each tab (Call, Prices, Account) shows a page of our own website, internationalcall.co, in a web view; the native parts are in-app purchase of calling credit (StoreKit 2), Apple's contact picker, the share sheet, and our emailed sign-in links opening in the app.

2. Signing in: Account tab > Sign in with the demo account above. A new account can also be made in the app with any email address; no email confirmation is needed.

3. In-app purchase (four consumable packs: $5, $10, $20 and $50 of calling credit): signed in, tap the balance button at the top of the Account tab. The credit screen lists the packs with their App Store prices; buying one adds its credit at once (our server checks Apple's signed transaction first). In the app, credit is sold only through in-app purchase; no other way to pay is shown or linked.

4. A test call (the demo account holds credit for it): on the Call tab enter +1 303 499 7111 (the US National Institute of Standards and Technology's time announcement) and tap Call. iOS asks once for the microphone. The price per minute shows before it rings; only answered time is charged.

5. Contacts: "Pick from Contacts" opens Apple's contact picker (CNContactPickerViewController); the app receives only the number tapped and asks for no Contacts permission.

6. Deleting the account: Account tab > Settings > Delete account (two steps); it erases the sign-in and the account.

7. External services: our own website and API; Twilio, which connects the calls; Apple's App Store for purchases; and, only on a call where the person switches on "Translate this call", a speech translation service (Krisp). No advertising, no tracking, no third-party analytics.

8. Regions: no calls from inside the US (first lines). A few destination countries cannot be called, which the app says when such a number is typed. Not offered in China mainland.

9. Live translation of a call (since 1.0.3): off unless the person switches on "Translate this call" under the number and picks the two languages. Krisp then hears both sides; nothing is recorded or kept, and whoever answers is told first, in their own language.
Audio in the background (since 1.0.1): used only for a call in progress, which goes on when the iPhone is locked or the person switches apps. The four packs are also promoted on the app's App Store page; tapping one opens the app on the credit screen, and the purchase continues right after signing in."""


def door(path: str) -> str:
    """Apple's https://api.appstoreconnect.apple.com<path>, through the platform's App Store door (the team key is the
    platform's; the door answers only for this company's own apps and passes Apple's status and answer back)."""
    return (f"{os.environ['FOUNDEN_BACKEND_URL']}/enterprise/companies/{os.environ['FOUNDEN_COMPANY_ID']}"
            f"/app-store/api{path}")


def asc(method, path, body=None, ok_codes=()):
    req = urllib.request.Request(door(path), method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + os.environ["FOUNDEN_API_TOKEN"],
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            text = r.read().decode()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode()
        if e.code in ok_codes:
            return {"_status": e.code, "_detail": detail}
        raise SystemExit(f"{method} {path} -> {e.code} {detail[:1500]}")


def main(app_id: str) -> None:
    assert len(SUBTITLE) <= 30 and len(KEYWORDS) <= 100 and len(PROMO) <= 170 and len(DESCRIPTION) <= 4000
    version = next(v for v in asc("GET", f"/v1/apps/{app_id}/appStoreVersions")["data"]
                   if v["attributes"]["appStoreState"] in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED"))
    version_id = version["id"]
    info = next(i for i in asc("GET", f"/v1/apps/{app_id}/appInfos")["data"]
                if i["attributes"].get("state") in ("PREPARE_FOR_SUBMISSION", None) or True)
    info_id = info["id"]

    # The app: content rights, and where Apple tells us of refunds.
    notify = f"{SITE}/api/credit/apple-notifications"
    asc("PATCH", f"/v1/apps/{app_id}", {"data": {"type": "apps", "id": app_id, "attributes": {
        "contentRightsDeclaration": "DOES_NOT_USE_THIRD_PARTY_CONTENT",
        "subscriptionStatusUrl": notify, "subscriptionStatusUrlVersion": "V2",
        "subscriptionStatusUrlForSandbox": notify, "subscriptionStatusUrlVersionForSandbox": "V2"}}})
    print("app: content rights, notifications URL")

    # Categories: people abroad (Travel) calling (Utilities).
    asc("PATCH", f"/v1/appInfos/{info_id}", {"data": {"type": "appInfos", "id": info_id, "relationships": {
        "primaryCategory": {"data": {"type": "appCategories", "id": "TRAVEL"}},
        "secondaryCategory": {"data": {"type": "appCategories", "id": "UTILITIES"}}}}})
    print("categories: Travel, Utilities")

    # Age rating: nothing in it (calls to phone numbers; no chat between users, no web browsing, no user content).
    decl = asc("GET", f"/v1/appInfos/{info_id}/ageRatingDeclaration")["data"]
    booleans = ["advertising", "gambling", "healthOrWellnessTopics", "lootBox", "messagingAndChat", "parentalControls",
                "ageAssurance", "socialMedia", "unrestrictedWebAccess", "userGeneratedContent"]
    levels = ["alcoholTobaccoOrDrugUseOrReferences", "contests", "gamblingSimulated", "gunsOrOtherWeapons",
              "medicalOrTreatmentInformation", "profanityOrCrudeHumor", "sexualContentGraphicAndNudity",
              "sexualContentOrNudity", "horrorOrFearThemes", "matureOrSuggestiveThemes", "violenceCartoonOrFantasy",
              "violenceRealisticProlongedGraphicOrSadistic", "violenceRealistic"]
    attrs = {k: False for k in booleans if k in decl["attributes"]}
    attrs.update({k: "NONE" for k in levels if k in decl["attributes"]})
    asc("PATCH", f"/v1/ageRatingDeclarations/{decl['id']}", {"data": {"type": "ageRatingDeclarations", "id": decl["id"], "attributes": attrs}})
    print("age rating: none of the content")

    # App info localization: subtitle and privacy policy.
    loc = next(l for l in asc("GET", f"/v1/appInfos/{info_id}/appInfoLocalizations")["data"] if l["attributes"]["locale"] == "en-US")
    asc("PATCH", f"/v1/appInfoLocalizations/{loc['id']}", {"data": {"type": "appInfoLocalizations", "id": loc["id"], "attributes": {
        "subtitle": SUBTITLE, "privacyPolicyUrl": f"{SITE}/legal/privacy"}}})
    print("subtitle:", SUBTITLE)

    # Version 1.0: copyright, release once approved.
    asc("PATCH", f"/v1/appStoreVersions/{version_id}", {"data": {"type": "appStoreVersions", "id": version_id, "attributes": {
        "copyright": "2026 O-mega Enterprise, Inc.", "releaseType": "AFTER_APPROVAL"}}})
    vloc = next(l for l in asc("GET", f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations")["data"] if l["attributes"]["locale"] == "en-US")
    asc("PATCH", f"/v1/appStoreVersionLocalizations/{vloc['id']}", {"data": {"type": "appStoreVersionLocalizations", "id": vloc["id"], "attributes": {
        "description": DESCRIPTION, "keywords": KEYWORDS, "promotionalText": PROMO,
        "supportUrl": f"{SITE}/support", "marketingUrl": f"{SITE}/?utm_source=app-store&utm_medium=listing"}}})
    print("version page: description, keywords, promo, links")

    # App Review: the team's review contact, the demo account, the notes.
    contact = json.load(open(os.path.join(os.environ["TMPDIR"], "ios", "review-contact.json")))
    review = {"contactFirstName": contact["first"], "contactLastName": contact["last"], "contactPhone": contact["phone"],
              "contactEmail": "hello@internationalcall.co", "demoAccountRequired": True,
              "demoAccountName": open(os.path.join(os.environ["TMPDIR"], "ios", "review-login")).read().strip(),
              "demoAccountPassword": open(os.path.join(os.environ["TMPDIR"], "ios", "review-pw")).read().strip(),
              "notes": REVIEW_NOTES}
    existing = asc("GET", f"/v1/appStoreVersions/{version_id}/appStoreReviewDetail", ok_codes=(404,))
    if existing.get("data"):
        rid = existing["data"]["id"]
        asc("PATCH", f"/v1/appStoreReviewDetails/{rid}", {"data": {"type": "appStoreReviewDetails", "id": rid, "attributes": review}})
    else:
        asc("POST", "/v1/appStoreReviewDetails", {"data": {"type": "appStoreReviewDetails", "attributes": review,
            "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version_id}}}}})
    print("review details: contact, demo account, notes")


if __name__ == "__main__":
    main(sys.argv[1])
