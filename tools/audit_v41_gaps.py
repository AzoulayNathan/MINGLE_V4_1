"""Audit V4.1 verified archive against PROMPT_CURSOR_V41 priorities."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
app = (ROOT / "public" / "app.js").read_text(encoding="utf-8", errors="replace")
sig_js = (ROOT / "public" / "signature.js").read_text(encoding="utf-8", errors="replace")
sig_css = (ROOT / "public" / "signature.css").read_text(encoding="utf-8", errors="replace")

checks = {
    "home/hero": ["function home(", "hero", "highlight"],
    "navbar B": ["topbar", "navlinks", "aria-current"],
    "editorial concept": ["function concept", "La vie se partage", "data-story-chapter"],
    "editorial community": ["function community", "Viens comme tu es"],
    "editorial solidaire": ["function solidaire", "Ensemble, on peut faire plus", "1 %"],
    "editorial SVGs": ["editorial-concept.svg", "editorial-community.svg", "editorial-solidarity.svg"],
    "questionnaire 6": ["function signup", "step", "onboarding", "questionnaire"],
    "catalogue filters": ["function experiences", "arrondissement", "replaceState", "debounce"],
    "posters": ["poster-", "coverFor", "posterSrc"],
    "studio 5 families": ["Pilotage", "Clients & ventes", "Communication", "Organisation", "studio-family"],
    "event wizard": ["wizard", "autosave", "étape", "etape"],
    "badges cleanup": ["Visuel illustratif", "image générée", "générée"],
    "demo strip single": ["MODE DÉMO", "VERSION DE DÉMONSTRATION", "demo-strip"],
    "motion story": ["mountStory", "data-story-chapter", "IntersectionObserver"],
    "celebrations": ["celebrate", "Mingle Pass", "signature-feedback"],
}

print("=== app.js feature scan ===")
for name, needles in checks.items():
    hit = [n for n in needles if n.lower() in app.lower() or n in app or n in sig_js]
    miss = [n for n in needles if n not in hit]
    status = "OK" if len(hit) >= max(1, len(needles) // 2) else "GAP"
    print(f"{status:3} {name}: hit={hit} miss={miss}")

# badge occurrences
for badge in ["Visuel illustratif", "image générée", "générée", "Illustration générée", "démo"]:
    print(f"count '{badge}' in app.js:", app.count(badge))

# posters on disk
posters = list((ROOT / "public" / "assets").glob("poster-*.svg"))
editorials = list((ROOT / "public" / "assets").glob("editorial-*.svg"))
print(f"\nposters on disk: {len(posters)}")
print(f"editorials on disk: {len(editorials)}")

# catalogue image mapping
cat = (ROOT / "public" / "assets" / "catalogue.json").read_text(encoding="utf-8", errors="replace")
print("catalogue poster refs:", cat.count("poster"))
print("catalogue webp refs:", cat.count(".webp"))

# studio routes
studio_tabs = re.findall(r"studio[/=]['\"]?([a-z_]+)", app, flags=re.I)
print("studio tab-like refs sample:", sorted(set(studio_tabs))[:40])

# signup steps
for pat in ["step===0", "step===1", "step===2", "step===3", "step===4", "step===5", "step<5", "step<6"]:
    print(pat, app.count(pat))

# filter fields
for f in ["city", "arr", "period", "category", "age", "kind", "budget", "availability", "universe", "sort"]:
    print(f"filter/{f}:", "name=\"" + f + "\"" in app or f"name='{f}'" in app or f"'{f}'" in app)

print("\nsignature.js mountStory:", "mountStory" in sig_js)
print("signature.css story:", sig_css.count("story"))
print("app.js size", len(app), "sig.js", len(sig_js), "sig.css", len(sig_css))
