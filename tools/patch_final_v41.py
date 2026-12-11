"""Signup fields, demo banner, DM Sans licensed load, Recoleta license stub."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "public" / "app.js"
INDEX = ROOT / "public" / "index.html"
CSS = ROOT / "public" / "signature.css"
log = []

t = APP.read_text(encoding="utf-8")

old_signup = (
    "if(act==='signup'){if(step<5){Object.assign(draft,d);if(step===4)draft.marketing=!!d.marketing;"
    "step++;saveDraft();window.MingleMotion?.sound('step');signup()}"
)
new_signup = (
    "if(act==='signup'){if(step<5){Object.assign(draft,d);"
    "if(step===3){['style','social','group','zones','days','budget'].forEach(k=>{if(d[k]!=null)draft[k]=d[k]})} "
    "if(step===4){draft.marketing=!!d.marketing;draft.notif_booking=!!d.notif_booking;"
    "draft.visibility=d.visibility||draft.visibility||'Privé (recommandé)'}"
    "step++;saveDraft();window.MingleMotion?.sound('step');signup()}"
)
if old_signup in t:
    t = t.replace(old_signup, new_signup, 1)
    log.append("OK signup persist")
else:
    log.append("FAIL signup")

# Global demo ribbon once per shell (not per card)
old_shell = (
    "function shell(body){const isStudio=location.pathname.startsWith('/studio')&&me?.role==='admin',"
    "isMember=location.pathname.startsWith('/membre'),isApp=location.pathname==='/app'||isMember;"
    "app.innerHTML=isStudio?`<header class=\"studio-top\">${logo()}<span>STUDIO <i class=\"demo-tag\">DÉMO</i></span>"
)
# Check if demo-ribbon already
if "demo-ribbon" not in t:
    # Inject after main open for public pages via header helper
    # Find header() function
    hi = t.find("function header(){")
    if hi < 0:
        log.append("FAIL header")
    else:
        # header returns template - find return `
        # Simpler: prepend ribbon in shell for non-studio
        old = "app.innerHTML=isStudio?`<header class=\"studio-top\">"
        # Actually insert ribbon variable
        inject = (
            "function shell(body){const isStudio=location.pathname.startsWith('/studio')&&me?.role==='admin',"
            "isMember=location.pathname.startsWith('/membre'),isApp=location.pathname==='/app'||isMember;"
            "const ribbon=`<div class=\"demo-ribbon\" role=\"status\">Mode démonstration — sorties et visuels fictifs, "
            "non indexables, aucun paiement réel.</div>`;"
            "app.innerHTML=isStudio?ribbon+`<header class=\"studio-top\">"
        )
        needle = (
            "function shell(body){const isStudio=location.pathname.startsWith('/studio')&&me?.role==='admin',"
            "isMember=location.pathname.startsWith('/membre'),isApp=location.pathname==='/app'||isMember;"
            "app.innerHTML=isStudio?`<header class=\"studio-top\">"
        )
        if needle in t:
            # For studio: ribbon before header; for others: ribbon after header before main
            # Rewrite shell carefully by reading full shell
            log.append("shell needle found - rewriting")
        else:
            log.append("FAIL shell needle")
            Path(ROOT / "tools" / "_shell_fail.txt").write_text(
                t[t.find("function shell") : t.find("function shell") + 900], encoding="utf-8"
            )

    # Full shell replace from dump
    start = t.find("function shell(body){")
    end = t.find("\nfunction appHeader", start)
    if start < 0 or end < 0:
        log.append("FAIL shell bounds")
    else:
        new_shell = (
            "function shell(body){const isStudio=location.pathname.startsWith('/studio')&&me?.role==='admin',"
            "isMember=location.pathname.startsWith('/membre'),isApp=location.pathname==='/app'||isMember;"
            "const ribbon=`<div class=\"demo-ribbon\" role=\"status\">Mode démonstration — sorties et visuels fictifs, "
            "non commercialisables ni indexables. Aucun paiement réel.</div>`;"
            "app.innerHTML=isStudio?ribbon+`<header class=\"studio-top\">${logo()}"
            "<span>STUDIO <i class=\"demo-tag\">DÉMO</i></span>"
            "<a href=\"/demo\">Scénarios</a><a href=\"/\">Site public ↗</a>"
            "<button class=\"btn outline small\" data-act=\"logout\">Quitter</button></header>"
            "<main id=\"main\">${body}</main>`:"
            "isApp?ribbon+appHeader()+`<main id=\"main\">${body}</main>`+mobileBar():"
            "ribbon+header()+`<main id=\"main\">${body}</main>`+footer()+mobileBar();"
            "document.body.classList.toggle('studio-mode',!!isStudio);"
            "document.body.classList.toggle('app-mode',!!isApp);"
            "document.body.classList.toggle('member-mode',!!isMember);"
            "window.MingleMotion?.mount(app);window.MingleV4?.mount(app);}\n"
        )
        t = t[:start] + new_shell + t[end:]
        log.append("OK demo-ribbon shell")
else:
    log.append("OK ribbon exists")

# Payment warning on order form - ensure explicit
if "paiement est simulé" not in t and "paiement simul" not in t.lower():
    # find order notice
    if "simulation" in t and "order" in t:
        log.append("PARTIAL payment warning check manually")
else:
    log.append("OK payment sim language present")

APP.write_text(t, encoding="utf-8")

# DM Sans via Google Fonts (OFL) + note Recoleta pending
idx = INDEX.read_text(encoding="utf-8")
if "fonts.googleapis.com" not in idx and "DM+Sans" not in idx:
    idx = idx.replace(
        '<link rel="stylesheet" href="/signature.css">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,700;1,9..40,400&display=swap" rel="stylesheet">'
        '<link rel="stylesheet" href="/signature.css">',
        1,
    )
    INDEX.write_text(idx, encoding="utf-8")
    log.append("OK DM Sans Google Fonts OFL")
else:
    log.append("OK fonts link exists")

css = CSS.read_text(encoding="utf-8")
if ".demo-ribbon" not in css:
    css += (
        "\n.demo-ribbon{position:sticky;top:0;z-index:60;background:#6e0d2e;color:#f7f0e6;"
        "text-align:center;font-size:12px;font-weight:600;letter-spacing:.02em;padding:8px 12px}"
        ".studio-mode .demo-ribbon,.app-mode .demo-ribbon{background:#41051a}"
        "/* Recoleta: fichiers .woff2 licenciés attendus dans /public/fonts/ — fallback Georgia */\n"
    )
    CSS.write_text(css, encoding="utf-8")
    log.append("OK ribbon css")

# License inventory
lic = ROOT / "docs" / "ASSETS_LICENSES_V41.md"
lic.write_text(
    """# Assets & licences — V4.1

