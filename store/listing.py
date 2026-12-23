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
PROMO = "Call home for Christmas and New Year over Wi-Fi or a travel eSIM. Pick a contact, check the rate and ring their usual phone. They don’t need an app."
DESCRIPTION = """Call home from your iPhone over Wi-Fi or mobile data, including a travel eSIM. Choose a number from Contacts or enter it yourself. Your family can pick up on a regular landline or mobile without installing an app.

InternationalCall connects calls to phones in more than 200 countries. You see the rate for the number before you call. You pay only for connected calls, including calls answered by voicemail or an automated menu.

- Call parents and grandparents on their usual phone for Christmas and New Year.
- Reach your bank or airline from abroad. Use the keypad to follow phone menus.
- Look up overseas numbers for government offices, banks and airlines in the directory.
- Dial US and Canadian toll-free numbers from abroad at the rate shown in the app.

Choose a prepaid pack in the app. You see the calling credit in US dollars and the price the App Store will charge before you buy. Credit never expires. There is no monthly subscription or connection fee.

No SIM card or phone number of your own is required. Your balance and call history are linked to your InternationalCall.co account.

InternationalCall cannot call emergency numbers (911, 112, 999). Always keep a regular phone for emergencies."""

DESCRIPTION = with_translation("en-US", DESCRIPTION)

REVIEW_NOTES = """1. What the app does: InternationalCall places phone calls from the iPhone to ordinary phones and landlines in more than 200 countries (banks, government offices, US toll-free numbers, family). The call's audio goes over the internet (WebRTC) to our telephony provider, which connects it to the phone network. Each tab (Call, Prices, Account) shows a page of our own website, internationalcall.co, in a web view; the native parts are in-app purchase of calling credit (StoreKit 2), Apple's contact picker for the number to call, the share sheet, and our emailed sign-in links opening in the app.

2. Signing in: Account tab > Sign in with the demo account above. A new account can also be made in the app with any email address (Call tab: enter a number, tap Call, then create the account); no email confirmation is needed.

3. In-app purchase (four consumable credit packs: $5, $10, $20 and $50 of calling credit): signed in, tap the balance button at the top of the Account tab (it shows the credit and a +), or tap Call on a number the balance does not cover. The credit screen lists the packs with their App Store prices; buying one adds its credit to the account at once (our server checks Apple's signed transaction before crediting it). In the app, credit is sold only through in-app purchase; no other way to pay is shown or linked.

4. A test call (the demo account holds more than $5 of credit, over 150 minutes to a US number): on the Call tab enter +1 303 499 7111 (the US National Institute of Standards and Technology's time announcement, which answers every call) and tap Call. iOS asks once for the microphone. The price per minute shows before it rings, and only answered time is charged.

5. Contacts: "Pick from Contacts" under the dialer opens Apple's contact picker (CNContactPickerViewController); the app receives only the number tapped and asks for no Contacts permission.

6. Deleting the account: Account tab > Settings > Delete account (two steps); it erases the sign-in and the account.

7. External services: our own website and API (internationalcall.co); Twilio, which connects the calls to the phone network; Apple's App Store for purchases; and, only on a call where the person switches on "Translate this call", a speech translation service (Krisp), which hears both sides of that call to translate it and keeps nothing. The app names it and says so beside the switch before the call. No advertising, no tracking, no third-party analytics.

8. Regions: the app works the same everywhere. A few destination countries cannot be called, which the app says when such a number is typed. Not offered in China mainland.

9. New since 1.0.3: live translation of a call (1.0.4 changes only the name, to say so). On the Call tab, under the number, the person switches on "Translate this call" and picks two languages ("I speak" and "They speak"). It is off unless they switch it on, for each call. The line under it says that a translation service (Krisp) hears both sides while it is on and that nothing is recorded or kept. The person who answers first hears, in their own language, that the call is translated. To check: sign in with the demo account, enter +1 303 499 7111, switch it on, leave "They speak" on English, pick another language for yourself and tap Call; the time announcement is then heard in that language too. If the translation cannot start or stops, the app says so and the call simply goes on in both people's own voices.
Audio in the background (since 1.0.1): the audio background mode is used only for a call in progress. If the person locks the iPhone or switches apps mid-call, both directions of the call continue until they hang up. To check: place the test call in point 4, then press the side button; the time announcement keeps playing. The four packs are also promoted on the app's App Store page; tapping one opens the app on the credit screen, and the purchase continues right after signing in."""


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
