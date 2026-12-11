# MINGLE V4.1 — Contrôle de relivraison

## Constats et corrections
- Archive originale : test CRC et extraction réussis dans cet environnement. Cause du problème rencontré sur l'ordinateur destinataire non déterminée.
- Six SVG thématiques comportaient un caractère & non échappé dans leur titre XML : apero, food, games, party, sport, travel. Corrigés, sans changement graphique.
- Lanceur local : vérification du port, attente de /api/health avant ouverture du navigateur, installation pip seulement si dépendances absentes. Scripts BAT en CRLF, sans BOM. Aucune base de données réelle incluse.
- Suppression du cache Python compilé livré précédemment et des caches générés par les tests.
- Aperçu V4.1 régénéré à partir du projet et d'une base temporaire.

## Contrôles effectués
- 11/11 tests unitaires/intégration API, y compris concurrence et billetterie.
- Syntaxe de tous les JS publics et compilation Python vérifiées.
- 21 PNG/WebP publics vérifiés par Pillow, 36 SVG publics analysés comme XML après correction, JSON et manifeste analysés.
- Conteneur DOCX du cahier des charges : CRC correct.
- 72 fichiers publics servis avec HTTP 200 et contenu identique au disque ; 9 routes SPA principales retournent HTTP 200.
- Lanceur Python : démarrage, santé API et page d'accueil vérifiés avec base temporaire.
- Aperçu régénéré : 38 écrans, 76 contrôles Chromium hors ligne à 1440 et 390 px, aucune image manquante ou erreur JS détectée. Filtres 24 → 2 → 0, navigation du questionnaire, groupes Studio, animations et simulateur vérifiés. Ces contrôles visuels ont précédé la correction des six SVG autonomes et le dernier empaquetage ; les SVG corrigés ont ensuite été validés par analyse XML.
- ZIP final : format ZIP standard Deflate sans ZIP64, noms ASCII, vérification CRC et extraction dans un second dossier ; empreintes SHA-256 des fichiers comparées à MANIFEST_SHA256.txt.

## Limites
Le démarrage est testé sous Linux, pas sur un ordinateur Windows physique. Chromium bloque la navigation directe vers localhost dans cet environnement (ERR_BLOCKED_BY_ADMINISTRATOR), donc pas de recette E2E navigateur/API directe. Les intégrations de production Stripe, Supabase et Resend, les photos authentiques HD, les polices officielles et l'application native restent à finaliser. Cette relivraison conserve la V4.1 locale, pas une nouvelle version fonctionnelle ni une certification de production.
