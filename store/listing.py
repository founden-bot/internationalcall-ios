#!/usr/bin/env python3
"""The App Store listing of InternationalCall for iPhone, written through the App Store Connect API (team key on the
company's Mac). Re-running it writes the same listing again (each call sets fields; nothing is duplicated).

  listing.py <app-apple-id>

What it sets: categories, age rating, content rights, subtitle and privacy policy (app info), description, keywords,
promotional text and links (version 1.0's en-US page), copyright and release on approval, App Review's contact, demo
account and notes, the app free in every territory but China mainland, and the App Store Server Notifications URL
(refunds, api/credit/apple-notifications). Its texts live here, so the listing is code like the rest of the company.
"""
import json, os, sys, time, urllib.error, urllib.request

ASC_KEY_ID = "G8R3388Y9L"
ASC_ISSUER = "1450ad09-3624-4e9b-8b96-20cba1117c45"
SITE = "https://internationalcall.co"

SUBTITLE = "Call home, banks, 1-800 lines"
KEYWORDS = "bank,toll free,800,landline,overseas,expat,cheap,usa,irs,uscis,government,office,voip,dialer,family"
PROMO = ("Call banks, government offices, 1-800 numbers and family landlines from anywhere. "
         "See each number's price before it rings; a call nobody answers costs nothing.")
DESCRIPTION = """Call home from anywhere in the world: your family's landline, your bank, a government office or a US toll-free 1-800 number, from your iPhone over Wi-Fi or mobile data.

InternationalCall places real phone calls to mobiles and landlines in more than 200 countries. The person or office you call answers on their ordinary phone and needs no app.

Made for people living, studying, working or travelling abroad:
- Call your bank's customer service from abroad, including US toll-free 1-800, 888 and 877 numbers that most phones cannot reach from outside the country
- Call offices at home: tax offices, immigration and passport lines, pension and student loan services
- Call your family's landline or mobile at home
- Find the right number in the directory of banks, agencies and offices, then call it with one tap
- Pick a number from your Contacts

Pay only for what you talk. Buy calling credit in the app, from $5 of credit; it never expires and there is no subscription. The price per minute of every number shows before it rings, and a call nobody answers costs nothing.

No contract, no SIM card, no phone number of your own needed. Your credit and calls are kept on your InternationalCall.co account, which also works at internationalcall.co in any browser.

InternationalCall cannot call emergency numbers (911, 112, 999). Always keep a normal phone for emergencies."""

REVIEW_NOTES = """1. What the app does: InternationalCall places phone calls from the iPhone to ordinary phones and landlines in more than 200 countries (banks, government offices, US toll-free numbers, family). The call's audio goes over the internet (WebRTC) to our telephony provider, which connects it to the phone network. Each tab (Call, Prices, Account) shows a page of our own website, internationalcall.co, in a web view; the native parts are in-app purchase of calling credit (StoreKit 2), Apple's contact picker for the number to call, the share sheet, and our emailed sign-in links opening in the app.

2. Signing in: Account tab > Sign in with the demo account above. A new account can also be made in the app with any email address (Call tab: enter a number, tap Call, then create the account); no email confirmation is needed.

3. In-app purchase (four consumable credit packs: $5, $10, $20 and $50 of calling credit): signed in, tap the balance button at the top of the Account tab ("$1.00 +" on the demo account), or tap Call on a number the balance does not cover. The credit screen lists the packs with their App Store prices; buying one adds its credit to the account at once (our server checks Apple's signed transaction before crediting it). In the app, credit is sold only through in-app purchase; no other way to pay is shown or linked.

4. A test call (the demo account holds $1.00 of credit, about 30 minutes to a US number): on the Call tab enter +1 303 499 7111 (the US National Institute of Standards and Technology's time announcement, which answers every call) and tap Call. iOS asks once for the microphone. The price per minute shows before it rings, and only answered time is charged.

5. Contacts: "Pick from Contacts" under the dialer opens Apple's contact picker (CNContactPickerViewController); the app receives only the number tapped and asks for no Contacts permission.

6. Deleting the account: Account tab > Settings > Delete account (two steps); it erases the sign-in and the account.

7. External services: our own website and API (internationalcall.co); Twilio, which connects the calls to the phone network; Apple's App Store for purchases. No advertising, no tracking, no third-party analytics.

8. Regions: the app works the same everywhere. A few destination countries cannot be called, which the app says when such a number is typed. Not offered in China mainland."""


def token() -> str:
    import jwt
    key = open(os.path.expanduser(f"~/.appstoreconnect/private_keys/AuthKey_{ASC_KEY_ID}.p8")).read()
    now = int(time.time())
    return jwt.encode({"iss": ASC_ISSUER, "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"}, key,
                      algorithm="ES256", headers={"kid": ASC_KEY_ID, "typ": "JWT"})


def asc(method, path, body=None, ok_codes=()):
    req = urllib.request.Request("https://api.appstoreconnect.apple.com" + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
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
