#!/usr/bin/env python3
"""Sign one GitHub build of the iPhone app and upload it to App Store Connect, from the company's Mac.

  sign-and-upload.py <build-number>           # sign and package only (writes the .ipa, prints its path)
  sign-and-upload.py <build-number> --upload  # ... and upload it to App Store Connect through the platform's build door

Why here: GitHub's Mac runner compiles the app unsigned (ci/build.sh), so nothing secret is ever on GitHub. Signing
needs the team's iOS Distribution certificate (made for this app through the App Store Connect API on 1 Dec 2026, its
key in .attachments/private/ios) and the App Store profile. Signing reads the key and certificate files directly
(rcodesign), so the Mac's own keychains are never touched. The upload goes through the platform's App Store build door
(the team's App Store Connect key is the platform's, never this company's): it takes the signed .ipa, finds our app by
its bundle id and answers Apple's processing state. Run the upload inside a builder turn, where FOUNDEN_BACKEND_URL,
FOUNDEN_COMPANY_ID and FOUNDEN_API_TOKEN are set.

Needs: .attachments/private/ios/{dist.key,dist.cer,app.mobileprovision,AppleWWDRCAG3.cer}.
"""
import json, os, plistlib, shutil, subprocess, sys, tempfile, time, urllib.parse, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
PRIVATE = os.path.join(HERE, "..", ".attachments", "private", "ios")
RELEASES = "https://github.com/founden-bot/internationalcall-ios/releases/download"
TEAM = "ZX9KHY6763"
BUNDLE = "co.internationalcall.app"
# rcodesign (apple-codesign 0.29.0, github.com/indygreg/apple-platform-rs): its path, or RCODESIGN in the environment.
RCODESIGN = os.environ.get("RCODESIGN", "rcodesign")


def run(*args, **kw):
    return subprocess.run(list(args), check=True, capture_output=True, text=True, **kw).stdout


def sign(build: str, work: str) -> str:
    zip_path = os.path.join(work, "app.zip")
    urllib.request.urlretrieve(f"{RELEASES}/build-{build}/InternationalCall.app.zip", zip_path)
    payload = os.path.join(work, "Payload")
    os.makedirs(payload)
    run("ditto", "-x", "-k", zip_path, payload)
    app = os.path.join(payload, "InternationalCall.app")
    shutil.copy(os.path.join(PRIVATE, "app.mobileprovision"), os.path.join(app, "embedded.mobileprovision"))

    entitlements = os.path.join(work, "entitlements.plist")
    with open(entitlements, "wb") as f:
        plistlib.dump({
            "application-identifier": f"{TEAM}.{BUNDLE}",
            "com.apple.developer.team-identifier": TEAM,
            "com.apple.developer.associated-domains": ["applinks:internationalcall.co"],
            "beta-reports-active": True,
            "get-task-allow": False,
        }, f)

    # rcodesign signs from the key and certificate files themselves (no keychain, so the Mac's own keychains and their
    # search list are never touched); it adds Apple's intermediate and root to the signature on its own.
    pem = os.path.join(work, "dist-cert.pem")
    run("/usr/bin/openssl", "x509", "-inform", "der", "-in", os.path.join(PRIVATE, "dist.cer"), "-out", pem)
    run(RCODESIGN, "sign", "--pem-file", os.path.join(PRIVATE, "dist.key"), "--pem-file", pem,
        "--entitlements-xml-file", entitlements, app)
    print(run(RCODESIGN, "print-signature-info", os.path.join(app, "InternationalCall"))[:1500])
    # Apple's own check of the result, as the App Store reads it.
    run("codesign", "--verify", "--deep", "--strict", app)

    ipa = os.path.join(work, f"InternationalCall-{build}.ipa")
    run("zip", "-qry", ipa, "Payload", cwd=work)
    print("signed", ipa)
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
    for _ in range(60):
        uploads = answer.get("uploads") or [answer]
        this = next((u for u in uploads if (mine and u.get("upload_id") == mine)
                     or (not mine and str(u.get("build")) == str(build))), None)
        if this and this.get("state") in ("COMPLETE", "FAILED"):
            print(build, this["state"], json.dumps({k: this.get(k) for k in ("errors", "warnings")})[:2000])
            return
        time.sleep(20)
        answer = door_call("GET", builds_door(urllib.parse.urlencode({"bundle_id": BUNDLE})))


if __name__ == "__main__":
    build = sys.argv[1]
    work = tempfile.mkdtemp(prefix=f"ic-ios-{build}-", dir=os.environ.get("TMPDIR"))
    ipa = sign(build, work)
    if "--upload" in sys.argv:
        upload(ipa, build)
