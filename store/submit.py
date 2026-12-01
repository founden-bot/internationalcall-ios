#!/usr/bin/env python3
"""Sends version 1.0 of the iPhone app and its credit packs to App Review, through the App Store Connect API.

  submit.py <app-apple-id> [--screenshots <dir>]

--screenshots uploads every PNG in <dir> (sorted by name) as the English page's 6.9-inch iPhone screenshots first,
replacing any there. Then each credit pack is submitted (the first in-app purchases ride with the version), and a
review submission carrying version 1.0 is created and submitted. Apple's answer comes by email to the team and shows in
App Store Connect; `asc GET /v1/apps/<id>/appStoreVersions` reads the version's state.
"""
import hashlib, os, sys, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing import asc  # noqa: E402

DISPLAY = "APP_IPHONE_67"


def upload_screenshots(version_id: str, folder: str, locale: str = "en-US") -> None:
    loc = next(l for l in asc("GET", f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations")["data"]
               if l["attributes"]["locale"] == locale)
    sets = asc("GET", f"/v1/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")["data"]
    shot_set = next((s for s in sets if s["attributes"]["screenshotDisplayType"] == DISPLAY), None)
    if shot_set:
        for old in asc("GET", f"/v1/appScreenshotSets/{shot_set['id']}/appScreenshots")["data"]:
            asc("DELETE", f"/v1/appScreenshots/{old['id']}")
    else:
        shot_set = asc("POST", "/v1/appScreenshotSets", {"data": {"type": "appScreenshotSets",
            "attributes": {"screenshotDisplayType": DISPLAY},
            "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": loc["id"]}}}}})["data"]
    for name in sorted(f for f in os.listdir(folder) if f.endswith(".png")):
        data = open(os.path.join(folder, name), "rb").read()
        shot = asc("POST", "/v1/appScreenshots", {"data": {"type": "appScreenshots",
            "attributes": {"fileName": name, "fileSize": len(data)},
            "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": shot_set["id"]}}}}})["data"]
        for op in shot["attributes"]["uploadOperations"]:
            req = urllib.request.Request(op["url"], data=data[op["offset"]:op["offset"] + op["length"]], method=op["method"],
                                         headers={h["name"]: h["value"] for h in op.get("requestHeaders") or []})
            urllib.request.urlopen(req, timeout=120).read()
        asc("PATCH", f"/v1/appScreenshots/{shot['id']}", {"data": {"type": "appScreenshots", "id": shot["id"],
            "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
        print("screenshot", name)
    # Apple checks each image before the version can be submitted.
    for _ in range(30):
        states = [s["attributes"].get("assetDeliveryState", {}).get("state")
                  for s in asc("GET", f"/v1/appScreenshotSets/{shot_set['id']}/appScreenshots")["data"]]
        if all(st == "COMPLETE" for st in states):
            return
        if any(st == "FAILED" for st in states):
            raise SystemExit(f"a screenshot failed Apple's check: {states}")
        time.sleep(5)


def main(app_id: str) -> None:
    version = next(v for v in asc("GET", f"/v1/apps/{app_id}/appStoreVersions")["data"]
                   if v["attributes"]["appStoreState"] in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED"))
    if "--screenshots" in sys.argv:
        upload_screenshots(version["id"], sys.argv[sys.argv.index("--screenshots") + 1])
    # The version goes into a review submission first; Apple takes an app's first consumables only while a version is
    # being submitted ("FIRST_CONSUMABLE_MUST_BE_SUBMITTED_ON_VERSION"), so the packs are submitted after it is in the
    # submission and before the submission is sent.
    submission = {}
    for _ in range(12):
        submission = asc("POST", "/v1/reviewSubmissions", {"data": {"type": "reviewSubmissions",
            "attributes": {"platform": "IOS"}, "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}},
            ok_codes=(409,))
        if "_status" not in submission:
            break
        open_ones = asc("GET", f"/v1/reviewSubmissions?filter[app]={app_id}&filter[state]=READY_FOR_REVIEW")["data"]
        if open_ones:
            submission = {"data": open_ones[0]}
            break
        time.sleep(10)  # an earlier submission still being cancelled
    sid = submission["data"]["id"]
    asc("POST", "/v1/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems", "relationships": {
        "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": sid}},
        "appStoreVersion": {"data": {"type": "appStoreVersions", "id": version["id"]}}}}}, ok_codes=(409,))
    for iap in asc("GET", f"/v1/apps/{app_id}/inAppPurchasesV2?limit=50")["data"]:
        state = iap["attributes"].get("state")
        if state in ("READY_TO_SUBMIT", "DEVELOPER_ACTION_NEEDED", "REJECTED"):
            answer = asc("POST", "/v1/inAppPurchaseSubmissions", {"data": {"type": "inAppPurchaseSubmissions",
                "relationships": {"inAppPurchaseV2": {"data": {"type": "inAppPurchases", "id": iap["id"]}}}}}, ok_codes=(409, 422))
            print("pack", iap["attributes"]["productId"], state, "->", answer.get("_detail", "submitted")[:400])
            if "_status" in answer:
                # FIRST_CONSUMABLE_MUST_BE_SUBMITTED_ON_VERSION: an app's first consumables can only be attached to its
                # version on the version page in App Store Connect (the public API has no way), so stop here rather than
                # send a version whose credit screen would have nothing to sell.
                raise SystemExit("credit packs not accepted for review: attach them on the version page, then submit there")
        else:
            print("pack", iap["attributes"]["productId"], state)
    done = asc("PATCH", f"/v1/reviewSubmissions/{sid}", {"data": {"type": "reviewSubmissions", "id": sid,
        "attributes": {"submitted": True}}})
    print("review submission", sid, done["data"]["attributes"].get("state"))


if __name__ == "__main__":
    main(sys.argv[1])