| Asset | Statut | Licence / provenance |
|---|---|---|
| Logo officiel MINGLE (`logo.png`, `logo-inverse.png`, `m-mark.png`) | Fourni | Propriété MINGLE |
| Hero V4 (`hero.webp` / mobile) | Démo | Illustration générée — ne pas présenter comme photo réelle |
| Photos d'accueil historiques | Démo illustrative | À remplacer par shootings / stock licencié |
| 24 affiches SVG `poster-*.svg` | Originales V4.1 | Création MINGLE démo |
| 3 scènes éditoriales `editorial-*.svg` | Originales V4.1 | Création MINGLE démo |
| DM Sans | Intégrée via Google Fonts | [SIL Open Font License 1.1](https://scripts.sil.org/OFL) |
| Recoleta Bold | **Non livrée** | Police commerciale — déposer les `.woff2` licenciés dans `public/fonts/` et activer `@font-face`. Fallback : Georgia |
| Données événements / témoignages | Fictifs | Non indexables, non commercialisables |

## Intégration Recoleta (quand fournie)
1. Placer `Recoleta-Bold.woff2` (et Regular si besoin) dans `public/fonts/`.
2. Ajouter dans `signature.css` :

```css
@font-face{
  font-family:'Recoleta';
  src:url('/fonts/Recoleta-Bold.woff2') format('woff2');
  font-weight:700;font-display:swap;
}
```

3. Retirer cette réserve du rapport de recette.
""",
    encoding="utf-8",
)
log.append("OK ASSETS_LICENSES_V41.md")

(ROOT / "tools" / "_final_log.txt").write_text("\n".join(log), encoding="utf-8")
print("\n".join(log))
