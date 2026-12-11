# MINGLE V4.1 — Editorial Edition (archive vérifiée)
Version locale enrichie, fondée sur la V3 et les choix graphiques validés. Ce n'est pas une version certifiée production. Aucune transaction ou campagne réelle.

## Démarrage
- Windows : extraire le ZIP dans un **nouveau dossier**, double-cliquer sur `START_MINGLE.bat`. Python 3.11+ requis, accès pip si les dépendances ne sont pas déjà installées.
- Linux/macOS : `sh start.sh`.
- Site : http://127.0.0.1:8080/ ; scénarios : `/demo` ; PWA : `/app` ; Studio : `/studio`.
- Les scripts utilisent `data/showcase.sqlite`, base fictive séparée. Ne jamais copier une base réelle dans ce dossier. Le serveur refuse le mode production et une interface réseau non locale.
- Les boutons de `/demo` ouvrent les comptes fictifs adaptés. Si nécessaire : `demo@mingle.local` ou `studio@mingle.local`, mot de passe local `MingleDemo2027!`. Pas de secret réel.
- Pour rejouer les données initiales (dont check-in en cours, brouillon, annulé, complet), arrêter le serveur puis utiliser `RESET_DEMO.bat` ou renommer la base fictive. Ne pas supprimer une base réelle.

## Nouveautés V4
- The Meeting : rencontre de deux formes, pop du logo officiel, slogan plus grand, éclat solaire, arrivée du logo dans la navbar, son synthétique facultatif et replay.
- CTA utilisant le m recadré du logo officiel, transition courte vers l'inscription, bloc final centré ; bouton de recherche avec animation distincte.
- Navbar B flottante bordeaux, état actif en fond doux, aucun soulignement jaune permanent, version claire au scroll sans changement de hauteur.
- Neuf SVG thématiques originaux intégrés, hover et clic avec transition non bloquante. Contrôleur unique `public/signature.js`, feuille active `public/signature.css` (source consolidée depuis les feuilles historiques). Les anciens JS ne sont plus chargés.
- Hero autonome 1672×941, version mobile 840 px, généré pour la démonstration ; autres photos historiques encore illustratives. Aucun upscale ni photo réelle MINGLE revendiquée.
- Recherche Paris par arrondissement (1er à 20e), sélecteurs colorés, bandeau quatre étapes alignées, grand CTA, newsletter et trois pages éditoriales enrichies.
- App PWA `/app` : navigation mobile, écran d'ouverture commun, billets et profil. Pas de binaire natif.
- Confirmations d'inscription, réservation simulée et scan après succès API ; animation du billet/QR à l'ouverture. Match et Together restent des animations de démonstration, pas des fonctionnalités sociales actives.
- Studio : filtres combinés ville, mois de la sortie, catégorie, événement et statut sur dashboard, sorties et finance ; recherche/tri/statut des tableaux ; formulaire de création avec date locale de Paris convertie en UTC ; prévisionnel conservé. Données de démo supplémentaires pour brouillon, annulé et complet sur base fraîche.
- Les 24 annonces fictives, recommandations, comptes, commandes, QR, historique, exports serveur et protections API locales sont conservés.

## Recette et documents
- `docs/DA_VALIDEE.png`, `docs/CAHIER_DES_CHARGES.docx` : sources de vérité.
- `docs/CDC_RECHECK_V4.md` : matrice des 22 sections + R01–R18, statut restant.
- `docs/MOTION_V4.md` : déclencheurs, règles et assets.
- `docs/TEST_REPORT_V4.txt`, `docs/VISUAL_REPORT_V4.txt` : résultats.
- `PROMPT_CURSOR.md` : prompt de reprise V4 ; `docs/SEO_GEO_V3.md` : recherche SEO/GEO conservée.
- `python -m unittest discover -s tests -v`, `node --check public/app.js`, `node --check public/signature.js`, `node --check public/sw.js`.
- `python tools/snapshot_v4.py chemin.html` (Python, Node et serveur local) : 33 écrans hors ligne avec données éphémères. Il ne faut pas utiliser cet aperçu pour confirmer une transaction. `python tools/visual_v4.py chemin.html dossier_sortie` nécessite Playwright Python et Chromium (adapter le chemin sur Windows).
- Son désactivé par défaut ; activation via ♪. Au chargement, l'audio peut être bloqué par le navigateur jusqu'au premier geste. Replay après activation pour entendre le pop. Respect de reduced-motion.

## Non livré / blocages
Les photos réellement prises par MINGLE, polices Recoleta/DM Sans licenciées et fichier Figma ne sont pas fournis. Le hero HD est une illustration IA, les autres photos de la démo peuvent encore manquer de définition. Les sélecteurs sont des contrôles natifs stylisés (pas encore les bottom sheets mobiles dessinés). Le navigateur a bloqué localhost et le domaine de test : la recette visuelle Chromium hors ligne est distincte d'un E2E navigateur/API réel. Les 11 tests d'intégration API ont été exécutés contre le serveur local. Les services de production, rôles granulaires, campagne réelle, CMS, Connect, facturation et remboursements avancés restent à finaliser. Ne pas exposer cette base fictive au public.

## V4.1 Editorial Edition
Voir `docs/STATUS_V41.md` et `PROMPT_CURSOR_V41.md`. L'aperçu autonome `docs/APERCU_V41.html` contient les 38 écrans. Démarrage inchangé. Aucun raccordement de production ajouté.

## Archive vérifiée — démarrage
Extraire tous les fichiers, idéalement dans C:\MINGLE. Le nouveau lanceur attend la réponse de /api/health avant d'ouvrir le navigateur. Les dépendances sont installées au premier démarrage uniquement si nécessaires. Si le port 8080 est occupé, fermer le serveur précédent, ou lancer `.venv\Scripts\python.exe launch_demo.py --port 8081` sous Windows. L'aperçu autonome `docs/APERCU_V41.html` ne nécessite aucune installation. Voir `docs/VERIFICATION_ARCHIVE.md`.
