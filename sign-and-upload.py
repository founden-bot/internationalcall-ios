#!/usr/bin/env python3
"""Sign one GitHub build of the iPhone app and upload it to App Store Connect, from the company's Mac.

  sign-and-upload.py <build-number>                 # sign and package only (writes the .ipa, prints its path)
  sign-and-upload.py <build-number> --upload <app>  # ... and upload it to the App Store app <app> (its Apple ID)

Why here: GitHub's Mac runner compiles the app unsigned (ci/build.sh), so nothing secret is ever on GitHub. Signing
needs the team's iOS Distribution certificate (made for this app through the App Store Connect API on 1 Dec 2026, its
key in .attachments/private/ios) and the App Store profile; the upload needs the team's App Store Connect key, which
stays in this Mac's ~/.appstoreconnect/private_keys. Signing reads the key and certificate files directly (rcodesign),
so the Mac's own keychains are never touched.

Needs: .attachments/private/ios/{dist.key,dist.cer,app.mobileprovision,AppleWWDRCAG3.cer}; PyJWT + cryptography for the
upload (a venv is fine: run it with that venv's python).
"""
import hashlib, json, os, plistlib, shutil, subprocess, sys, tempfile, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
PRIVATE = os.path.join(HERE, "..", ".attachments", "private", "ios")
RELEASES = "https://github.com/founden-bot/internationalcall-ios/releases/download"
TEAM = "ZX9KHY6763"
BUNDLE = "co.internationalcall.app"
ASC_KEY_ID = "G8R3388Y9L"
ASC_ISSUER = "1450ad09-3624-4e9b-8b96-20cba1117c45"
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


def asc_token() -> str:
    import jwt  # PyJWT
    key = open(os.path.expanduser(f"~/.appstoreconnect/private_keys/AuthKey_{ASC_KEY_ID}.p8")).read()
    now = int(time.time())
    return jwt.encode({"iss": ASC_ISSUER, "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"}, key,
                      algorithm="ES256", headers={"kid": ASC_KEY_ID, "typ": "JWT"})


def asc(method: str, path: str, body=None):
    req = urllib.request.Request("https://api.appstoreconnect.apple.com" + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + asc_token(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            text = r.read().decode()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path} -> {e.code} {e.read().decode()[:1500]}")


def upload(ipa: str, app_id: str, build: str) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        run("unzip", "-q", ipa, "Payload/InternationalCall.app/Info.plist", "-d", tmp)
        with open(os.path.join(tmp, "Payload/InternationalCall.app/Info.plist"), "rb") as f:
            info = plistlib.load(f)
    data = open(ipa, "rb").read()
    created = asc("POST", "/v1/buildUploads", {"data": {
        "type": "buildUploads",
        "attributes": {"cfBundleShortVersionString": info["CFBundleShortVersionString"],
                       "cfBundleVersion": info["CFBundleVersion"], "platform": "IOS"},
        "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}})
    upload_id = created["data"]["id"]
    file = asc("POST", "/v1/buildUploadFiles", {"data": {
        "type": "buildUploadFiles",
        "attributes": {"assetType": "ASSET", "fileName": os.path.basename(ipa), "fileSize": len(data),
                       "uti": "com.apple.ipa"},
        "relationships": {"buildUpload": {"data": {"type": "buildUploads", "id": upload_id}}}}})
    file_id = file["data"]["id"]
    for op in file["data"]["attributes"].get("uploadOperations") or []:
        chunk = data[op["offset"]:op["offset"] + op["length"]]
        headers = {h["name"]: h["value"] for h in op.get("requestHeaders") or []}
        req = urllib.request.Request(op["url"], data=chunk, method=op.get("method", "PUT"), headers=headers)
        with urllib.request.urlopen(req, timeout=600) as r:
            if r.status >= 300:
                raise SystemExit(f"upload part at {op['offset']} -> {r.status}")
    asc("PATCH", f"/v1/buildUploadFiles/{file_id}", {"data": {
        "type": "buildUploadFiles", "id": file_id,
        "attributes": {"uploaded": True,
                       "sourceFileChecksums": {"file": {"hash": hashlib.md5(data).hexdigest(), "algorithm": "MD5"}}}}})
    print("uploaded", build, "as build upload", upload_id)
    for _ in range(60):
        state = asc("GET", f"/v1/buildUploads/{upload_id}")["data"]["attributes"]["state"]
        print(json.dumps(state))
        if state.get("state") in ("COMPLETE", "FAILED"):
            return
        time.sleep(20)


if __name__ == "__main__":
    build = sys.argv[1]
    work = tempfile.mkdtemp(prefix=f"ic-ios-{build}-", dir=os.environ.get("TMPDIR"))
    ipa = sign(build, work)
    if "--upload" in sys.argv:
        upload(ipa, sys.argv[sys.argv.index("--upload") + 1], build)
