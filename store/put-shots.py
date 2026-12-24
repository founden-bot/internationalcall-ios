#!/usr/bin/env python3
"""Puts the composed screenshots of compose-translate.sh on a version of the iPhone app.

  put-shots.py <version-id> <folder> [ipad]

With "ipad" the pictures go in the 13-inch iPad's set (2064x2752), which every iPad shows, and the iPhone's stay as they are.

A language whose folder holds one shot (it already has a set of its own) gets it as its second screenshot, the others
kept and in their order. A language whose folder holds a whole set gets that set in place of what it had. Languages
without screenshots of their own show the English ones, which is Apple's rule.
"""
import hashlib, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing import asc  # noqa: E402
from submit import DISPLAY as IPHONE, upload_screenshots  # noqa: E402

DISPLAY = "APP_IPAD_PRO_3GEN_129" if "ipad" in sys.argv[3:] else IPHONE

# A folder is named after the App Store language it is for; these also serve the languages that read the same.
LOCALES = {"en": ["en-US"], "de": ["de-DE"], "fr": ["fr-FR", "fr-CA"], "nl": ["nl-NL"],
           "en-US": ["en-US", "en-CA", "en-GB", "en-AU"], "fr-FR": ["fr-FR", "fr-CA"]}


def add_second(version_id: str, path: str, locale: str) -> str:
    loc = next(l for l in asc("GET", f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations?limit=200")["data"]
               if l["attributes"]["locale"] == locale)
    shot_set = next(s for s in asc("GET", f"/v1/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")["data"]
                    if s["attributes"]["screenshotDisplayType"] == DISPLAY)
    name, data = f"translate-{locale}.png", open(path, "rb").read()
    had = asc("GET", f"/v1/appScreenshotSets/{shot_set['id']}/appScreenshots")["data"]
    for old in [s for s in had if s["attributes"]["fileName"] == name]:  # running again replaces this shot alone
        asc("DELETE", f"/v1/appScreenshots/{old['id']}")
    had = [s["id"] for s in had if s["attributes"]["fileName"] != name]
    shot = asc("POST", "/v1/appScreenshots", {"data": {"type": "appScreenshots", "attributes": {"fileName": name, "fileSize": len(data)},
        "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": shot_set["id"]}}}}})["data"]
    for op in shot["attributes"]["uploadOperations"]:
        urllib.request.urlopen(urllib.request.Request(op["url"], data=data[op["offset"]:op["offset"] + op["length"]], method=op["method"],
            headers={h["name"]: h["value"] for h in op.get("requestHeaders") or []}), timeout=120).read()
    asc("PATCH", f"/v1/appScreenshots/{shot['id']}", {"data": {"type": "appScreenshots", "id": shot["id"],
        "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
    order = had[:1] + [shot["id"]] + had[1:]
    asc("PATCH", f"/v1/appScreenshotSets/{shot_set['id']}/relationships/appScreenshots",
        {"data": [{"type": "appScreenshots", "id": i} for i in order]})
    for _ in range(30):
        now = asc("GET", f"/v1/appScreenshotSets/{shot_set['id']}/appScreenshots")["data"]
        states = [s["attributes"].get("assetDeliveryState", {}).get("state") for s in now]
        if "FAILED" in states:
            raise SystemExit(f"{locale}: a screenshot failed Apple's check {states}")
        if all(s == "COMPLETE" for s in states):
            return f"{locale} {[s['attributes']['fileName'] for s in now]}"
        time.sleep(4)
    raise SystemExit(f"{locale}: Apple still checks the screenshots {states}")


def put(version_id: str, folder: str, locale: str) -> str:
    shots = sorted(f for f in os.listdir(folder) if f.endswith(".png"))
    if len(shots) == 1:
        return add_second(version_id, os.path.join(folder, shots[0]), locale)
    upload_screenshots(version_id, folder, locale, DISPLAY)
    return f"{locale} {shots}"


if __name__ == "__main__":
    version, root = sys.argv[1:3]
    jobs = [(os.path.join(root, d), l) for d in sorted(os.listdir(root)) for l in LOCALES.get(d, [d]) if os.path.isdir(os.path.join(root, d))]
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(lambda job: put(version, *job), jobs):
            print(line)
