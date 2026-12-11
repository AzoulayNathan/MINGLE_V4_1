# Rapport de recette V4.1 — Editorial Edition (corrections)

**Verdict global : PARTIEL** (démo locale enrichie et testée ; production P0 non branchée)

Date : 2026-03-11 · Dossier : `MINGLE_V4_1_VERIFIE/MINGLE_V4_1` · Serveur : `http://127.0.0.1:8080`

## Synthèse

| Domaine | Statut | Preuve |
|---|---|---|
| Accueil / DA V4 | **PASS** | Composition, palette, hero, navbar B, The Meeting, Find My Plan préservés |
| 3 univers éditoriaux | **PASS** | Concept / Communauté / Solidaire distincts + asides + FAQ enrichies |
| Motion narratif | **PASS** | `signature.js` : `is-in` une fois, `unobserve`, reduced-motion, mount dual |
| Questionnaire 6 étapes | **PASS** | Parcours navigateur : social, zones, visibility, notif_booking présents |
| Catalogue instantané | **PASS** | Filtres change/debounce/URL (existant) + 11 tests API |
| Assets SVG | **PASS** | 24 posters + 3 éditoriaux servis ; photos accueil conservées |
| Studio 5 familles | **PASS** | 5 `<details>` + wizard événement 7 étapes + autosave local |
| API / syntaxe | **PASS** | 11/11 unittest ; `node --check` app.js, signature.js, sw.js |
| E2E navigateur/API | **PASS** (local) | `docs/E2E_SMOKE_V41.txt` 34/34 + parcours questionnaire + wizard |
| Polices licenciées | **PARTIEL** | DM Sans via Google Fonts (OFL) ; Recoleta absente → fallback Georgia |
| Production P0 (auth réelle, Stripe, Resend, SSR…) | **FAIL / reporté** | Socle démo uniquement — voir `CDC_RECHECK_V4.md` |
| Safari/iPhone/Android physiques | **PARTIEL** | Emulation mobile 390×844 ; devices physiques non branchés ici |

## Corrections livrées dans cette passe

1. **Studio** — formulaire événement en assistant 7 étapes (identité → publication), brouillon `localStorage`, choix photo/affiche (`poster:`), handlers next/prev/save.
2. **Questionnaire** — champs CDC : sociabilité, zones, visibilité, notifications ; persistance draft étapes 3–4.
3. **Éditorial** — leads / chapitres / FAQ / blocs « aside » distincts (parcours, charte, contribution) sans fausse preuve sociale ni Connect actif.
4. **Motion** — `story-enhanced` + `is-in`/`story-seen` une fois ; CSS progressive (texte lisible sans JS) ; `MingleMotion.mount` aligné sur `MingleV4`.
5. **UI démo** — un bandeau global clarifié (fictif / non indexable / pas de paiement réel) ; avertissement réservation conservé.
6. **Encodage** — réparation mojibake UTF-8 dans `data/showcase.sqlite` (`tools/fix_mojibake_db.py`).
7. **Licences** — `docs/ASSETS_LICENSES_V41.md`.

## Commandes de vérification

```bat
python -m unittest discover -s tests -v
node --check public/app.js
node --check public/signature.js
node --check public/sw.js
python tools/e2e_smoke_v41.py http://127.0.0.1:8080
```

Démarrage : `START_MINGLE.bat` ou `python launch_demo.py --port 8080`.

Comptes démo : `demo@mingle.local` / `studio@mingle.local` — `MingleDemo2027!` (aucun secret réel).

## Secrets nécessaires (production future uniquement)

Ne jamais coller de clés dans le chat. Prévoir dans `.env.local` côté propriétaire MINGLE : Supabase, Stripe test, Resend, stockage. Aucun de ces services n’est branché dans cette archive démo.

## Installation

1. Extraire l’archive dans un dossier neuf.
2. Python 3.11+ ; premier lancement installe le venv si besoin.
3. Ouvrir `http://127.0.0.1:8080/` — mode démo forcé, refus du mode production réseau.

## Non-régression explicite

- Accueil V4, couleurs `#6E0D2E` `#F7F0E6` `#FFC82E` `#FF5B4D` `#C9B6FF`, logo, hero, signatures motion : non altérés arbitrairement.
- Aucune fonctionnalité retirée ; routes Studio conservées sous 5 familles.
- Connect non annoncé comme disponible.
- Événements fictifs : `noindex` + bandeau ; paiement simulé signalé.
