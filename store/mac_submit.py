#!/usr/bin/env python3
"""Sends a version of the Mac app to App Review: its build, its screenshots, then the version.

  mac_submit.py <mac-app-store-version-id> <build-number> [<screenshots dir>] [--send]

The build must have been uploaded (sign-and-upload-mac.py) and processed. <screenshots dir> holds a folder per language
(compose-mac.mjs); a language without its own shows the English ones. Without --send everything is put in place and nothing is submitted. The credit packs are
already approved with the iPhone app, so they do not ride along.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing import asc  # noqa: E402
from submit import upload_screenshots  # noqa: E402


def main(version_id: str, build_number: str, folder: str | None, send: bool) -> None:
    app_id = asc("GET", f"/v1/appStoreVersions/{version_id}?include=app")["data"]["relationships"]["app"]["data"]["id"]
    builds = asc("GET", f"/v1/builds?filter[app]={app_id}&filter[version]={build_number}&filter[preReleaseVersion.platform]=MAC_OS")["data"]
    if not builds or builds[0]["attributes"]["processingState"] != "VALID":
        raise SystemExit(f"build {build_number} is not ready: {[b['attributes']['processingState'] for b in builds]}")
    asc("PATCH", f"/v1/appStoreVersions/{version_id}/relationships/build", {"data": {"type": "builds", "id": builds[0]["id"]}})
    print("build", build_number, "chosen for the version")
    if folder:
        for locale in sorted(d for d in os.listdir(folder) if os.path.isdir(os.path.join(folder, d))):
            print(locale)
            upload_screenshots(version_id, os.path.join(folder, locale), locale=locale, display="APP_DESKTOP")
    if not send:
        return
    drafts = asc("GET", f"/v1/reviewSubmissions?filter[app]={app_id}&filter[state]=READY_FOR_REVIEW&filter[platform]=MAC_OS")["data"]
    submission = drafts[0] if drafts else asc("POST", "/v1/reviewSubmissions", {"data": {"type": "reviewSubmissions",
        "attributes": {"platform": "MAC_OS"}, "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}})["data"]
    asc("POST", "/v1/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems", "relationships": {
        "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": submission["id"]}},
        "appStoreVersion": {"data": {"type": "appStoreVersions", "id": version_id}}}}}, ok_codes=(409,))
    done = asc("PATCH", f"/v1/reviewSubmissions/{submission['id']}", {"data": {"type": "reviewSubmissions", "id": submission["id"],
        "attributes": {"submitted": True}}})
    print("review submission", submission["id"], done["data"]["attributes"].get("state"))


if __name__ == "__main__":
    words = [a for a in sys.argv[1:] if a != "--send"]
    main(words[0], words[1], words[2] if len(words) > 2 else None, "--send" in sys.argv)
