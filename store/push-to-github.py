#!/usr/bin/env python3
"""push.py <dir> <message>: one commit of every file under <dir> to founden-bot/internationalcall-ios (main), via the platform's GitHub door."""
import base64, json, os, subprocess, sys
REPO = "/repos/founden-bot/internationalcall-ios"
def gh(method, path, body=None):
    req = json.dumps({"method": method, "path": path, "body": body})
    out = subprocess.run(["curl", "-s", "-X", "POST", f"{os.environ['FOUNDEN_BACKEND_URL']}/enterprise/companies/{os.environ['FOUNDEN_COMPANY_ID']}/github",
        "-H", f"Authorization: Bearer {os.environ['FOUNDEN_API_TOKEN']}", "-H", "Content-Type: application/json", "--data-binary", "@-"],
        input=req.encode(), capture_output=True).stdout
    d = json.loads(out)
    if d.get("status", 0) >= 300: raise SystemExit(f"{method} {path} -> {d.get('status')} {json.dumps(d.get('body'))[:600]}")
    return d["body"]
root, msg = sys.argv[1], sys.argv[2]
head = gh("GET", f"{REPO}/git/ref/heads/main")["object"]["sha"]
base_tree = gh("GET", f"{REPO}/git/commits/{head}")["tree"]["sha"]
tree = []
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d not in ("out", "build", ".DS_Store", "__pycache__") and not d.endswith(".xcodeproj")]
    for f in fn:
        if f == ".DS_Store": continue
        p = os.path.join(dp, f); rel = os.path.relpath(p, root)
        mode = "100755" if os.access(p, os.X_OK) else "100644"
        data = open(p, "rb").read()
        try:
            tree.append({"path": rel, "mode": mode, "type": "blob", "content": data.decode("utf-8")})
        except UnicodeDecodeError:
            sha = gh("POST", f"{REPO}/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})["sha"]
            tree.append({"path": rel, "mode": mode, "type": "blob", "sha": sha})
t = gh("POST", f"{REPO}/git/trees", {"base_tree": base_tree, "tree": tree})["sha"]
c = gh("POST", f"{REPO}/git/commits", {"message": msg, "tree": t, "parents": [head]})["sha"]
gh("PATCH", f"{REPO}/git/refs/heads/main", {"sha": c})
print("pushed", c, len(tree), "files")
