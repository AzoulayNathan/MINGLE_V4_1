from pathlib import Path
import re

app = Path(__file__).resolve().parents[1] / "public" / "app.js"
t = app.read_text(encoding="utf-8", errors="replace")

# Find page router
for key in ["concept", "communaute", "communauté", "solidaire", "experiences", "signup", "studio"]:
    idxs = [m.start() for m in re.finditer(re.escape(key), t, flags=re.I)]
    print(key, "count", len(idxs), "first", idxs[:5])

# Extract editorial page builders by searching distinctive strings
for label, needle in [
    ("concept_block", "La vie se partage"),
    ("community_block", "Viens comme tu es"),
    ("solidaire_block", "Ensemble, on peut faire plus"),
    ("poster_map", "poster-"),
    ("visuel", "Visuel illustratif"),
    ("studio_nav", "Pilotage"),
    ("filters", "replaceState"),
]:
    i = t.find(needle)
    print("\n====", label, "at", i, "====")
    if i >= 0:
        print(t[max(0, i - 200) : i + 500])

# Cover / image helper
for pat in [r"function\s+\w*[Cc]over\w*\([^)]*\)\{[^}]+\}", r"poster-\$\{", r"assets/\$\{", r"\.webp"]:
    ms = list(re.finditer(pat, t))
    print(pat, "matches", len(ms))
    if ms:
        print(ms[0].group(0)[:200])
