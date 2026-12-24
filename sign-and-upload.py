#!/usr/bin/env python3
"""Send one GitHub build of the iPhone app to App Store Connect, from the company's Mac.

  sign-and-upload.py <build-number>           # package only (writes the .ipa, prints its path)
  sign-and-upload.py <build-number> --upload  # ... and upload it to App Store Connect through the platform's build door
  sign-and-upload.py <build-number> --as <version> <new-build-number> [--upload]
                                              # the same compiled app under a new version, for a version that changes only
                                              # its store page (a name, say): no compile, so no wait for GitHub's Macs

GitHub's Mac runner compiles the app unsigned (ci/build.sh), so nothing secret is ever on GitHub. Here the app gets an
ad-hoc signature that only carries its entitlements; the platform's App Store build door signs it for the App Store with
the team's certificate and a profile of our bundle id, uploads it and answers Apple's processing state (since 23 Dec 2026;
before, this script signed with a certificate of its own through rcodesign, which had to be fetched every time). Run the
upload inside a builder turn, where FOUNDEN_BACKEND_URL, FOUNDEN_COMPANY_ID and FOUNDEN_API_TOKEN are set.
"""
import json, os, subprocess, sys, tempfile, time, urllib.parse, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
RELEASES = "https://github.com/founden-bot/internationalcall-ios/releases/download"
BUNDLE = "co.internationalcall.app"


def run(*args, **kw):
    return subprocess.run(list(args), check=True, capture_output=True, text=True, **kw).stdout


def package(build: str, work: str, version: str = "", number: str = "") -> str:
    zip_path = os.path.join(work, "app.zip")
    urllib.request.urlretrieve(f"{RELEASES}/build-{build}/InternationalCall.app.zip", zip_path)
    payload = os.path.join(work, "Payload")
    os.makedirs(payload)
    run("ditto", "-x", "-k", zip_path, payload)
    app = os.path.join(payload, "InternationalCall.app")
    if version:
        info = os.path.join(app, "Info.plist")
        run("plutil", "-replace", "CFBundleShortVersionString", "-string", version, info)
        run("plutil", "-replace", "CFBundleVersion", "-string", number, info)
        build = number
    run("codesign", "--force", "--sign", "-", "--entitlements",
        os.path.join(HERE, "InternationalCall", "InternationalCall.entitlements"), app)
    run("codesign", "--verify", "--deep", "--strict", app)

    ipa = os.path.join(work, f"InternationalCall-{build}.ipa")
    run("zip", "-qry", ipa, "Payload", cwd=work)
    print("packaged", ipa)
    return ipa


def builds_door(query: str) -> str:
    return (f"{os.environ['FOUNDEN_BACKEND_URL']}/enterprise/companies/{os.environ['FOUNDEN_COMPANY_ID']}"
            f"/app-store/builds?{query}")


def door_call(method: str, url: str, data: bytes | None = None, content_type: str = "application/json", timeout: int = 120):
    req = urllib.request.Request(url, method=method, data=data,
                                 headers={"Authorization": "Bearer " + os.environ["FOUNDEN_API_TOKEN"],
                                          "Content-Type": content_type})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            text = r.read().decode()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {url.split('/app-store/')[-1]} -> {e.code} {e.read().decode()[:1500]}")


def upload(ipa: str, build: str) -> None:
    name = os.path.basename(ipa)
    with open(ipa, "rb") as f:
        data = f.read()
    answer = door_call("POST", builds_door(urllib.parse.urlencode({"name": name})), data,
                       content_type="application/octet-stream", timeout=900)
    print("uploaded", build, json.dumps(answer)[:2000])
    # The door answers Apple's processing state of this upload; GET ...?bundle_id= lists every upload of the app
    # ({"uploads": [{"upload_id", "version", "build", "state", "errors", "warnings"}, ...]}), so follow this one by id
    # (or by its build number) until Apple has processed it.
    mine = answer.get("upload_id") or ((answer.get("uploads") or [{}])[0].get("upload_id"))
    # Apple takes 2 to 30 minutes: follow it for a minute and a half, then say where it stands.
    for _ in range(6):
        uploads = answer.get("uploads") or [answer]
        this = next((u for u in uploads if (mine and u.get("upload_id") == mine)
                     or (not mine and str(u.get("build")) == str(build))), None)
        if this and this.get("state") in ("COMPLETE", "FAILED"):
            print(build, this["state"], json.dumps({k: this.get(k) for k in ("errors", "warnings")})[:2000])
            return
        time.sleep(15)
        answer = door_call("GET", builds_door(urllib.parse.urlencode({"bundle_id": BUNDLE})))
    print(build, (this or {}).get("state"), "at Apple: read it again later with GET .../app-store/builds?bundle_id=" + BUNDLE)


if __name__ == "__main__":
    build = sys.argv[1]
    work = tempfile.mkdtemp(prefix=f"ic-ios-{build}-", dir=os.environ.get("TMPDIR"))
    version = number = ""
    if "--as" in sys.argv:
        version, number = sys.argv[sys.argv.index("--as") + 1:][:2]
    ipa = package(build, work, version, number)
    build = number or build
    if "--upload" in sys.argv:
        upload(ipa, build)
