from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
t = (ROOT / "public" / "app.js").read_text(encoding="utf-8", errors="replace")
out = []

def w(s=""):
    out.append(s)

w(f"function editorial @ {t.find('function editorial')}")
w(f"editorialSpecs @ {t.find('const editorialSpecs')}")

i = t.find("const editorialSpecs")
w("\n=== editorialSpecs ===")
w(t[i : i + 5000])

j = t.find("function editorial")
w("\n=== function editorial ===")
w(t[j : j + 3500])

si = t.find("Pilotage")
w("\n=== studio families ===")
w(t[max(0, si - 400) : si + 1500])

su = t.find("function signup")
w("\n=== signup ===")
w(t[su : su + 2800])

# event form
for needle in ['data-form="event"', "Nouvelle sortie", "autosave", "studio-wizard", "event-step"]:
    w(f"{needle}: {t.find(needle)}")

# filters availability universe
for needle in ["availability", "available", "universe", "pillar", "Réinitialiser", "reset"]:
    w(f"filter-ish {needle}: {t.count(needle)}")

(ROOT / "tools" / "_dig_out.txt").write_text("\n".join(out), encoding="utf-8")
print("wrote", len(out), "lines")
