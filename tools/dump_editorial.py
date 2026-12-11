from pathlib import Path

t = Path(__file__).resolve().parents[1].joinpath("public/app.js").read_text(encoding="utf-8")
out = Path(__file__).resolve().parent
i = t.find("function editorial")
out.joinpath("_editorial_snip.js").write_text(t[i : i + 4000], encoding="utf-8")
j = t.find("editorialSpecs=")
start = t.find("{", j)
depth = 0
for n, ch in enumerate(t[start:], start):
    if ch == "{":
        depth += 1
    elif ch == "}":
        depth -= 1
        if depth == 0:
            out.joinpath("_editorial_specs.js").write_text(t[j : n + 1], encoding="utf-8")
            print("specs", n + 1 - j)
            break
print("social in app", "name=\"social\"" in t or "'social'" in t)
print("zones", "'zones'" in t)
print("visibility", "'visibility'" in t)
print("notif_booking", "notif_booking" in t)
# formData includes checkboxes?
print("formData fn", t[t.find("function formData") : t.find("function formData") + 350])
