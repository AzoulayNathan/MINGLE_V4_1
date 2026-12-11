from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
t = (ROOT / "public" / "app.js").read_text(encoding="utf-8", errors="replace")
lines = []

def dump(label, start, n=2000):
    lines.append(f"\n=== {label} @ {start} ===")
    if start < 0:
        lines.append("MISSING")
        return
    lines.append(t[start : start + n])

# questions definition
qi = t.find("const questions")
if qi < 0:
    qi = t.find("questions=[")
dump("questions", qi, 3500)

# studio shell / families
for needle in ["studioFamilies", "studio-nav", "famille", "family-group", "data-family", "Sorties", "new-event"]:
    lines.append(f"{needle}: {t.find(needle)}")

# new event modal/form
ni = t.find("data-act=\"new-event\"")
# find handler
hi = t.find("new-event")
dump("near new-event first", hi, 800)
# find form builder
fi = t.find("data-form=\"event\"")
dump("event form", max(0, fi - 200), 2500)

# catalogue filter panel
ci = t.find("function catalogue")
if ci < 0:
    ci = t.find("filter-panel")
dump("catalogue/filters", ci if ci >= 0 else t.find("Réinitialiser"), 2000)

# studio groups UI
for needle in ["studio-group", "studio-family", "group-open", "accordion", "Pilotage", "Clients"]:
    lines.append(f"nav {needle}: count={t.count(needle)} idx={t.find(needle)}")

si = t.find("function studio")
dump("studio fn start", si, 1800)

(ROOT / "tools" / "_dig_more.txt").write_text("\n".join(lines), encoding="utf-8")
print("ok", len(lines))
