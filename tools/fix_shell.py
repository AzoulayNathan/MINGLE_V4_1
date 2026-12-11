from pathlib import Path

app = Path(__file__).resolve().parents[1] / "public" / "app.js"
t = app.read_text(encoding="utf-8")
start = t.find("function shell(body){")
end = t.find("\nfunction appHeader", start)
if start < 0 or end < 0:
    raise SystemExit(f"bounds {start} {end}")

new_shell = r"""function shell(body){const isStudio=location.pathname.startsWith('/studio')&&me?.role==='admin',isMember=location.pathname.startsWith('/membre'),isApp=location.pathname==='/app'||isMember;app.innerHTML=isStudio?`<header class="studio-top">${logo()}<span>STUDIO <i class="demo-tag">DÉMO</i></span><a href="/demo">Scénarios</a><a href="/">Site public ↗</a><button class="btn outline small" data-act="logout">Quitter</button></header><div class="demo-strip"><span>Mode démo Studio — données fictives, aucune action réelle.</span></div><main id="main">${body}</main>`:isApp?appHeader()+`<main id="main">${body}</main>`+mobileBar():header()+`<main id="main">${body}</main>`+footer()+mobileBar();document.body.classList.toggle('studio-mode',!!isStudio);document.body.classList.toggle('app-mode',!!isApp);document.body.classList.toggle('member-mode',!!isMember);(window.MingleV4||window.MingleMotion)?.mount?.(app);}
"""

t = t[:start] + new_shell + t[end:]

# Ensure public demo-strip has the global disclaimer
for old in [
    "MODE DÉMO · aucun paiement réel",
    "MODE DÉMO - aucun paiement réel",
    "MODE DÉMO — aucun paiement réel",
]:
    if old in t:
        t = t.replace(
            old,
            "Mode démo — sorties et visuels fictifs, non indexables. Aucun paiement réel.",
            1,
        )
        break

app.write_text(t, encoding="utf-8")
print("shell fixed, has ${body}:", "${body}" in new_shell)
print("demo-strip text present:", "non indexables" in t)
