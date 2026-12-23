#!/usr/bin/env python3
"""Sign one GitHub build of the Mac app, pack its App Store installer and upload it, from the company's Mac.

  sign-and-upload-mac.py <build-number>           # sign and pack only (the .pkg lands in .attachments/app-store/)
  sign-and-upload-mac.py <build-number> --upload  # ... and upload it through the platform's App Store build door

As sign-and-upload.py does for the iPhone: GitHub compiles unsigned (ci/build-mac.sh), and only here are the keys. The
app is signed with our own Mac App Distribution certificate (.attachments/private/ios/mac/{mac.key,app.cer}) and the
Mac App Store profile of co.internationalcall.app (app.provisionprofile), by rcodesign from the files themselves, so
the Mac's keychains are never touched. The installer around it carries a Mac Installer Distribution signature: with
installer.cer beside mac.key it is signed here; without one the platform's door signs it (Apple allows a team only a
few such certificates, and other companies of the founder's hold them).
"""
import importlib.util, os, plistlib, shutil, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("phone", os.path.join(HERE, "sign-and-upload.py"))
phone = importlib.util.module_from_spec(spec)
spec.loader.exec_module(phone)
PRIVATE = os.path.join(phone.PRIVATE, "mac")


def pem(name: str, work: str) -> str:
    out = os.path.join(work, name + ".pem")
    phone.run("/usr/bin/openssl", "x509", "-inform", "der", "-in", os.path.join(PRIVATE, name + ".cer"), "-out", out)
    return out


def sign(build: str, work: str) -> str:
    archive = os.path.join(work, "app.zip")
    urllib.request.urlretrieve(f"{phone.RELEASES}/mac-{build}/InternationalCallMac.app.zip", archive)
    phone.run("ditto", "-x", "-k", archive, work)
    app = os.path.join(work, "InternationalCall.app")
    shutil.copy(os.path.join(PRIVATE, "app.provisionprofile"), os.path.join(app, "Contents", "embedded.provisionprofile"))
    phone.run("xattr", "-cr", app)
    with open(os.path.join(HERE, "Mac", "InternationalCallMac.entitlements"), "rb") as f:
        entitlements = plistlib.load(f)
    entitlements |= {"com.apple.application-identifier": f"{phone.TEAM}.{phone.BUNDLE}", "com.apple.developer.team-identifier": phone.TEAM}
    wanted = os.path.join(work, "entitlements.plist")
    with open(wanted, "wb") as f:
        plistlib.dump(entitlements, f)
    phone.run(phone.RCODESIGN, "sign", "--pem-file", os.path.join(PRIVATE, "mac.key"), "--pem-file", pem("app", work),
              "--entitlements-xml-file", wanted, "--code-signature-flags", "runtime", app)
    phone.run("codesign", "--verify", "--deep", "--strict", app)
    print(subprocess.run(["codesign", "-dvv", app], capture_output=True, text=True).stderr)

    package = os.path.join(work, f"InternationalCall-mac-{build}.pkg")
    phone.run("productbuild", "--component", app, "/Applications", package)
    if os.path.exists(os.path.join(PRIVATE, "installer.cer")):
        phone.run(phone.RCODESIGN, "sign", "--pem-file", os.path.join(PRIVATE, "mac.key"), "--pem-file", pem("installer", work), package)
        print(subprocess.run(["pkgutil", "--check-signature", package], capture_output=True, text=True).stdout)
    # Kept in the workspace, where the platform can read it (a company file holds 6 MB at most, less than this).
    kept = os.path.join(HERE, "..", ".attachments", "app-store")
    os.makedirs(kept, exist_ok=True)
    package = os.path.realpath(shutil.copy(package, kept))
    print("packed", package)
    return package


if __name__ == "__main__":
    build = sys.argv[1]
    package = sign(build, tempfile.mkdtemp(prefix=f"ic-mac-{build}-", dir=os.environ.get("TMPDIR")))
    if "--upload" in sys.argv:
        phone.upload(package, build)
