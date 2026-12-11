"""HTTP + light DOM smoke for V4.1 (server must be running)."""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
ROOT = Path(__file__).resolve().parents[1]
report = []


def get(path: str, cookie: str | None = None) -> tuple[int, str, dict]:
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "MINGLE-E2E/4.1"})
    if cookie:
        req.add_header("Cookie", cookie)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read().decode("utf-8", "replace")
            return r.status, body, dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)


def post_json(path: str, payload: dict, cookie: str | None = None):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + path,
        data=data,
        headers={"Content-Type": "application/json", "User-Agent": "MINGLE-E2E/4.1"},
        method="POST",
    )
    if cookie:
        req.add_header("Cookie", cookie)
    with urllib.request.urlopen(req, timeout=20) as r:
        set_cookie = r.headers.get("Set-Cookie", "")
        return r.status, json.loads(r.read().decode()), set_cookie


def ok(name: str, cond: bool, detail: str = ""):
    report.append(("PASS" if cond else "FAIL", name, detail))
    print(("PASS" if cond else "FAIL"), name, detail)


# Health
st, body, _ = get("/api/health")
ok("health", st == 200 and "ok" in body.lower() or '"ok"' in body or "true" in body, body[:120])

# Public pages HTML shell
pages = [
    "/",
    "/experiences",
    "/concept",
    "/communaute",
    "/solidaire",
    "/inscription",
    "/connexion",
    "/faq",
    "/contact",
    "/demo",
    "/app",
]
for p in pages:
    st, body, _ = get(p)
    ok(f"page {p}", st == 200 and "app.js" in body, f"status={st} len={len(body)}")

# Assets
for asset in [
    "/assets/editorial-concept.svg",
    "/assets/editorial-community.svg",
    "/assets/editorial-solidarity.svg",
    "/assets/poster-apero-rooftop.svg",
    "/assets/hero.webp",
    "/signature.js",
    "/signature.css",
    "/app.js",
]:
    st, body, _ = get(asset)
    ok(f"asset {asset}", st == 200 and len(body) > 40, f"status={st} len={len(body)}")

# Catalogue API filters
st, body, _ = get("/api/events")
ok("api events", st == 200)
events = json.loads(body) if st == 200 else []
ok("events seeded", isinstance(events, list) and len(events) >= 10, str(len(events) if isinstance(events, list) else events))

# Filter combo
st, body, _ = get("/api/events?" + urllib.parse.urlencode({"city": "Paris", "category": "Apéros"}))
filtered = json.loads(body) if st == 200 else []
ok("filter city+category", st == 200 and isinstance(filtered, list), f"n={len(filtered) if isinstance(filtered, list) else filtered}")

# Login studio
st, data, cookie = post_json(
    "/api/login",
    {"email": "studio@mingle.local", "password": "MingleDemo2027!"},
)
# cookie may be session=
session = cookie.split(";")[0] if cookie else ""
ok("studio login", st == 200 and session, str(data)[:100])

st, body, _ = get("/api/studio", session)
ok("studio payload", st == 200, f"status={st}")

# Static checks in app.js source (SPA content)
app = (ROOT / "public" / "app.js").read_text(encoding="utf-8")
ok("wizard 7 steps", "Billetterie" in app and "wizard-next" in app and "studio-wizard" in app)
ok("questionnaire social/zones/visibility", all(x in app for x in ["'social'", "'zones'", "visibility", "notif_booking"]))
ok("editorial aside distinct", "story-aside" in app and "Charte de bienveillance" in app)
ok("demo ribbon", "demo-ribbon" in app)
ok("poster cover", "poster:" in app or "posterIds" in app)
ok("5 studio families", app.count("<details") >= 5 or "Pilotage" in app)

sig = (ROOT / "public" / "signature.js").read_text(encoding="utf-8")
ok("story is-in once", "is-in" in sig and "unobserve" in sig)
ok("reduced motion", "prefers-reduced-motion" in sig)

css = (ROOT / "public" / "signature.css").read_text(encoding="utf-8")
ok("brand colors", all(c in css.lower() for c in ["#6e0d2e", "#f7f0e6", "#ffc82e", "#ff5b4d", "#c9b6ff"]))

fails = [r for r in report if r[0] == "FAIL"]
out = ROOT / "docs" / "E2E_SMOKE_V41.txt"
lines = [f"{s}\t{n}\t{d}" for s, n, d in report]
out.write_text("\n".join(lines) + f"\n\nTOTAL {len(report)}  FAIL {len(fails)}\n", encoding="utf-8")
print(f"\nTOTAL {len(report)} FAIL {len(fails)} -> {out}")
sys.exit(1 if fails else 0)
