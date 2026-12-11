from pathlib import Path
import re
root = Path(__file__).resolve().parents[1]
t = (root / "public" / "app.js").read_text(encoding="utf-8", errors="replace")
o = []
for needle in ["sidebar", "studio-main", "studioPage(", "/studio/", "Clients & ventes", "Communication", "Organisation"]:
    o.append(f"{needle} idx={t.find(needle)} count={t.count(needle)}")
i = t.find("shell(`<div class=\"studio\"")
if i < 0:
    i = t.find("class=\"studio\"")
o.append(f"\nstudio shell {i}")
o.append(t[i:i+2500] if i >= 0 else "none")
links = re.findall(r"/studio/[a-z_]+", t)
o.append("\nstudio routes " + str(sorted(set(links))))
# also look for nav construction near end of studioPage
j = t.find("studio-main")
o.append(f"\nstudio-main context:\n{t[max(0,j-200):j+800]}")
(root / "tools" / "_studio_nav.txt").write_text("\n".join(o), encoding="utf-8")
print("wrote")
